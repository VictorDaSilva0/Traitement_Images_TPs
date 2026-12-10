import cv2
import numpy

# Demi-largeur I de l'intervalle de teinte autour du rouge pur (teinte 0)
# OpenCV code la teinte sur [0, 179] (angle divisé par 2) : I = 10 correspond à +/- 20°
I = 10

# Chargement de l'image
img = cv2.imread("boules.png")

# Conversion BGR -> HSV puis séparation des trois canaux
img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
teinte, saturation, luminosite = cv2.split(img_hsv)

# Recherche des pixels dont la teinte est comprise dans [0, I]
masque_bas = cv2.inRange(teinte, 0, I)
# Recherche des pixels dont la teinte est comprise dans [179 - I, 179]
masque_haut = cv2.inRange(teinte, 179 - I, 179)
# Fusion des deux ensembles de pixels (OU logique)
segmentation = cv2.bitwise_or(masque_bas, masque_haut)

# Nombre de pixels blancs et nombre d'objets trouvés
print("Pixels dont la teinte est proche de 0 :", numpy.sum(segmentation) // 255)
contours, _ = cv2.findContours(segmentation, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
print("Nombre d'objets blancs :", len(contours))

# Enregistrement des résultats
cv2.imwrite("Figures_Rapport/Canal_Teinte.png", teinte)
cv2.imwrite("Figures_Rapport/Canal_Saturation.png", saturation)
cv2.imwrite("Figures_Rapport/Segmentation_Teinte.png", segmentation)

# Affichage des résultats
cv2.imshow("Teinte", teinte)
cv2.imshow("Saturation", saturation)
cv2.imshow("Segmentation sur la teinte", segmentation)

cv2.waitKey(0)
cv2.destroyAllWindows()
