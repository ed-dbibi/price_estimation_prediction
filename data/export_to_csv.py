import os
import pandas as pd
from google.cloud import firestore

# 1) Auth Firebase (gardez le même chemin que dans votre main.py)
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "keys/firebase-adminsdk.json"

# 2) Client Firestore
db = firestore.Client()

def fetch_properties():
    docs = db.collection("properties").stream()
    rows = []
    for d in docs:
        r = d.to_dict()
        r["_id"] = d.id  # utile pour tracer l’origine du doc
        rows.append(r)
    return pd.DataFrame(rows)

def clean_and_cast(df: pd.DataFrame) -> pd.DataFrame:
    # 3) Normaliser les colonnes attendues (ajoute si manquantes)
    expected_cols = ["_id", "address", "city", "bedrooms", "bathrooms", "year_built", "price"]
    for c in expected_cols:
        if c not in df.columns:
            df[c] = None

    # 4) Types : convertir en numériques quand nécessaire
    for c in ["bedrooms", "bathrooms", "year_built", "price"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # 5) Nettoyage simple (ex: enlever lignes sans prix)
    df = df.dropna(subset=["price"])

    # 6) Réordonner les colonnes
    df = df[expected_cols]
    return df

def export_csv(df: pd.DataFrame, out_path="data/properties.csv"):
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"✅ CSV exporté : {out_path} ({len(df)} lignes)")

if __name__ == "__main__":
    df_raw = fetch_properties()
    df = clean_and_cast(df_raw)
    export_csv(df)
