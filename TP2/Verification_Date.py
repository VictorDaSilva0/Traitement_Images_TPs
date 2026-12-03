# TP2 - Vérification du premier chiffre de la date de péremption :
# détection du premier caractère par projections, puis comparaison avec le 1 étalon
# Import des bibliothèques
import os
import cv2
import numpy
import matplotlib.pyplot as plt

# Dossier contenant les images fournies avec le TP
DOSSIER_IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Figures_Rapport")

# Images fournies avec le TP
FICHIER_ETALON = "Image_1.BMP"
FICHIERS_BRIQUES = ["LAIT_OK.bmp", "LAIT_KO.bmp"]

# Seuil de décision : au-delà de ce pourcentage de pixels différents, le caractère n'est pas un 1
SEUIL_DECISION = 20.0

# Un bord de la brique est placé là où la projection franchit la moitié de son maximum
RATIO_FRONT = 0.5

# Position et taille de la zone de date dans la brique (figure 8 du sujet), en pixels
X_DECALAGE = 57
Y_DECALAGE = 303
LARGEUR_DATE = 41
LONGUEUR_DATE = 95

# Une ligne (ou une colonne) appartient à un caractère si elle contient au moins ce nombre de pixels blancs
NB_PIXELS_BLANCS_MIN = 1

# Hauteur minimale d'un caractère, en lignes (élimine les petites taches)
HAUTEUR_MIN_CARACTERE = 4

# Facteurs d'agrandissement pour l'affichage des petites images
ZOOM_DATE = 4
ZOOM_CARACTERE = 8

# Couleurs (BGR pour OpenCV, hexadécimal pour matplotlib)
COULEUR_BRIQUE = (0, 170, 0)
COULEUR_DATE = (224, 125, 37)
COULEUR_CARACTERE = (71, 70, 236)
COULEUR_COURBE = "#257de0"
COULEUR_SEGMENT = "#ec4647"


def charger_image_gris(nom_fichier):
    """Lit une image du dossier des images en niveaux de gris."""
    chemin = os.path.join(DOSSIER_IMAGES, nom_fichier)
    image = cv2.imread(chemin, cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Impossible de lire l'image {chemin}")
    return image


def calculer_projections(image):
    """Somme des niveaux de gris de chaque ligne et de chaque colonne de l'image."""
    # axis=1 : somme le long de chaque ligne -> une valeur par ligne (de haut en bas)
    projection_lignes = numpy.sum(image, axis=1)
    # axis=0 : somme le long de chaque colonne -> une valeur par colonne (de gauche à droite)
    projection_colonnes = numpy.sum(image, axis=0)
    return projection_lignes, projection_colonnes


def detecter_fronts(projection):
    """Renvoie les indices du front montant et du front descendant d'une projection."""
    seuil = RATIO_FRONT * numpy.max(projection)
    # Indices de toutes les lignes (ou colonnes) qui traversent la brique
    indices_brique = numpy.where(projection > seuil)[0]
    # Le premier indice est le front montant, le dernier le front descendant
    return indices_brique[0], indices_brique[-1]


def localiser_brique(image):
    """Renvoie les quatre bords de la brique (haut, bas, gauche, droite), bornes incluses."""
    projection_lignes, projection_colonnes = calculer_projections(image)
    haut, bas = detecter_fronts(projection_lignes)
    gauche, droite = detecter_fronts(projection_colonnes)
    return haut, bas, gauche, droite


def decouper_brique(image, bords):
    """Extrait la brique de l'image par slicing."""
    haut, bas, gauche, droite = bords
    # Dans un slicing la borne de fin est exclue, d'où le + 1
    return image[haut:bas + 1, gauche:droite + 1]


def extraire_date(brique):
    """Découpe la zone de date, toujours au même endroit dans la brique."""
    return brique[Y_DECALAGE:Y_DECALAGE + LONGUEUR_DATE, X_DECALAGE:X_DECALAGE + LARGEUR_DATE]


def binariser_date(zone_date):
    """Binarisation inverse d'Otsu : caractères sombres -> blancs, fond clair -> noir."""
    seuil, date_binaire = cv2.threshold(zone_date, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    return seuil, date_binaire


def compter_pixels_blancs(image_binaire):
    """Projections d'une image binaire, exprimées en nombre de pixels blancs par ligne et par colonne."""
    projection_lignes, projection_colonnes = calculer_projections(image_binaire)
    # Un pixel blanc vaut 255 : on divise pour compter les pixels
    return projection_lignes // 255, projection_colonnes // 255


def trouver_segments(projection):
    """Découpe une projection en segments (debut, fin) d'indices consécutifs non vides."""
    segments = []
    debut = None
    for indice, nb_pixels_blancs in enumerate(projection):
        if nb_pixels_blancs >= NB_PIXELS_BLANCS_MIN and debut is None:
            # Front montant : début d'un segment
            debut = indice
        elif nb_pixels_blancs < NB_PIXELS_BLANCS_MIN and debut is not None:
            # Front descendant : fin du segment à l'indice précédent
            segments.append((debut, indice - 1))
            debut = None
    # Segment qui touche le bord de l'image
    if debut is not None:
        segments.append((debut, len(projection) - 1))
    return segments


def segmenter_caracteres(date_binaire):
    """Renvoie la liste (haut, bas) des caractères de la date, de haut en bas.

    La date est imprimée verticalement : les caractères sont empilés et séparés par
    des lignes entièrement noires. Chaque segment de la projection en lignes est un caractère.
    """
    projection_lignes, _ = compter_pixels_blancs(date_binaire)
    return [(haut, bas) for haut, bas in trouver_segments(projection_lignes)
            if bas - haut + 1 >= HAUTEUR_MIN_CARACTERE]


def delimiter_caractere(date_binaire, haut, bas):
    """Rectangle (x, y, largeur, hauteur) du caractère situé entre les lignes haut et bas.
    La projection en colonnes de cette seule bande de lignes donne sa largeur."""
    _, projection_colonnes = compter_pixels_blancs(date_binaire[haut:bas + 1, :])
    colonnes_caractere = numpy.where(projection_colonnes >= NB_PIXELS_BLANCS_MIN)[0]
    gauche, droite = colonnes_caractere[0], colonnes_caractere[-1]
    return gauche, haut, droite - gauche + 1, bas - haut + 1


def localiser_premier_caractere(date_binaire):
    """Rectangle (x, y, largeur, hauteur) du premier caractère de la date, ou None.
    La date se lit de bas en haut : le premier caractère est le segment le plus bas."""
    caracteres = segmenter_caracteres(date_binaire)
    if len(caracteres) == 0:
        return None
    haut, bas = caracteres[-1]
    return delimiter_caractere(date_binaire, haut, bas)


def charger_etalon():
    """Charge le 1 étalon et le met en blanc sur fond noir, comme le caractère extrait."""
    etalon = charger_image_gris(FICHIER_ETALON)
    # Le fichier fourni contient un 1 noir sur fond blanc : on l'inverse
    return cv2.bitwise_not(etalon)


def positions_possibles(image, hauteur_cadre, largeur_cadre):
    """Toutes les positions (dy, dx) où l'image tient entièrement dans le cadre."""
    hauteur, largeur = image.shape
    for dy in range(hauteur_cadre - hauteur + 1):
        for dx in range(largeur_cadre - largeur + 1):
            yield dy, dx


def placer_dans_cadre(image, hauteur_cadre, largeur_cadre, position):
    """Copie l'image, sans la déformer, dans un cadre noir à la position (dy, dx)."""
    cadre = numpy.zeros((hauteur_cadre, largeur_cadre), dtype=numpy.uint8)
    dy, dx = position
    hauteur, largeur = image.shape
    cadre[dy:dy + hauteur, dx:dx + largeur] = image
    return cadre


def comparer_caracteres(caractere, etalon):
    """Compare pixel à pixel le caractère extrait et l'étalon, sans redimensionnement.

    Les deux images n'ont pas forcément la même taille. Pour ne pas déformer les
    caractères, on les pose sur un cadre noir commun, assez grand pour contenir
    chacune d'elles, on essaie toutes les positions relatives possibles et on garde
    celle qui donne le moins de pixels différents.
    Renvoie (nombre de pixels différents, nombre de pixels comparés, superposition retenue).
    """
    hauteur_cadre = max(caractere.shape[0], etalon.shape[0])
    largeur_cadre = max(caractere.shape[1], etalon.shape[1])

    min_differences = None
    meilleure_superposition = None
    for position_caractere in positions_possibles(caractere, hauteur_cadre, largeur_cadre):
        cadre_caractere = placer_dans_cadre(caractere, hauteur_cadre, largeur_cadre, position_caractere)
        for position_etalon in positions_possibles(etalon, hauteur_cadre, largeur_cadre):
            cadre_etalon = placer_dans_cadre(etalon, hauteur_cadre, largeur_cadre, position_etalon)
            nb_differences = numpy.count_nonzero(cadre_caractere != cadre_etalon)
            if min_differences is None or nb_differences < min_differences:
                min_differences = nb_differences
                meilleure_superposition = (cadre_caractere, cadre_etalon)

    nb_pixels_compares = hauteur_cadre * largeur_cadre
    return min_differences, nb_pixels_compares, meilleure_superposition


def colorer_superposition(cadre_caractere, cadre_etalon):
    """Image couleur de la superposition : blanc = pixels communs,
    rouge = seulement dans le caractère, bleu = seulement dans l'étalon."""
    hauteur, largeur = cadre_caractere.shape
    image_couleur = numpy.zeros((hauteur, largeur, 3), dtype=numpy.uint8)
    dans_caractere = cadre_caractere > 0
    dans_etalon = cadre_etalon > 0
    image_couleur[dans_caractere & dans_etalon] = (255, 255, 255)
    image_couleur[dans_caractere & ~dans_etalon] = (0, 0, 255)
    image_couleur[~dans_caractere & dans_etalon] = (255, 0, 0)
    return image_couleur


def agrandir(image, facteur):
    """Agrandit une petite image sans lisser les pixels, pour l'affichage."""
    return cv2.resize(image, None, fx=facteur, fy=facteur, interpolation=cv2.INTER_NEAREST)


def dessiner_detection(image, bords, rectangle_caractere):
    """Dessine sur l'image en couleur la brique, la zone de date et le premier caractère."""
    haut, bas, gauche, droite = bords
    x, y, w, h = rectangle_caractere
    # Coordonnées de la zone de date et du caractère dans l'image complète
    x_date = gauche + X_DECALAGE
    y_date = haut + Y_DECALAGE
    image_couleur = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    cv2.rectangle(image_couleur, (gauche, haut), (droite, bas), COULEUR_BRIQUE, 2)
    cv2.rectangle(image_couleur, (x_date, y_date),
                  (x_date + LARGEUR_DATE - 1, y_date + LONGUEUR_DATE - 1), COULEUR_DATE, 1)
    cv2.rectangle(image_couleur, (x_date + x - 2, y_date + y - 2),
                  (x_date + x + w + 1, y_date + y + h + 1), COULEUR_CARACTERE, 2)
    return image_couleur


def preparer_figure_projection(date_binaire, rectangle_caractere, titre):
    """Prépare la figure : date binarisée, sa projection en lignes et le premier caractère."""
    projection_lignes, _ = compter_pixels_blancs(date_binaire)
    x, y, w, h = rectangle_caractere

    figure, axes = plt.subplots(1, 3, figsize=(9, 5), gridspec_kw={"width_ratios": [1, 1.6, 1.2]})
    figure.suptitle(titre)

    # Date binarisée avec le rectangle du premier caractère
    axes[0].imshow(date_binaire, cmap="gray", vmin=0, vmax=255)
    axes[0].add_patch(plt.Rectangle((x - 0.5, y - 0.5), w, h, fill=False, edgecolor=COULEUR_SEGMENT, linewidth=2))
    axes[0].set_title("Date binarisée")

    # Projection en lignes : les caractères sont séparés par des lignes vides
    axes[1].plot(projection_lignes, numpy.arange(len(projection_lignes)), color=COULEUR_COURBE, linewidth=2)
    axes[1].axhspan(y - 0.5, y + h - 0.5, color=COULEUR_SEGMENT, alpha=0.2)
    axes[1].set_ylim(len(projection_lignes) - 0.5, -0.5)
    axes[1].set_xlabel("pixels blancs par ligne")
    axes[1].set_title("Projection en lignes")
    axes[1].grid(alpha=0.3)

    # Premier caractère découpé
    axes[2].imshow(date_binaire[y:y + h, x:x + w], cmap="gray", vmin=0, vmax=255)
    axes[2].set_title(f"Premier caractère ({w} x {h} px)")

    figure.tight_layout()


def detecter_premier_caractere(nom_fichier):
    """Traite une image de brique de lait : affiche et renvoie le premier caractère de la date."""
    print("===", nom_fichier, "===")
    image = charger_image_gris(nom_fichier)

    # 1. Localisation et découpage de la brique par projections
    bords = localiser_brique(image)
    haut, bas, gauche, droite = bords
    brique = decouper_brique(image, bords)
    print("Brique : lignes", haut, "à", bas, "- colonnes", gauche, "à", droite,
          f"({brique.shape[0]} x {brique.shape[1]} px)")

    # 2. Extraction et binarisation de la date
    zone_date = extraire_date(brique)
    seuil_otsu, date_binaire = binariser_date(zone_date)
    print("Seuil de binarisation de la date (Otsu) :", seuil_otsu)

    # 3. Détection du premier caractère par projections de la date binarisée
    caracteres = segmenter_caracteres(date_binaire)
    print("Caractères trouvés par la projection en lignes :", len(caracteres))
    for numero, (haut_caractere, bas_caractere) in enumerate(caracteres, start=1):
        print(f"  segment {numero} : lignes {haut_caractere} à {bas_caractere}")

    rectangle = localiser_premier_caractere(date_binaire)
    if rectangle is None:
        print("Aucun caractère trouvé dans la zone de date")
        return None
    x, y, w, h = rectangle
    print(f"Premier caractère : x = {x}, y = {y}, {w} x {h} px dans la zone de date")
    print(f"Position dans l'image : x = {gauche + X_DECALAGE + x}, y = {haut + Y_DECALAGE + y}")
    premier_caractere = date_binaire[y:y + h, x:x + w]

    # Affichage des résultats
    cv2.imshow(nom_fichier + " - detection", dessiner_detection(image, bords, rectangle))
    cv2.imshow(nom_fichier + " - date binarisee", agrandir(date_binaire, ZOOM_DATE))
    cv2.imshow(nom_fichier + " - premier caractere", agrandir(premier_caractere, ZOOM_CARACTERE))
    preparer_figure_projection(date_binaire, rectangle, nom_fichier)
    return premier_caractere


def verifier_premier_chiffre(nom_fichier, etalon):
    """Détecte le premier caractère de la date, le compare au 1 étalon et décide.
    Renvoie (pourcentage de pixels différents, True si le premier chiffre est un 1)."""
    premier_caractere = detecter_premier_caractere(nom_fichier)
    if premier_caractere is None:
        print("Décision : date NON conforme (pas de caractère)")
        print()
        return None, False

    nb_differences, nb_pixels_compares, superposition = comparer_caracteres(premier_caractere, etalon)
    pourcentage = 100 * nb_differences / nb_pixels_compares
    print(f"{nb_differences} pixels de différence entre le premier caractère et le 1 étalon, "
          f"soit {pourcentage:.1f} % (sur {nb_pixels_compares} pixels comparés)")

    est_un_1 = pourcentage <= SEUIL_DECISION
    if est_un_1:
        print(f"Décision : le premier chiffre est un 1 ({pourcentage:.1f} % <= {SEUIL_DECISION} %) -> date conforme")
    else:
        print(f"Décision : le premier chiffre n'est PAS un 1 ({pourcentage:.1f} % > {SEUIL_DECISION} %) -> date NON conforme")

    cadre_caractere, cadre_etalon = superposition
    cv2.imshow(nom_fichier + " - superposition avec le 1 etalon",
               agrandir(colorer_superposition(cadre_caractere, cadre_etalon), ZOOM_CARACTERE))
    print()
    return pourcentage, est_un_1


def main():
    etalon = charger_etalon()
    print("1 étalon :", etalon.shape[1], "x", etalon.shape[0], "px")
    print()
    cv2.imshow("1 etalon", agrandir(etalon, ZOOM_CARACTERE))

    resultats = []
    for nom_fichier in FICHIERS_BRIQUES:
        pourcentage, est_un_1 = verifier_premier_chiffre(nom_fichier, etalon)
        resultats.append((nom_fichier, pourcentage, est_un_1))

    print("=== Bilan ===")
    for nom_fichier, pourcentage, est_un_1 in resultats:
        if est_un_1:
            print(f"{nom_fichier} : {pourcentage:.1f} % -> le premier chiffre est un 1 : date conforme")
        elif pourcentage is None:
            print(f"{nom_fichier} : aucun caractère trouvé -> date NON conforme")
        else:
            print(f"{nom_fichier} : {pourcentage:.1f} % -> le premier chiffre n'est pas un 1 : date NON conforme")

    # Fenêtres OpenCV, puis graphiques des projections (fermer les fenêtres pour terminer)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    plt.show()


if __name__ == "__main__":
    main()
