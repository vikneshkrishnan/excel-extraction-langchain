import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.extraction_agent import ExcelExtractionAgent
from src.utils import load_env_config, validate_excel_file, format_dataframe_info


def main():
    config = load_env_config()

    excel_file = "path/to/your/excel/file.xlsx"

    try:
        validate_excel_file(excel_file)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}")
        return

    agent = ExcelExtractionAgent(
        file_path=excel_file,
        model_provider=config['model_provider'],
        model_name=config['model_name'],
        verbose=True
    )

    print("=" * 50)
    print("Excel Extraction Agent - Example Usage")
    print("=" * 50)

    print("\n1. Getting file summary...")
    summary = agent.get_summary()
    print(f"File: {summary['file_path']}")
    print(f"Sheets: {summary['sheet_names']}")

    print("\n2. Loading first sheet...")
    df = agent.get_dataframe(sheet_name=0)
    print(format_dataframe_info(df, sample_rows=3))

    print("\n3. Creating agent for the first sheet...")
    agent.create_agent_for_sheet(0)

    print("\n4. Example queries:")

    queries = [
        "How many rows are in this dataset?",
        "What are the column names?",
        "What is the average value in the first numeric column?",
        "Are there any missing values? If so, which columns have them?"
    ]

    for i, query in enumerate(queries, 1):
        print(f"\nQuery {i}: {query}")
        try:
            response = agent.query(query)
            print(f"Answer: {response}")
        except Exception as e:
            print(f"Error: {e}")

    print("\n5. Batch query example:")
    batch_results = agent.batch_query(queries)

    print("\nBatch Results Summary:")
    successful = sum(1 for r in batch_results if r['status'] == 'success')
    print(f"Total queries: {len(batch_results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {len(batch_results) - successful}")

    print("\n6. Custom extraction query:")
    custom_query = "Extract all unique values from the first column and count them"
    print(f"Query: {custom_query}")
    response = agent.extract_data(custom_query)
    print(f"Response: {response}")

    print("\n" + "=" * 50)
    print("Example completed!")
    print("=" * 50)


if __name__ == "__main__":
    main()