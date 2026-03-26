## Installation
Installez les dépendances avec :
```
pip install -r requirements.txt
```
Les programmes utilisent les bibliothèques suivantes : argparse, pandas, shutil, os, geopandas, PyQt5, typing, itertools, time.

## Workflows et Scripts

### Workflow FME
- **Bassins de vie** avec paramétrage de la région : `bassins_de_vie.fmw`

### Scripts Python

#### Dalles MNT
Commande : `python dalles.py --source "dossier source avec les dalles dedans" --destination "dossier de sortie" --csv "nom du fichier.csv"`

#### Géotraitement QGIS
- Bassin de vie : `geotraitement_bv.py`
- Graphe complet : `geotraitement_build_graph.py`

#### Bassins de Vie
Commande : `python make_bv.py --communes "fichier shp contenant les communes" --regions "numéro de région" --bv BV2022.csv --output "dossier de sortie"`

#### Interface Graphique (GUI)
- Bassins de vie avec GUI (utilisant geopandas) : `make_bv_qt.py`  
  *Dépendances : `make_bv.py` et `region_2022.py`*

## Plugins QGIS

### Bassins de Vie
- `bassin_de_vie_plugin.zip`

### Graphe Complet
- `graph_complet.zip`

### Résolution TSP
- Avec 3 approches : `shortest_path.zip`  
  Fonctionne avec une couche en entrée provenant du plugin `graph_complet.zip`

### Comparaisons de Performances
- Courbes de comparaison entre les 2 approches : intégré dans `shortest_path.zip`

### Jeux de Tests
- Jeux de tests pour les 2 approches et générateur de tests (tirage aléatoire de villes dans la couche « world_cities ») : intégré dans `graph_complet.zip`