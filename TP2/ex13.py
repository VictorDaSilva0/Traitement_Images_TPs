import numpy

tab = numpy.random.randint(0, 100, (3,4))

print(tab)

sommes_colonnes = numpy.sum(tab, axis=0)
print("Somme de chaque colonne :", sommes_colonnes)

sommes_lignes = numpy.sum(tab, axis=1)
print("Somme de chaque lignes :", sommes_lignes)

print("Centre : ", tab[1:2, 1:3])