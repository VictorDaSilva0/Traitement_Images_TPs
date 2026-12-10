# Q23 : En utilisant l'attribut shape, afficher les dimensions du tableau Numpy qui contient l'image. Indiquer à quoi correspondent ces valeurs.

La première valeur correspond à la hauteur de l'image (356), la deuxième valeur correspond à la largeur de l'image (363) et la dernière valeur correspond au nombre de canaux de couleur. L'image étant en couleurs on en a 3 (BGR).

# Utilisation de l'instruction OpenCV split, extraction du canal Rouge

Voir code Utilisation_Split.py

# Q24 : Placer dans le rapport cette image de la composante rouge. Conclure sur l'inefficacité de la démarche, en prenant par exemple le cas des pixels jaunes ou blanc. On pourrait imaginer surmonter ce problème en sélectionnant les pixels avec une valeur rouge élevée et des valeurs vertes et bleues faibles

Image de la composante rouge : `Figures_Rapport/Utilisation_Split.jpg`.

Sur la composante rouge, la bille rouge n'est pas l'objet le plus clair. Nous avons relevé la valeur du canal R sur chaque objet :

| Objet | Composante rouge (médiane) |
|---|---|
| Disque blanc | 255 |
| Bille jaune | 220 |
| Bille rouge | 207 |
| Fond en carton | 185 environ |
| Billes bleues et turquoise | 70 environ |

Le disque blanc (R = G = B = 255) et la bille jaune (en théorie R = 255, G = 255, B = 0) ont autant ou plus de rouge que la bille rouge, et le fond en carton en contient aussi beaucoup. Un seuil sur ce seul canal ne permet donc pas d'isoler la bille : avec un seuil à 180, on garde 55 % de l'image (presque tout le fond), et avec un seuil à 200 il reste 2 336 pixels, dont seulement 492 dans la bille.

La composante rouge indique la quantité de rouge d'un pixel, alors qu'un pixel est rouge quand son rouge domine le vert et le bleu.

# Q25 : Expliquere pourquoi cette démarche est également vouée à l'échec, en prenant par exemple les cas du rouge orangé (R : 255 - G : 100 - B : 0) et du rouge rose (R : 255 - G : 190 - B : 200). En conséquence on privilégie souvent la représentation HSV(Hue, Saturation, Lightness - teinte, saturation, luminosité) à la représentation RGB.

Voir code Seuillage_RGB.py (image `Figures_Rapport/Seuillage_RGB.png`).

Nous avons testé cette idée : `inRange` garde les pixels où R ≥ 150, G ≤ 100 et B ≤ 100. On obtient 1 488 pixels, dont 794 dans la bille : on récupère 79 % de la bille, mais aussi 694 pixels en dehors. Avec G et B ≤ 80, on ne garde plus que 45 % de la bille. Nous n'avons pas trouvé de réglage qui prenne toute la bille et rien d'autre. Les couleurs du sujet montrent pourquoi :

- le rouge orangé (255, 100, 0) est juste à la limite : il est accepté avec G ≤ 100 et refusé avec un seuil plus strict, mais on perd alors une partie de la bille, qui est elle-même plutôt orangée (R = 207, G = 91, B = 55) ;
- le rouge rose (255, 190, 200) a beaucoup de vert et de bleu, donc il est refusé alors que c'est un rouge, juste moins saturé. Si on relâche les seuils pour l'accepter, on accepte aussi le blanc, le jaune et le fond ;
- l'éclairage change les trois composantes en même temps : le côté de la bille à l'ombre a moins de rouge et le reflet est presque blanc, donc ces zones sont refusées (trou dans la bille sur l'image).

En HSV, ces couleurs se séparent beaucoup mieux. Nous les avons converties avec `cvtColor` dans Seuillage_RGB.py :

| Couleur (R, G, B) | Teinte (OpenCV, 0 à 179) | Saturation | Luminosité |
|---|---|---|---|
| Rouge pur (255, 0, 0) | 0 | 255 | 255 |
| Rouge orangé (255, 100, 0) | 12 (24°) | 255 | 255 |
| Rouge rose (255, 190, 200) | 175 (350°) | 65 | 255 |
| Jaune (255, 255, 0) | 30 (60°) | 255 | 255 |
| Blanc (255, 255, 255) | 0 | 0 | 255 |

La couleur est donnée par un seul canal, la teinte. Le rose a une teinte de rouge et ne change que par sa saturation, l'orangé et le jaune ont une teinte différente, et l'éclairage joue surtout sur la luminosité.

# Segmentation sur la teinte

Voir code Segmentation_Teinte.py (images `Figures_Rapport/Canal_Teinte.png` et `Figures_Rapport/Segmentation_Teinte.png`).

L'image est convertie en HSV avec `cvtColor`, puis séparée en trois canaux avec `split`. On garde avec `inRange` les teintes dans [0, I] et dans [179 - I, 179], et on réunit les deux masques avec `bitwise_or`. Dans OpenCV, la teinte va de 0 à 179 (l'angle divisé par 2), donc I = 10 correspond à ± 20° autour du rouge.

On ne peut pas beaucoup augmenter I : la bille a une teinte de 5 à 8 et le fond de 14 à 16, et avec I = 15 tout le fond est sélectionné.

# Q26 : Le résultat obtenu est-il satisfaisant ? Pourquoi ?

Non. Avec I = 10, on obtient 2 010 pixels blancs répartis en 41 objets. La bille rouge est bien détectée (915 pixels), mais on garde aussi :

- le disque blanc (674 pixels) : pour un pixel blanc, gris ou noir, R = G = B, donc la teinte n'a pas de sens et OpenCV lui met la valeur 0, qui correspond au rouge ;
- des anneaux autour des trois billes bleues : sur leur bord, le bleu se mélange au marron du fond et à l'ombre, ce qui donne des pixels peu colorés avec une teinte proche de 0 ou de 179 ;
- des petits points isolés et les reflets, qui sont presque blancs eux aussi.

La teinte n'a de sens que pour des pixels assez colorés, il faut donc aussi filtrer sur la saturation.

# Segmentation multi-canaux

Voir code Segmentation_Multicanaux.py (image `Figures_Rapport/Segmentation_Multicanaux.png`).

`inRange` peut filtrer les trois canaux HSV en même temps. On garde les teintes dans [0, 10] ou [169, 179] avec une saturation d'au moins 100. Nous n'avons pas filtré la luminosité (0 à 255), car un seuil sur ce canal ne changeait pas le résultat sur ces images.

```python
masque_bas = cv2.inRange(img_hsv, (0, 100, 0), (10, 255, 255))
masque_haut = cv2.inRange(img_hsv, (169, 100, 0), (179, 255, 255))
segmentation = cv2.bitwise_or(masque_bas, masque_haut)
```

Le disque blanc (saturation 0) disparaît, et le fond n'est pas pris non plus (saturation de 108 à 150, mais teinte de 14 à 16). Il reste 1 077 pixels blancs.

# Q27 : L'image obtenue est-elle de bonne qualité ? Quelles opérations morphologiques peuvent améliorer cette image ? Les programmer. Enfin, avec les opération findContours déjà étudiée, détecter la bille.

L'image est bien meilleure, mais pas encore parfaite : il reste 31 objets au lieu d'un seul. Il y a des faux positifs (des pointillés autour des billes bleues et quelques points isolés) et un faux négatif, le trou dans la bille à l'endroit du reflet, presque blanc donc peu saturé.

Comme au TP1, nous avons utilisé la morphologie (voir code Morphologie.py, images `Figures_Rapport/Ouverture.png` et `Figures_Rapport/Fermeture.png`), avec un élément structurant en forme d'ellipse, proche de la forme de la bille :

- une ouverture 5 x 5 (érosion puis dilatation) supprime les objets plus petits que l'élément : on passe de 31 objets à 1 seul ;
- puis une fermeture 9 x 9 (dilatation puis érosion) bouche le trou du reflet : la bille passe de 938 à 962 pixels.

On fait l'ouverture avant la fermeture pour la même raison qu'au TP1 : sinon la fermeture grossirait les points parasites et l'ouverture ne pourrait plus les enlever.

Enfin, `findContours` (mode `RETR_EXTERNAL`) donne le contour de la bille (voir code Detection_Bille.py). Au cas où il resterait plusieurs contours, on garde celui qui a la plus grande aire (`contourArea`) ; ici il n'en reste qu'un, d'aire 909 pixels.

# Affichage de la bille détectée

Voir code Detection_Bille.py (image `Figures_Rapport/Bille_Detectee.png`).

`minEnclosingCircle` renvoie le plus petit cercle qui contient le contour. Son centre est un couple de deux réels, ici (237.9, 213.4), et son rayon un réel, ici 18.2 pixels. Comme `circle` attend des entiers, on convertit le centre et le rayon avec `int()`, puis on trace le cercle en vert (0, 255, 0), avec une épaisseur de 2, sur une copie de l'image qu'on affiche ensuite.

# Q28 : Pourquoi l'approximation par un cercle est-elle pertinente dans cette application ?

Une bille est une sphère : vue de dessus, elle apparaît toujours comme un disque dans l'image, quelle que soit sa position. Le cercle correspond donc à la forme de l'objet, et il suffit de trois valeurs pour le décrire (x, y et le rayon).

Le plus petit cercle englobant dépend seulement des points extérieurs du contour, donc un trou dans la bille (le reflet) ou quelques pixels manquants sur le bord ne le changent presque pas. Enfin, son centre donne directement la position de la bille, ce dont on a besoin pour la suivre dans la vidéo, et le cercle se voit bien quand on l'affiche sur l'image.

# Factorisation du code

Voir code Fonction_Detection_Bille.py.

Nous avons regroupé toutes ces étapes dans le sous-programme `detecter_bille(img)`. Il prend en paramètre une image (tableau Numpy BGR) et fait :

1. conversion HSV ;
2. segmentation sur la teinte et la saturation ;
3. ouverture puis fermeture ;
4. recherche du plus grand contour ;
5. calcul du cercle englobant et tracé avec `circle` directement sur l'image passée en paramètre.

Il renvoie le centre et le rayon du cercle, ou `None` si aucune bille n'est trouvée. Le bloc `if __name__ == "__main__":` permet de le tester sur boules.png ; ce bloc ne s'exécute pas quand le fichier est importé par le programme vidéo.

# Travail sur la vidéo

Voir code Video_Bille.py (images `Figures_Rapport/Video_Image_1.png`, `Video_Image_31.png` et `Video_Image_36.png`).

On reprend le programme minimal donné dans le sujet et on appelle `detecter_bille` sur chaque image de la vidéo. On utilise une seule fenêtre « TP3 », puisque son titre ne change pas, et `waitKey(100)` fait une pause entre deux images. Le programme affiche aussi le centre de la bille pour chaque image.

La bille rouge est détectée sur les 42 images, avec un rayon de 37 à 40 pixels. Elle est immobile en (613, 357) jusqu'à l'image 30, se fait taper par la bille bleue à l'image 31, puis roule jusqu'en (916, 689). La bille bleue n'est jamais détectée, car sa teinte (environ 112) est très loin du rouge.

# Q29 : La bille ne peut pas se déplacer brutalement d'une extrémité de l'image à l'autre entre deux images sucessives. Comment cette propriété peut-elle être exploitée pour réduire le temps de calcul ? Comment appelle-t-on cette technique en vision par ordinateur ?

Entre deux images, la bille ne bouge que de quelques dizaines de pixels. Sur notre vidéo, le plus grand déplacement est de 51 pixels, entre les images 31 et 32, pour un rayon d'environ 39 pixels. Il n'est donc pas utile de chercher la bille dans toute l'image : on peut la chercher seulement dans une fenêtre autour de sa position dans l'image précédente.

Concrètement, on découpe cette fenêtre par slicing (`frame[y - d:y + d, x - d:x + d]`), on applique la détection sur cette petite image, puis on ajoute (x - d, y - d) aux coordonnées trouvées pour revenir dans le repère de l'image complète. Avec d = 100 pixels (le rayon, le déplacement maximal et une marge), la fenêtre fait 200 x 200 = 40 000 pixels au lieu de 1280 x 720 = 921 600, soit environ 23 fois moins de pixels à traiter, donc un calcul beaucoup plus rapide. Si la bille n'est pas trouvée dans la fenêtre (première image, bille perdue ou cachée), on refait la recherche sur toute l'image.

Cette technique s'appelle le suivi d'objet (tracking), avec une fenêtre de recherche ou région d'intérêt (ROI). On pourrait l'améliorer en prédisant la position suivante à partir de la vitesse de la bille (par exemple avec un filtre de Kalman), ce qui permettrait d'utiliser une fenêtre encore plus petite.
