import pandas as pd
from google.cloud import firestore
from google.oauth2 import service_account
import os

KEY_PATH = "keys/firebase-adminsdk.json"   # <-- ton vrai fichier

# Petit check pour être sûr que le fichier existe
if not os.path.exists(KEY_PATH):
    raise FileNotFoundError(f"Clé introuvable: {KEY_PATH}. Vérifie le chemin.")

# On crée explicitement les credentials et le client Firestore
creds = service_account.Credentials.from_service_account_file(KEY_PATH)
db = firestore.Client(credentials=creds, project=creds.project_id)

def get_properties():
    docs = db.collection("properties").stream()
    data = [d.to_dict() for d in docs]
    return pd.DataFrame(data)

if __name__ == "__main__":
    df = get_properties()
    print("Données Firestore récupérées :")
    print(df if not df.empty else "(Aucun document)")
