#!/usr/bin/env python3
"""Voix et bruits de personnages via l'API REST ElevenLabs, sans passer par RAFF.

La clé n'est pas dans le dépôt : dans l'environnement cloud « claude-tik-tok », le proxy ajoute
l'en-tête xi-api-key à chaque requête vers api.elevenlabs.io (secret réseau). Ailleurs, on peut
exporter XI_API_KEY.

usage :
  python3 tools/elevenlabs_api.py credits
  python3 tools/elevenlabs_api.py voix  projects/<nom>/script_fr.txt projects/<nom>/voice.mp3 [--estimer]
  python3 tools/elevenlabs_api.py bruit "young man sharp shocked gasp, close mic, no music" out.mp3 [--duree 1.5]
  python3 tools/elevenlabs_api.py bruits projects/<nom>/bruits.json [--estimer]

bruits.json : [{"nom": "gasp", "prompt": "...", "duree": 1.5}, ...] → projects/<nom>/bruits/<nom>.mp3
Un fichier déjà présent n'est jamais régénéré (pas de double dépense). Toute commande qui dépense
s'arrête si elle coûte plus que --max (défaut 1000 crédits) ou plus que le solde restant.
"""
import argparse, base64, json, os, sys, time
from pathlib import Path

import requests

API = 'https://api.elevenlabs.io'
VOIX_JUSTIN = '3BZLNrQEzQVYs6kPOW4S'      # « Justin Doré - Documentary Narrator » (FR standard)
MODELE_VOIX = 'eleven_v4'
MODELE_SFX = 'eleven_text_to_sound_v3'
FORMAT = 'mp3_44100_128'
COUT_SFX = 20                               # ~17 crédits mesurés par bruit, marge comprise


def _headers():
    h = {'Accept': 'application/json'}
    if os.environ.get('XI_API_KEY'):
        h['xi-api-key'] = os.environ['XI_API_KEY']
    return h


def _req(method, path, **kw):
    for essai in range(3):
        try:
            r = requests.request(method, API + path, headers=_headers(), timeout=180, **kw)
        except requests.ConnectionError as e:
            sys.exit(f'Connexion refusée vers api.elevenlabs.io ({e.__class__.__name__}). '
                     "La session ne tourne pas sur l'environnement « claude-tik-tok » ?")
        if r.status_code in (429, 500, 502, 503) and essai < 2:
            time.sleep(4 * (essai + 1)); continue
        if r.status_code == 401:
            sys.exit('401 : clé refusée. Vérifier le secret réseau (en-tête xi-api-key, hôte api.elevenlabs.io).')
        if not r.ok:
            sys.exit(f'Erreur {r.status_code} sur {path} : {r.text[:400]}')
        return r


def solde():
    s = _req('GET', '/v1/user/subscription').json()
    return s['character_limit'] - s['character_count'], s


def garde(cout, args):
    reste, _ = solde()
    print(f'Coût estimé : ~{cout} crédits ; solde : {reste}.')
    if args.estimer:
        sys.exit(0)
    if cout > reste:
        sys.exit('Solde insuffisant : rien lancé.')
    if cout > args.max:
        sys.exit(f'Au-dessus de --max {args.max} : demander l’accord de RAFF, puis relancer avec --max {cout + 50}.')


def cmd_credits(args):
    reste, s = solde()
    reset = time.strftime('%Y-%m-%d', time.localtime(s.get('next_character_count_reset_unix', 0)))
    print(f"Offre {s.get('tier')} : {s['character_count']}/{s['character_limit']} utilisés, reste {reste}, recharge {reset}.")


def cmd_voix(args):
    texte = Path(args.script).read_text(encoding='utf-8').strip()
    garde(len(texte), args)
    corps = {'text': texte, 'model_id': args.modele, 'language_code': 'fr'}
    r = _req('POST', f'/v1/text-to-speech/{args.voix_id}/with-timestamps?output_format={FORMAT}', json=corps)
    d = r.json()
    out = Path(args.sortie); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(d['audio_base64']))
    # Alignement caractère par caractère fourni par ElevenLabs → mots (même format que tools/aligner.py)
    al = d.get('normalized_alignment') or d.get('alignment')
    if al:
        mots = _mots(al)
        p = out.with_name('words.json' if out.stem == 'voice' else out.stem.replace('voice', 'words') + '.json')
        p.write_text(json.dumps(mots, ensure_ascii=False, indent=0), encoding='utf-8')
        print(f'{len(mots)} mots alignés → {p}')
    print(f'Voix → {out}')


def _mots(al):
    """Regroupe les caractères en mots, en ignorant les tags [..] de ton."""
    mots, cur, t0, t1, tag = [], '', None, None, False
    for ch, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if ch == '[': tag = True
        if tag:
            if ch == ']': tag = False
            continue
        if ch.isspace():
            if cur: mots.append([round(t0, 3), round(t1, 3), cur])
            cur, t0 = '', None
            continue
        if t0 is None: t0 = a
        cur += ch; t1 = b
    if cur: mots.append([round(t0, 3), round(t1, 3), cur])
    return mots


def _sfx(prompt, sortie, duree):
    corps = {'text': prompt, 'model_id': MODELE_SFX, 'prompt_influence': 0.5}
    if duree: corps['duration_seconds'] = duree
    r = _req('POST', f'/v1/sound-generation?output_format={FORMAT}', json=corps)
    sortie = Path(sortie); sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_bytes(r.content)
    print(f'Bruit → {sortie} ({len(r.content) // 1024} Ko)')


def cmd_bruit(args):
    garde(COUT_SFX, args)
    _sfx(args.prompt, args.sortie, args.duree)


def cmd_bruits(args):
    liste = json.loads(Path(args.fichier).read_text(encoding='utf-8'))
    dossier = Path(args.fichier).parent / 'bruits'
    a_faire = [b for b in liste if not (dossier / f"{b['nom']}.mp3").exists()]
    print(f'{len(a_faire)} bruit(s) à générer sur {len(liste)}.')
    if not a_faire:
        return
    garde(COUT_SFX * len(a_faire), args)
    for b in a_faire:
        _sfx(b['prompt'], dossier / f"{b['nom']}.mp3", b.get('duree'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('credits').set_defaults(f=cmd_credits)
    for nom, f in (('voix', cmd_voix), ('bruit', cmd_bruit), ('bruits', cmd_bruits)):
        p = sp.add_parser(nom); p.set_defaults(f=f)
        if nom == 'voix':
            p.add_argument('script'); p.add_argument('sortie')
            p.add_argument('--voix-id', default=VOIX_JUSTIN); p.add_argument('--modele', default=MODELE_VOIX)
        elif nom == 'bruit':
            p.add_argument('prompt'); p.add_argument('sortie'); p.add_argument('--duree', type=float)
        else:
            p.add_argument('fichier')
        p.add_argument('--estimer', action='store_true', help='afficher coût et solde, ne rien générer')
        p.add_argument('--max', type=int, default=1000, help='plafond de crédits sans accord de RAFF')
    args = ap.parse_args()
    args.f(args)


if __name__ == '__main__':
    main()
