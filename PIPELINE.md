# Face à Face — chaîne de production

Chaîne TikTok « Face à Face » (compte @mypharmaia jusqu'au changement de @ prévu après le 30/12/2026).
Duels en motion design (~85–90 s, 1080×1920) comparant les programmes de deux candidats à la présidentielle 2027.

## Règles éditoriales (non négociables)

- Strictement neutre : même temps de parole, même nombre de mesures, même ton pour les deux candidats. Pas d'adjectif évaluatif.
- Chaque chiffre et chaque mesure vient d'une source de presse ou officielle datée, vérifiée le jour de la production. Pas de source → pas de carte (écrire « Pas encore chiffré » / « Programme à venir » plutôt qu'inventer).
- Jaune (#FFB020) = candidat de gauche de l'écran, bleu (#36C2FF) = candidat de droite de l'écran. Pions stylisés sans visage. **Jamais** de photo, caricature ou dessin d'un candidat, **jamais** de logo de parti.
- La vidéo se termine par : « Les programmes peuvent encore bouger. Et toi, quel duel tu veux voir ensuite ? Dis-le en commentaire. »
- Pause des publications la veille et le jour de chaque tour (17–18 avril et 1er–2 mai 2027).

## Outils (`tools/`)

- `template.html` : animation pilotée par `window.__CFG` (le duel) et `window.__TL` (minutage de la voix off).
- `gen.py <id>` : génère la voix off (edge-tts, voix fr-FR-HenriNeural) et `out/<id>/timeline.json` + `vo.wav`.
- `render2.py <id> [t1 t2 …]` : sans temps → rendu complet + musique + mixage dans `final/<file>.mp4` ; avec des temps → images de contrôle `out/<id>/prev_*.png`.
- La variable d'environnement `DUELS` pointe vers le fichier JSON des duels (par défaut `tools/duels.json`). Format : voir `tools/example-duels.json`.

Pré-requis : `pip install --break-system-packages edge-tts` ; Playwright + Chromium ; ffmpeg. Lancer depuis `tools/`.

### Format d'un duel (mono-thème)

```json
{"id":"retraites-lepen-melenchon","file":"Retraites - Le Pen vs Melenchon","label":"POINT",
 "L":{"name":"Marine Le Pen","short":"LE PEN","ini":"MLP","party":"Rassemblement national"},
 "R":{"name":"Jean-Luc Mélenchon","short":"MÉLENCHON","ini":"JLM","party":"La France insoumise"},
 "hook":"Retraites : Le Pen ou Mélenchon ? On compare en quatre-vingt-dix secondes.",
 "profils":["…","…"],
 "themes":[{"title":"L'âge de départ","chip":"Âge","icon":"hourglass",
   "s":["Phrase titre.","Phrase candidat gauche.","Phrase candidat droite.","(option) Point commun : …"],
   "L":{"num":62,"suf":" ans","sub":"…"},"R":{"txt":"62 → 60 ans","sub":"…"},
   "banner":{"txt":"Point commun : …","si":3,"dt":0}}],
 "recap":{"s":["…","…"],"L":{"txt":"…","sub":"…"},"R":{"txt":"…","sub":"…"}}}
```

Icônes disponibles : hourglass, euro, passport, bank, chart, clock, shield, check.
3 ou 4 points par vidéo. Nombres écrits en toutes lettres dans les phrases parlées.

## Déroulé d'un lot

1. Lire le calendrier (Claude Sheet https://claude.ai/artifact/Bu95tFqEt2LUJ9Tdp181h7, feuille « Calendrier ») et prendre les 10 premiers sujets « À produire ».
2. Pour chacun : rechercher les positions actuelles des deux candidats sur le thème (web), écrire le duel JSON, noter les sources.
3. `python3 gen.py <id>` puis contrôle visuel `python3 render2.py <id> 3 20 50` (regarder les images), puis `python3 render2.py <id>`.
4. Copier les MP4 dans `videos/AAAA-MM-JJ/` (noms sans accents ni espaces), commit + push sur `main`. Lien public : `https://raw.githubusercontent.com/Victorlabgit/faceaface-videos/main/videos/…`.
5. Mettre à jour le calendrier : statut « Produite », sources, date de publication prévue.
6. Envoyer le lot à l'utilisateur pour validation (vidéos + sources + légendes). **Ne rien programmer avant son « ok ».**
7. Après validation : programmer dans Buffer (organisation 682f7fb2792ca6778c6a2f85, chaîne TikTok mypharmaia 6b1467d58541f09ecb5b3c94), `mode: customScheduled`, `schedulingType: automatic`, `metadata.tiktok.isAiGenerated: true`, aux créneaux 12 h, 17 h, 21 h (Europe/Paris, 3 posts par jour depuis le 6/12/2026). L'offre Buffer gratuite limite à 10 posts programmés : ne pas dépasser. Passer les lignes en « Validée ».

### Légende type

`<Thème> : <Candidat A> ou <Candidat B> ? Les programmes comparés en 90 s. Sources : <médias>, <date>. #presidentielle2027 #politique #<theme>`

## Miniature TikTok

TikTok ignore le réglage de miniature de Buffer et prend une image vers 1 s. render2.py fige donc les 1,5 premières secondes sur l'écran complet « noms + VS » (seek à 1,5 s). Dans Buffer, laisser `thumbnailOffset: 0`.
