# utils/data_processor.py

import pandas as pd
from io import StringIO


def process_diet_data(csv_content: str):
    """
    Process dataset based on actual columns from your original project.
    """

    df = pd.read_csv(StringIO(csv_content))

    # 🔍 DEBUG (keep this for now)
    print("COLUMNS:", df.columns)

    # --- MATCH YOUR REAL DATASET ---
    diet_col = "Diet_type"
    protein_col = "Protein(g)"
    carbs_col = "Carbs(g)"
    fat_col = "Fat(g)"

    # Validate required columns
    required_cols = [diet_col, protein_col, carbs_col, fat_col]

    for col in required_cols:
        if col not in df.columns:
            raise Exception(f"Missing column in dataset: {col}")

    # --- CLEAN numeric columns ---
    for col in [protein_col, carbs_col, fat_col]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df[[protein_col, carbs_col, fat_col]] = df[
        [protein_col, carbs_col, fat_col]
    ].fillna(df[[protein_col, carbs_col, fat_col]].mean())

    # --- GROUP BY DIET ---
    grouped = df.groupby(diet_col)

    labels = list(grouped.groups.keys())

    # Map to your dashboard format
    calories_by_diet = grouped[carbs_col].mean().round(2).tolist()   # using carbs as proxy
    weight_trend = grouped[fat_col].mean().round(2).tolist()        # using fat as proxy
    protein_distribution = grouped[protein_col].mean().round(2).tolist()

    return {
        "labels": labels,
        "calories_by_diet": calories_by_diet,
        "weight_trend": weight_trend,
        "protein_distribution": protein_distribution,
    }