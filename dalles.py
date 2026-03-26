import argparse
import pandas as pd
import shutil as sh
import os
from typing import Tuple

def options() -> Tuple[str, str, str]: #fonction de lecture des options passées en ligne de commande
    parser = argparse.ArgumentParser(description = 'Lecture des options')

    parser.add_argument("--source", type = str, help = "Répertoire source des rasters")
    parser.add_argument("--destination", type = str, help = "Répertoire destination des rasters")
    parser.add_argument("--csv", type = str, help = "Fichier CSV des raster")

    args = parser.parse_args()

    return (args.source, args.destination, args.csv)

def copie_dalles(op: Tuple[str, str, str]) -> None: #fonction de copie des dalles à partir du répertoire source vers le répertoire destination
    print("Répertoire source = " + op[0])
    print("Répertoire destination = " + op[1])
    print("Fichier CSV des rasters = " + op[2])

    source = op[0]
    destination = op[1]

    if not os.path.exists(destination): #si le répertoire destination n'existe pas, on le crée
        os.makedirs(destination)

    # Lectures dans le fichier csv des noms de dalles à récupérer
    data = pd.read_csv(op[2])
    data.columns = data.columns.str.strip()   # enlève les espaces
    nom_dalles = data["NOM_DALLE"]
    dalles = nom_dalles.tolist()

    for d in dalles: #pour chaque nom de dalle, on construit les chemins source et destination, puis on copie le fichier raster
        nom_source = source + '/' + d + '.asc'
        nom_destination = destination + '/' + d + '.asc'
        print('Transfert de ' + nom_source)
        print('Vers ' + nom_destination)
        sh.copy(nom_source, nom_destination)

if __name__ == '__main__':
    o = options()
    copie_dalles(o)