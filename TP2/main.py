from pathlib import Path

import cv2
import numpy


DOSSIER = Path(__file__).parent
IMAGE_PATH = DOSSIER / "LAIT_OK.bmp"
TEMPLATE_PATH = DOSSIER / "1.bmp"


def binariser_caractere(image):
    """Renvoie une image binaire avec le caractère blanc sur un fond noir."""
    _, image_binaire = cv2.threshold(
        image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # Si le fond est clair, on inverse pour garder le caractère en blanc.
    bord = numpy.concatenate(
        (image_binaire[0, :], image_binaire[-1, :],
         image_binaire[:, 0], image_binaire[:, -1])
    )
    if numpy.median(bord) > 127:
        image_binaire = cv2.bitwise_not(image_binaire)

    return image_binaire


def extraire_premier_caractere(image):
    """Extrait le premier chiffre de la date, après détection de la brique."""
    # La brique claire se détache du fond sombre avec un seuillage d'Otsu.
    _, brique_binaire = cv2.threshold(
        image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    contours, _ = cv2.findContours(
        brique_binaire, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    if not contours:
        raise ValueError("Impossible de détecter la brique dans l'image.")

    contour_brique = max(contours, key=cv2.contourArea)
    x_brique, y_brique, _, _ = cv2.boundingRect(contour_brique)

    # Coordonnées de la zone de date données dans l'énoncé, relatives à la brique.
    x_date = x_brique + 57
    y_date = y_brique + 303
    date = image[y_date:y_date + 95, x_date:x_date + 41]
    if date.shape != (95, 41):
        raise ValueError("La zone de date est hors des limites de l'image.")

    date_binaire = binariser_caractere(date)
    contours_date, _ = cv2.findContours(
        date_binaire, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    # On ignore les petits artefacts, puis on prend le caractère le plus haut :
    # les caractères de la date sont disposés verticalement sur la brique.
    caracteres = []
    for contour in contours_date:
        if cv2.contourArea(contour) >= 20:
            x, y, largeur, hauteur = cv2.boundingRect(contour)
            caracteres.append((y, x, largeur, hauteur))

    if not caracteres:
        raise ValueError("Aucun caractère détecté dans la zone de date.")

    y, x, largeur, hauteur = min(caracteres)
    return date_binaire[y:y + hauteur, x:x + largeur]


def normaliser_caractere(caractere, taille=64):
    """Redimensionne sans déformer et centre le caractère sur un canevas carré."""
    hauteur, largeur = caractere.shape
    facteur = min(taille / largeur, taille / hauteur)
    nouvelle_largeur = max(1, round(largeur * facteur))
    nouvelle_hauteur = max(1, round(hauteur * facteur))
    caractere_redimensionne = cv2.resize(
        caractere,
        (nouvelle_largeur, nouvelle_hauteur),
        interpolation=cv2.INTER_NEAREST,
    )

    canevas = numpy.zeros((taille, taille), dtype=numpy.uint8)
    x = (taille - nouvelle_largeur) // 2
    y = (taille - nouvelle_hauteur) // 2
    canevas[y:y + nouvelle_hauteur, x:x + nouvelle_largeur] = caractere_redimensionne
    return canevas


def main():
    # Parties 5 et 6 : extraction et comparaison du premier chiffre de la date.
    image = cv2.imread(str(IMAGE_PATH), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Image introuvable : {IMAGE_PATH}")

    premier_caractere = extraire_premier_caractere(image)
    print("\nPartie 5 — premier caractère extrait de la date.")

    if not TEMPLATE_PATH.exists():
        print(
            "Partie 6 non exécutée : le fichier étalon "
            f"{TEMPLATE_PATH.name} est absent du dossier TP2."
        )
        return

    etalon = cv2.imread(str(TEMPLATE_PATH), cv2.IMREAD_GRAYSCALE)
    if etalon is None:
        raise ValueError(f"Impossible de lire l'image étalon : {TEMPLATE_PATH}")

    etalon_binaire = binariser_caractere(etalon)
    caractere_compare = normaliser_caractere(premier_caractere)
    etalon_compare = normaliser_caractere(etalon_binaire)

    differences = cv2.countNonZero(
        cv2.absdiff(caractere_compare, etalon_compare)
    )
    nombre_pixels = caractere_compare.size
    pourcentage = differences / nombre_pixels * 100
    print(
        f"Partie 6 — {differences} pixels de différence sur {nombre_pixels}, "
        f"soit {pourcentage:.1f} %."
    )


if __name__ == "__main__":
    main()
