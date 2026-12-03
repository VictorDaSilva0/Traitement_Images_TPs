# TP2 - Suite : limites de la comparaison pixel à pixel (question 19)
# et décision sur la date complète (question 20)
# Ce programme réutilise les sous-programmes de Verification_Date.py et n'affiche que des résultats texte
# Import des bibliothèques
import cv2
import numpy
import Verification_Date as verification

# Date attendue, dans l'ordre de lecture, et briques étudiées
DATE_ATTENDUE = "17SEP"
FICHIER_REFERENCE = "LAIT_OK.bmp"
FICHIER_A_VERIFIER = "LAIT_KO.bmp"
DATE_LUE_A_VERIFIER = "25SEP"

# Défauts simulés sur le 1 de LAIT_OK (question 19)
ANGLES_ROTATION = [5, 10, 15]
FACTEURS_ECHELLE = [0.8, 1.25]
TAILLE_EPAISSISSEMENT = 2
SEUILS_FIXES = [150, 240]

# Marge noire ajoutée autour du caractère avant de le tourner, pour ne pas le couper
MARGE_ROTATION = 10


def extraire_date_binaire(nom_fichier):
    """Zone de date en niveaux de gris et binarisée (Otsu inverse) d'une image de brique."""
    image = verification.charger_image_gris(nom_fichier)
    brique = verification.decouper_brique(image, verification.localiser_brique(image))
    zone_date = verification.extraire_date(brique)
    _, date_binaire = verification.binariser_date(zone_date)
    return zone_date, date_binaire


def extraire_caracteres(date_binaire):
    """Liste des caractères de la date dans l'ordre de lecture, c'est-à-dire de bas en haut."""
    caracteres = []
    for haut, bas in reversed(verification.segmenter_caracteres(date_binaire)):
        x, y, w, h = verification.delimiter_caractere(date_binaire, haut, bas)
        caracteres.append(date_binaire[y:y + h, x:x + w])
    return caracteres


def pourcentage_difference(caractere, etalon):
    """Pourcentage de pixels différents entre un caractère et un étalon (même méthode que la vérification)."""
    nb_differences, nb_pixels_compares, _ = verification.comparer_caracteres(caractere, etalon)
    return 100 * nb_differences / nb_pixels_compares


def recadrer(image_binaire):
    """Réduit une image binaire au rectangle englobant de ses pixels blancs."""
    lignes, colonnes = numpy.where(image_binaire > 0)
    return image_binaire[lignes.min():lignes.max() + 1, colonnes.min():colonnes.max() + 1]


def tourner(caractere, angle):
    """Tourne le caractère de l'angle donné (en degrés), comme une brique légèrement inclinée."""
    image = cv2.copyMakeBorder(caractere, MARGE_ROTATION, MARGE_ROTATION, MARGE_ROTATION, MARGE_ROTATION,
                               cv2.BORDER_CONSTANT, value=0)
    hauteur, largeur = image.shape
    rotation = cv2.getRotationMatrix2D((largeur / 2, hauteur / 2), angle, 1.0)
    return recadrer(cv2.warpAffine(image, rotation, (largeur, hauteur), flags=cv2.INTER_NEAREST))


def afficher_resultat(description, pourcentage):
    """Affiche le pourcentage de différence et la décision prise avec le seuil de Verification_Date."""
    decision = "accepté comme 1" if pourcentage <= verification.SEUIL_DECISION else "REFUSÉ"
    print(f"  {description:<50} {pourcentage:5.1f} %  -> {decision}")


def etudier_defauts(etalon):
    """Question 19 : on dégrade le vrai 1 de LAIT_OK et on observe la décision."""
    print(f"=== Question 19 : le 1 de {FICHIER_REFERENCE} dégradé, comparé au 1 étalon "
          f"(seuil {verification.SEUIL_DECISION} %) ===")
    zone_date, date_binaire = extraire_date_binaire(FICHIER_REFERENCE)
    un_reel = extraire_caracteres(date_binaire)[0]
    afficher_resultat("1 réel, sans défaut", pourcentage_difference(un_reel, etalon))

    for angle in ANGLES_ROTATION:
        afficher_resultat(f"brique inclinée de {angle}°", pourcentage_difference(tourner(un_reel, angle), etalon))

    for facteur in FACTEURS_ECHELLE:
        caractere = cv2.resize(un_reel, None, fx=facteur, fy=facteur, interpolation=cv2.INTER_NEAREST)
        afficher_resultat(f"caméra plus proche ou plus loin (x {facteur})", pourcentage_difference(caractere, etalon))

    element = numpy.ones((TAILLE_EPAISSISSEMENT, TAILLE_EPAISSISSEMENT), numpy.uint8)
    afficher_resultat("encre plus épaisse (dilatation 2 x 2)",
                      pourcentage_difference(recadrer(cv2.dilate(un_reel, element)), etalon))

    # Seuil de binarisation fixe au lieu d'Otsu : équivaut à un éclairage plus fort ou plus faible
    for seuil in SEUILS_FIXES:
        _, date_seuillee = cv2.threshold(zone_date, seuil, 255, cv2.THRESH_BINARY_INV)
        x, y, w, h = verification.localiser_premier_caractere(date_seuillee)
        nb_caracteres = len(verification.segmenter_caracteres(date_seuillee))
        afficher_resultat(f"binarisation au seuil {seuil} ({nb_caracteres} caractères trouvés)",
                          pourcentage_difference(date_seuillee[y:y + h, x:x + w], etalon))
    print()


def etudier_date_complete():
    """Question 20 : chaque caractère de LAIT_KO est comparé au caractère attendu à la même place.
    Faute d'étalons pour tous les caractères, on prend comme étalons ceux de LAIT_OK (17SEP)."""
    print(f"=== Question 20 : date de {FICHIER_A_VERIFIER} ({DATE_LUE_A_VERIFIER}) comparée "
          f"aux caractères de {FICHIER_REFERENCE} ({DATE_ATTENDUE}) ===")
    _, date_reference = extraire_date_binaire(FICHIER_REFERENCE)
    _, date_a_verifier = extraire_date_binaire(FICHIER_A_VERIFIER)
    etalons = extraire_caracteres(date_reference)
    caracteres = extraire_caracteres(date_a_verifier)

    pourcentages = []
    for lu, attendu, caractere, etalon in zip(DATE_LUE_A_VERIFIER, DATE_ATTENDUE, caracteres, etalons):
        pourcentage = pourcentage_difference(caractere, etalon)
        pourcentages.append(pourcentage)
        print(f"  {lu} comparé à l'étalon {attendu} : {pourcentage:5.1f} %")

    moyenne = numpy.mean(pourcentages)
    maximum = numpy.max(pourcentages)
    seuil = verification.SEUIL_DECISION
    # La date lue n'est pas la date attendue : la bonne décision est "NON conforme"
    for nom_critere, valeur in (("Moyenne des différences", moyenne), ("Plus grande différence", maximum)):
        if valeur <= seuil:
            print(f"  {nom_critere:<24}: {valeur:5.1f} % <= {seuil} % -> date conforme : décision FAUSSE")
        else:
            print(f"  {nom_critere:<24}: {valeur:5.1f} % > {seuil} % -> date NON conforme : décision juste")

    # Date fictive 27SEP : un seul caractère faux, le 7 étant celui de LAIT_OK
    pourcentages_27 = [pourcentages[0], 0.0] + pourcentages[2:]
    print(f"  Date fictive 27SEP (seul le premier caractère est faux) : moyenne "
          f"{numpy.mean(pourcentages_27):.1f} %, plus grande différence {numpy.max(pourcentages_27):.1f} %")
    print()


def main():
    etalon = verification.charger_etalon()
    etudier_defauts(etalon)
    etudier_date_complete()


if __name__ == "__main__":
    main()
