# Rendu 3D façon « video original »

- 2026-12-06 : nouveau cap (voir [[Préférences]]). Pipeline Blender en code : `tools/blender/` (README), PR 4.
- Versions livrées le 2026-12-06 : v1 (planche + scène test), v2 (persos arrondis, expressions), v3 (shaders),
  v4 (corps d'une seule pièce, silhouette fine), v5 (cheveux châtain en casque à frange, lumière peinte,
  mains à doigts, larmes sans saut, respiration sans gonfler la tête, papi à moustache).
- Retours de RAFF à respecter : pas carré (« Minecraft »), persos assez grands à l'écran, corps lisse d'une
  seule pièce, silhouette fine, visages très expressifs, vignette légère, pas de grain.
- Rendu : ~25 s par image 720×1280 ; 2 rendus Blender en parallèle au maximum (~5 Go chacun), par paquets
  de 18 images (la mémoire grimpe sur les longs rendus).
- Fichiers : `/mnt/project-files/rendu3d/` ; PC : `projet tik tok/Fiches vidéos/En préparation/` (note « Rendu 3D »).
