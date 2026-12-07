# Étude studio — Décomposition visuelle et sonore

> Sources : analyse image par image automatisée (vidIQ, visionnage complet), miniature officielle en 1280×720, transcription horodatée.
> **Fiabilité** : l'analyse automatique a dérivé sur les timecodes à partir de ~9 min (décalage de 30 s à 1 min) et contient quelques erreurs factuelles (ex. « −563 Md$ » au lieu de 589, Jensen « en costume » alors que la vidéo insiste sur la veste en cuir). Ci-dessous, **les timecodes ont été recalés sur la transcription** et les points incertains sont marqués **(à vérifier)**. Une vérification à l'œil sur 10-15 images clés reste recommandée avant de figer la bible graphique.

---

## 1. Le style en un coup d'œil (d'après la miniature)

![miniature](https://i.ytimg.com/vi/_MG4v3foET8/maxresdefault.jpg)

| Aspect | Observation |
|---|---|
| Famille de style | **Caricature « grosse tête »** (≈ 1/3 de la hauteur du corps), visages ronds, nez minimal, grandes expressions. Proche du cartoon éditorial / chibi occidental. |
| Trait | Contour **noir, épais, régulier** (≈ 3-4 px en 720p), légèrement plus fin sur les détails intérieurs. |
| Remplissage | Pas de simple aplat : **ombrage doux peint** (cel-shading adouci), reflets spéculaires sur le cuir, le verre, les lunettes. |
| Lumière | **Cinématographique et motivée** : bougie au centre (orange chaud), lueur verte de la puce sous la table (lumière d'accent narrative), fond en bokeh flou. |
| Profondeur | Personnages nets au premier plan, décor peint et flou (profondeur de champ simulée). |
| Origine probable | Images fixes **générées par IA** dans un style constant (cohérent avec l'outil revendiqué en description), puis animées en 2.5D (parallaxe, zooms, quelques rigs). **(à vérifier sur extraits : part réelle d'animation des membres)** |

> L'analyse automatique décrit des personnages « type bonhomme filiforme ». C'est **contredit par la miniature** (corps volumineux, mains détaillées). À trancher en revoyant 3-4 plans ; il est possible que la miniature soit plus « léchée » que les plans internes — pratique courante.

### Codes couleur

| Rôle | Couleur | Hex approx. |
|---|---|---|
| Fond nuit / intérieurs sombres | Bleu nuit ardoise | `#0B0F19` → `#121826` |
| **Nvidia / puces / argent illicite** | Vert néon | `#00FF66` (lueur) / `#10B981` (aplat) |
| **Alice / Chine / danger** | Rouge | `#B91C1C` (robe), `#E11D2A` (titres) |
| Chaleur du dîner | Orange bougie | `#F59E0B` → `#FDBA74` |
| Documents, mémos, cartes | Crème papier | `#FEF3C7` |
| Peau | Beige chaud | `#FFD1A9` / `#E5AC84` |
| Vêtements neutres | Noir charbon, marine | `#1F2937`, `#1E3A8A` |
| Texte miniature | Rouge + blanc, contour noir | `#E11D2A` / `#FFFFFF` |

**Règle sémantique** : le **vert** désigne toujours la technologie/l'argent Nvidia, le **rouge** l'espionne et la Chine, l'**orange** l'intimité/la confiance trahie. Les trois se rencontrent dans l'image-clé (dîner).

### Texture
Léger grain numérique global (~3 %) et papier sur les documents, pour éviter l'aspect vectoriel lisse.

---

## 2. Bible des personnages

| Personnage | Signes distinctifs (silhouette identifiable en ombre chinoise) | Expressions-types | Voix |
|---|---|---|---|
| **Jensen** | Cheveux gris épais en arrière, **lunettes rectangulaires**, **veste en cuir noir** zippée, t-shirt noir. Version enfant/ado : cheveux noirs, mêmes lunettes. | Sourire large, yeux plissés, enthousiasme naïf ; jamais menaçant. | Chaleureuse, enjouée |
| **Alice** | **Carré noir à frange**, **lunettes de soleil opaques** (on ne voit jamais ses yeux), **rouge** (robe ou tailleur), boucles d'oreille dorées, rouge à lèvres. | Demi-sourire en coin, menton sur la main ; calme absolu. | Douce, posée, légèrement froide |
| **Officier du MSS** | Costume strict, lunettes rectangulaires, dossier sous le bras. | Neutre, sourire de façade. | Sèche |
| **Agents / analystes US** | Costumes sombres, cravate, oreillette ; casques audio au centre d'écoute ; longue-vue / appareil photo. | Concentrés, blasés. | Plates, techniques |
| **« Washington »** | Fonctionnaire générique devant un tableau blanc ou au téléphone. | Perpétuellement en train de changer d'avis. | Bureaucratique |
| **Figurants de gag** | Serveuse de Denny's, colocataire tatoué/scarifié, inspecteur en imperméable, chef d'entrepôt en casque, douanier, petit épargnant. | Une seule émotion forte chacun. | Typées, caricaturales |

Règle : **chaque personnage récurrent a un accessoire-signature lisible à 100 px** (lunettes + cuir ; lunettes noires + rouge). C'est ce qui permet de garder la cohérence malgré une génération image par image.

---

## 3. Grammaire de l'image

| Élément | Convention observée |
|---|---|
| Nombre de plans | ≈ 340 (analyse automatique) |
| Durée moyenne d'un plan | ≈ 3,5 s (de 1,5 s dans les montages chiffrés à 6-8 s dans les plans d'ambiance) |
| Mouvement de caméra | Presque toujours **un mouvement lent par plan** : zoom avant/arrière lent (Ken Burns), panoramique latéral, léger travelling. Jamais de plan totalement immobile. |
| Animation | 2.5D : calques en **parallaxe** (pluie au premier plan, décor au fond), personnages en cut-out avec quelques articulations (bras, tête), effets (lueur pulsée de la puce, vapeur, faisceau de lampe torche). |
| Cadrages des sketches | Plan taille ou plan poitrine ; **champ/contrechamp** ou **écran partagé** pour les appels téléphoniques (Washington | Nvidia). |
| Infographies | Cartes stylisées bleu nuit avec épingles rouges et trajets en pointillés ; camemberts ; barres de croissance ; comptes à rebours géants ; tableaux blancs écrits au feutre. Toujours **intégrées dans un décor** (tableau, écran, document) plutôt qu'en motion design « plat ». |
| Documents | Mémos « TOP SECRET », formulaires, factures, une de journal : papier crème, tampons rouges, surlignage, loupe. |
| Transitions | Majoritairement **cuts francs**. Fondus au noir entre époques. Volets/glissements pour les comparaisons. Écran-titre de chapitre (voir §4). |

### Ce que montre l'image selon le type de son

| Bande son | Image |
|---|---|
| **Voix off factuelle** | Illustration littérale du fait (lieu + date en incrustation, document, carte, personnage en action) avec mouvement lent. |
| **Chiffre** | Le chiffre écrit **dans le décor** puis sa conversion en objet (voiture, canapé, parking, limonade). |
| **Sketch dialogué** | Personnages face à face, expressions marquées, gag visuel autonome. |
| **Citation réelle** | Texte du document/déclaration à l'écran (e-mail, mémo, citation sourcée), voix lue. |

---

## 4. Textes à l'écran

| Type | Style | Exemples |
|---|---|---|
| **Lieu / date** | Majuscules grasses, cartouche blanc cerclé de noir, coin inférieur gauche, entrée latérale | `SINGAPORE`, `OCT 2022`, `JUNE 2024`, `LATE 2024 • MALAYSIA` |
| **Sous-titre d'emphase** | Écriture manuscrite type feutre, blanche, bas de l'écran | *having dinner with a…* |
| **Titre de la vidéo** | Blanc + orange, centré sur fond noir, après l'accroche (~0:37) | `HOW A CHINESE SPY GOT INSIDE NVIDIA` |
| **Titre de chapitre** | Cursive blanche sur noir | *The Man With the Key* |
| **Chiffres** | Gras, vert (gain) ou rouge (perte), grande taille | `$2 BILLION`, `$33,000,000`, `−$589B` |
| **Écritures diégétiques** | Sur tableaux blancs, panneaux, étiquettes, enseignes | `BEST CHIPS: BLOCKED`, `30`, `29`, `BOTTOMLESS COFFEE 49¢` |
| **Noms** | Cartouche jaune ou étiquette sur dossier | `JENSEN HUANG`, `ALICE HUANG` |

Pour la version française : **toutes** ces chaînes sont à traduire, y compris les écritures diégétiques (tableaux, enseignes, dossiers) — ce qui impose de générer les décors **sans texte** puis d'incruster le texte en compositing.

---

## 5. Son

| Couche | Observation |
|---|---|
| Voix off | Un narrateur unique, posé, neutre, débit ≈ 155 mots/min. |
| Voix de personnages | Distinctes par personnage, jouées (enthousiasme, froideur, ironie). Probablement synthétiques. |
| Musique | Change par séquence : jazz lounge (dîner), nostalgie (enfance), électro-swing (succès), tension géopolitique (embargo), « casse » stylisé (Megaspeed), thriller d'espionnage (écoute), satirique (Washington), orchestral mélancolique (fin). **La musique annonce le genre de la séquence.** |
| Bruitages | Très présents et littéraux : couverts, verres qui trinquent, déclencheur photo, pluie et tonnerre, sonnerie de téléphone rétro, tic-tac, caisse enregistreuse, grues portuaires, écho d'entrepôt, parasites radio, tampon « CLAC », frappe clavier, alerte boursière. |
| Signature sonore | Son « magique/électronique » à chaque apparition de la puce verte. |

---

## 6. Déroulé visuel recalé (séquences principales)

| TC | Séquence | Décor | Image dominante | Ambiance musicale |
|---|---|---|---|---|
| 0:00-0:06 | Dîner VIP | Restaurant chic, bois sombre, bougie, roses | Plan moyen Jensen/Alice, zoom avant lent ; `SINGAPORE` | Jazz lounge |
| 0:06-0:13 | Présentations | Restaurant → carte du monde | Gros plan Jensen, carte nocturne avec tours lumineuses | Idem |
| 0:13-0:20 | Surveillance | Chambre d'hôtel sous la pluie | Agents, longue-vue, tableau en liège à fils rouges | Pluie, tonnerre |
| 0:20-0:36 | Toast et puce sous la table | Table, vue sous la nappe | Verres qui trinquent ; main gantée, puce verte lumineuse (= miniature) | Tintement, son « magique » |
| 0:36-0:53 | L'appel / titre | Bureau à Washington, Capitole | Réticule d'objectif 600 mm ; titre vidéo ; titre chapitre 2 | Sonnerie |
| 0:53-1:25 | Enfance | Carte Taïwan→Kentucky, pensionnat, champs de tabac, toilettes | Trajet en pointillés, formulaires, balai | Nostalgie |
| 1:25-2:08 | Dortoir, Denny's | Lits superposés, Denny's (damier noir et blanc) | Colocataire balafré ; piles de vaisselle, étiquettes de poste | Restaurant, eau |
| 2:08-3:00 | Fondation, quasi-faillite | Banquette Denny's la nuit ; bureau 1997 | Puce dessinée sur serviette ; billets de 200 $ ; compte à rebours `30`→`29` | Tic-tac, caisse |
| 3:00-4:31 | Le chef et les 10 000 commis, l'ascension | Cuisine industrielle, scène, data centers | Écran partagé ; duplication de sprites ; plaque de la banquette ; Jensen en tablier | Électro-swing, applaudissements |
| 4:31-6:01 | L'embargo, le MSS | Washington \| Nvidia en écran partagé ; tableau blanc | Ligne téléphonique rouge ; balance voiture/puce ; camembert 95 %→0 % | Tension |
| 6:01-7:17 | Megaspeed | Open-space Seven Road → bureaux vitrés à Singapour | Enseigne néon ; carte Asie du Sud-Est, flux verts contournant la Chine ; `$33,000,000` | Hold-up stylisé |
| 7:17-9:10 | L'approche, l'explosion | Computex, bar à whisky ; port de nuit, conteneurs | Photos avec Alice ; livraisons ; parking de 60 000 voitures vu du ciel ; barres de croissance | Grues, verres |
| 9:10-9:52 | L'inspecteur | Entrepôt malaisien sombre | Lampe torche en vue subjective révélant des cartons | Écho, pas, porte |
| 9:52-10:20 | L'écoute | Centre d'écoute | Formes d'onde, fenêtres `AN AMERICAN CITIZEN` → `REQUEST NAME` → `JENSEN HUANG` | Parasites radio, thriller |
| 10:20-11:49 | Le pipeline | Poste-frontière, entrepôts | Douanier et liste noire ; homards ; factures | Thriller |
| 11:49-14:07 | Washington change d'avis | Bureau ovale, Sénat, tableau blanc | Pourcentages réécrits, journaux, courbes en dents de scie | Satirique, tampons |
| 14:07-15:39 | Les feux verts douteux | Bureau vide de New Matrix | Coquille grise, fils pendants ; tampons `APPROVED` | Tension |
| 15:39-16:29 | Le mémo | Couloirs sombres, dossiers | Loupe sur les photos des dîners ; mémo tamponné | Dramatique |
| 16:29-17:20 | Publication, fuite | Rédaction, bourse | Une du NYT ; cours de bourse | — |
| 17:20-18:12 | Le briefing jamais donné, la lettre | Bureau de Jensen la nuit | Rappel 2015 ; écran d'e-mail `TO: ALL STAFF`, clic `SEND` | Clavier, musique retenue |
| 18:12-19:10 | Ton portefeuille, DeepSeek | Salle de marché, écrans | Écran qui vire au rouge, chiffre de perte géant | Alerte, krach |
| 19:10-19:48 | La chaise vide | **Retour au restaurant du début** | Bougie, toast, **chaise vide** ; dernière citation | Orchestral mélancolique, fondu 3 s |

---

## 7. La miniature

| Élément | Choix | Pourquoi ça marche |
|---|---|---|
| Composition | Deux personnages face à face, table au centre, **action sous la table** | Récit complet en une image : complicité en haut, trahison en bas |
| Contraste d'expression | Jensen candide et ravi / Alice rusée, lunettes noires | Le spectateur comprend l'ironie dramatique avant de cliquer |
| Point focal | La **puce verte lumineuse** au centre-bas, seule source froide dans une image chaude | L'œil y va directement |
| Texte | `$2 BILLION OF CHIPS` — 4 mots, chiffre en rouge | Le chiffre crée l'échelle, ne répète pas le titre |
| Titre vs miniature | Titre = « espionne chez Nvidia » ; miniature = « 2 milliards de puces » | Complémentaires, pas redondants |
