# utils/data_processor.py

import pandas as pd
from io import StringIO


def process_diet_data(csv_content: str):
    """
    Processes CSV content and returns structured analytics data.

    Expected columns (example):
    - Diet
    - Calories
    - Weight
    - Protein

    If your dataset uses different names, adjust below.

    Returns:
        dict
    """

    # 1. Convert CSV string → pandas DataFrame
    df = pd.read_csv(StringIO(csv_content))

    # --- DEBUG TIP ---
    # print(df.columns) to inspect real column names if needed

    # Normalize column names (lowercase)
    df.columns = [col.strip().lower() for col in df.columns]

    # --- IMPORTANT ---
    # Adjust these based on your dataset
    diet_col = "diet"
    calories_col = "calories"
    weight_col = "weight"
    protein_col = "protein"

    # Validate required columns exist
    required_cols = [diet_col, calories_col, weight_col, protein_col]

    for col in required_cols:
        if col not in df.columns:
            raise Exception(f"Missing column in dataset: {col}")

    # 2. Group by diet
    grouped = df.groupby(diet_col)

    # 3. Build labels (unique diets)
    labels = list(grouped.groups.keys())

    # 4. Calories per diet (average)
    calories_by_diet = grouped[calories_col].mean().round(2).tolist()

    # 5. Weight trend (average weight per diet)
    weight_trend = grouped[weight_col].mean().round(2).tolist()

    # 6. Protein distribution (sum or avg — choose one)
    protein_distribution = grouped[protein_col].sum().round(2).tolist()

    # 7. Return structured response
    return {
        "labels": labels,
        "calories_by_diet": calories_by_diet,
        "weight_trend": weight_trend,
        "protein_distribution": protein_distribution,
    }