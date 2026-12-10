import cv2
import numpy

# Seuils de la méthode naïve : beaucoup de rouge, peu de vert et peu de bleu
ROUGE_MIN = 150
VERT_BLEU_MAX = 100

# Chargement de l'image
img = cv2.imread("boules.png")

# Sélection des pixels avec R >= 150, G <= 100 et B <= 100
# inRange travaille sur les trois canaux à la fois, dans l'ordre BGR d'OpenCV
seuillage = cv2.inRange(img, (0, 0, ROUGE_MIN), (VERT_BLEU_MAX, VERT_BLEU_MAX, 255))

# Enregistrement du résultat
cv2.imwrite("Figures_Rapport/Seuillage_RGB.png", seuillage)

# Pixels conservés
print("Pixels avec R >=", ROUGE_MIN, "et G, B <=", VERT_BLEU_MAX, ":", numpy.sum(seuillage) // 255)

# Conversion en HSV des couleurs citées dans le sujet, pour comparer leurs représentations BGR et HSV
# Chaque couleur est placée dans une image d'un seul pixel (tableau Numpy 1 x 1 x 3 d'entiers 0-255)
couleurs = [("rouge pur", (0, 0, 255)), ("rouge orangé", (0, 100, 255)), ("rouge rose", (200, 190, 255)),
            ("jaune", (0, 255, 255)), ("blanc", (255, 255, 255))]
for nom, bgr in couleurs:
    pixel = numpy.array([[bgr]], dtype=numpy.uint8)
    h, s, v = cv2.cvtColor(pixel, cv2.COLOR_BGR2HSV)[0, 0]
    print(f"{nom:<13} B, G, R = {bgr} -> teinte {h}, saturation {s}, luminosité {v}")

# Affichage du résultat
cv2.imshow("Image originale", img)
cv2.imshow("R eleve, G et B faibles", seuillage)

cv2.waitKey(0)
cv2.destroyAllWindows()
