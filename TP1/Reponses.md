# Q1 : En consultant cette aide, indiquer quel est le rôle de la fonction OpenCV waitKey. Que se passe-t-il quand le paramètre vaut zéro ? Que représente la valeur de retour ?

La fonction waitKey attend qu'une touche soit pressée. Si la valeur est à 0 cela veut qu'elle attendra jusqu'à ce qu'une touche soit pressé car cette valeur représente le temps d'attente en milisecondes. La valeur de retour représente soit la touche pressé, soit -1 si une durée a été determinée et qu'aucune touche n'a été pressé.

# Q2 : Pourquoi le tableau qui contient l’image de béton est-il à deux dimensions ? Dans quel cas une image est-elle stockée dans un tableau à trois dimensions ?

Etant donné que l'image est en niveau de gris, les dimensions sont donc Longueur et Hauteur ce qui donne un tableau 2D. Si c'était une image en BGR, là nous aurions un tableau 3D.

# Q3 : Les granulats apparaissent-ils plus sombre ou plus clair que le fond ?

Les granulats apparaissent plus sombres.

# Q4 : Indiquer les termes consacrés, vus durant le cours magistral, correspondant aux trois étapes ci-dessous.

1. Détection de deux classes de pixels : le fond et les granulats de caoutchouc (autrement dit : séparation des objets et du fond). Opération de Binarisation

2. Élimination des faux positifs, c’est-à-dire des petits éléments détectés comme des granulats de caoutchouc, mais qui sont en réalité des impuretés. 
Opération d'Ouverture

3. Élimination des faux négatifs, c’est-à-dire des éléments détectés comme du fond alors qu’ils font partie des granulats (pixels noirs dans un granulat). 
Opération de Fermeture

# Q5 : Le seuil calculé automatiquement par Otsu semble-t-il cohérent avec l’image observée ?Justifier.

En partie oui, une grande partie des bouts de caoutchouc détectés correspondent bien à ceux présent dans le bloc de béton.

# Q6 : La fonction de détection des contours utilisée ultérieurement suppose que les objets sont blancs sur fond noir. En tenant compte de l’apparence des granulats sur l’image originale, expliquer pourquoi une binarisation inverse est nécessaire.

Les granulats sont plus sombres que le béton. Avec une binarisation classique, le béton passe en blanc et les granulats en noir. Or findContours cherche des objets blancs sur fond noir : il détecterait le béton comme un seul gros objet. Avec THRESH_BINARY_INV, ce sont les pixels sous le seuil qui passent à 255, donc les granulats sont blancs sur fond noir. C'est aussi ce qu'il faut pour l'ouverture et la fermeture, qui travaillent sur les objets blancs.

# Q7 : Sur l’image binarisée obtenue, les granulats semblent-ils tous correctement détectés ? Si non, quels défauts observe-t-on ?

Non, la détection n'est pas encore bonne. Les gros granulats sont bien détectés, mais l'image binarisée contient 247 objets blancs alors qu'on voit une dizaine de granulats. On remarque :
- beaucoup de petits points blancs isolés (faux positifs), qui viennent des impuretés et des pores du béton ;
- une fine ligne blanche tout en haut de l'image, car la première ligne de pixels est plus sombre que le reste (défaut de l'image) ;
- des trous et des bords irréguliers dans certains granulats (faux négatifs), en particulier le gros granulat en haut à droite, qui est coupé en plusieurs morceaux.

# Q8 : Pourquoi l’ouverture supprime-t-elle les impuretés ? Votre réponse doit faire apparaître les mots « érosion » et « dilatation ».

L'ouverture est une érosion suivie d'une dilatation avec le même élément structurant (un carré 6x6). L'érosion garde un pixel blanc seulement si le carré 6x6 centré sur ce pixel est entièrement dans l'objet. Les impuretés plus petites que le carré disparaissent complètement, alors que les granulats sont juste amincis. La dilatation redonne ensuite aux granulats leur taille d'origine, et elle ne peut pas faire revenir les impuretés puisqu'il n'en reste plus aucun pixel. On passe de 247 à 19 objets.

# Q9 : Que se passerait-il si le traitement 3 était réalisé avant le traitement 2 ?

Si on fait la fermeture avant l'ouverture, la fermeture agit aussi sur les impuretés : des petits points proches les uns des autres se collent et forment des taches plus grandes que le carré 6x6, que l'ouverture ne peut plus enlever. Nous l'avons testé : avec l'ordre inversé, on obtient 20 objets au lieu de 15, et les granulats sont un peu plus gros (24543.5 px -> 25555.5 px pour le plus gros, soit +4 %).

# Q10 : Le nombre de granulats détectés correspond-il visuellement à ce qu’on observe sur l’image ? Si ce n’est pas le cas, proposer une explication.

Non, 15 c'est trop. À l'œil, on compte six granulats bien visibles (n°4, 5, 7, 9, 12 et 15) et quatre petites taches sombres qui peuvent être de petits granulats (n°8, 10, 11 et 13). Les autres objets sont des erreurs de détection :
- n°1 et 14 (9.5 et 21 px) : petits morceaux dans les coins de l'image, que l'ouverture n'a pas supprimés car ils touchent le bord ;
- n°2 (147 px) : coin en bas à gauche, plus sombre que le reste de l'image ;
- n°3 (234 px) : tache ronde plus claire que les granulats, sûrement un pore ou une bulle d'air ;
- n°6 (67.5 px) : petite impureté un peu plus grande que le carré 6x6.

On pourrait les enlever en imposant une aire minimale ou avec une ouverture plus forte. De plus, les granulats n°4 et 15 touchent le bord de l'image : ils sont coupés, donc leur aire est sous-estimée.

# Q11 : Quelle est l’aire moyenne des granulats. En quelle unité est exprimée cette aire ?

L'aire moyenne est de 3816.97 px. C'est une surface exprimée en pixels (des pixels carrés), on n'a pas d'unité physique. Pour avoir une valeur en mm², il faudrait connaître la taille réelle d'un pixel, par exemple en photographiant une règle à côté de l'échantillon. On voit aussi des demi-pixels : contourArea calcule l'aire du polygone qui passe par le centre des pixels du contour, ce qui donne une valeur un peu plus petite que le nombre de pixels de l'objet.

# Q12 : L’aire moyenne semble-t-elle être un indicateur pertinent pour décrire cette population de granulats ?

Non, la moyenne n'est pas très représentative ici. Les tailles sont très différentes, de 9.5 à 24543.5 px : seuls 4 granulats sur 15 sont au-dessus de la moyenne, et les six plus gros font presque toute la surface de caoutchouc. La moyenne est aussi faussée par les fausses détections. Il vaudrait mieux donner la répartition des tailles (avec un histogramme par exemple), la médiane (163 px), ou le pourcentage de l'image occupé par le caoutchouc, ici environ 13 %.
