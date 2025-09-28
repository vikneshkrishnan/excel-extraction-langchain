import os
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd


def validate_excel_file(file_path: str) -> bool:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix not in ['.xlsx', '.xls', '.xlsm']:
        raise ValueError(f"Invalid Excel file format: {path.suffix}. Expected .xlsx, .xls, or .xlsm")

    if path.stat().st_size == 0:
        raise ValueError(f"File is empty: {file_path}")

    return True


def load_env_config() -> Dict[str, str]:
    from dotenv import load_dotenv
    load_dotenv()

    config = {
        'openai_api_key': os.getenv('OPENAI_API_KEY'),
        'anthropic_api_key': os.getenv('ANTHROPIC_API_KEY'),
        'model_provider': os.getenv('MODEL_PROVIDER', 'openai'),
        'model_name': os.getenv('MODEL_NAME')
    }

    return config


def format_dataframe_info(df: pd.DataFrame, include_sample: bool = True, sample_rows: int = 5) -> str:
    info = []
    info.append(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    info.append(f"\nColumns: {', '.join(df.columns.tolist())}")
    info.append(f"\nData Types:\n{df.dtypes.to_string()}")

    if df.isnull().any().any():
        info.append(f"\nMissing Values:\n{df.isnull().sum().to_string()}")

    if include_sample:
        info.append(f"\nSample Data (first {sample_rows} rows):")
        info.append(df.head(sample_rows).to_string())

    return '\n'.join(info)


def save_results_to_json(results: Any, output_path: str) -> None:
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)


def load_results_from_json(input_path: str) -> Any:
    with open(input_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    quality_report = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'missing_values': df.isnull().sum().to_dict(),
        'duplicate_rows': int(df.duplicated().sum()),
        'column_types': df.dtypes.astype(str).to_dict(),
        'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
        'text_columns': df.select_dtypes(include=['object']).columns.tolist(),
        'datetime_columns': df.select_dtypes(include=['datetime']).columns.tolist()
    }

    numeric_stats = {}
    for col in quality_report['numeric_columns']:
        numeric_stats[col] = {
            'min': float(df[col].min()),
            'max': float(df[col].max()),
            'mean': float(df[col].mean()),
            'median': float(df[col].median())
        }

    quality_report['numeric_stats'] = numeric_stats

    return quality_report


def chunk_dataframe(df: pd.DataFrame, chunk_size: int = 1000) -> List[pd.DataFrame]:
    chunks = []
    for i in range(0, len(df), chunk_size):
        chunks.append(df.iloc[i:i + chunk_size])
    return chunks


def merge_extraction_results(results: List[Dict]) -> Dict:
    merged = {
        'total_queries': len(results),
        'successful': sum(1 for r in results if r.get('status') == 'success'),
        'failed': sum(1 for r in results if r.get('status') == 'error'),
        'results': results
    }

    return merged