import cv2
# Chargement de l'image
img = cv2.imread("boules.png")

# Séparation des canaux
B, G, R = cv2.split(img)

# Enregistrement du résultat
cv2.imwrite("Figures_Rapport/Utilisation_Split.jpg", R)

# Affichage du canal rouge
cv2.imshow("Canal Rouge", R)

cv2.waitKey(0)
cv2.destroyAllWindows()
