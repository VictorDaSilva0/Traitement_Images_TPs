# Question 23

Le tableau de `boules.png` a pour dimensions `(356, 363, 3)`. La première valeur correspond au nombre de lignes (la hauteur), la deuxième au nombre de colonnes (la largeur) et la troisième aux trois composantes couleur de chaque pixel. OpenCV les stocke dans l’ordre BGR : bleu, vert, rouge.

# Question 24

Voici le canal rouge de l’image :

![Canal rouge de l’image boules.png](canal_rouge.png)

Cette méthode ne permet pas d’isoler correctement la bille rouge : des pixels jaunes ou blancs peuvent également avoir une forte composante rouge. Le canal contient aussi l’intensité rouge de tous les objets et du fond, pas une classification de leur couleur.

# Question 25

Un seuillage RGB exige des seuils qui restent valables pour les différentes nuances de rouge. Or, un rouge orangé (R = 255, G = 100, B = 0) possède une composante verte importante, tandis qu’un rouge rose (R = 255, G = 190, B = 200) possède des composantes verte et bleue élevées. Des seuils exigeant des valeurs faibles pour G et B risqueraient donc de rejeter ces deux rouges. Les seuils RGB sont également sensibles aux variations d’éclairage.

# Question 26

Non. La teinte seule ne suffit pas à isoler la bille : pour les pixels peu saturés (gris, blancs ou presque noirs), la teinte est peu significative et peut prendre des valeurs proches du rouge. Des pixels parasites peuvent donc être sélectionnés avec la bille.

# Question 27

Une segmentation sur plusieurs canaux, en sélectionnant à la fois les teintes proches du rouge et une saturation minimale, donne un meilleur masque. Les deux intervalles de teinte autour de 0 sont nécessaires, car le rouge se trouve de part et d’autre de la limite de l’échelle HSV d’OpenCV.

On peut ensuite appliquer une **ouverture** pour supprimer les petits pixels parasites, puis une **fermeture** pour combler les petits trous dans la bille. Le programme correspondant est implémenté dans `main.py`.

# Question 28

Une bille est approximativement sphérique ; sa silhouette dans l’image est donc proche d’un cercle. Le cercle englobant permet d’indiquer simplement sa position (centre) et sa taille (rayon).

# Question 29

Entre deux images successives, la bille ne peut généralement se déplacer que sur une courte distance. Après l’avoir détectée dans une image, on peut donc chercher la bille dans une petite région autour de sa position précédente, plutôt que traiter toute l’image. Cela réduit le temps de calcul. Cette technique est appelée **suivi d’objet** (*object tracking*).
