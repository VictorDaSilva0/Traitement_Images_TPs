import cv2
import numpy

# Intervalle de teinte autour du rouge (OpenCV : teinte sur [0, 179], I = 10 correspond à +/- 20°)
I = 10
# Saturation minimale : on écarte les pixels peu colorés (blanc, gris, reflets), dont la teinte n'a pas de sens
SATURATION_MIN = 100

# Chargement de l'image et conversion BGR -> HSV
img = cv2.imread("boules.png")
img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# Segmentation multi-canaux : un intervalle par canal (teinte, saturation, luminosité)
# Teinte dans [0, I] et saturation suffisante (la luminosité n'est pas filtrée : 0 à 255)
masque_bas = cv2.inRange(img_hsv, (0, SATURATION_MIN, 0), (I, 255, 255))
# Teinte dans [179 - I, 179] et saturation suffisante
masque_haut = cv2.inRange(img_hsv, (179 - I, SATURATION_MIN, 0), (179, 255, 255))
# Fusion des deux ensembles de pixels (OU logique)
segmentation = cv2.bitwise_or(masque_bas, masque_haut)

# Nombre de pixels blancs et nombre d'objets trouvés
print("Pixels rouges et saturés :", numpy.sum(segmentation) // 255)
contours, _ = cv2.findContours(segmentation, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
print("Nombre d'objets blancs :", len(contours))

# Enregistrement du résultat
cv2.imwrite("Figures_Rapport/Segmentation_Multicanaux.png", segmentation)

# Affichage du résultat
cv2.imshow("Segmentation teinte + saturation", segmentation)

cv2.waitKey(0)
cv2.destroyAllWindows()
