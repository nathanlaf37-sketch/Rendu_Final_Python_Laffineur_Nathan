import geopandas as gpd
import argparse
import os
import typing

def get_options() -> typing.Tuple[str, str, str, str]:
    """
    Fonction de lecture des options passées en ligne de commande.
    
    Returns:
        Tuple[str, str, str, str]: Chemins vers communes, numéro de région, fichier BV, dossier de sortie.
    """
    parser=argparse.ArgumentParser(description="Lecture des options")
    parser.add_argument("--communes", type=str, help="Chemin vers le fichier des communes (shp)")
    parser.add_argument("--regions", type=str, help="Numéro de région")
    parser.add_argument("--bv", type=str, help="Fichier de bassins de vie")
    parser.add_argument("--output", type=str, help="Dossier de sortie")
    args=parser.parse_args()
    return args.communes, args.regions, args.bv, args.output
def make_bv(communes_path, region_num, bv_path ) -> gpd.GeoDataFrame:
    """
    Fonction de création du fichier de bassins de vie à partir des fichiers de communes et de bassins de vie.
    
    Args:
        communes_path (str): Chemin vers le fichier shapefile des communes.
        region_num (str): Numéro de la région.
        bv_path (str): Chemin vers le fichier des bassins de vie.
    
    Returns:
        gpd.GeoDataFrame: GeoDataFrame des bassins de vie dissous par région.
    """
    communes = gpd.read_file(communes_path)
    bv = gpd.read_file(bv_path)
    communes['insee_reg'] = communes['insee_reg'].astype(str)
    bv['REG'] = bv['REG'].astype(str)
    communes_region = communes[communes['insee_reg'] == region_num]
    bv_region = bv[bv['REG'] == region_num]
    communes_bv = communes_region.merge(bv_region, left_on='insee_com', right_on='CODGEO')
    communes_bv=communes_bv.dissolve("BV2022")
    return communes_bv
 
if __name__ == "__main__":
    o=get_options()
    bv: gpd.GeoDataFrame=make_bv(communes_path=o[0],region_num=o[1],bv_path=o[2])
    if not os.path.exists(o[3]):
        os.makedirs(o[3])
    bv.to_file(os.path.join(o[3], "bv_"+ o[1]+".shp"))
