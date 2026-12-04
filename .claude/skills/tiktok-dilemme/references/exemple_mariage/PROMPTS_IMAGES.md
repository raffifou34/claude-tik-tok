# « Le mariage » — dilemme 100 % original (prompts finalisés 2026-12-03, style 2D plat)

## Texte ElevenLabs (à coller d'un bloc, voix Justin Doré, v4) — transition adoucie 2026-12-03

```
[fast-paced] Ta petite sœur se marie demain, et ce soir, tu viens de voir son fiancé embrasser une autre femme. Sur le parking du restaurant, à la fin de son enterrement de vie de garçon. Ils sont ensemble depuis six ans. Elle a choisi sa robe il y a un an, et elle t'a dit : « Ce sera le plus beau jour de ma vie. »

[slowing down, softer] Mais ce jour-là, ce n'est pas seulement le sien.

[calm] Parce que votre père est malade. Les médecins lui donnent trois mois. Il s'accroche juste pour une chose : la conduire jusqu'à l'autel. Puis le fiancé te rattrape sous la pluie, en larmes. « C'était une erreur. Je l'aime. Ne lui gâche pas ça. » Si tu parles, tu brises le plus beau jour de ta sœur, et le dernier bonheur de ton père. Si tu te tais, elle épouse demain un homme qui lui ment déjà.

[slowly] Alors, ce soir, devant la porte de sa chambre... tu frappes, ou tu repars ?
```
152 mots, ≈ 760 caractères (≈ 760 crédits si généré sur ElevenLabs).

## Ce qui a changé par rapport à la 1re version
- **Style 2D vectoriel plat** (et non 3D) : la 1re planche en 3D ne ressemblait pas aux vidéos publiées.
- **Chaque prompt est autonome** (style + description complète des personnages présents) : il se colle tel quel
  dans n'importe quel outil, avec ou sans image de référence.
- **Plan 0 (planche)** : n'impose plus « vertical 9:16 » (contradiction avec le 16:9 demandé).
- **Plans 10 et 11** rendus cohérents avec « si tu parles » : le mariage est annulé, donc plus d'église pleine ;
  la sœur pleure seule dans sa chambre, le père est seul chez lui face à son costume.
- **Plan 2** : enseigne néon sans lettres (évite du texte parasite dans l'image).
- **Plan 13** : la housse de robe est accrochée à côté de la porte (pas sur la poignée, souvent mal rendu).
- Mot « HERO » remplacé par « young man » + description, plus fiable pour les générateurs.

## Bloc STYLE (déjà inclus dans chaque prompt ci-dessous) — révisé 2026-12-03 d'après les vidéos publiées
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette.

## Personnages (fixes)
- **TOI** : young man, short messy brown hair with a swept fringe, purple hoodie with white drawstrings, blue jeans, red sneakers with white soles.
- **SŒUR** : woman about 25, long wavy chestnut hair in a low ponytail, freckles, cream knit sweater.
- **FIANCÉ** : man about 30, short black hair, short black beard, charcoal grey suit, loosened dark tie.
- **PÈRE** : frail man about 65, thin white hair, round glasses, grey cardigan, wooden cane.

## Méthode
1. Générer la **planche personnages** (plan 0) et la valider.
2. Pour chaque plan : donner la planche en **image de référence** + le prompt. Format **9:16**.
3. Déposer dans `projects/mariage_original/img/` avec les noms ci-dessous.

---

### 0 — planche.png (16:9)
```
2D flat vector cartoon character reference sheet in a TikTok explainer-animation style, 16:9, NOT 3D, plain light grey background, four characters standing side by side, full body, front view, neutral friendly pose. Clean thin dark outlines, flat colors with soft simple shading, large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, short bodies about three heads tall. From left to right: (1) a young man with short messy brown hair with a swept fringe, purple hoodie with white drawstrings, blue jeans, red sneakers with white soles; (2) a woman about 25 with long wavy chestnut hair in a low ponytail, freckles, cream knit sweater, jeans; (3) a man about 30 with short black hair and short black beard, charcoal grey suit, loosened dark tie; (4) a frail man about 65 with thin white hair, round glasses, grey cardigan, leaning on a wooden cane. No text, no letters, no watermark.
```

### 01_parking_baiser.png — « Ta petite sœur se marie demain… »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Rainy purple night, restaurant parking lot with warm yellow windows and string lights. Foreground, seen from behind-left: a young man with short messy brown hair with a swept fringe, purple hoodie with white drawstrings, blue jeans, red sneakers with white soles, frozen, holding his phone. Background under a street lamp: a man with short black hair, short black beard and charcoal grey suit kissing a woman in a red dress against a car. No text, no letters, no watermark.
```

### 02_parking_choc.png — « C'était sur le parking… »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Close-up of a young man with short messy brown hair with a swept fringe and purple hoodie with white drawstrings, shocked face, eyes wide, mouth slightly open, rain drops on his face, pink and blue glow of an abstract neon tube shape without letters on a restaurant wall behind him, a few bachelor party balloons tied to a fence. Rainy purple night. No text, no letters, no watermark.
```

### 03_couple_photo.png — « Ils sont ensemble depuis six ans. »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. A wooden framed photo on a cosy living-room shelf next to a small plant: inside the photo, a woman with long wavy chestnut hair and freckles and a man with short black hair and short black beard laughing together, cheek to cheek, on a beach at sunset, warm golden tones. No text, no letters, no watermark.
```

### 04_robe_souvenir.png — « Elle a choisi sa robe… »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Warm golden bridal shop, a white wedding dress on a mannequin under a soft spotlight. A woman about 25 with long wavy chestnut hair in a low ponytail, freckles, cream knit sweater, looks at the dress with both hands on her heart, moved. No text, no letters, no watermark.
```

### 05_soeur_sourire.png — « Ce sera le plus beau jour de ma vie. »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Medium close-up of a woman about 25 with long wavy chestnut hair in a low ponytail, freckles, cream knit sweater, happy tears and a big smile, warm sunset light through a window, sparkles of dust in the air. No text, no letters, no watermark.
```

### 06_pere_malade.png — « Votre père est malade… trois mois. »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. A frail man about 65 with thin white hair and round glasses, in a hospital gown with an IV line in his arm, sitting on a hospital bed, looking out of the window with a tired, gentle smile. His grey cardigan and wooden cane rest on a chair. No text, no letters, no watermark.
```

### 07_pere_costume.png — « Il s'accroche… jusqu'à l'autel. »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Bedroom at home, a frail man about 65 with thin white hair and round glasses stands in front of a full-length mirror trying on a dark suit that is too big for him, leaning on a wooden cane, proud and determined smile, his reflection visible. No text, no letters, no watermark.
```

### 08_fiance_pluie.png — « Puis le fiancé te rattrape sous la pluie… »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Rainy purple night parking lot with wet reflections. A man about 30 with short black hair, short black beard, charcoal grey suit and loosened tie grabs the arm of a young man with short messy brown hair with a swept fringe, purple hoodie with white drawstrings, blue jeans, red sneakers with white soles, who turns around angry. Tears and rain on the bearded man's face. No text, no letters, no watermark.
```

### 09_fiance_supplie.png — « C'était une erreur. Je l'aime… »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Close-up of a man about 30 with short black hair and short black beard, charcoal grey suit, loosened dark tie, hands joined in front of him, pleading, eyes wet, rain falling, red car tail lights blurred behind him, purple night. No text, no letters, no watermark.
```

### 10_soeur_effondree.png — « Si tu parles, tu brises le plus beau jour de ta sœur… » (désaturée au montage)
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Bedroom in the early morning, a woman about 25 with long wavy chestnut hair and freckles, wearing a white wedding dress, sits on the floor against the bed, crying, her veil fallen on the floor, a bouquet of white flowers dropped beside her. No text, no letters, no watermark.
```

### 11_pere_seul.png — « …et le dernier bonheur de ton père. » (désaturée au montage)
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. A frail man about 65 with thin white hair and round glasses, grey cardigan, sits alone on the edge of his bed, holding his wooden cane with both hands, head down, sad. A dark suit hangs unused on the wardrobe door behind him. No text, no letters, no watermark.
```

### 12_autel_mensonge.png — « Si tu te tais, elle épouse demain un homme qui lui ment déjà. »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. At the altar, a woman with long wavy chestnut hair and freckles, radiant in a white wedding dress, holds the hands of a man with short black hair, short black beard and charcoal grey suit; he smiles but glances sideways with guilty eyes. No text, no letters, no watermark.
```

### 13_couloir_porte.png — « Alors, ce soir, devant la porte de sa chambre… »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Dim family-house hallway at night, a young man with short messy brown hair with a swept fringe, purple hoodie with white drawstrings, blue jeans, red sneakers with white soles, stands in front of a closed wooden bedroom door with warm light glowing underneath it. A white wedding dress in a clear garment bag hangs on a hook on the wall next to the door. No text, no letters, no watermark.
```

### 14_main_porte.png — « …tu frappes, ou tu repars ? »
```
2D flat vector cartoon illustration in a TikTok explainer-animation style, vertical 9:16, NOT 3D, no CGI render. Clean thin dark outlines, flat colors with soft simple shading and subtle gradients. Characters with large round heads, big round white eyes with black dot pupils, thick dark eyebrows, small rounded nose, visible round ears, peach skin with tiny freckle dots on the cheeks, simple small mouth, short bodies about three heads tall. Detailed flat vector background with simple props, slightly muted palette, soft light, light vignette. Close-up of a young man's hand in a purple hoodie sleeve, raised in a loose fist an inch from a wooden door, hesitating, warm light glowing under the door, dark hallway. No text, no letters, no watermark.
```

---

Puis voix en `voice.mp3` (générée par l'utilisateur sur ElevenLabs), musique en `music.mp3`, et :
`python3 tools/render.py projects/mariage_original`
