# « Le mariage » — dilemme 100 % original

## Texte ElevenLabs (à coller d'un bloc, voix Justin Doré, v4)

```
[fast-paced] Ta petite sœur se marie demain, et ce soir, tu viens de voir son fiancé embrasser une autre femme. C'était sur le parking du restaurant, à la fin de son enterrement de vie de garçon. Ils sont ensemble depuis six ans. Elle a choisi sa robe il y a un an, et elle t'a dit : « Ce sera le plus beau jour de ma vie. »

[calm] Votre père est malade. Les médecins lui donnent trois mois. Il s'accroche juste pour une chose : la conduire jusqu'à l'autel. Puis le fiancé te rattrape sous la pluie, en larmes. « C'était une erreur. Je l'aime. Ne lui gâche pas ça. » Si tu parles, tu brises le plus beau jour de ta sœur, et le dernier bonheur de ton père. Si tu te tais, elle épouse demain un homme qui lui ment déjà.

[slowly] Alors, ce soir, devant la porte de sa chambre... tu frappes, ou tu repars ?
```
≈ 760 caractères (≈ 760 crédits ElevenLabs).

## Images (format vertical 9:16, 14 plans)

Méthode conseillée (personnages identiques d'une image à l'autre) :
1. générer d'abord la **planche personnages** (prompt 0) ;
2. pour chaque plan, donner la planche en image de référence + le prompt du plan.

**Style commun à coller au début de chaque prompt :**
> 3D cartoon animation still, vertical 9:16, toon-shaded characters with thick clean black outlines, big round heads,
> large round white eyes with small black pupils, simple expressive faces, short stylized bodies, clean low-poly 3D
> environment, soft cinematic lighting, light vignette, no text, no watermark.

**Personnages :**
- HÉROS (« toi ») : jeune homme, cheveux bruns en épis, sweat à capuche violet, jean, baskets rouges.
- SŒUR : ~25 ans, longs cheveux châtains ondulés en queue basse, taches de rousseur, pull crème.
- FIANCÉ : ~30 ans, cheveux noirs courts, barbe noire courte, costume gris anthracite, cravate desserrée.
- PÈRE : ~65 ans, fragile, cheveux blancs clairsemés, lunettes rondes, gilet gris, canne en bois.

| # | Fichier | Phrase | Prompt (après le style commun) |
|---|---|---|---|
| 0 | planche | — | Character reference sheet, plain light grey background, the four characters above standing side by side, full body, front view (16:9). |
| 1 | 01_parking_baiser.png | « Ta petite sœur se marie demain… » | Rainy purple night, restaurant parking lot with warm yellow windows and string lights. Foreground: the HERO seen from behind-left, frozen, holding his phone. Background under a street lamp: the FIANCÉ kissing a woman in a red dress against a car. |
| 2 | 02_parking_choc.png | « C'était sur le parking… » | Close-up of the HERO's shocked face in the rain, eyes wide, rain drops, neon sign glow from a restaurant behind him, bachelor party balloons tied to a fence. |
| 3 | 03_couple_photo.png | « Ils sont ensemble depuis six ans. » | A framed photo on a cosy living-room shelf: the SISTER and the FIANCÉ laughing together on a beach at sunset, warm golden tones. |
| 4 | 04_robe_souvenir.png | « Elle a choisi sa robe… » | Warm golden bridal shop, a white wedding dress on a mannequin in soft spotlight, the SISTER in her cream sweater looking at it with her hands on her heart. |
| 5 | 05_soeur_sourire.png | « Ce sera le plus beau jour… » | Medium close-up of the SISTER, happy tears, big smile, warm sunset light through a window, sparkles of dust in the air. |
| 6 | 06_pere_malade.png | « Votre père est malade… » | Cold blue-grey hospital room, the FATHER sitting on the bed in a hospital gown with an IV line, looking out the window, tired gentle smile. |
| 7 | 07_pere_costume.png | « Il s'accroche… l'autel. » | Bedroom with warm lamp light, the FATHER standing in front of a mirror trying on a dark suit too big for him, leaning on his cane, proud determined smile. |
| 8 | 08_fiance_pluie.png | « Puis le fiancé te rattrape… » | Rainy purple night parking lot, the FIANCÉ grabbing the HERO's arm from behind, tears and rain on his face, the HERO turning around angry. |
| 9 | 09_fiance_supplie.png | « C'était une erreur… » | Close-up of the FIANCÉ pleading, hands joined, eyes wet, loosened tie, rain, red tail lights blurred behind him. |
| 10 | 10_mariage_gache.png | « Si tu parles… » | Church aisle with white flowers, the SISTER in her wedding dress crying alone at the altar, guests whispering in the pews (will be desaturated in the edit). |
| 11 | 11_pere_seul.png | « …le dernier bonheur de ton père. » | The FATHER alone in the front pew of the church, holding his cane with both hands, head down, sad. |
| 12 | 12_autel_mensonge.png | « Si tu te tais… » | Bright church altar, the SISTER radiant in her wedding dress holding the FIANCÉ's hands, the FIANCÉ smiling but glancing sideways with guilty eyes. |
| 13 | 13_couloir_porte.png | « Alors, ce soir… » | Dim family-house hallway at night, the HERO standing in front of a closed bedroom door with warm light under it, a wedding dress bag hanging on the door handle. |
| 14 | 14_main_porte.png | « …tu frappes, ou tu repars ? » | Close-up of the HERO's hand raised in a fist an inch from the wooden door, hesitating, warm light under the door, dark hallway. |

Déposer les images dans `projects/mariage_original/img/`, la voix en `voice.mp3`, puis :
`python3 tools/render.py projects/mariage_original`
