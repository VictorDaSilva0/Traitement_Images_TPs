# Question 14

Les projections correspondent à la somme des niveaux de gris des pixels de chaque ligne ou de chaque colonne. La brique de lait est beaucoup plus claire que le fond sombre qui l’entoure. Lorsqu’une ligne ou une colonne atteint le bord de la brique, la somme augmente donc fortement ; lorsqu’elle en sort, elle diminue fortement. Ces variations brusques forment les fronts montants et descendants visibles sur les projections.

# Question 15

Non. La projection en lignes permet de repérer les limites horizontales de la brique, c’est-à-dire ses bords supérieur et inférieur (coordonnées verticales). Elle ne donne pas les coordonnées de ses bords gauche et droit. Il faut également utiliser la projection en colonnes pour localiser ces deux autres côtés.

# Partie 4 — Extraction de la date

## Question 16

Les coordonnées de la date sont fixes par rapport à la brique : elle est toujours imprimée au même endroit sur celle-ci. Une fois la brique localisée et découpée, on peut donc extraire la date avec les mêmes décalages et dimensions, même si la brique se trouve à une position différente dans l’image d’origine.

## Question 17

Non. Pour localiser la date avec ses décalages par rapport au coin supérieur gauche de la brique, il suffit de détecter le bord gauche et le bord supérieur. Les dimensions connues de la zone de date permettent ensuite de la découper ; détecter les bords droit et inférieur n’est pas nécessaire.

# Partie 6 — Comparaison avec le chiffre étalon

## Question 18

Pour comparer les deux chiffres sans les déformer, on peut les redimensionner proportionnellement afin qu’ils aient la même hauteur, puis les placer au centre d’un canevas noir de mêmes dimensions. On complète ainsi les côtés du caractère le plus étroit avec des pixels noirs, sans étirer sa largeur ni sa hauteur.

## Question 19

La comparaison pixel à pixel peut donner une mauvaise décision si le chiffre réel est légèrement décalé ou incliné par rapport à l’étalon : même s’il s’agit du même chiffre, de nombreux pixels ne coïncideront pas. Elle est également sensible au bruit, à une mauvaise binarisation ou aux variations d’impression (épaisseur et forme des traits).

## Question 20

Pour toute la date, il vaut mieux comparer chaque caractère avec l’étalon correspondant, puis prendre une décision pour chaque caractère à l’aide d’un seuil adapté. On peut ensuite vérifier que la suite reconnue respecte le format attendu et correspond à une date valide. Une simple moyenne des différences risque de masquer un caractère très différent parmi plusieurs caractères bien reconnus.

## Question 21

Non. Deux briques ne constituent pas un échantillon assez représentatif pour fixer un seuil fiable. Il faut tester un nombre plus important d’exemples conformes et non conformes, en tenant compte des variations d’impression, d’éclairage et de qualité d’image, puis évaluer les erreurs de faux positifs et de faux négatifs.

## Question 22

Un OCR (« reconnaissance optique de caractères ») est un système qui détecte et reconnaît automatiquement le texte dans une image. OpenCV ne fournit pas, dans son usage courant, un moteur OCR complet prêt à l’emploi ; il peut être associé à un moteur externe comme Tesseract, et ses outils DNN peuvent contribuer à la détection ou à la reconnaissance du texte.

Un OCR pourrait reconnaître directement plusieurs caractères et gérer certaines variations de taille ou de police, ce qui éviterait de comparer chaque caractère à une image étalon. En revanche, il nécessite souvent une configuration ou un modèle adapté et peut mal lire une impression peu nette, inclinée ou atypique. Pour cette application limitée à un caractère dans une zone connue, la comparaison avec un étalon peut être plus simple, à condition de bien aligner et binariser le chiffre.
