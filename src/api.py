import os
import shutil
from pathlib import Path
from typing import Optional, Dict, List, Any
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

from .excel_loader import ExcelLoader

load_dotenv()

app = FastAPI(
    title="Excel Extraction API",
    description="API for extracting and analyzing Excel files using AI",
    version="1.0.0"
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".xlsx", ".xls"}


class SheetData(BaseModel):
    headers: List[str]
    rows: List[Dict[str, Any]]


class UploadResponse(BaseModel):
    file_id: str
    filename: str
    file_path: str
    sheet_names: list[str]
    total_sheets: int
    file_size_bytes: int
    sheets_data: Dict[str, SheetData]


def validate_excel_file(filename: str) -> bool:
    file_ext = Path(filename).suffix.lower()
    return file_ext in ALLOWED_EXTENSIONS


@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    if not validate_excel_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Only Excel files ({', '.join(ALLOWED_EXTENSIONS)}) are allowed"
        )

    try:
        file_id = Path(file.filename).stem
        file_path = UPLOAD_DIR / file.filename

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        loader = ExcelLoader(str(file_path))
        summary = loader.get_summary()

        all_sheets = loader.load_all_sheets()
        sheets_data = {}

        for sheet_name, df in all_sheets.items():
            sheets_data[sheet_name] = SheetData(
                headers=df.columns.tolist(),
                rows=df.to_dict(orient='records')
            )

        file_size = file_path.stat().st_size

        return UploadResponse(
            file_id=file_id,
            filename=file.filename,
            file_path=str(file_path),
            sheet_names=summary["sheet_names"],
            total_sheets=len(summary["sheet_names"]),
            file_size_bytes=file_size,
            sheets_data=sheets_data
        )

    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Excel Extraction API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)