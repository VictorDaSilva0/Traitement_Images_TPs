import cv2

# Paramètres de la détection (voir Segmentation_Multicanaux.py, Morphologie.py et Detection_Bille.py)
I = 10
SATURATION_MIN = 100
TAILLE_OUVERTURE = 5
TAILLE_FERMETURE = 9
COULEUR_CERCLE = (0, 255, 0)
EPAISSEUR_CERCLE = 2


def detecter_bille(img):
    """Détecte la bille rouge dans l'image img (tableau Numpy BGR) et dessine sur cette image
    le cercle qui l'entoure. Renvoie le centre et le rayon du cercle, ou None si aucune bille n'est trouvée."""
    # Segmentation multi-canaux : teinte proche de 0 et saturation suffisante
    img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    masque_bas = cv2.inRange(img_hsv, (0, SATURATION_MIN, 0), (I, 255, 255))
    masque_haut = cv2.inRange(img_hsv, (179 - I, SATURATION_MIN, 0), (179, 255, 255))
    segmentation = cv2.bitwise_or(masque_bas, masque_haut)

    # Ouverture puis fermeture
    element_ouverture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TAILLE_OUVERTURE, TAILLE_OUVERTURE))
    element_fermeture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TAILLE_FERMETURE, TAILLE_FERMETURE))
    ouverture = cv2.morphologyEx(segmentation, cv2.MORPH_OPEN, element_ouverture)
    fermeture = cv2.morphologyEx(ouverture, cv2.MORPH_CLOSE, element_fermeture)

    # La bille est le plus grand contour restant
    contours, _ = cv2.findContours(fermeture, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if len(contours) == 0:
        return None
    contour_bille = contours[0]
    for i in range(1, len(contours)):
        if cv2.contourArea(contours[i]) > cv2.contourArea(contour_bille):
            contour_bille = contours[i]

    # Cercle englobant, dessiné directement sur l'image passée en paramètre
    center, radius = cv2.minEnclosingCircle(contour_bille)
    cv2.circle(img, (int(center[0]), int(center[1])), int(radius), COULEUR_CERCLE, EPAISSEUR_CERCLE)
    return center, radius


# Test du sous-programme sur l'image fixe (ne s'exécute pas quand le fichier est importé)
if __name__ == "__main__":
    img = cv2.imread("boules.png")
    cercle = detecter_bille(img)
    print("Cercle de la bille (centre, rayon) :", cercle)
    cv2.imshow("Bille rouge detectee", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
