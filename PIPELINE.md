# Face à Face — chaîne de production

Chaîne TikTok « Face à Face » (compte @mypharmaia jusqu'au changement de @ prévu après le 30/12/2026).
Duels en motion design (~85–90 s, 1080×1920) comparant les programmes de deux candidats à la présidentielle 2027.

## Règles éditoriales (non négociables)

- Strictement neutre : même temps de parole, même nombre de mesures, même ton pour les deux candidats. Pas d'adjectif évaluatif.
- Chaque chiffre et chaque mesure vient d'une source de presse ou officielle datée, vérifiée le jour de la production. Pas de source → pas de carte (écrire « Pas encore chiffré » / « Programme à venir » plutôt qu'inventer).
- Jaune (#FFB020) = candidat de gauche de l'écran, bleu (#36C2FF) = candidat de droite de l'écran. Pions stylisés sans visage. **Jamais** de photo, caricature ou dessin d'un candidat, **jamais** de logo de parti.
- La vidéo se termine par : « Les programmes peuvent encore bouger. Et toi, quel duel tu veux voir ensuite ? Dis-le en commentaire. »
- Pause des publications la veille et le jour de chaque tour : 10–11 avril et 24–25 avril 2027 (nouvelles dates annoncées par l'Élysée le 23/12/2026 selon service-public.gouv.fr, au lieu des 18 avril et 2 mai ; outre-mer : vote les samedis 10 et 24 avril).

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
6. Validation : depuis le 31/12/2026 (décision du propriétaire), plus de demande de validation lot par lot. Une fois les contrôles faits (sources datées, images dont l'image 0, durée d'au moins 61 s, liens raw en 200), les lignes du lot passent directement en « Validée » (consigne Face à Face du dépôt mon-qg, partie B). Jamais de publication immédiate : la programmation passe par la recharge quotidienne.
7. Après validation : programmer dans Buffer (organisation 682f7fb2792ca6778c6a2f85, chaîne TikTok mypharmaia 6b1467d58541f09ecb5b3c94), `mode: customScheduled`, `schedulingType: automatic`, `metadata.tiktok.isAiGenerated: true`, aux créneaux 12 h, 17 h, 21 h (Europe/Paris, 3 posts par jour depuis le 6/12/2026). L'offre Buffer gratuite limite à 10 posts programmés : ne pas dépasser. Passer les lignes en « Validée ».

### Légende type

`<Thème> : <Candidat A> ou <Candidat B> ? Les programmes comparés en 90 s. Sources : <médias>, <date>. #presidentielle2027 #politique #<theme>`

## Miniature TikTok

TikTok ignore le réglage de miniature de Buffer et prend une image vers 1 s. render2.py fige donc les 1,5 premières secondes sur l'écran complet « noms + VS » (seek à 1,5 s). Dans Buffer, laisser `thumbnailOffset: 0`.

## Formats depuis le 6/12/2026

**TikTok est en pause** (décision de l'utilisateur le 6/12). Les publications se font sur la chaîne **YouTube Shorts « FaceàFace »** (Buffer 6b15ac795ead0a865d3663df), 3 par jour à 12 h, 17 h et 21 h.

Toutes les vidéos durent **au moins 1 min 01** (61,6 s) et l'image 0 montre déjà l'accroche complète (miniature).

1. **Solo « Si X gagne en 2027, voilà ce qui change pour toi »** : `tools/solo.html`, `tools/gen_solo.py`, `tools/render_solo.py`, une config par candidat dans `tools/solo/<nom>.json` (5 mesures en « tu », avec un chiffre chacune, la dernière annoncée par « Et attends la dernière mesure, celle-là te concerne directement », une carte « comment il/elle paie », puis « Team X ou team contre ? »). Lancer : `DUELS=solo/x.json python3 gen_solo.py <id> && DUELS=solo/x.json python3 render_solo.py <id>`.
2. **Duel accéléré** : `tools/template_v2.html`, `tools/gen_v2.py`, `tools/render_v2.py`, configs dans `tools/v2.json` (champs `hq` = question affichée en haut, `hook2` = 2 phrases d'accroche centrées sur « toi », par exemple « Ta retraite, à quel âge ? Ça dépend de qui gagne : X ou Y. » + « Attends le dernier point, il te concerne directement. »). Pas d'écran « Qui sont-ils ? ». Voix +22 %.

Les vidéos sont dans `videos/solo/` et `videos/v2/`.

## Variantes de test (17/12/2026, règle 70/30 du carnet « ce qui marche »)

Nouveaux fichiers, les outils ci-dessus restent inchangés :
- `tools/solo_chiffre.html` + `tools/render_solo_tpl.py` : solo dont l'image 0 met un chiffre en avant (champ `hookNum` = {label, val, chip}). Lancer : `TEMPLATE=solo_chiffre.html DUELS=solo/x.json python3 render_solo_tpl.py <id>` (après `gen_solo.py`).
- `tools/gen_v2_rythme.py` : comme `gen_v2.py` mais débit de voix fixe (`RATE`, défaut +10 %), pour tester un rythme plus posé.
- Configs des duels du lot refait le 17/12 : `tools/v2_lot_2026-12-17b.json` (`DUELS=v2_lot_2026-12-17b.json`).
- edge-tts coupe parfois la connexion (close code 1006) quand deux générations tournent en même temps : lancer les `gen_*.py` l'un après l'autre et réessayer en cas d'erreur.

## Variantes du 21/12/2026 (nouveaux fichiers, les outils existants restent inchangés)

- `tools/render_solo_fit.py` : comme `render_solo_tpl.py`, mais réduit la police d'une valeur qui déborde de sa carte (mots en capitales larges : AMENDE, EXAMEN, NOTATION…). À utiliser pour les solos : `[TEMPLATE=solo_chiffre.html] DUELS=solo/x.json python3 render_solo_fit.py <id>`.
- `tools/template_v2_date.html` + `tools/render_v2_tpl.py` : duel dont l'écran final lit la date (`asof`) et la ligne de sources (`srcline`) dans la config, au lieu de « Programmes au 6 décembre 2026 » figé. Lancer : `TEMPLATE=template_v2_date.html DUELS=x.json python3 render_v2_tpl.py <id>`.
- Duel à 4 points au même débit : `RATE=22 python3 gen_v2_rythme.py <id>` (gen_v2.py accélère la voix au-delà de 68 s).
- Configs du lot du 21/12 (thème école) : `tools/solo/lot-2026-12-21.json`, `tools/v2_lot_2026-12-21.json`.
- Constat : après la fin de la voix, l'écran reste vide jusqu'à la fin de la vidéo (1,2 s au minimum). Écrire des scripts dont la voix finit après 60,4 s pour éviter une fin vide plus longue.

## Variantes du 24/12/2026 (nouveaux fichiers, les outils existants restent inchangés)

- `tools/template_v2_hold.html` : copie de `template_v2_date.html` dont l'écran final reste affiché jusqu'à la dernière image (plus d'écran vide après la voix). Lancer : `TEMPLATE=template_v2_hold.html DUELS=x.json python3 render_v2_tpl.py <id>`.
- `tools/solo_neutre.html` : copie de `solo.html` avec un badge blanc « NEUTRE ET SOURCÉ · PRÉSIDENTIELLE 2027 » en haut de l'image 0 (seule différence). Lancer : `TEMPLATE=solo_neutre.html DUELS=solo/x.json python3 render_solo_fit.py <id>`.
- Configs du lot du 24/12 : `tools/solo/lot-2026-12-24.json`, `tools/v2_lot_2026-12-24.json` (le duel 41 a 4 points : `RATE=22 python3 gen_v2_rythme.py`).
- Rappel : `gen_v2.py` et `gen_solo.py` accélèrent la voix au-delà de 68 s (+26 %, +30 %) ; pour garder la formule (+22 %), raccourcir le texte et relancer plutôt que d'accepter l'accélération.

## Variantes du 28/12/2026 (nouveaux fichiers, les outils existants restent inchangés)

- `tools/gen_solo_rythme.py` : comme `gen_solo.py`, mais débit de voix fixe (`RATE`, défaut +22 %), sans accélération au-delà de 68 s, pour tester un solo plus long au même débit. Lancer : `RATE=22 DUELS=solo/x.json python3 gen_solo_rythme.py <id>` puis `render_solo_fit.py`.
- Configs du lot du 28/12 : `tools/solo/lot-2026-12-28.json`, `tools/v2_lot_2026-12-28.json` (duel 75 à 4 points : `RATE=22 python3 gen_v2_rythme.py` ; duels rendus avec `TEMPLATE=template_v2_date.html python3 render_v2_tpl.py`).

## Journal des séances

- 21/12/2026 : début de la séance de production du lundi (créneaux à partir du samedi 26/12). Détail des tests et des résultats : carnet `ops/carnets/face-a-face.md` du dépôt mon-qg.
- 21/12/2026 : lot de 8 vidéos sur l'école pour les 26 et 27/12 (4 solos, 4 duels, dont 2 tests : accroche chiffrée, duel à 4 points).
- 24/12/2026 : début de la séance de production du jeudi (créneaux du lundi 28/12 au vendredi 01/01). Détail des tests et des résultats : carnet `ops/carnets/face-a-face.md` du dépôt mon-qg.
- 24/12/2026 : lot de 20 vidéos pour les 20 créneaux du lundi 28/12 au vendredi 01/01 (10 solos, 10 duels, dont 6 tests d'une variable : fin « laquelle te concerne » 2e essai, duel à 4 points 2e essai, badge « neutre et sourcé » ×2, écran final maintenu ×2). 6 vidéos sur le logement, 1er duel santé.
- 28/12/2026 : début de la séance de production du lundi (créneaux à partir du samedi 02/01/2027 12 h). Détail des tests et des résultats : carnet `ops/carnets/face-a-face.md` du dépôt mon-qg.
- 28/12/2026 : lot de 11 vidéos pour les créneaux du samedi 02/01 12 h au lundi 04/01 19 h (6 solos, 5 duels, dont 3 tests d'une variable : durée de 74 s au même débit, duel à 4 points 3e essai, vrai ou faux 2e essai). Thème nouveau : l'Europe et la guerre en Ukraine (6 vidéos), plus 3 vidéos sur les retraites.
- 31/12/2026 : lot du jeudi, 9 vidéos pour les créneaux du lundi 04/01 20 h au mercredi 06/01 21 h (5 duels, 4 solos, dont 2 « qu'est-ce que tu perds »). Configs du lot : `tools/v2_lot_2026-12-31.json` (duels rendus avec `TEMPLATE=template_v2_date.html python3 render_v2_tpl.py`), `tools/solo/lot-2026-12-31.json` (`render_solo_fit.py`) et `tools/solo/lot-2026-12-31-perds.json` (`TEMPLATE=solo_perds.html python3 render_solo_fit.py`). Toutes les voix à +22 % ; voix finie après 60,4 s partout (texte du duel 61 rallongé après un 1er essai à 57,5 s). Attention aux noms : le lot annulé du 17/12 a laissé `videos/v2/50-ukraine-retailleau-vs-attal.mp4` et `videos/v2/53-ukraine-philippe-vs-glucksmann.mp4` (anciennes versions, gardées) ; les nouvelles s'appellent `50-europe-retailleau-vs-attal.mp4` et `53-europe-philippe-vs-glucksmann.mp4`. Détail des tests et des résultats : carnet `ops/carnets/face-a-face.md` du dépôt mon-qg.
- 01/01/2027 : 21 vidéos pour les créneaux du lundi 04/01 17 h au jeudi 14/01 12 h (9 duels, 12 solos, dont 4 solos « pouvoir d'achat » qui reprennent la construction de la vidéo la plus vue pour 4 autres candidats, et 2 tests d'une variable : accroche chiffrée 3e essai, créneau de 20 h 2e essai). Configs : `tools/v2_lot_2027-01-01.json` (`TEMPLATE=template_v2_date.html python3 render_v2_tpl.py`), `tools/solo/lot-2027-01-01.json` et `lot-2027-01-01b.json` (`python3 render_solo_fit2.py`). Nouveau : `tools/verif_programme.py`, à lancer sur chaque phrase AVANT la voix (il a rattrapé trois erreurs de ce lot : un propos attribué au mauvais candidat, un chiffre absent de la page citée, une ligne de sources recopiée).
