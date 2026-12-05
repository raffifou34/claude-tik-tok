#!/usr/bin/env python3
"""Étape 6 — musique (rallongée sans ralentir), ducking sous la voix, volume, assemblage final.

    python3 -I tools/traduction/6_mixer.py <dossier> <sortie.mp4> [--sans-musique] [--adoucir-souffles] [--voix-brute]

--voix-brute + --sans-musique : voix fournie par l'utilisateur → un seul gain linéaire (vers -14 LUFS, crête ≤ -1 dBFS),
                ni restauration, ni limiteur, ni rééchantillonnage.

Entrées : video_fr_silent.mp4, voice_fr.wav, music.wav, words_fr.json
Musique : si elle est plus courte que la voix, on répète un passage de N temps choisi par similarité
          (chroma + MFCC, librosa) et on raccorde en fondu à puissance constante de 80 ms — jamais de ralenti.
Mix     : musique 5 dB sous la voix ; elle baisse de 4 dB quand la voix parle (9 dB sur la dernière phrase),
          creux d'égaliseur à 1,2 et 2,5 kHz pour dégager la voix ; fondu de sortie 2 s ;
          normalisation 2 passes + limiteur ≈ -11 LUFS (niveau des TikTok d'origine).
Contrôle: transcription du mix final (whisper medium) affichée à la fin.
"""
import json, os, subprocess, sys, wave
import numpy as np, soundfile as sf

D, OUT = sys.argv[1], sys.argv[2]; NO_MUSIC = "--sans-musique" in sys.argv
v, sr = sf.read(f"{D}/voice_fr.wav")
if v.ndim > 1: v = v.mean(1)

# --- Voice restoration. ElevenLabs takes arrive as 44.1 kHz MP3 but their content stops dead at ~8.5 kHz
# (-60 dB above 10 kHz): heard alone, that sounds muffled, "through a radio". If so: rebuild the missing air with
# exciter harmonics kept ONLY above 8.5 kHz and mixed in parallel (the 1–6 kHz body stays untouched),
# remove rumble < 75 Hz, ease the 220 Hz mud ([softly] takes are boomy), soften sibilants.
f_ = np.fft.rfftfreq(len(v), 1 / sr); P_ = np.abs(np.fft.rfft(v)) ** 2
air_db = 10 * np.log10(P_[(f_ >= 10000) & (f_ < 16000)].sum() / P_[(f_ >= 1000) & (f_ < 3000)].sum() + 1e-12)
if air_db < -40 and "--voix-brute" not in sys.argv:
    sf.write(f"{D}/.v_in.wav", v, sr)
    fc = ("[0:a]asplit[a][b];[a]highpass=f=75:poles=2,equalizer=f=220:t=q:w=1:g=-3[d];"
          "[b]aexciter=amount=4:drive=8.5:freq=5000:ceil=18000:listen=1,"
          "highpass=f=8500:poles=2,highpass=f=8500:poles=2,highpass=f=8500:poles=2,volume=5dB[h];"
          "[d][h]amix=inputs=2:normalize=0,deesser=i=0.3:m=0.5:f=0.5[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/.v_in.wav", "-filter_complex", fc, "-map", "[o]",
                    "-ar", str(sr), f"{D}/.v_rest.wav"], check=True)
    v, _ = sf.read(f"{D}/.v_rest.wav")
    if v.ndim > 1: v = v.mean(1)
    print(f"voix restaurée (aigus d'origine à {air_db:.0f} dB au-dessus de 10 kHz : coupés par ElevenLabs)")
    print("   -> mieux : générer la voix avec eleven_v3 (pleine bande, fond -85 dB) plutôt que v4 / multilingual_v2")

if NO_MUSIC and "--adoucir-souffles" in sys.argv:  # opt-in: would also flatten deliberate [sighs]/[exhales] tags
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from respirations import soften_breaths
    v, secs = soften_breaths(v, sr, f"{D}/words_fr.json", depth=10.0, margin=0.12)
    print(f"respirations adoucies : {secs:.2f} s atténuées de 10 dB")
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
mix = np.stack([v, v], 1)

if not NO_MUSIC:
    m, msr = sf.read(f"{D}/music.wav"); assert msr == sr, "music.wav et voice_fr.wav doivent être à 44,1 kHz"
    need = len(v) / sr
    while len(m) / sr < need + 0.5:  # extend by repeating a matching stretch of beats
        import librosa
        mono = m.mean(1).astype(np.float32)
        _, beats = librosa.beat.beat_track(y=mono, sr=sr); bt = librosa.frames_to_time(beats, sr=sr)
        hop = 512
        C = librosa.feature.chroma_cqt(y=mono, sr=sr, hop_length=hop); M = librosa.feature.mfcc(y=mono, sr=sr, hop_length=hop, n_mfcc=13)
        F = np.vstack([C / (np.linalg.norm(C, axis=0) + 1e-9), M / (np.linalg.norm(M, axis=0) + 1e-9)])
        want = need + 0.5 - len(m) / sr; dur = len(m) / sr; best = None; w = int(2.0 * sr / hop)
        for i, t1 in enumerate(bt):
            for t2 in bt[i + 1:]:
                L = t2 - t1
                if L < min(want, dur * 0.45) - 0.6 or L > want + 2.5 or t1 < 2 or t2 > dur - 2: continue
                a, b = int(t1 * sr / hop), int(t2 * sr / hop)
                sim = float(np.mean(np.sum(F[:, a - w:a + w] * F[:, b - w:b + w], axis=0)))
                if best is None or sim > best[0]: best = (sim, t1, t2)
        if best is None: raise SystemExit("pas de point de boucle trouvé : relancer avec --sans-musique ou fournir une musique")
        _, t1, t2 = best; a, b = int(t2 * sr), int(t1 * sr); xf = int(0.08 * sr)
        fade = np.linspace(0, np.pi / 2, xf)[:, None]
        m = np.concatenate([m[:a - xf], m[a - xf:a] * np.cos(fade) + m[b:b + xf] * np.sin(fade), m[b + xf:]])
        print(f"musique rallongée : boucle {t1:.2f}->{t2:.2f} s (similarité {best[0]:.3f}), durée {len(m) / sr:.2f} s")
    m = m[:len(v)]
    sf.write(f"{D}/.m.wav", m, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/.m.wav", "-af",
                    "equalizer=f=2500:t=q:w=1.0:g=-4,equalizer=f=1200:t=q:w=1.2:g=-2", f"{D}/.meq.wav"], check=True)
    meq, _ = sf.read(f"{D}/.meq.wav"); meq = meq[:len(v)]
    meq *= 10 ** (((db(v) - 5.0) - db(m.mean(1))) / 20)
    hop = int(0.01 * sr); n = len(v) // hop
    act = np.array([np.abs(v[i * hop:(i + 1) * hop]).max() for i in range(n)]) > 0.02
    words = json.load(open(f"{D}/words_fr.json"))
    starts = [w[0] for i, w in enumerate(words) if i == 0 or words[i - 1][2][-1:] in ".?!»"]
    depth = np.where(np.arange(n) * 0.01 >= starts[-1] - 0.3, 9.0, 4.0)
    sm = np.zeros(n); up, dn = 1 - np.exp(-1 / 6), 1 - np.exp(-1 / 35)
    for i in range(1, n): sm[i] = sm[i - 1] + (act[i] - sm[i - 1]) * (up if act[i] > sm[i - 1] else dn)
    duck = np.repeat(10 ** (-depth * sm / 20), hop); duck = np.pad(duck, (0, len(v) - len(duck)), constant_values=duck[-1])
    meq *= duck[:, None]; fo = int(2.0 * sr); meq[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    mix = mix + meq

sf.write(f"{D}/.mix_pre.wav", mix.astype(np.float32), sr)
if NO_MUSIC and "--voix-brute" in sys.argv:
    # Voice supplied by the user: ONE linear gain only (towards -14 LUFS but never past -1 dBFS peak), no limiter,
    # no resampling: the take is bit-for-bit what they heard on ElevenLabs, just louder.
    st = subprocess.run(["ffmpeg", "-nostats", "-i", f"{D}/.mix_pre.wav", "-af", "ebur128=peak=sample", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    I = float([l for l in st.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    gain = min(-14.0 - I, -1.0 - 20 * np.log10(np.abs(mix).max() + 1e-12))
    sf.write(f"{D}/mix_final.wav", (mix * 10 ** (gain / 20)).astype(np.float32), sr, subtype="PCM_24")
    print(f"voix brute : gain {gain:+.1f} dB, aucun autre traitement")
    TARGET = None
else:
    TARGET = -14.0 if NO_MUSIC else -10.5   # voice alone: TikTok reference level, no limiter squeeze (= no distortion)
if TARGET is not None:
  meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{D}/.mix_pre.wav", "-af", f"loudnorm=I={TARGET}:TP=-1.0:LRA=9:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
  j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
  ln = (f"loudnorm=I={TARGET}:TP=-1.0:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
        f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
  subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/.mix_pre.wav", "-af",
                  f"{ln}," + ("" if NO_MUSIC else "volume=1.5dB,") + "alimiter=limit=0.89:attack=3:release=60:level=false,aresample=48000",
                  "-c:a", "pcm_s16le", f"{D}/mix_final.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/video_fr_silent.mp4", "-i", f"{D}/mix_final.wav", "-map", "0:v",
                "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                "-movflags", "+faststart", OUT], check=True)
lufs = subprocess.run(["ffmpeg", "-nostats", "-i", OUT, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
print("volume intégré :", [l.strip() for l in lufs.splitlines() if l.strip().startswith("I:")][-1])

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-ac", "1", "-ar", "16000", f"{D}/.final16.wav"], check=True)
from faster_whisper import WhisperModel
a = np.frombuffer(wave.open(f"{D}/.final16.wav").readframes(10**9), np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel("medium", compute_type="int8").transcribe(a, language=os.environ.get("LANGUE", "fr"), beam_size=5)
print("transcription du mix final :\n", " ".join(s.text.strip() for s in segs))
