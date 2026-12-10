from pathlib import Path
import argparse

import cv2
import numpy as np


DOSSIER = Path(__file__).parent
IMAGE_PATH = DOSSIER / "boules.png"
VIDEO_PATH = DOSSIER / "billes.mp4"

# Dans OpenCV, H est compris entre 0 et 179. Le rouge se trouve de part et
# d'autre de la discontinuité de la teinte : il faut donc deux intervalles.
HUE_BAS_1 = np.array((0, 80, 40), dtype=np.uint8)
HUE_HAUT_1 = np.array((12, 255, 255), dtype=np.uint8)
HUE_BAS_2 = np.array((168, 80, 40), dtype=np.uint8)
HUE_HAUT_2 = np.array((179, 255, 255), dtype=np.uint8)


def masque_rouge(image_bgr):
    """Segmente les pixels rouges d'une image BGR avec des seuils HSV."""
    image_hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    masque_1 = cv2.inRange(image_hsv, HUE_BAS_1, HUE_HAUT_1)
    masque_2 = cv2.inRange(image_hsv, HUE_BAS_2, HUE_HAUT_2)
    return cv2.bitwise_or(masque_1, masque_2)


def nettoyer_masque(masque):
    """Supprime le bruit et comble les petits trous du masque."""
    noyau_ouverture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    noyau_fermeture = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    masque = cv2.morphologyEx(
        masque, cv2.MORPH_OPEN, noyau_ouverture, iterations=1
    )
    return cv2.morphologyEx(
        masque, cv2.MORPH_CLOSE, noyau_fermeture, iterations=1
    )


def detecter_bille(image_bgr, centre_precedent=None, rayon_precedent=None):
    """
    Détecte la bille rouge.

    Après la première détection, la recherche est limitée à une région autour
    de sa position précédente afin de réduire le nombre de pixels traités.
    Retourne (centre, rayon, masque) ou (None, None, masque).
    """
    hauteur, largeur = image_bgr.shape[:2]
    decalage_x = decalage_y = 0
    zone = image_bgr

    if centre_precedent is not None:
        marge = max(80, int((rayon_precedent or 30) * 3))
        x_precedent, y_precedent = centre_precedent
        x0 = max(0, x_precedent - marge)
        y0 = max(0, y_precedent - marge)
        x1 = min(largeur, x_precedent + marge)
        y1 = min(hauteur, y_precedent + marge)
        zone = image_bgr[y0:y1, x0:x1]
        decalage_x, decalage_y = x0, y0

    masque = nettoyer_masque(masque_rouge(zone))
    contours, _ = cv2.findContours(
        masque, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    contours_valides = [c for c in contours if cv2.contourArea(c) >= 200]

    # Si la bille est sortie de la fenêtre de suivi ou si le masque local est
    # incomplet, on relance une recherche sur toute l'image.
    if not contours_valides and centre_precedent is not None:
        return detecter_bille(image_bgr)
    if not contours_valides:
        return None, None, masque

    contour = max(contours_valides, key=cv2.contourArea)
    centre, rayon = cv2.minEnclosingCircle(contour)
    centre = (
        int(round(centre[0] + decalage_x)),
        int(round(centre[1] + decalage_y)),
    )
    return centre, int(round(rayon)), masque


def traiter_image(afficher=True):
    image = cv2.imread(str(IMAGE_PATH), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"Image introuvable : {IMAGE_PATH}")

    # Question 24 : OpenCV charge les canaux dans l'ordre B, G, R.
    _, _, canal_rouge = cv2.split(image)
    chemin_canal_rouge = DOSSIER / "canal_rouge.png"
    if not cv2.imwrite(str(chemin_canal_rouge), canal_rouge):
        raise OSError(f"Impossible d'enregistrer {chemin_canal_rouge}")
    print(f"Canal rouge enregistré dans : {chemin_canal_rouge.name}")

    centre, rayon, masque = detecter_bille(image)
    if centre is None:
        print("Aucune bille rouge détectée sur l'image.")
        resultat = image.copy()
    else:
        resultat = image.copy()
        cv2.circle(resultat, centre, rayon, (0, 255, 0), 2)
        cv2.circle(resultat, centre, 3, (255, 0, 0), -1)
        print(f"Bille détectée : centre={centre}, rayon={rayon} px")

    if afficher:
        cv2.imshow("Canal rouge", canal_rouge)
        cv2.imshow("Masque HSV nettoyé", masque)
        cv2.imshow("Bille détectée", resultat)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def traiter_video(afficher=True):
    capture = cv2.VideoCapture(str(VIDEO_PATH))
    if not capture.isOpened():
        raise FileNotFoundError(f"Impossible d'ouvrir la vidéo : {VIDEO_PATH}")

    fps = capture.get(cv2.CAP_PROP_FPS)
    delai = max(1, int(1000 / fps)) if fps > 0 else 33
    centre_precedent = None
    rayon_precedent = None
    numero_image = 0

    try:
        while True:
            succes, image = capture.read()
            if not succes:
                break

            centre, rayon, _ = detecter_bille(
                image, centre_precedent, rayon_precedent
            )
            if centre is not None:
                centre_precedent = centre
                rayon_precedent = rayon
                cv2.circle(image, centre, rayon, (0, 255, 0), 2)
                cv2.circle(image, centre, 3, (255, 0, 0), -1)
                cv2.putText(
                    image,
                    f"Bille ({centre[0]}, {centre[1]})",
                    (max(10, centre[0] - 80), max(25, centre[1] - rayon - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2,
                )
            else:
                cv2.putText(
                    image,
                    "Bille non detectee",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2,
                )

            numero_image += 1
            if afficher:
                cv2.imshow("TP3 - Suivi de la bille rouge", image)
                if cv2.waitKey(delai) & 0xFF == ord("q"):
                    break

        print(f"Images vidéo traitées : {numero_image}")
    finally:
        capture.release()
        if afficher:
            cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(
        description="TP3 : détection et suivi d'une bille rouge avec OpenCV."
    )
    parser.add_argument(
        "--image-only",
        action="store_true",
        help="Traiter uniquement l'image fixe boules.png.",
    )
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="Traiter les fichiers sans ouvrir de fenêtres OpenCV.",
    )
    args = parser.parse_args()

    afficher = not args.no_display
    traiter_image(afficher)
    if not args.image_only:
        traiter_video(afficher)


if __name__ == "__main__":
    main()
