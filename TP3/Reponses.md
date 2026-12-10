# Q23 : En utilisant l'attribut shape, afficher les dimensions du tableau Numpy qui contient l'image. Indiquer à quoi correspondent ces valeurs.

La première valeur correspond à la hauteur de l'image (356), la deuxième valeur correspond à la largeur de l'image (363) et la dernière valeur correspond au nombre de canaux de couleur. L'image étant en couleurs on en a 3 (BGR).

# Utilisation de l'instruction OpenCV split, extraction du canal Rouge

Voir code Utilisation_Split.py

# Q24 : Placer dans le rapport cette image de la composante rouge. Conclure sur l'inefficacité de la démarche, en prenant par exemple le cas des pixels jaunes ou blanc. On pourrait imaginer surmonter ce problème en sélectionnant les pixels avec une valeur rouge élevée et des valeurs vertes et bleues faibles

Image de la composante rouge : `Figures_Rapport/Utilisation_Split.jpg`.

Dans la composante rouge, la bille rouge n'est pas le pixel le plus blanc de l'image :

| Objet | Composante rouge (médiane) |
|---|---|
| Disque blanc | 255 |
| Bille jaune | 220 |
| Bille rouge | 207 |
| Fond en carton | 185 environ |
| Billes bleues et turquoise | 70 environ |

Le disque blanc (R = G = B = 255) et la bille jaune (R = 255, G = 255, B = 0 en théorie) ont une composante rouge aussi forte, voire plus forte, que la bille rouge. Le fond en carton, brun clair, contient lui aussi beaucoup de rouge.

Un seuil sur ce seul canal ne peut donc pas isoler la bille :

- au seuil 180, on garde 71 574 pixels sur 129 228, soit 55 % de l'image, presque tout le fond ;
- au seuil 200, on ne garde plus que 2 336 pixels, dont seulement 492 appartiennent à la bille, le reste étant le disque blanc, la bille jaune et les reflets.

La démarche est inefficace parce que la composante rouge mesure la quantité de rouge contenue dans un pixel, pas le fait qu'il soit rouge. Un pixel est rouge quand sa composante rouge domine les deux autres, c'est-à-dire selon le rapport entre les trois composantes.

# Q25 : Expliquere pourquoi cette démarche est également vouée à l'échec, en prenant par exemple les cas du rouge orangé (R : 255 - G : 100 - B : 0) et du rouge rose (R : 255 - G : 190 - B : 200). En conséquence on privilégie souvent la représentation HSV(Hue, Saturation, Lightness - teinte, saturation, luminosité) à la représentation RGB.

Voir code Seuillage_RGB.py (image `Figures_Rapport/Seuillage_RGB.png`).

On garde avec `inRange` les pixels où R ≥ 150, G ≤ 100 et B ≤ 100. Le résultat compte 1 488 pixels, mais seulement 794 d'entre eux sont dans la bille : on récupère 79 % de la bille et 694 pixels en dehors. Si on resserre les seuils à G et B ≤ 80, on ne garde plus que 45 % de la bille. Il n'existe pas de réglage qui prenne toute la bille sans rien d'autre.

La démarche est vouée à l'échec pour plusieurs raisons :

- **Le rouge orangé (255, 100, 0)** est à la limite : avec G ≤ 100, il est accepté comme rouge ; avec un seuil plus strict, il est refusé, mais on perd aussi une partie de la bille. La bille de l'image est d'ailleurs elle-même un rouge orangé (R = 207, G = 91, B = 55 en médiane). La frontière entre rouge et orange n'est pas une limite simple sur chacun des trois canaux.
- **Le rouge rose (255, 190, 200)** a des composantes verte et bleue élevées : il est refusé alors que c'est une nuance de rouge, simplement moins saturée. Si on relâche les seuils pour l'accepter, on accepte aussi le blanc, le jaune et le fond.
- **L'éclairage** modifie les trois composantes à la fois. Le côté de la bille dans l'ombre a une composante rouge plus faible, et le reflet de la lumière est presque blanc : ces deux zones sont refusées alors que la bille est toujours rouge. En RGB, la couleur et la luminosité sont mélangées dans les trois canaux.

En HSV, ces couleurs se séparent beaucoup mieux, comme le montre la conversion faite dans Seuillage_RGB.py :

| Couleur (R, G, B) | Teinte (OpenCV, 0 à 179) | Saturation | Luminosité |
|---|---|---|---|
| Rouge pur (255, 0, 0) | 0 | 255 | 255 |
| Rouge orangé (255, 100, 0) | 12 (24°) | 255 | 255 |
| Rouge rose (255, 190, 200) | 175 (350°) | 65 | 255 |
| Jaune (255, 255, 0) | 30 (60°) | 255 | 255 |
| Blanc (255, 255, 255) | 0 | 0 | 255 |

La couleur est portée par un seul canal, la teinte. Le rose a la même teinte qu'un rouge (proche de 0 sur le disque chromatique) et ne diffère que par sa saturation. Le jaune et l'orangé sont repérés par leur teinte, et l'éclairage agit surtout sur la luminosité.

# Segmentation sur la teinte

Voir code Segmentation_Teinte.py (images `Figures_Rapport/Canal_Teinte.png` et `Figures_Rapport/Segmentation_Teinte.png`).

L'image est convertie en HSV avec `cvtColor`, puis séparée en trois canaux avec `split`. On cherche avec `inRange` les teintes dans [0, I] et dans [179 − I, 179], puis on fusionne les deux masques avec `bitwise_or`. OpenCV code la teinte sur [0, 179] (l'angle divisé par 2) : on prend I = 10, soit ± 20° autour du rouge pur.

Le choix de I est serré :

- la bille rouge a une teinte de 5 à 8 ;
- le fond en carton a une teinte de 14 à 16.

Avec I = 15, tout le fond est sélectionné (95 809 pixels).

# Q26 : Le résultat obtenu est-il satisfaisant ? Pourquoi ?

Non. Avec I = 10, on obtient 2 010 pixels blancs répartis en 41 objets. La bille rouge est bien là (915 pixels), mais aussi :

- **le disque blanc (674 pixels)** : un pixel blanc, gris ou noir a R = G = B, sa teinte n'est pas définie et OpenCV lui donne la valeur 0, c'est-à-dire le rouge ;
- **des anneaux autour des trois billes bleues** : sur leur bord, le bleu se mélange au brun du fond et à l'ombre, ce qui donne des pixels peu colorés dont la teinte tombe près de 0 ou de 179 ;
- de nombreux petits points isolés et les reflets de lumière, eux aussi presque blancs.

La teinte seule ne suffit pas, car elle n'a de sens que pour des pixels suffisamment colorés. Il faut aussi tenir compte de la saturation.

# Segmentation multi-canaux

Voir code Segmentation_Multicanaux.py (image `Figures_Rapport/Segmentation_Multicanaux.png`).

`inRange` filtre en une seule fois les trois canaux HSV. On garde les teintes dans [0, 10] ou [169, 179], toujours fusionnées par `bitwise_or`, avec une saturation d'au moins 100. La luminosité n'est pas filtrée (0 à 255) : sur ces images, un seuil de luminosité ne change pas le résultat.

```python
masque_bas = cv2.inRange(img_hsv, (0, 100, 0), (10, 255, 255))
masque_haut = cv2.inRange(img_hsv, (169, 100, 0), (179, 255, 255))
segmentation = cv2.bitwise_or(masque_bas, masque_haut)
```

Le disque blanc (saturation 0) disparaît, ainsi que le fond (saturation 108 à 150, mais teinte 14 à 16). Il reste 1 077 pixels blancs.

# Q27 : L'image obtenue est-elle de bonne qualité ? Quelles opérations morphologiques peuvent améliorer cette image ? Les programmer. Enfin, avec les opération findContours déjà étudiée, détecter la bille.

L'image est bien meilleure, mais pas encore de bonne qualité : il reste 31 objets au lieu d'un seul.

- **Faux positifs** : des pointillés subsistent autour des billes bleues (pixels de bord encore assez saturés) ainsi que quelques points isolés.
- **Faux négatifs** : la bille contient un trou noir à l'endroit du reflet de la lumière, qui est presque blanc donc peu saturé.

Comme au TP1, on corrige ces deux défauts par morphologie (voir code Morphologie.py, images `Figures_Rapport/Ouverture.png` et `Figures_Rapport/Fermeture.png`). L'élément structurant est elliptique, une forme proche de celle de la bille.

1. **Ouverture** (élément 5 x 5) : une érosion puis une dilatation suppriment les objets plus petits que l'élément structurant. On passe de 31 objets à 1 seul.
2. **Fermeture** (élément 9 x 9) : une dilatation puis une érosion comblent le trou du reflet. La bille passe de 938 à 962 pixels.

On ouvre avant de fermer, pour la même raison qu'au TP1 : fermer d'abord grossirait les points parasites, qui ne seraient plus supprimés par l'ouverture.

Enfin, `findContours` (mode `RETR_EXTERNAL`) donne le contour de la bille (voir code Detection_Bille.py). Par sécurité, si plusieurs contours restaient, on garderait celui de plus grande aire (`contourArea`). Ici il n'en reste qu'un, d'aire 909 pixels.

# Affichage de la bille détectée

Voir code Detection_Bille.py (image `Figures_Rapport/Bille_Detectee.png`).

`minEnclosingCircle` renvoie le plus petit cercle contenant le contour :

- son centre `center` est un tuple de deux réels, ici (237.9, 213.4) ;
- son rayon `radius` est un réel, ici 18.2 pixels.

`circle` attend des entiers : on convertit le centre et le rayon avec `int()` avant de tracer le cercle en vert (0, 255, 0), d'épaisseur 2, sur une copie de l'image, puis on affiche cette image.

# Q28 : Pourquoi l'approximation par un cercle est-elle pertinente dans cette application ?

- **C'est la forme de l'objet** : une bille est une sphère. Vue de dessus, sa projection dans l'image est un disque, quelles que soient sa position et sa rotation. Le cercle est donc un modèle exact de la bille, décrit par seulement trois valeurs (x, y, rayon).
- **C'est robuste aux défauts de la segmentation** : le plus petit cercle englobant ne dépend que des points extérieurs du contour. Un trou à l'intérieur de la bille (reflet) ne change pas son contour extérieur, et quelques pixels manquants sur le bord ne modifient presque pas le cercle.
- **C'est ce dont on a besoin** : le centre du cercle donne directement la position de la bille, qu'on veut suivre dans la vidéo. Le rayon renseigne sur sa taille apparente.
- **C'est lisible** : le cercle se superpose bien à la bille sur l'image affichée.

# Factorisation du code

Voir code Fonction_Detection_Bille.py.

Le sous-programme `detecter_bille(img)` prend en paramètre une image (tableau Numpy BGR) et enchaîne toutes les étapes précédentes :

1. conversion HSV ;
2. segmentation teinte et saturation ;
3. ouverture et fermeture ;
4. plus grand contour ;
5. `minEnclosingCircle` ;
6. tracé du cercle avec `circle` directement sur l'image passée en paramètre.

Il renvoie le centre et le rayon du cercle, ou `None` si aucune bille n'est trouvée. Le bloc `if __name__ == "__main__":` le teste sur boules.png. Il ne s'exécute pas quand le fichier est importé par le programme vidéo.

# Travail sur la vidéo

Voir code Video_Bille.py (images `Figures_Rapport/Video_Image_1.png`, `Video_Image_31.png` et `Video_Image_36.png`).

On reprend le programme minimal du sujet :

1. `VideoCapture` ouvre la vidéo et `isOpened` vérifie l'ouverture ;
2. `read` lit les images une par une jusqu'à la fin de la vidéo ;
3. `detecter_bille` est appelé sur chaque image ;
4. l'image, avec son cercle, est affichée dans l'unique fenêtre « TP3 » ;
5. `waitKey(100)` marque une pause entre deux images ;
6. `release` et `destroyAllWindows` libèrent la vidéo et ferment la fenêtre.

Le programme affiche aussi le centre de la bille pour chaque image. La vidéo contient 42 images de 1280 x 720 pixels :

- la bille rouge est détectée sur les 42 images, avec un rayon de 37 à 40 pixels ;
- elle reste immobile en (613, 357) jusqu'à l'image 30 ;
- elle est heurtée par la bille bleue à l'image 31, puis roule jusqu'en (916, 689) à l'image 42.

La bille bleue n'est jamais détectée, puisque sa teinte (environ 112) est très éloignée du rouge.

# Q29 : La bille ne peut pas se déplacer brutalement d'une extrémité de l'image à l'autre entre deux images sucessives. Comment cette propriété peut-elle être exploitée pour réduire le temps de calcul ? Comment appelle-t-on cette technique en vision par ordinateur ?

Entre deux images successives, la bille ne se déplace que de quelques dizaines de pixels. Sur la vidéo, le plus grand déplacement mesuré est de 51 pixels, entre les images 31 et 32, juste après le choc, pour une bille de rayon 39 pixels.

Il est donc inutile de la chercher dans toute l'image à chaque fois. On la cherche seulement dans une **fenêtre de recherche**, ou région d'intérêt (ROI, *Region Of Interest*), centrée sur sa position dans l'image précédente :

- la fenêtre est extraite par slicing (`frame[y - d:y + d, x - d:x + d]`) ;
- on applique la détection à cette petite image ;
- on ajoute (x − d, y − d) aux coordonnées trouvées pour revenir dans le repère de l'image entière.

La demi-largeur d doit couvrir le rayon de la bille et son déplacement maximal, avec une marge, par exemple d = 100 pixels. La fenêtre fait alors 200 x 200 = 40 000 pixels, contre 1280 x 720 = 921 600 pixels pour l'image entière, soit environ 23 fois moins de pixels.

La conversion HSV, les seuillages, la morphologie et la recherche de contours ont un coût proportionnel au nombre de pixels traités : le temps de calcul baisse dans les mêmes proportions. Si la bille n'est pas trouvée dans la fenêtre (première image, bille perdue ou cachée), on revient à une recherche dans l'image entière.

Cette technique s'appelle le **suivi d'objet** (*tracking*). On peut encore l'améliorer en prédisant la position suivante à partir de la vitesse de la bille, par exemple avec un filtre de Kalman, pour placer la fenêtre là où la bille va arriver et la réduire.
