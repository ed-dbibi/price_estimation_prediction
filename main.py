import pandas as pd
from google.cloud import firestore
from google.oauth2 import service_account
import os

# 1) Connexion à Firestore
KEY_PATH = "keys/firebase-adminsdk.json"   # ton fichier JSON

if not os.path.exists(KEY_PATH):
    raise FileNotFoundError(f"Clé introuvable: {KEY_PATH}. Vérifie le chemin.")

creds = service_account.Credentials.from_service_account_file(KEY_PATH)
db = firestore.Client(credentials=creds, project=creds.project_id)


# 2) Fonction pour IMPORTER le CSV -> Firestore
def import_properties_from_csv():
    csv_path = "data/properties.csv"

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV introuvable: {csv_path}. Vérifie le chemin.")

    df = pd.read_csv(csv_path)
    print(f"➡️ {len(df)} lignes trouvées dans le CSV")

    for _, row in df.iterrows():
        data = {
            "avg_area_income": float(row["Avg. Area Income"]),
            "avg_area_house_age": float(row["Avg. Area House Age"]),
            "avg_area_number_of_rooms": float(row["Avg. Area Number of Rooms"]),
            "avg_area_number_of_bedrooms": float(row["Avg. Area Number of Bedrooms"]),
            "area_population": float(row["Area Population"]),
            "price": float(row["Price"]),
            "address": row["Address"],
        }

        # ID automatique généré par Firestore
        db.collection("properties").add(data)

    print("✅ Import CSV → Firestore terminé !")


# 3) Fonction pour LIRE ce qu'il y a dans Firestore
def get_properties():
    docs = db.collection("properties").stream()
    data = [d.to_dict() for d in docs]
    return pd.DataFrame(data)


# 4) Point d'entrée
if __name__ == "__main__":
    # 1️⃣ D'abord : importer toutes les lignes du CSV dans Firestore
    import_properties_from_csv()

    # 2️⃣ Ensuite : lire ce qu'il y a dans Firestore pour vérifier
    df = get_properties()
    print("Données Firestore récupérées :")
    print(df if not df.empty else "(Aucun document)")
