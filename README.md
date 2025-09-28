# Excel Extraction with LangChain

An AI-powered agent for extracting and analyzing information from Excel files using LangChain and Large Language Models (LLMs).

## Features

- **REST API**: FastAPI-based REST API for uploading and extracting Excel data
- **Intelligent Data Extraction**: Use natural language queries to extract information from Excel files
- **Multi-Sheet Support**: Work with Excel files containing multiple sheets
- **Flexible LLM Integration**: Support for OpenAI (GPT-4) and Anthropic (Claude) models
- **Advanced Excel Handling**: Handle complex Excel features like merged cells, formulas, and formatting
- **Batch Processing**: Process multiple queries in a single operation
- **Data Quality Validation**: Built-in data quality checks and reporting
- **Easy-to-Use API**: Simple, intuitive Python API and REST endpoints

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd excel-extraction-langchain
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

## Quick Start

### Option 1: REST API (Recommended)

1. Start the FastAPI server:
```bash
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

2. Upload an Excel file and extract data:
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@your-file.xlsx"
```

3. Access interactive API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Option 2: Python SDK

```python
from src.extraction_agent import ExcelExtractionAgent

# Initialize the agent
agent = ExcelExtractionAgent(
    file_path="path/to/your/file.xlsx",
    model_provider="openai",  # or "anthropic"
    verbose=True
)

# Get file summary
summary = agent.get_summary()
print(f"Sheets: {summary['sheet_names']}")

# Create an agent for a specific sheet
agent.create_agent_for_sheet(sheet_name=0)

# Query the data
response = agent.query("What is the total revenue in the dataset?")
print(response)

# Extract specific data
result = agent.extract_data("List all products with price greater than $100")
print(result)
```

## REST API Usage

### Upload Endpoint

Upload an Excel file and receive all headers and row data from all sheets:

**Endpoint:** `POST /upload`

**Request:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@schools-data.xlsx"
```

**Response:**
```json
{
  "file_id": "schools-data",
  "filename": "schools-data.xlsx",
  "file_path": "uploads/schools-data.xlsx",
  "sheet_names": ["Students", "Teachers"],
  "total_sheets": 2,
  "file_size_bytes": 15420,
  "sheets_data": {
    "Students": {
      "headers": ["ID", "Name", "Grade"],
      "rows": [
        {"ID": 1, "Name": "Alice", "Grade": "A"},
        {"ID": 2, "Name": "Bob", "Grade": "B"}
      ]
    },
    "Teachers": {
      "headers": ["ID", "Name", "Subject"],
      "rows": [
        {"ID": 1, "Name": "Mr. Smith", "Subject": "Math"}
      ]
    }
  }
}
```

### Health Check Endpoint

**Endpoint:** `GET /health`

**Request:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Excel Extraction API"
}
```

## Python SDK Usage Examples

### 1. Basic File Loading

```python
from src.excel_loader import ExcelLoader

loader = ExcelLoader("data.xlsx")

# Get all sheet names
sheets = loader.get_sheet_names()

# Load a specific sheet
df = loader.load_sheet("Sheet1")

# Load all sheets
all_sheets = loader.load_all_sheets()
```

### 2. Natural Language Queries

```python
from src.extraction_agent import ExcelExtractionAgent

agent = ExcelExtractionAgent("sales_data.xlsx")

# Ask questions in natural language
questions = [
    "How many rows are in this dataset?",
    "What is the average sales amount?",
    "Which product has the highest sales?",
    "Are there any missing values?"
]

for question in questions:
    answer = agent.query(question)
    print(f"Q: {question}")
    print(f"A: {answer}\n")
```

### 3. Batch Processing

```python
agent = ExcelExtractionAgent("data.xlsx")

queries = [
    "Calculate total revenue",
    "Find top 5 customers by sales",
    "Identify products with low inventory"
]

results = agent.batch_query(queries)

for result in results:
    print(f"Query: {result['question']}")
    print(f"Answer: {result['answer']}")
    print(f"Status: {result['status']}\n")
```

### 4. Working with Complex Excel Files

```python
from src.excel_loader import ExcelLoader

loader = ExcelLoader("complex_file.xlsx")

# Load with openpyxl for advanced features
wb = loader.load_with_openpyxl()

# Get merged cells
merged = loader.get_merged_cells("Sheet1")
print(f"Merged cells: {merged}")

# Get specific cell value
value = loader.get_cell_value("Sheet1", row=1, col=1)
```

### 5. Data Quality Validation

```python
from src.utils import validate_data_quality

df = agent.get_dataframe(sheet_name=0)
quality_report = validate_data_quality(df)

print(f"Total rows: {quality_report['total_rows']}")
print(f"Missing values: {quality_report['missing_values']}")
print(f"Duplicate rows: {quality_report['duplicate_rows']}")
print(f"Numeric stats: {quality_report['numeric_stats']}")
```

## Project Structure

```
excel-extraction-langchain/
├── src/
│   ├── __init__.py
│   ├── api.py                # FastAPI REST API
│   ├── excel_loader.py       # Excel file loading and parsing
│   ├── extraction_agent.py   # Main LangChain agent
│   ├── prompts.py            # Prompt templates
│   └── utils.py              # Helper functions
├── tests/
│   ├── __init__.py
│   ├── test_api.py           # API endpoint tests
│   └── test_extraction.py    # Unit tests
├── examples/
│   └── sample_extraction.py  # Usage examples
├── uploads/                  # Uploaded Excel files (created automatically)
├── .env.example              # Environment variables template
├── .gitignore
├── requirements.txt
└── README.md
```

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic Configuration (if using Claude)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Model Selection
MODEL_PROVIDER=openai  # or "anthropic"
MODEL_NAME=gpt-4-turbo-preview  # or "claude-3-sonnet-20240229"
```

### Model Providers

#### OpenAI (GPT-4)
```python
agent = ExcelExtractionAgent(
    file_path="data.xlsx",
    model_provider="openai",
    model_name="gpt-4-turbo-preview"
)
```

#### Anthropic (Claude)
```python
agent = ExcelExtractionAgent(
    file_path="data.xlsx",
    model_provider="anthropic",
    model_name="claude-3-sonnet-20240229"
)
```

## API Reference

### ExcelExtractionAgent

Main class for AI-powered Excel extraction.

**Methods:**

- `load_sheet(sheet_name)`: Load a specific sheet into memory
- `create_agent_for_sheet(sheet_name)`: Create a LangChain agent for a sheet
- `query(question, sheet_name)`: Ask a question about the data
- `extract_data(extraction_query, sheet_name)`: Extract specific data
- `get_summary(sheet_name)`: Get summary statistics
- `batch_query(questions, sheet_name)`: Process multiple queries

### ExcelLoader

Low-level Excel file handling.

**Methods:**

- `load_sheet(sheet_name, **kwargs)`: Load sheet as pandas DataFrame
- `load_all_sheets(**kwargs)`: Load all sheets
- `get_sheet_names()`: Get list of sheet names
- `load_with_openpyxl(sheet_name)`: Load with openpyxl for advanced features
- `get_merged_cells(sheet_name)`: Get merged cell ranges
- `get_summary()`: Get file summary

## Testing

Run all tests:

```bash
python -m pytest tests/ -v
```

Run specific test files:

```bash
# Test API endpoints
python -m pytest tests/test_api.py -v

# Test extraction functionality
python -m unittest tests/test_extraction.py -v
```

**Test Results:**
- ✅ 11 extraction tests passing
- ✅ 5 API endpoint tests passing
- ✅ Total: 16 tests passing

## Best Practices

1. **Always validate files first**: Use `validate_excel_file()` before processing
2. **Handle errors gracefully**: Wrap queries in try-except blocks
3. **Use specific queries**: More specific questions get better results
4. **Monitor token usage**: Be mindful of API costs with large files
5. **Test with sample data**: Validate your extraction logic on small samples first

## Limitations

- **File Size**: Large files (>10MB) may require chunking
- **Complex Formulas**: Some Excel formulas may not evaluate correctly
- **API Costs**: Each query uses API tokens
- **Security**: The agent executes Python code - use in trusted environments

## Troubleshooting

### "File not found" error
- Verify the file path is correct and absolute
- Check file permissions

### API authentication errors
- Verify API keys in `.env` file
- Ensure environment variables are loaded

### Slow performance
- Use smaller sheets or chunk large files
- Consider using faster models for simple queries
- Enable verbose mode to debug

## Contributing

Contributions are welcome! Please follow these guidelines:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review examples in the `examples/` directory