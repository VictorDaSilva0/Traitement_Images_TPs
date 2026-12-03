# TP2 - Question 13 : prise en main de Numpy
# Import de la bibliothèque Numpy
import numpy


def creer_tableau_aleatoire(nb_lignes, nb_colonnes, valeur_max):
    """Crée un tableau nb_lignes x nb_colonnes rempli d'entiers aléatoires entre 0 et valeur_max."""
    # La borne haute de randint est exclue, d'où le + 1
    return numpy.random.randint(0, valeur_max + 1, size=(nb_lignes, nb_colonnes))


def main():
    tableau = creer_tableau_aleatoire(3, 4, 10)
    print("Tableau :")
    print(tableau)

    # axis=0 : on additionne en descendant le long des lignes -> une somme par colonne
    print("Somme par colonne :")
    print(numpy.sum(tableau, axis=0))

    # axis=1 : on additionne le long de chaque ligne -> une somme par ligne
    print("Somme par ligne :")
    print(numpy.sum(tableau, axis=1))

    # Slicing : ligne 1 (1:2 garde un tableau à 2 dimensions) et colonnes 1 et 2 (1:3)
    print("Extraction du centre du tableau :")
    print(tableau[1:2, 1:3])


if __name__ == "__main__":
    main()
