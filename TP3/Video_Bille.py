import cv2
# Sous-programme de détection écrit sur l'image fixe
from Fonction_Detection_Bille import detecter_bille

# Ouvrir une vidéo
cap = cv2.VideoCapture("billes.mp4")
# Vérifier si succès
if not cap.isOpened():
    print("Erreur : impossible d'ouvrir la vidéo.")
    exit()

numero_image = 0
while True:
    # Lire une frame de la vidéo
    ret, frame = cap.read()
    # Vérifier si la fin de la vidéo n'est pas atteinte
    if not ret:
        break
    numero_image = numero_image + 1

    # Détection de la bille rouge : le cercle est dessiné directement sur la frame
    cercle = detecter_bille(frame)
    if cercle is None:
        print("Image", numero_image, ": pas de bille rouge")
    else:
        center, radius = cercle
        print("Image", numero_image, ": centre (", int(center[0]), ",", int(center[1]), "), rayon", int(radius))

    # Enregistrement de trois images de la vidéo pour le rapport :
    # bille immobile, choc avec la bille bleue, bille en mouvement
    if numero_image == 1 or numero_image == 31 or numero_image == 36:
        cv2.imwrite("Figures_Rapport/Video_Image_" + str(numero_image) + ".png", frame)

    # Afficher la frame
    cv2.imshow('TP3', frame)
    # Attendre 100 millisecondes avant de passer à la frame suivante
    cv2.waitKey(100)

# Libérer les ressources de la vidéo et fermer la fenêtre d'affichage
cap.release()
cv2.destroyAllWindows()
