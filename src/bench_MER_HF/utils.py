import pandas as pd
import os
from datetime import datetime

def save_csv(data, feature_type, output_dir="features"):
    """
    Sauvegarde des données dans un fichier CSV en utilisant Pandas avec un format de nom standardisé.

    :param data: Liste de dictionnaires ou DataFrame représentant les données.
    :param feature_type: Type de feature (latex, mathml, image, etc.).
    :param output_dir: Répertoire de sauvegarde des fichiers CSV.
    """
    # Assure-toi que le répertoire existe
    os.makedirs(output_dir, exist_ok=True)
    
    # Nomme le fichier de manière standardisée
    date = datetime.now().strftime("%M%H%d%m%Y")
    filename = f"features_{feature_type}_{date}.csv"
    filepath = os.path.join(output_dir, filename)
    
    # Convertit les données en DataFrame si elles ne le sont pas déjà
    if not isinstance(data, pd.DataFrame):
        data = pd.DataFrame(data)
    
    # Sauvegarde au format CSV
    data.to_csv(filepath, index=False, encoding="utf-8")
    print(f"CSV sauvegardé : {filepath}")