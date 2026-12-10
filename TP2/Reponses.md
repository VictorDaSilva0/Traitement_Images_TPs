# Vérification du premier chiffre de la date

Voir `Verification_Date.py`, ainsi que `Exercice_Numpy.py` pour la question 13 et `Etude_Comparaison.py` pour les questions 19 et 20. L'objectif est de savoir, sur les deux briques, si le premier chiffre de la date est bien un 1 en le comparant à l'image du 1 étalon (`Image_1.BMP`).

Résultat obtenu :

```
=== Bilan ===
LAIT_OK.bmp : 11.2 % -> le premier chiffre est un 1 : date conforme
LAIT_KO.bmp : 32.2 % -> le premier chiffre n'est pas un 1 : date NON conforme
```

## 1. Numpy et extraction de la brique (questions 13 à 17)

### Question 13 – Exercice Numpy

Voir `Exercice_Numpy.py`.

- Le tableau 3 x 4 est créé en une seule instruction avec `numpy.random.randint(0, 11, size=(3, 4))`.
- `numpy.sum(tableau, axis=0)` additionne en descendant le long des lignes, donc donne la somme de chaque colonne (4 valeurs).
- `numpy.sum(tableau, axis=1)` additionne le long de chaque ligne, donc donne la somme de chaque ligne (3 valeurs).
- Le slicing `tableau[1:2, 1:3]` extrait la ligne 1 et les colonnes 1 et 2, la borne de fin étant exclue. Écrire `1:2` plutôt que `1` garde un tableau à deux dimensions, d'où l'affichage `[[7 6]]`, comme dans le sujet.

Exemple d'exécution (les valeurs changent à chaque lancement) :

```
Tableau :
[[4 3 6 8]
 [2 7 6 7]
 [3 2 6 2]]
Somme par colonne :
[ 9 12 18 17]
Somme par ligne :
[21 22 13]
Extraction du centre du tableau :
[[7 6]]
```

Ce sont exactement les opérations utilisées ensuite sur l'image : `numpy.sum` pour les projections, et le slicing pour découper la brique puis la date.

### Question 14 – Pourquoi des fronts aussi marqués ?

Voir `Figures_Rapport/fig0_projections_brique.png`.

- **Fort contraste** : la brique est presque blanche (niveau de gris moyen de 230) alors que le fond est presque noir (niveau moyen de 13). Chaque valeur de projection additionne une ligne ou une colonne entière. Dès qu'une colonne entre dans la brique, ses 465 pixels de brique passent d'environ 13 à environ 230, et la somme fait un saut d'environ 100 000 : elle passe de moins de 20 000 dans le fond à environ 120 000 dans la brique.
- **Bords droits et alignés sur les axes** : la brique n'est pas tournée, donc tous les pixels d'un bord vertical changent sur la même colonne. Le saut se fait en quelques pixels seulement : la projection en colonnes passe de 21 800 à 111 100 entre x = 117 et x = 123.

Le bord haut est un peu moins net (une vingtaine de lignes, de la ligne 50 à la ligne 72) car le haut de la brique n'est pas parfaitement horizontal. Le seuil à 50 % du maximum place malgré tout le bord de façon stable.

### Question 15 – La projection en lignes suffit-elle ?

**Non.** La projection en lignes donne une valeur par ligne, obtenue en additionnant toutes les colonnes. Elle indique seulement à quelles lignes se trouve la brique, donc ses bords haut et bas (lignes 57 et 521).

En sommant le long des colonnes, on a perdu toute l'information horizontale : on ne sait pas où la brique commence et finit en x. Il faut la projection en colonnes pour trouver les bords gauche et droit (colonnes 121 et 435).

Les deux projections ensemble donnent le rectangle de la brique. Cela marche ici parce que la brique est un rectangle aligné avec les axes et le seul objet clair de l'image.

### Question 16 – Pourquoi des coordonnées fixes pour la date ?

Une fois la brique découpée, les coordonnées sont mesurées depuis le coin haut gauche de la brique, et non plus depuis celui de l'image : le déplacement de la brique dans l'image est compensé par la découpe.

Or plusieurs choses ne changent pas d'une image à l'autre :

- la date est imprimée par la machine de marquage toujours au même endroit sur l'emballage ;
- toutes les briques ont le même format ;
- la caméra est fixe, donc l'échelle est la même (la brique mesure 465 x 315 px sur les deux images) ;
- la brique n'est pas tournée.

La seule chose qui change est une translation, et la découpe l'annule.

### Question 17 – Fallait-il détecter les quatre côtés ?

**Non.** X_décalage et Y_décalage sont mesurés depuis le bord gauche et le bord haut, et la taille de la zone de date est connue (41 x 95 px). Il suffit donc de trouver le coin haut gauche de la brique, c'est-à-dire le front montant de chaque projection.

Les bords bas et droit servent uniquement à découper la brique entière. Ils pourraient servir de contrôle : vérifier que la brique a bien la taille attendue, sinon elle est mal placée, tournée ou d'un autre format.

## 2. Détection du premier caractère par projection

Voir `Figures_Rapport/fig1_premier_caractere.png`.

La brique est d'abord localisée par projections en lignes et en colonnes de l'image (un bord est placé là où la projection franchit la moitié de son maximum), puis la zone de date est découpée avec les décalages du sujet (X = 57, Y = 303, 41 x 95 px).

La date est binarisée avec Otsu en inverse (seuil 210 pour LAIT_OK, 208 pour LAIT_KO) pour avoir les caractères en blanc sur fond noir. Elle est imprimée verticalement et se lit de bas en haut : les caractères sont empilés et séparés par des lignes entièrement noires. On applique donc la même méthode que pour la brique :

1. Projection en lignes de la date binarisée (nombre de pixels blancs par ligne) : chaque suite de lignes non vides est un caractère. On trouve bien 5 caractères sur chaque image (17SEP et 25SEP).
2. Le premier caractère est le segment le plus bas : lignes 77 à 85 pour LAIT_OK.
3. Projection en colonnes de cette seule bande de lignes : elle donne la largeur du caractère (colonnes 9 à 33).

| Image | Lignes | Colonnes | Taille | Position dans l'image |
|---|---|---|---|---|
| LAIT_OK | 77 à 85 | 9 à 33 | 25 x 9 px | x = 187, y = 437 |
| LAIT_KO | 76 à 88 | 7 à 32 | 26 x 13 px | x = 185, y = 436 |

Le résultat est le même qu'avec `findContours` + `boundingRect`. La méthode suppose qu'il reste au moins une ligne noire entre deux caractères : sur LAIT_KO il n'y en a qu'une entre le 5 et le 2 (ligne 75).

## 3. Comparaison avec le 1 étalon

Voir `Figures_Rapport/fig2_comparaison.png`.

- **Couleurs** : le 1 étalon fourni est noir sur fond blanc, alors que le caractère extrait est blanc sur fond noir. On inverse donc l'étalon (`cv2.bitwise_not`) avant de comparer, sinon presque tous les pixels seraient différents.
- **Tailles différentes** : l'étalon fait 25 x 10 px, le premier caractère de LAIT_OK 25 x 9 px et celui de LAIT_KO 26 x 13 px. Plutôt que de redimensionner (ce qui déformerait le caractère), on pose les deux images sans les modifier sur un fond noir commun, de la taille de la plus grande (25 x 10 pour OK, 26 x 13 pour KO). On essaie toutes les positions possibles de l'une par rapport à l'autre et on garde celle qui donne le moins de différences : cela corrige aussi un décalage d'un ou deux pixels du rectangle englobant.
- **Mesure** : on compte les pixels différents (`numpy.count_nonzero(cadre_caractere != cadre_etalon)`) et on l'exprime en pourcentage du nombre de pixels comparés.

| Image | Premier caractère | Pixels différents | Pixels comparés | Différence | Décision |
|---|---|---|---|---|---|
| LAIT_OK | 1 | 28 | 250 | 11.2 % | c'est un 1, date conforme |
| LAIT_KO | 2 | 109 | 338 | 32.2 % | ce n'est pas un 1, date non conforme |

On retrouve les 28 pixels de différence de l'exemple du sujet pour LAIT_OK. Le sujet affiche 12.4 %, ce qui correspond à 28 pixels sur 225, c'est-à-dire une comparaison sur la seule taille du 1 réel (25 x 9) ; ici on compare sur 250 pixels (25 x 10), d'où 11.2 %.

## 4. Seuil de décision

Le seuil est fixé à **20 %** : à peu près au milieu entre le 1 de LAIT_OK (11.2 %) et le 2 de LAIT_KO (32.2 %), pour garder une marge des deux côtés. Pour vérifier qu'il n'est pas trop large, on a aussi comparé au 1 étalon les autres caractères des deux dates : le 7 donne 38.2 %, et S, E, P, 5 entre 47 et 57 %. Seul le 1 passe sous le seuil.

Ce seuil reste fixé à partir d'un seul vrai 1 et d'un seul faux : il faudrait le valider sur beaucoup plus de briques (variations d'impression, d'éclairage, de position) avant de l'utiliser en production.

## 5. Questions 18 à 22

Les chiffres des questions 19 et 20 sont produits par `Etude_Comparaison.py`, qui réutilise les sous-programmes de `Verification_Date.py`.

### Question 18 – Gérer la différence de taille

Il ne faut pas redimensionner : l'étalon (25 x 10 px) et le caractère réel (25 x 9 px pour LAIT_OK, 26 x 13 px pour LAIT_KO) n'ont pas les mêmes proportions. Étirer la largeur et la hauteur indépendamment déformerait le caractère, et l'interpolation ajouterait des niveaux de gris qu'il faudrait re-binariser.

Notre stratégie (voir la partie 2) conserve les deux images telles quelles :

1. on crée un cadre noir de la taille de la plus grande des deux, dimension par dimension ;
2. on y pose le caractère et l'étalon, sans les modifier, en essayant toutes leurs positions relatives possibles ;
3. on garde la position qui donne le moins de pixels différents, et le pourcentage est calculé sur la surface du cadre.

Le surplus de taille d'une des deux images est donc compté comme une différence, ce qui est voulu : un caractère beaucoup plus grand que le 1 n'est pas un 1. La recherche de la meilleure position corrige aussi un décalage d'un ou deux pixels du rectangle englobant. Le nombre de positions reste très faible (2 combinaisons pour LAIT_OK, 8 pour LAIT_KO), donc le calcul est immédiat.

### Question 19 – Situations où la comparaison pixel à pixel se trompe

On a dégradé le vrai 1 de LAIT_OK pour simuler des défauts de prise de vue ou d'impression, puis on l'a comparé au 1 étalon avec le seuil de 20 % :

| Situation simulée | Différence | Décision |
|---|---|---|
| 1 réel, sans défaut | 11.2 % | accepté |
| Brique inclinée de 5° | 16.4 % | accepté |
| Brique inclinée de 10° | 19.7 % | accepté de justesse |
| Brique inclinée de 15° | 25.5 % | **refusé à tort** |
| Caméra plus proche (caractère x 1.25) | 29.9 % | **refusé à tort** |
| Caméra plus loin (caractère x 0.8) | 16.4 % | accepté |
| Encre plus épaisse (dilatation 2 x 2) | 19.2 % | accepté de justesse |
| Binarisation au seuil fixe 150 (image plus claire) : le 1 est coupé | 38.0 % | **refusé à tort** |
| Binarisation au seuil fixe 240 : seulement 3 caractères séparés au lieu de 5 | 18.5 % | accepté, mais la segmentation de la suite de la date est fausse |

Situations qui peuvent conduire à une mauvaise décision :

- **Rotation** : si la brique est inclinée sur le tapis, le caractère tourne et ses pixels ne se superposent plus à ceux de l'étalon. Au-delà de 10 à 15°, un vrai 1 est refusé.
- **Changement d'échelle** : si la distance entre la caméra et la brique change (ou si la police change), le caractère n'a plus la taille de l'étalon. Un 1 agrandi de 25 % est refusé.
- **Éclairage et binarisation** : un éclairage plus fort, plus faible ou non uniforme change le résultat de la binarisation. Le caractère peut être coupé (refusé à tort), ou deux caractères peuvent se toucher et ne plus être séparés par la projection.
- **Qualité d'impression** : encre plus épaisse, bavure, trait interrompu ou tache d'encre près de la date modifient les pixels comparés. Une tache placée sous la date serait même prise pour le premier caractère, puisque c'est le segment le plus bas.
- **Caractères qui se ressemblent** : la comparaison compte des pixels, elle ne « comprend » pas la forme. Un caractère proche du 1 (un 7 mal imprimé, un I ou un l) peut passer sous le seuil et être accepté à tort.
- **Décalage de la zone de date** : si l'impression est décalée sur la brique, les coordonnées fixes (X = 57, Y = 303) coupent un caractère ou en manquent un.

### Question 20 – Décision sur l'intégralité de la date

La moyenne des différences n'est **pas adaptée**. Une erreur sur un seul caractère est diluée par les caractères corrects.

On l'a vérifié en comparant chaque caractère de LAIT_KO (25SEP) au caractère attendu à la même place. Faute d'étalons pour tous les caractères, on a pris comme étalons ceux de LAIT_OK (17SEP) :

| Caractère lu | Étalon attendu | Différence |
|---|---|---|
| 2 | 1 | 30.5 % |
| 5 | 7 | 44.9 % |
| S | S | 1.9 % |
| E | E | 1.8 % |
| P | P | 1.4 % |
| **Moyenne** | | **16.1 %** |
| **Plus grande différence** | | **44.9 %** |

Avec la moyenne et le seuil de 20 %, la date 25SEP serait déclarée **conforme**, alors que deux chiffres sur cinq sont faux. Pour une date fictive 27SEP, où un seul caractère serait faux, la moyenne tomberait à 7.1 %.

Méthodes plus adaptées :

- **Tous les caractères doivent être conformes** : un ET logique des décisions individuelles, ce qui revient à comparer au seuil la plus grande des différences (44.9 % ici, la date est refusée). Une date n'est correcte que si chacun de ses caractères l'est.
- **Seuil par caractère** : certains caractères sont plus faciles à confondre que d'autres (1 et 7, 5 et S, 0 et O). Le seuil peut donc dépendre du caractère attendu.
- **Reconnaissance de chaque caractère** : mieux encore, comparer chaque caractère à tous les étalons (0 à 9, lettres des mois) et retenir le plus proche. On lit ainsi la date (« 25SEP »), puis on la compare à la chaîne attendue. On sait alors quel caractère est faux, et la décision ne dépend plus d'un seuil absolu mais de l'écart entre le meilleur et le deuxième meilleur étalon.

On remarque aussi qu'un étalon extrait d'une vraie impression ne diffère que de 1 à 2 % du même caractère imprimé sur une autre brique, contre 11.2 % avec le fichier `Image_1.BMP`. Des étalons issus de la même imprimante laissent beaucoup plus de marge entre « bon » et « mauvais » caractère.

### Question 21 – Deux échantillons suffisent-ils pour fixer le seuil ?

**Non.** Avec un seul vrai 1 (11.2 %) et un seul faux (32.2 %), n'importe quel seuil entre ces deux valeurs donne 100 % de bonnes décisions sur les échantillons. On ne peut donc pas choisir entre 12 % et 32 %, ni savoir quelle marge prendre.

Deux échantillons ne disent rien sur la **dispersion** des mesures :

- des vrais 1 : variations d'impression, d'éclairage, d'inclinaison. La question 19 montre qu'un vrai 1 incliné de 10° atteint déjà 19.7 %, très près du seuil ;
- des faux, dont les caractères les plus proches du 1, comme le 7.

Il faudrait mesurer la différence sur un grand nombre de briques conformes et non conformes, prises dans des conditions réelles de production. On tracerait les deux distributions et on placerait le seuil pour minimiser les erreurs, en tenant compte de leur coût :

- accepter une date fausse (fausse acceptation) est plus grave que rejeter une bonne brique (faux rejet), qui sera simplement contrôlée ou écartée ;
- on peut ensuite estimer les taux d'erreur attendus, par exemple avec une courbe ROC, et vérifier le seuil sur des briques qui n'ont pas servi à le choisir.

### Question 22 – OCR

Un **OCR** (*Optical Character Recognition*, reconnaissance optique de caractères) est un logiciel qui transforme l'image d'un texte en texte informatique (une chaîne de caractères). Il localise les lignes et les caractères, puis reconnaît chaque caractère, aujourd'hui le plus souvent avec un réseau de neurones entraîné sur de nombreuses polices. Il peut aussi s'appuyer sur un dictionnaire ou un modèle de langue.

**OpenCV et l'OCR :**

- OpenCV ne fournit pas d'OCR prêt à l'emploi dans ses fonctions de base. Il n'y a pas de fonction qui lise directement un texte sans modèle.
- Le module `dnn` propose depuis la version 4.5 une interface de haut niveau pour la lecture de texte : `cv2.dnn_TextDetectionModel_EAST` ou `cv2.dnn_TextDetectionModel_DB` pour trouver le texte, et `cv2.dnn_TextRecognitionModel` pour le lire. Il faut lui fournir un réseau pré-entraîné (par exemple un modèle CRNN au format ONNX).
- Le module `text` d'`opencv-contrib` (paquet `opencv-contrib-python`) contient `OCRTesseract`, une interface vers le moteur libre Tesseract, ainsi que des décodeurs OCR plus anciens.
- En Python, on utilise aussi souvent Tesseract directement (`pytesseract`) ou EasyOCR, avec OpenCV pour préparer l'image.

**Avantages d'un OCR dans cette application :**

- Il lit toute la date d'un coup et donne une chaîne (« 17SEP ») qu'il suffit de comparer à la date attendue. Il n'est pas nécessaire de créer et de maintenir un étalon par caractère.
- La date de péremption change chaque jour : avec un OCR, il suffit de changer la chaîne attendue, alors que l'approche par étalons demande les étalons de tous les chiffres et de tous les mois.
- Il est plus tolérant aux petites variations de taille, d'épaisseur, de position et de police que la comparaison pixel à pixel (question 19).
- Il donne souvent un indice de confiance pour chaque caractère, utilisable pour la décision.

**Inconvénients :**

- Les dates sur les briques sont imprimées par jet d'encre ou en matrice de points, avec des points séparés. Un OCR généraliste, entraîné sur du texte imprimé classique, les reconnaît souvent mal sans entraînement spécifique.
- Le texte est vertical : il faut d'abord détecter l'orientation et faire tourner l'image.
- Il peut confondre des caractères proches (1, I et l ; 0 et O ; 5 et S), surtout sur des caractères de 25 x 10 pixels. Il faut donc imposer les caractères attendus à chaque position (chiffres puis lettres).
- Il est plus lourd à mettre en place (installation de Tesseract ou d'un modèle de réseau de neurones) et plus lent qu'une simple comparaison de pixels, ce qui compte sur une ligne de production rapide.
- Son fonctionnement est moins transparent : en cas d'erreur, il est plus difficile de comprendre pourquoi et de le régler qu'avec un simple comptage de pixels et un seuil.

Dans cette application, où le texte attendu est connu à l'avance et l'impression très régulière, la comparaison à des étalons est simple, rapide et suffisante si les conditions de prise de vue sont maîtrisées. Un OCR devient intéressant si la date varie, si plusieurs lignes de produits ou imprimantes coexistent, ou si les conditions de prise de vue sont moins contrôlées.
