"""
Group 3 - Cloud Processing
Project 1 — Cloud-Native Nutritional Insights Application
Task 1: Data processing + analysis + visualizations
Task 2: Docker-ready script (saves outputs instead of plt.show())
"""

# Pseudo code from the Project 1 document
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# Paths
DATA_PATH = Path('data/All_Diets.csv')
OUTPUT_PATH = Path('output')

# Constants
TEXT_COLS = ["Diet_type", "Recipe_name", "Cuisine_type"]
MACRO_COLS = ["Protein(g)", "Carbs(g)", "Fat(g)"]
SEPARATOR = "-------------------------\n"


# -------------------
# HELPER METHODS
# -------------------

# LOADING AND CLEANING
def load_dataset(csv_path):
    """
    Loads the dataset from a CSV file and returns a DataFrame.
    Raises a FileNotFoundError if the file does not exist.
    """
    if not csv_path.exists():
        raise FileNotFoundError(f"Error: The file {csv_path} does not exist.")
    
    # Read the CSV file into a DataFrame
    df = pd.read_csv(csv_path)
    return df


def validate_columns(df):
    """
    Validates that the required columns are present in the DataFrame.
    Raises a ValueError if any required columns are missing.
    Makes debugging easier.
    """
    required = TEXT_COLS + MACRO_COLS
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(
            f"Missing required columns:"
            f"{missing}"
            f"Columns found: {df.columns.tolist()}"
        )

# Handle missing data (fill missing values with mean)
def clean_numeric_data(df):
    """
    Cleans the numeric data in the DataFrame by converting to numeric types and filling missing values.
    """
    # Convert macros to numeric, coercing errors to NaN
    for col in MACRO_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fill NaNs/missing columns with the MEAN of the column
    numeric_cols = df.select_dtypes(include="number").columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean(numeric_only=True))

    return df    


def add_ratio_metrics(df):
    """
    Add new ratio metrics

    If Carbs(g) or Fat(g) is 0, division becomes inf.
    We'll replace inf/-inf with NA to keep dataset clean.
    """
    df['Protein_to_Carbs_ratio'] = df['Protein(g)'] / df['Carbs(g)']
    df['Carbs_to_Fat_ratio'] = df['Carbs(g)'] / df['Fat(g)']

    # Replace inf/-inf values with NA to avoid corrupt outputs
    df.replace([float("inf"), float("-inf")], pd.NA, inplace=True)

    return df


# ANALYSIS METHODS
def compute_avg_macros_by_diet(df):
    """
    Compute the average macronutrient content for each diet type.
    Returns a DataFrame with the average Protein, Carbs, and Fat for each diet type.
    """
    avg_macros = df.groupby('Diet_type')[MACRO_COLS].mean()
    return avg_macros


def compute_top_5_protein_by_diet(df):
    """
    Top 5 protein-rich recipes for each diet type.
    1 Sort by 'Protein(g)' in descending order.
    2 Group by 'Diet_type'.    
    3 Take head(5) per group
    """
    top_protein = (
        df.sort_values('Protein(g)', ascending=False)
        .groupby('Diet_type', as_index=False)
        .head(5)
        .loc[:, ['Diet_type', 'Recipe_name', 'Cuisine_type'] + MACRO_COLS]
    )
    return top_protein


def diet_with_highest_avg_protein(avg_macros):
    """
    DIET TYPE with highest AVERAGE PROTEIN.
    """
    best_diet = avg_macros['Protein(g)'].idxmax()
    best_value = float(avg_macros.loc[best_diet, "Protein(g)"])
    return best_diet, best_value


def most_common_cuisine_by_diet(df):
    """
    Most common cuisine per diet type
    """
    # count rows per (Diet_type, Cuisine_type)
    counts = (
        df.groupby(['Diet_type', 'Cuisine_type'])
          .size()
          .reset_index(name='count')
          .sort_values(['Diet_type', 'count'], ascending=[True, False])
    )

    # pick the cuisine with max count in each diet
    top_cuisine = counts.groupby('Diet_type', as_index=False).head(1).reset_index(drop=True)
    return top_cuisine


# VISUALIZATION METHODS
def ensure_output_dir():
    """
    Ensure the output directory exists.
    """
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


def save_bar_chart_avg_macros(avg_macros):
    """
    Bar chart: Average macros by Diet_type.
    Seaborn barplot shows aggregated values (mean by default). :contentReference[oaicite:14]{index=14}
    """
    ensure_output_dir()

    # convert wide to long for seaborn
    plot_df = avg_macros.reset_index().melt(
        id_vars="Diet_type",
        value_vars=MACRO_COLS,
        var_name="Macro",
        value_name="Average_grams"
    )

    plt.figure(figsize=(12, 6))
    sns.barplot(data=plot_df, x="Diet_type", y="Average_grams", hue="Macro")
    plt.title("Average Macronutrients by Diet Type")
    plt.ylabel("Average Grams (g)")
    plt.xlabel("Diet Type")
    plt.legend(title="Macronutrient")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    # Save the plot to the output directory
    plt.savefig(OUTPUT_PATH / "avg_macros_by_diet_bar.png")
    plt.close()  # Close the plot to free memory


def save_heatmap_avg_macros(avg_macros):
    """
    Heatmap: Diet_type vs average macro values.
    seaborn.heatmap expects rectangular data like a DataFrame. :contentReference[oaicite:16]{index=16}
    """
    ensure_output_dir()

    plt.figure(figsize=(10, 8))
    sns.heatmap(avg_macros, annot=True, fmt=".1f")
    plt.title("Heatmap: Average Macronutrients by Diet Type")
    plt.ylabel("Diet Type")
    plt.xlabel("Macronutrient")
    plt.tight_layout()

    # Save the plot to the output directory
    plt.savefig(OUTPUT_PATH / "avg_macros_heatmap.png")
    plt.close()  # Close the plot to free memory


def save_scatter_top_protein(top_protein):
    """
    Scatter plot: top protein recipes distribution across cuisines.
    - x: Cuisine_type (categorical)
    - y: Protein(g)
    - hue: Diet_type
    """
    ensure_output_dir()

    plt.figure(figsize=(14,6))
    sns.scatterplot(data=top_protein, x="Cuisine_type", y="Protein(g)", hue="Diet_type")
    plt.title("Top Protein Recipes by Cuisine and Diet Type")
    plt.xlabel("Cuisine Type")
    plt.ylabel("Protein (g)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    # Save
    plt.savefig(OUTPUT_PATH / "top_protein_scatter.png")
    plt.close()  # Close the plot to free memory
        



# -------------------
# MAIN EXECUTION
# -------------------

# MAIN
def main():

    # Load Dataset - df - data frame
    df = load_dataset(DATA_PATH)

    # Validate early
    validate_columns(df)

    #Improvement Task 5: keep only the columns we actually use
    df = df[TEXT_COLS + MACRO_COLS]

    # Clean data
    df = clean_numeric_data(df)

    # Add ratio metrics
    df = add_ratio_metrics(df)

    # Task 1 - Analysis
    avg_macros = compute_avg_macros_by_diet(df)
    top_protein = compute_top_5_protein_by_diet(df)
    top_cuisine = most_common_cuisine_by_diet(df)
    best_diet, best_value = diet_with_highest_avg_protein(avg_macros)

    # Save analysis tables for output
    ensure_output_dir()
    avg_macros.to_csv(OUTPUT_PATH / 'avg_macros_by_diet.csv')
    top_protein.to_csv(OUTPUT_PATH / 'top_5_protein_by_diet.csv', index=False)
    top_cuisine.to_csv(OUTPUT_PATH / 'most_common_cuisine_by_diet.csv', index=False)

    # Task 1 - Visualizations
    save_bar_chart_avg_macros(avg_macros)
    save_heatmap_avg_macros(avg_macros)
    save_scatter_top_protein(top_protein)


    # Console output for docker logs and screenshots
    print(SEPARATOR)
    print("Group 3 - Assignment 1")
    print("Nutritional Insights Summary")
    print(SEPARATOR)
    print(f"Diet with highest average protein: {best_diet} ({best_value:.2f} g)")
    print(f"Saved outputs to: {OUTPUT_PATH.resolve()}")
    print("Generated files:")
    print("- avg_macros_by_diet.csv")
    print("- top_5_protein_by_diet.csv")
    print("- most_common_cuisine_by_diet.csv")
    print("- avg_macros_by_diet_bar.png")
    print("- avg_macros_heatmap.png")
    print("- top_protein_scatter.png")
    

# This function will only run when the script is executed directly.
if __name__ == "__main__":
    main()
