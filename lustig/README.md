# L'homme qui a vendu la tour Eiffel — échantillon de 20 s

Vidéo d'animation en français, **entièrement dessinée en code** (Cairo, image par image, 1920×1080, 30 i/s).
Personnages et histoire originaux ; seul le *style général* du format étudié est repris (aplats, contours épais, éclairage de nuit, mouvements qui snappent).

**Fichier final :** `out/lhomme_qui_a_vendu_la_tour_eiffel_echantillon_20s.mp4` (H.264 + AAC 320 kb/s, 20,0 s, 600 images).

## Script (voix off)

> Paris, 1925. Dans un salon de l'hôtel de Crillon, des ferrailleurs écoutent un haut fonctionnaire leur confier un secret d'État : la tour Eiffel va être démolie, et vendue au plus offrant. Petit problème : cet homme n'est pas fonctionnaire. Il s'appelle Victor Lustig. Et la tour n'est pas à vendre.

Textes à l'écran : PARIS • 1925 · HÔTEL DE CRILLON · HAUT FONCTIONNAIRE · SECRET D'ÉTAT · TOUR — 300 M / 7 300 T DE FER · DÉMOLITION · AU PLUS OFFRANT · Petit problème… · VICTOR LUSTIG · escroc professionnel · À VENDRE / PAS · L'HOMME QUI A VENDU LA TOUR EIFFEL · Paris, 1925 — une histoire vraie.

## Chaîne de fabrication

| Étape | Outil | Fichiers |
|---|---|---|
| Chronologie (plans + événements, partagée image/son) | Python | `tools/chronologie.py` |
| Liste de prononciation | JSON : règles IPA + alias | `script/prononciation.json`, `tools/lexique.py` |
| Voix off | Synthèse vocale HeyGen (voix « Gaston », fr-FR), dictionnaire IPA envoyé à l'API | `audio/vo/vo_echantillon.wav` |
| Vérification de la voix | Reconnaissance vocale Whisper *medium* (faster-whisper) + contrôle acoustique des formants | `tools/verifier_vo.py`, `audio/vo/verification_stt.json` |
| Dessin et animation | Cairo, 7 plans, rendu de chaque plan en ProRes | `tools/dessin.py`, `tools/plans.py`, `tools/rendu.py` |
| Musique et bruitages | Synthèse en code (numpy/scipy) | `tools/son.py` |
| Mixage | Ducking de la musique sous la voix (−11 dB, anticipation 60 ms) | `audio/gen/ducking.json` |
| Volume YouTube | ffmpeg loudnorm en 2 passes : −14 LUFS, crête vraie −1,5 dBTP avant AAC | `tools/normaliser.sh` |
| Assemblage | Concaténation des plans + piste son | `tools/assembler.sh` |

Pour tout refaire : `python3 tools/rendu.py && python3 tools/son.py && tools/normaliser.sh audio/gen/mix_avant_normalisation.wav audio/gen/mix_final_youtube.wav && tools/assembler.sh out/echantillon.mp4`

## Vérification de la voix off

- **Prise 1 rejetée** : avec le dictionnaire IPA `/kʁi.jɔ̃/`, deux modèles (Whisper medium et large-v3) entendaient « Crayon » / « Crion ». « Crillon » est passé en règle d'alias (« Criyon »).
- **Prise 2** : Whisper medium entend encore « Crayon ». Mesure des formants de la voyelle : F1 ≈ 225 Hz, F2 ≈ 2 160 Hz, comme le /i/ de « Paris » (≈ 210/2 310) et loin du /ɛ/ de « être » (F1 ≈ 400). La prononciation est donc bien [kʁi.jɔ̃] ; « Crayon » est un biais du modèle de reconnaissance vers un mot courant. Prise acceptée.
- Autres écarts : homophones (au/aux, offrant/offrants, démolie/démoli). « 1925 », « Lustig » et « Eiffel » sont retrouvés.
- Le fichier final a été revérifié (`out/verification_stt_final.json`), avec sa synchronisation : chaque événement visuel tombe à ±0,05 s de son mot.

## Mesures finales

- Intensité intégrée : −14,1 LUFS ; crête après AAC : −1,4 dBFS ; plage de loudness : 3,1 LU.
- Musique sous la voix : −11 dB (0 dB hors voix) ; la voix est ≈ 13 dB au-dessus de la musique.

## Personnages (originaux)

- **Victor** : grand, mince, tête ovale, cheveux gominés avec une raie nette, fine moustache, monocle à chaîne, petite cicatrice sous l'œil gauche, costume aubergine à fines rayures, nœud papillon vert sombre, œillet rouge.
- **Les ferrailleurs** : corps ronds, petites jambes, grosses têtes rondes ; casquette, chapeau melon ou crâne chauve, moustaches variées. Celui qui porte un melon et des lunettes est le futur acheteur.

## Faits historiques utilisés

En 1925, Victor Lustig se fait passer pour un haut fonctionnaire du ministère des Postes et Télégraphes. Il réunit des ferrailleurs à l'hôtel de Crillon et leur annonce, sous le sceau du secret, que la tour Eiffel va être démolie et vendue pour sa ferraille. Repères chiffrés affichés : 300 m de hauteur d'origine, environ 7 300 t de fer pour la structure métallique.

## Polices

Anton et Oswald (SIL Open Font License), Permanent Marker (licence Apache 2.0), dans `fonts/`.
