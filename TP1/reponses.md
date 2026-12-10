1. 
Le programme attend que l'utilisateur appuie sur une touche avant de continuer son exécution.
Quand le paramètre est à 0, la fonction attendra indéfiniment, à l'opposé d'une valeur positive où le programme attendra la durée indiquée en millisecondes.
Le programme retournera la touche pressée ou -1 si aucune touche n'a été pressée avant la fin du temps imparti

2. 
2 dimensions car c'est des nuances de gris donc les 2 dimensions sont la hauteur et la longueur. Lorsque l'image est en couleurs, il y a une 3e dimensions car il y a 3 couches, une par couleur : rouge, vert, bleu

3. 
Les granulats sont plus sombres

4.
Opération de binarisation
Opération d'ouverture
Opération de fermeture

5.
Oui car on voit que les granulats de caoutchouc ressortent en noir par rapport au fond qui est en blanc.

6.
Comme les granulats sont plus sombres sur l'image originale, après binarisation, ces éléments seront noirs. Si on veut qu'ils deviennent blanc, il faut inverser la binarisation.

7.
Les granulats sont bien détectés, mais il y a beaucoup d'impuretés qui ressortent alors qu'elles sont censées faire partie du fond.

8.
L'ouverture commence par éroder l'image, c'est-à-dire enlever les impuretés blanches du fond noir puis il y a une dilatation pour limiter la déformation de l'image.

9.
Il n'y aurai pas de différence car l'ouverture et la fermeture limite la déformation de l'image tout en réduisant le bruit blanc et noir respectivement. Donc les 2 opérations peuvent s'exécuter dans n'importe quel ordre sans différence sur le résultat final.

10.
Le code détecte 15 granulats et j'en compte 15 visuellement.

11.
L'aire est exprimée en pixels². Aire moyenne : 3817px²

12.
