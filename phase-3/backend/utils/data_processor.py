import pandas as pd
import logging
import re
from io import StringIO


def normalize_column_name(column_name):
    """Map dataset-specific column names into the simple names the app expects."""
    normalized = re.sub(r'[^a-z0-9]+', '_', column_name.strip().lower()).strip('_')
    aliases = {
        'cuisine_type': 'cuisine',
        'protein_g': 'protein',
        'carbs_g': 'carbs',
        'fat_g': 'fat',
    }
    return aliases.get(normalized, normalized)


def clean_and_process_data(csv_content):
    """
    Clean raw CSV data and return processed DataFrame + analysis results
    This is the expensive operation that should only run when file changes
    """
    # Read CSV
    df = pd.read_csv(StringIO(csv_content))
    logging.info(f'Raw data: {len(df)} rows, columns: {list(df.columns)}')
    
    # Normalize column names
    df.columns = [normalize_column_name(column) for column in df.columns]

    # Derive calories from macros when the CSV does not provide a calories column.
    if 'calories' not in df.columns and all(col in df.columns for col in ['protein', 'carbs', 'fat']):
        for col in ['protein', 'carbs', 'fat']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        df['calories'] = (df['protein'] * 4) + (df['carbs'] * 4) + (df['fat'] * 9)
    
    # Data cleaning steps
    initial_count = len(df)
    
    # Remove rows with missing critical data
    critical_cols = ['diet_type', 'recipe_name', 'calories']
    for col in critical_cols:
        if col in df.columns:
            df = df[df[col].notna()]
    
    # Clean numeric columns
    numeric_cols = ['calories', 'protein', 'carbs', 'fat', 'weight', 'cooking_time']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['recipe_name'] if 'recipe_name' in df.columns else None)
    
    # Standardize text fields
    text_cols = ['diet_type', 'cuisine', 'difficulty']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].str.strip().str.title()
    
    cleaned_count = len(df)
    logging.info(f'Cleaned data: {cleaned_count} rows (removed {initial_count - cleaned_count})')
    
    # Generate analysis results
    analysis_results = generate_analysis_results(df)
    
    return {
        'cleaned_df': df,
        'cleaned_csv': df.to_csv(index=False),
        'analysis_results': analysis_results,
        'metadata': {
            'original_rows': initial_count,
            'cleaned_rows': cleaned_count,
            'columns': list(df.columns)
        }
    }


def generate_analysis_results(df):
    """Generate visualization data from cleaned DataFrame"""
    # Group by diet type
    diet_groups = df.groupby('diet_type') if 'diet_type' in df.columns else df.groupby(df.columns[0])
    
    labels = []
    calories_by_diet = []
    weight_trend = []
    protein_distribution = []
    
    for diet_name, group in diet_groups:
        if pd.isna(diet_name):
            continue
            
        labels.append(str(diet_name))
        
        # Average calories
        if 'calories' in group.columns:
            calories_by_diet.append(int(round(group['calories'].mean())))
        else:
            calories_by_diet.append(0)
        
        # Average weight (or use protein as proxy if weight not available)
        weight_col = 'weight' if 'weight' in group.columns else 'protein'
        if weight_col in group.columns:
            weight_trend.append(round(float(group[weight_col].mean()), 1))
        else:
            weight_trend.append(0.0)
        
        # Protein distribution
        if 'protein' in group.columns:
            protein_distribution.append(int(round(group['protein'].mean())))
        else:
            protein_distribution.append(0)
    
    return {
        'labels': labels,
        'calories_by_diet': calories_by_diet,
        'weight_trend': weight_trend,
        'protein_distribution': protein_distribution,
        'generated_at': pd.Timestamp.now().isoformat()
    }


def generate_cluster_results(df):
    """
    Generate simple cluster-style groupings from the dataset.
    We keep this by grouping recipes into
    lower / mid / higher calorie buckets.
    """
    if 'calories' not in df.columns or df.empty:
        return {'clusters': []}

    working_df = df.copy()
    working_df['calories'] = pd.to_numeric(working_df['calories'], errors='coerce')
    working_df = working_df[working_df['calories'].notna()].copy()

    if working_df.empty:
        return {'clusters': []}

    cluster_labels = ['Lower Calories', 'Balanced', 'Higher Calories']

    try:
        working_df['cluster_label'] = pd.qcut(
            working_df['calories'],
            q=min(3, working_df['calories'].nunique()),
            labels=cluster_labels[:min(3, working_df['calories'].nunique())],
            duplicates='drop'
        )
    except ValueError:
        working_df['cluster_label'] = 'Balanced'

    clusters = []
    grouped = working_df.groupby('cluster_label', observed=False)

    for cluster_id, (label, group) in enumerate(grouped, start=1):
        if pd.isna(label):
            continue

        sample_items = []
        for _, row in group.head(5).iterrows():
            sample_items.append({
                'recipe_name': row.get('recipe_name', 'Unknown Recipe'),
                'diet_type': row.get('diet_type', 'Unknown'),
                'calories': int(round(row['calories'])) if pd.notna(row['calories']) else None,
                'cuisine': row.get('cuisine', 'N/A')
            })

        average_protein = None
        if 'protein' in group.columns:
            protein_values = pd.to_numeric(group['protein'], errors='coerce').dropna()
            if not protein_values.empty:
                average_protein = round(float(protein_values.mean()), 1)

        clusters.append({
            'clusterId': cluster_id,
            'label': str(label),
            'recipeCount': int(len(group)),
            'averageCalories': int(round(group['calories'].mean())),
            'averageProtein': average_protein,
            'items': sample_items
        })

    return {'clusters': clusters}


def search_recipes(df, query=None, diet_type=None, cuisine=None, page=1, per_page=10):
    """
    Search and filter recipes with pagination
    """
    results = df.copy()
    
    # Text search across multiple fields
    if query:
        query = query.lower()
        search_cols = ['recipe_name', 'diet_type', 'ingredients', 'description', 'cuisine']
        available_cols = [c for c in search_cols if c in df.columns]
        
        if available_cols:
            mask = results[available_cols].apply(
                lambda row: row.astype(str).str.lower().str.contains(query, na=False).any(), 
                axis=1
            )
            results = results[mask]
    
    # Filter by diet type
    if diet_type and diet_type != 'all':
        if 'diet_type' in results.columns:
            results = results[results['diet_type'].str.lower() == diet_type.lower()]
    
    # Filter by cuisine
    if cuisine and cuisine != 'all':
        if 'cuisine' in results.columns:
            results = results[results['cuisine'].str.lower() == cuisine.lower()]
    
    # Get total count before pagination
    total_count = len(results)
    
    # Apply pagination
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_results = results.iloc[start_idx:end_idx]
    
    # Convert to dict for JSON serialization
    records = paginated_results.to_dict('records')
    
    return {
        'recipes': records,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total_count': total_count,
            'total_pages': (total_count + per_page - 1) // per_page,
            'has_next': end_idx < total_count,
            'has_prev': page > 1
        }
    }
