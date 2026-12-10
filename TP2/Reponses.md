# Vérification du premier chiffre de la date

Voir code Verification_Date.py (programme complet), Exercice_Numpy.py pour la question 13 et Etude_Comparaison.py pour les questions 19 et 20.

Le but est de savoir, pour les deux briques, si le premier chiffre de la date est bien un 1, en le comparant à l'image du 1 étalon (`Image_1.BMP`). Résultat obtenu :

```
=== Bilan ===
LAIT_OK.bmp : 11.2 % -> le premier chiffre est un 1 : date conforme
LAIT_KO.bmp : 32.2 % -> le premier chiffre n'est pas un 1 : date NON conforme
```

# Q13 : Rédiger un programme Python qui crée un tableau 3 x 4 rempli d'entiers aléatoires, l'affiche, affiche la somme des éléments de chaque colonne et de chaque ligne, puis extrait par slicing les deux éléments du centre du tableau (positions [1,1] et [1,2]).

Voir code Exercice_Numpy.py

Le tableau 3 x 4 est créé en une seule instruction avec `numpy.random.randint(0, 11, size=(3, 4))`. Avec `axis=0`, `numpy.sum` additionne en descendant le long des lignes, donc on obtient une somme par colonne ; avec `axis=1`, on obtient une somme par ligne. Pour le slicing, la borne de fin est exclue : `tableau[1:2, 1:3]` correspond à la ligne 1 et aux colonnes 1 et 2. On écrit `1:2` pour la ligne afin de garder un tableau à deux dimensions, d'où l'affichage `[[7 6]]` comme dans le sujet.

Exemple d'exécution (les valeurs changent à chaque fois) :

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

Ces deux opérations servent dans la suite du TP : `numpy.sum` pour les projections, et le slicing pour découper la brique puis la date.

# Localisation de la brique par projections

Voir code Verification_Date.py (image `Figures_Rapport/fig0_projections_brique.png`).

La brique est très claire et le fond presque noir. On calcule les projections de l'image, c'est-à-dire la somme des niveaux de gris de chaque ligne et de chaque colonne, et on place un bord de la brique là où la projection dépasse la moitié de son maximum. La brique occupe les lignes 57 à 521 et les colonnes 121 à 435 sur les deux images (465 x 315 px).

# Q14 : Pourquoi les projections présentent-elles des fronts montants et descendants aussi marqués au niveau des bords de la brique ?

Les fronts sont très marqués parce que le contraste est très fort : la brique est presque blanche (niveau moyen 230) et le fond presque noir (niveau moyen 13). Une valeur de projection additionne toute une ligne ou toute une colonne. Quand une colonne entre dans la brique, ses 465 pixels passent d'environ 13 à environ 230, et la somme fait un saut d'environ 100 000.

En plus, les bords de la brique sont droits et alignés avec les axes de l'image : tous les pixels d'un bord changent sur la même colonne, donc le saut se fait en quelques pixels. Le bord du haut est un peu moins net, car le haut de la brique n'est pas parfaitement horizontal.

# Q15 : Une projection en lignes permet-elle à elle seule de localiser complètement la brique ? Justifier.

Non. La projection en lignes donne une valeur par ligne, en additionnant toutes les colonnes. Elle permet seulement de savoir sur quelles lignes se trouve la brique, donc ses bords haut et bas (lignes 57 et 521). Pour les bords gauche et droit (colonnes 121 et 435), il faut aussi la projection en colonnes.

Avec les deux, on obtient le rectangle de la brique, parce que la brique est un rectangle droit et le seul objet clair de l'image.

# Extraction de la date

La date est toujours imprimée au même endroit sur la brique, donc on la découpe par slicing avec les décalages donnés dans le sujet (X = 57 px, Y = 303 px, zone de 41 x 95 px). On la binarise ensuite avec Otsu en inverse (seuil 210 pour LAIT_OK, 208 pour LAIT_KO) pour avoir les caractères en blanc sur fond noir.

# Q16 : Pourquoi est-il possible d'utiliser des coordonnées fixes pour localiser la date à l'intérieur de la brique ?

Une fois la brique découpée, les coordonnées sont mesurées depuis le coin en haut à gauche de la brique, et plus depuis celui de l'image : si la brique est déplacée dans l'image, la découpe compense ce déplacement.

Comme la date est toujours imprimée au même endroit sur l'emballage, que les briques ont toutes le même format, que la caméra est fixe (la brique fait 465 x 315 px sur les deux images) et que la brique n'est pas tournée, la position de la date dans la brique ne change pas.

# Q17 : A l'étape précédente, était-il nécessaire de détecter les quatre cotés de la brique de lait pour pouvoir extraire la date ?

Non. Les décalages X et Y sont mesurés depuis les bords gauche et haut, et on connaît la taille de la zone de date (41 x 95 px). Il suffit donc de trouver le coin en haut à gauche de la brique, c'est-à-dire le front montant de chaque projection.

Les bords bas et droit pourraient quand même servir à vérifier que la brique a la bonne taille (sinon elle est mal placée, tournée ou d'un autre format).

# Extraction du premier caractère de la date

Voir image `Figures_Rapport/fig1_premier_caractere.png`.

La date est imprimée verticalement et se lit de bas en haut. Les caractères sont donc empilés dans la zone de date, séparés par des lignes noires. On réutilise les projections sur la date binarisée :

1. la projection en lignes (nombre de pixels blancs par ligne) découpe la date en groupes de lignes non vides, chaque groupe étant un caractère. On en trouve bien 5 sur chaque image (17SEP et 25SEP) ;
2. le premier caractère est le groupe le plus bas ;
3. la projection en colonnes de ces lignes donne la largeur du caractère.

| Image | Lignes | Colonnes | Taille | Position dans l'image |
|---|---|---|---|---|
| LAIT_OK | 77 à 85 | 9 à 33 | 25 x 9 px | x = 187, y = 437 |
| LAIT_KO | 76 à 88 | 7 à 32 | 26 x 13 px | x = 185, y = 436 |

On obtient le même rectangle qu'avec findContours et boundingRect. Cette méthode suppose qu'il y a au moins une ligne noire entre deux caractères ; sur LAIT_KO, il n'y en a qu'une entre le 5 et le 2.

# Comparaison avec le 1 étalon

Voir image `Figures_Rapport/fig2_comparaison.png`.

Le fichier `Image_1.BMP` contient un 1 noir sur fond blanc, alors que notre caractère est blanc sur fond noir. On inverse donc l'étalon avec `bitwise_not` avant de comparer, sinon presque tous les pixels seraient différents.

On compte ensuite les pixels différents avec `numpy.count_nonzero(cadre_caractere != cadre_etalon)`. Le pourcentage de différence est ce nombre divisé par le nombre de pixels comparés, c'est-à-dire tous les pixels du cadre commun (voir Q18). Les pixels noirs dans les deux images comptent comme identiques. Plus le pourcentage est faible, plus le caractère ressemble au 1 ; 0 % veut dire que les deux formes sont identiques.

| Image | Premier caractère | Pixels différents | Pixels comparés | Différence | Décision |
|---|---|---|---|---|---|
| LAIT_OK | 1 | 28 | 250 (25 x 10) | 11.2 % | c'est un 1 : date conforme |
| LAIT_KO | 2 | 109 | 338 (26 x 13) | 32.2 % | pas un 1 : date non conforme |

Sur LAIT_OK, on retrouve bien les 28 pixels de différence de l'exemple du sujet. Le sujet affiche 12.4 %, soit 28 pixels sur 225 : il compare sur la taille du 1 réel (25 x 9), alors que nous comparons sur le cadre commun de 250 pixels (25 x 10).

# Q18 : Quelle est votre stratégie pour gérer élégamment cette différence de taille ?

L'étalon fait 25 x 10 px, le premier caractère de LAIT_OK 25 x 9 px et celui de LAIT_KO 26 x 13 px. Nous n'avons pas voulu redimensionner, car cela déformerait le caractère.

On place donc les deux images, sans les modifier, dans un cadre noir de la taille de la plus grande, et on teste toutes les positions possibles de l'une par rapport à l'autre. On garde la position qui donne le moins de pixels différents, ce qui corrige aussi un petit décalage du rectangle englobant.

Si une image est plus grande que l'autre, les pixels en trop comptent comme des différences, ce qui est logique : un caractère beaucoup plus grand que le 1 n'est pas un 1. Il n'y a que 2 positions à tester pour LAIT_OK et 8 pour LAIT_KO, donc le calcul est rapide.

# Q19 : Citer au moins deux situations dans lesquelles la comparaison pixel à pixel pourrait conduire à une mauvaise décision.

Voir code Etude_Comparaison.py

Pour trouver ces situations, nous avons dégradé le vrai 1 de LAIT_OK de plusieurs façons, puis nous l'avons comparé au 1 étalon avec le seuil de 20 % :

| Situation simulée sur le 1 de LAIT_OK | Différence | Décision |
|---|---|---|
| 1 réel, sans défaut | 11.2 % | accepté |
| Brique inclinée de 5° | 16.4 % | accepté |
| Brique inclinée de 10° | 19.7 % | accepté de justesse |
| Brique inclinée de 15° | 25.5 % | refusé à tort |
| Caméra plus loin (caractère x 0.8) | 16.4 % | accepté |
| Caméra plus proche (caractère x 1.25) | 29.9 % | refusé à tort |
| Encre plus épaisse (dilatation 2 x 2) | 19.2 % | accepté de justesse |
| Binarisation au seuil fixe 150 : le 1 est coupé | 38.0 % | refusé à tort |
| Binarisation au seuil fixe 240 : 3 caractères séparés au lieu de 5 | 18.5 % | accepté, mais la suite de la date est mal découpée |

La comparaison pixel à pixel peut donc se tromper dans les cas suivants :

- si la brique est inclinée, les pixels du caractère ne tombent plus sur ceux de l'étalon : au-delà de 10 à 15°, un vrai 1 est refusé ;
- si la distance entre la caméra et la brique change, ou si la police change, la taille du caractère n'est plus la même : un 1 agrandi de 25 % est refusé ;
- si l'éclairage change (plus fort, plus faible ou pas uniforme), la binarisation change aussi : le caractère peut être coupé, ou deux caractères peuvent se toucher et ne plus être séparés par la projection ;
- si l'impression est mauvaise (encre plus épaisse, bavure, trait coupé, tache) ; une tache sous la date serait même prise pour le premier caractère, puisque c'est le groupe le plus bas ;
- si un autre caractère ressemble au 1 : la méthode compte des pixels sans reconnaître la forme, donc un 7 mal imprimé ou un I peuvent passer sous le seuil ;
- si l'impression est décalée sur la brique : les coordonnées fixes de la zone de date (X = 57, Y = 303) peuvent alors couper un caractère.

# Seuil de décision

Nous avons fixé le seuil de décision à 20 % : en dessous, le premier chiffre est considéré comme un 1 et la date est conforme. Ce seuil est à peu près au milieu entre le 1 de LAIT_OK (11.2 %) et le 2 de LAIT_KO (32.2 %).

Pour vérifier qu'il n'est pas trop large, nous avons aussi comparé au 1 étalon les autres caractères des deux dates : le 7 donne 38.2 %, et S, E, P et 5 entre 47 et 57 %. Seul le 1 passe sous le seuil.

# Q20 : Supposons qu'on travaille sur l'intégralité des caractères de la date. Quelle méthode de prise de décision serait la plus adaptée ? Moyenne des différences entre chaque caractère réel et son étalon, par exemple ?

Voir code Etude_Comparaison.py

Faire la moyenne des différences n'est pas une bonne idée, car une erreur sur un seul caractère est diluée par les caractères corrects. Nous l'avons vérifié en comparant chaque caractère de LAIT_KO (25SEP) au caractère attendu à la même place. Comme nous n'avions pas d'étalon pour tous les caractères, nous avons pris ceux de LAIT_OK (17SEP) comme étalons :

| Caractère lu sur LAIT_KO | Étalon attendu (LAIT_OK) | Différence |
|---|---|---|
| 2 | 1 | 30.5 % |
| 5 | 7 | 44.9 % |
| S | S | 1.9 % |
| E | E | 1.8 % |
| P | P | 1.4 % |
| Moyenne | | 16.1 % |
| Plus grande différence | | 44.9 % |

Avec la moyenne et le seuil de 20 %, la date 25SEP serait acceptée alors que deux chiffres sur cinq sont faux. Pour une date 27SEP, avec un seul caractère faux, la moyenne descendrait à 7.1 %. Nous proposons plutôt :

- d'exiger que chaque caractère soit conforme, ce qui revient à comparer au seuil la plus grande des différences (44.9 % ici, donc date refusée) ;
- de fixer un seuil par caractère, car certains caractères se confondent plus facilement que d'autres (1 et 7, 5 et S, 0 et O) ;
- ou de reconnaître chaque caractère en le comparant à tous les étalons (chiffres de 0 à 9 et lettres des mois) et en gardant le plus proche. On peut alors lire la date (« 25SEP »), la comparer à la date attendue et savoir quel caractère est faux.

On remarque aussi qu'un étalon pris sur une vraie brique ne diffère que de 1 à 2 % du même caractère sur l'autre brique, contre 11.2 % avec `Image_1.BMP`. Des étalons venant de la même imprimante laissent donc beaucoup plus de marge entre un bon et un mauvais caractère.

# Q21 : Pour fixer le seuil de décision, peut-on raisonner valablement avec uniquement deux échantillons de briques de lait ?

Non. Avec un seul vrai 1 (11.2 %) et un seul faux (32.2 %), n'importe quel seuil entre ces deux valeurs classe correctement les deux briques, et on ne peut pas choisir entre 12 % et 32 %. Deux échantillons ne montrent pas comment les mesures varient, que ce soit pour les vrais 1 (un vrai 1 incliné de 10° atteint déjà 19.7 %) ou pour les autres caractères, surtout ceux qui ressemblent au 1.

Il faudrait mesurer la différence sur beaucoup de briques conformes et non conformes, dans les conditions réelles de production, tracer les deux distributions et placer le seuil pour limiter les erreurs, en sachant qu'accepter une date fausse est plus grave que rejeter une bonne brique. Il faudrait enfin vérifier ce seuil sur d'autres briques que celles qui ont servi à le choisir.

# Q22 : L'approche développée dans ce TP consiste à comparer le caractère extrait à une image étalon. Rechercher ce qu'est un OCR. OpenCV propose-t-il des outils d'OCR ? Expliquer quels avantages et quels inconvénients présenterait l'utilisation d'un OCR dans cette application.

Un OCR (Optical Character Recognition, ou reconnaissance optique de caractères) transforme l'image d'un texte en texte que l'ordinateur peut lire. Il repère les lignes et les caractères, puis reconnaît chaque caractère, souvent avec un réseau de neurones entraîné sur beaucoup de polices.

OpenCV n'a pas d'OCR directement dans ses fonctions de base, mais il existe plusieurs solutions :

- le module `dnn` d'OpenCV permet d'utiliser un réseau de neurones déjà entraîné pour détecter le texte puis le lire ;
- le module `text` d'opencv-contrib donne accès au moteur libre Tesseract ;
- en Python, on peut aussi utiliser directement Tesseract (`pytesseract`) ou EasyOCR, et garder OpenCV pour préparer l'image.

Dans notre cas, les avantages d'un OCR seraient :

- la date entière est lue d'un coup, sous forme de texte (« 17SEP ») qu'on compare directement à la date attendue, sans créer d'étalon pour chaque caractère ;
- comme la date change chaque jour, il suffit de changer le texte attendu ;
- il supporte mieux les changements de taille, d'épaisseur, de position et de police (voir Q19) ;
- il donne souvent un indice de confiance pour chaque caractère, qu'on peut utiliser pour la décision.

Il y a aussi des inconvénients :

- les dates sont imprimées en jet d'encre ou en points, et un OCR classique les reconnaît souvent mal sans entraînement spécifique ;
- le texte est vertical, il faut d'abord le tourner ;
- il peut confondre des caractères proches (1, I et l, 0 et O, 5 et S), surtout avec des caractères de 25 x 10 pixels ;
- il est plus lourd à installer et plus lent qu'un simple comptage de pixels, ce qui peut poser problème sur une ligne de production rapide ;
- quand il se trompe, il est plus difficile de comprendre pourquoi.

Ici, la date attendue est connue et l'impression est très régulière, donc la comparaison à des étalons est simple, rapide et suffisante si la prise de vue est bien maîtrisée. Un OCR serait plus intéressant si les dates, les imprimantes ou les produits changent souvent, ou si la prise de vue est moins contrôlée.
