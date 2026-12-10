import cv2

# Paramètres de la segmentation et du nettoyage (voir Segmentation_Multicanaux.py et Morphologie.py)
I = 10
SATURATION_MIN = 100
TAILLE_OUVERTURE = 5
TAILLE_FERMETURE = 9
# Couleur (BGR) et épaisseur du cercle dessiné autour de la bille : vert, bien visible sur du rouge
COULEUR_CERCLE = (0, 255, 0)
EPAISSEUR_CERCLE = 2

# Chargement de l'image et segmentation multi-canaux
img = cv2.imread("boules.png")
img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
masque_bas = cv2.inRange(img_hsv, (0, SATURATION_MIN, 0), (I, 255, 255))
masque_haut = cv2.inRange(img_hsv, (179 - I, SATURATION_MIN, 0), (179, 255, 255))
segmentation = cv2.bitwise_or(masque_bas, masque_haut)

# Ouverture puis fermeture
element_ouverture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TAILLE_OUVERTURE, TAILLE_OUVERTURE))
element_fermeture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TAILLE_FERMETURE, TAILLE_FERMETURE))
ouverture = cv2.morphologyEx(segmentation, cv2.MORPH_OPEN, element_ouverture)
fermeture = cv2.morphologyEx(ouverture, cv2.MORPH_CLOSE, element_fermeture)

# Détection des contours externes : la bille est le plus grand objet restant
contours, _ = cv2.findContours(fermeture, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
print("Nombre d'objets détectés :", len(contours))

img_resultat = img.copy()
if len(contours) == 0:
    print("Aucune bille rouge détectée")
else:
    contour_bille = contours[0]
    for i in range(1, len(contours)):
        if cv2.contourArea(contours[i]) > cv2.contourArea(contour_bille):
            contour_bille = contours[i]
    print("Aire de la bille :", cv2.contourArea(contour_bille), "px")

    # Plus petit cercle contenant le contour : center est un tuple de deux réels, radius un réel
    center, radius = cv2.minEnclosingCircle(contour_bille)
    print("Centre du cercle :", center, "- rayon :", radius)

    # cv2.circle attend des entiers pour le centre et le rayon
    centre_entier = (int(center[0]), int(center[1]))
    cv2.circle(img_resultat, centre_entier, int(radius), COULEUR_CERCLE, EPAISSEUR_CERCLE)

# Enregistrement et affichage de l'image avec le cercle
cv2.imwrite("Figures_Rapport/Bille_Detectee.png", img_resultat)
cv2.imshow("Bille rouge detectee", img_resultat)

cv2.waitKey(0)
cv2.destroyAllWindows()
