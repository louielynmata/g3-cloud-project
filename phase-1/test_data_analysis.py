import pytest
import pandas as pd
from pathlib import Path
from data_analysis import load_dataset, validate_columns, clean_numeric_data

def test_load_dataset_file_not_found():
    """Test that FileNotFoundError is raised when file doesn't exist"""
    with pytest.raises(FileNotFoundError):
        load_dataset(Path('nonexistent.csv'))

def test_validate_columns_success():
    """Test successful column validation"""
    df = pd.DataFrame({
        'Diet_type': ['A'], 'Recipe_name': ['B'], 'Cuisine_type': ['C'],
        'Protein(g)': [10], 'Carbs(g)': [20], 'Fat(g)': [5]
    })
    validate_columns(df)  # Should not raise

def test_clean_numeric_data():
    """Test numeric data cleaning"""
    df = pd.DataFrame({
        'Protein(g)': [10, None, 20],
        'Carbs(g)': [30, 40, None],
        'Fat(g)': [5, 10, 15]
    })
    cleaned = clean_numeric_data(df)
    assert cleaned['Protein(g)'].isna().sum() == 0  # No NaN values