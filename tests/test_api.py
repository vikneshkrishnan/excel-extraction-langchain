import pytest
import os
import sys
from pathlib import Path
import pandas as pd
import tempfile
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api import app

client = TestClient(app)


@pytest.fixture
def sample_excel_file():
    temp_dir = tempfile.mkdtemp()
    test_file = os.path.join(temp_dir, "test_data.xlsx")

    df1 = pd.DataFrame({
        'ID': [1, 2, 3],
        'Name': ['Alice', 'Bob', 'Charlie'],
        'Score': [95, 87, 92]
    })
    df2 = pd.DataFrame({
        'Product': ['Apple', 'Banana', 'Orange'],
        'Price': [1.2, 0.5, 0.8],
        'Stock': [100, 150, 80]
    })

    with pd.ExcelWriter(test_file, engine='openpyxl') as writer:
        df1.to_excel(writer, sheet_name='Students', index=False)
        df2.to_excel(writer, sheet_name='Products', index=False)

    yield test_file

    if os.path.exists(test_file):
        os.remove(test_file)
    os.rmdir(temp_dir)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Excel Extraction API"


def test_upload_valid_excel(sample_excel_file):
    with open(sample_excel_file, "rb") as f:
        response = client.post(
            "/upload",
            files={"file": ("test_data.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
        )

    assert response.status_code == 200
    data = response.json()

    assert "file_id" in data
    assert data["filename"] == "test_data.xlsx"
    assert "file_path" in data
    assert "sheet_names" in data
    assert data["total_sheets"] == 2
    assert "file_size_bytes" in data
    assert "sheets_data" in data

    assert "Students" in data["sheet_names"]
    assert "Products" in data["sheet_names"]

    students_data = data["sheets_data"]["Students"]
    assert "headers" in students_data
    assert "rows" in students_data
    assert students_data["headers"] == ["ID", "Name", "Score"]
    assert len(students_data["rows"]) == 3
    assert students_data["rows"][0]["Name"] == "Alice"

    products_data = data["sheets_data"]["Products"]
    assert products_data["headers"] == ["Product", "Price", "Stock"]
    assert len(products_data["rows"]) == 3
    assert products_data["rows"][0]["Product"] == "Apple"


def test_upload_invalid_file_type():
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False)
    temp_file.write("This is a text file")
    temp_file.close()

    try:
        with open(temp_file.name, "rb") as f:
            response = client.post(
                "/upload",
                files={"file": ("test.txt", f, "text/plain")}
            )

        assert response.status_code == 400
        data = response.json()
        assert "Invalid file type" in data["detail"]
    finally:
        os.unlink(temp_file.name)


def test_upload_no_file():
    response = client.post("/upload")
    assert response.status_code == 422


def test_upload_response_structure(sample_excel_file):
    with open(sample_excel_file, "rb") as f:
        response = client.post(
            "/upload",
            files={"file": ("test.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
        )

    assert response.status_code == 200
    data = response.json()

    required_fields = ["file_id", "filename", "file_path", "sheet_names", "total_sheets", "file_size_bytes", "sheets_data"]
    for field in required_fields:
        assert field in data, f"Missing required field: {field}"

    for sheet_name, sheet_data in data["sheets_data"].items():
        assert "headers" in sheet_data
        assert "rows" in sheet_data
        assert isinstance(sheet_data["headers"], list)
        assert isinstance(sheet_data["rows"], list)