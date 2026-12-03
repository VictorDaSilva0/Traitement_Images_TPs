# Vérification du premier chiffre de la date

Voir `Verification_Date.py`. L'objectif est de savoir, sur les deux briques, si le premier chiffre de la date est bien un 1 en le comparant à l'image du 1 étalon (`Image_1.BMP`).

Résultat obtenu :

```
=== Bilan ===
LAIT_OK.bmp : 11.2 % -> le premier chiffre est un 1 : date conforme
LAIT_KO.bmp : 32.2 % -> le premier chiffre n'est pas un 1 : date NON conforme
```

## 1. Détection du premier caractère par projection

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

## 2. Comparaison avec le 1 étalon

Voir `Figures_Rapport/fig2_comparaison.png`.

- **Couleurs** : le 1 étalon fourni est noir sur fond blanc, alors que le caractère extrait est blanc sur fond noir. On inverse donc l'étalon (`cv2.bitwise_not`) avant de comparer, sinon presque tous les pixels seraient différents.
- **Tailles différentes** : l'étalon fait 25 x 10 px, le premier caractère de LAIT_OK 25 x 9 px et celui de LAIT_KO 26 x 13 px. Plutôt que de redimensionner (ce qui déformerait le caractère), on pose les deux images sans les modifier sur un fond noir commun, de la taille de la plus grande (25 x 10 pour OK, 26 x 13 pour KO). On essaie toutes les positions possibles de l'une par rapport à l'autre et on garde celle qui donne le moins de différences : cela corrige aussi un décalage d'un ou deux pixels du rectangle englobant.
- **Mesure** : on compte les pixels différents (`numpy.count_nonzero(cadre_caractere != cadre_etalon)`) et on l'exprime en pourcentage du nombre de pixels comparés.

| Image | Premier caractère | Pixels différents | Pixels comparés | Différence | Décision |
|---|---|---|---|---|---|
| LAIT_OK | 1 | 28 | 250 | 11.2 % | c'est un 1, date conforme |
| LAIT_KO | 2 | 109 | 338 | 32.2 % | ce n'est pas un 1, date non conforme |

On retrouve les 28 pixels de différence de l'exemple du sujet pour LAIT_OK. Le sujet affiche 12.4 %, ce qui correspond à 28 pixels sur 225, c'est-à-dire une comparaison sur la seule taille du 1 réel (25 x 9) ; ici on compare sur 250 pixels (25 x 10), d'où 11.2 %.

## 3. Seuil de décision

Le seuil est fixé à **20 %** : à peu près au milieu entre le 1 de LAIT_OK (11.2 %) et le 2 de LAIT_KO (32.2 %), pour garder une marge des deux côtés. Pour vérifier qu'il n'est pas trop large, on a aussi comparé au 1 étalon les autres caractères des deux dates : le 7 donne 38.2 %, et S, E, P, 5 entre 47 et 57 %. Seul le 1 passe sous le seuil.

Ce seuil reste fixé à partir d'un seul vrai 1 et d'un seul faux : il faudrait le valider sur beaucoup plus de briques (variations d'impression, d'éclairage, de position) avant de l'utiliser en production.
