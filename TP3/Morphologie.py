import cv2
import numpy

# Paramètres de la segmentation (voir Segmentation_Multicanaux.py)
I = 10
SATURATION_MIN = 100
# Tailles des éléments structurants : petits points à supprimer, petits trous à combler
TAILLE_OUVERTURE = 5
TAILLE_FERMETURE = 9

# Chargement de l'image et segmentation multi-canaux
img = cv2.imread("boules.png")
img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
masque_bas = cv2.inRange(img_hsv, (0, SATURATION_MIN, 0), (I, 255, 255))
masque_haut = cv2.inRange(img_hsv, (179 - I, SATURATION_MIN, 0), (179, 255, 255))
segmentation = cv2.bitwise_or(masque_bas, masque_haut)

contours, _ = cv2.findContours(segmentation, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
print("Objets avant traitement :", len(contours))

# Ouverture avec un élément structurant elliptique (forme proche de la bille) :
# érosion puis dilatation, supprime les petits points blancs isolés
element_ouverture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TAILLE_OUVERTURE, TAILLE_OUVERTURE))
ouverture = cv2.morphologyEx(segmentation, cv2.MORPH_OPEN, element_ouverture)
contours, _ = cv2.findContours(ouverture, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
print("Objets après ouverture :", len(contours))

# Fermeture : dilatation puis érosion, comble les petits trous noirs dans la bille (reflet de la lumière)
element_fermeture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TAILLE_FERMETURE, TAILLE_FERMETURE))
fermeture = cv2.morphologyEx(ouverture, cv2.MORPH_CLOSE, element_fermeture)
contours, _ = cv2.findContours(fermeture, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
print("Objets après fermeture :", len(contours))
print("Pixels blancs : avant", numpy.sum(segmentation) // 255, "- après ouverture", numpy.sum(ouverture) // 255,
      "- après fermeture", numpy.sum(fermeture) // 255)

# Enregistrement des résultats
cv2.imwrite("Figures_Rapport/Ouverture.png", ouverture)
cv2.imwrite("Figures_Rapport/Fermeture.png", fermeture)

# Affichage des résultats
cv2.imshow("Segmentation teinte + saturation", segmentation)
cv2.imshow("Apres ouverture", ouverture)
cv2.imshow("Apres ouverture puis fermeture", fermeture)

cv2.waitKey(0)
cv2.destroyAllWindows()
