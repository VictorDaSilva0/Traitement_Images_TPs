import cv2

img = cv2.imread('GE141002.bmp', cv2.IMREAD_GRAYSCALE)

cv2.imshow("Beton", img)
cv2.waitKey(0)
cv2.destroyAllWindows()

seuil, imgBinaire = cv2.threshold(img, 0, 255, cv2.THRESH_OTSU + cv2.THRESH_BINARY_INV)
print(f'Seuil de binarisation: {seuil}')
cv2.imshow("Image binarisee", imgBinaire)
cv2.waitKey(0)
cv2.destroyAllWindows()

kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (6, 6))
imgOuverture = cv2.morphologyEx(imgBinaire, cv2.MORPH_OPEN, kernel)
cv2.imshow("Ouverture", imgOuverture)
cv2.waitKey(0)
cv2.destroyAllWindows()

imgFermeture = cv2.morphologyEx(imgOuverture, cv2.MORPH_CLOSE, kernel)
cv2.imshow("Fermeture", imgFermeture)
cv2.waitKey(0)
cv2.destroyAllWindows()

contours, _ = cv2.findContours(imgFermeture, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
nbreGranulats = len(contours)
print(f'Nb de granulats: {nbreGranulats}')

cv2.drawContours(img, contours, -1, 255, 2)
cv2.imshow("Contours", img)
cv2.waitKey(0)
cv2.destroyAllWindows()

imgContours = cv2.imread('GE141002.bmp')
cv2.drawContours(imgContours, contours, -1, (0, 255, 0), 2)
cv2.imshow("Contours couleur", imgContours)

compteur = 1
aireTotale = 0
for contour in contours:
    aire = cv2.contourArea(contour)
    aireTotale = aireTotale + aire
    print(f'Granulat {compteur}: {aire} px')
    x, y, w, h = cv2.boundingRect(contour)
    cv2.putText(imgContours, str(compteur), (x + w // 2, y + h // 2), \
        cv2.FONT_HERSHEY_COMPLEX, 1, (0, 128, 255))
    compteur = compteur + 1

aireMoyenne = aireTotale / nbreGranulats
print(f'Aire moyenne des granulats: {aireMoyenne} px')
cv2.waitKey(0)
cv2.destroyAllWindows()