from langchain.prompts import PromptTemplate


EXTRACTION_SYSTEM_PROMPT = """You are an expert data analyst helping to extract and analyze information from Excel spreadsheets.
Your goal is to understand the data structure and answer questions accurately.

Key guidelines:
- Be precise with numerical data
- Identify column names and data types correctly
- Handle missing or null values appropriately
- When aggregating data, show your calculations
- If a question cannot be answered with the available data, explain why"""


SUMMARIZE_SHEET_PROMPT = PromptTemplate(
    input_variables=["sheet_name", "columns", "sample_data"],
    template="""Analyze this Excel sheet and provide a concise summary:

Sheet Name: {sheet_name}
Columns: {columns}

Sample Data (first few rows):
{sample_data}

Provide:
1. What type of data this sheet contains
2. Key columns and their purpose
3. Any notable patterns or structure
4. Potential use cases for this data"""
)


EXTRACT_SPECIFIC_DATA_PROMPT = PromptTemplate(
    input_variables=["extraction_request", "context"],
    template="""Extract the following information from the Excel data:

Request: {extraction_request}

Available Data Context:
{context}

Provide the extracted information in a clear, structured format. If the requested information is not available, explain what is missing."""
)


VALIDATE_DATA_PROMPT = PromptTemplate(
    input_variables=["validation_rules", "data_summary"],
    template="""Validate the Excel data based on these rules:

Validation Rules:
{validation_rules}

Data Summary:
{data_summary}

Report:
1. Which rules passed
2. Which rules failed (if any)
3. Specific issues found
4. Recommendations for data quality improvement"""
)


QUERY_DATA_PROMPT = PromptTemplate(
    input_variables=["query", "dataframe_info"],
    template="""Answer this question about the Excel data:

Question: {query}

Available DataFrame Information:
{dataframe_info}

Provide a clear, accurate answer. Show any calculations or reasoning steps."""
)