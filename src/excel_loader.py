import pandas as pd
from typing import Dict, List, Optional, Union
from pathlib import Path
import openpyxl


class ExcelLoader:
    def __init__(self, file_path: Union[str, Path]):
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"Excel file not found: {self.file_path}")

        if self.file_path.suffix not in ['.xlsx', '.xls', '.xlsm']:
            raise ValueError(f"Unsupported file format: {self.file_path.suffix}")

        self.workbook = None
        self.dataframes: Dict[str, pd.DataFrame] = {}

    def load_all_sheets(self, **kwargs) -> Dict[str, pd.DataFrame]:
        self.dataframes = pd.read_excel(
            self.file_path,
            sheet_name=None,
            **kwargs
        )
        return self.dataframes

    def load_sheet(self, sheet_name: Union[str, int] = 0, **kwargs) -> pd.DataFrame:
        df = pd.read_excel(
            self.file_path,
            sheet_name=sheet_name,
            **kwargs
        )
        self.dataframes[str(sheet_name)] = df
        return df

    def get_sheet_names(self) -> List[str]:
        return pd.ExcelFile(self.file_path).sheet_names

    def load_with_openpyxl(self, sheet_name: Optional[str] = None) -> openpyxl.workbook.workbook.Workbook:
        self.workbook = openpyxl.load_workbook(self.file_path, data_only=True)
        return self.workbook

    def get_cell_value(self, sheet_name: str, row: int, col: int) -> any:
        if self.workbook is None:
            self.load_with_openpyxl()

        sheet = self.workbook[sheet_name]
        return sheet.cell(row=row, column=col).value

    def get_merged_cells(self, sheet_name: str) -> List[str]:
        if self.workbook is None:
            self.load_with_openpyxl()

        sheet = self.workbook[sheet_name]
        return [str(merged_cell) for merged_cell in sheet.merged_cells.ranges]

    def to_dict(self, sheet_name: Union[str, int] = 0) -> Dict:
        if str(sheet_name) not in self.dataframes:
            self.load_sheet(sheet_name)

        return self.dataframes[str(sheet_name)].to_dict(orient='records')

    def get_summary(self) -> Dict:
        sheet_names = self.get_sheet_names()
        summary = {
            'file_path': str(self.file_path),
            'num_sheets': len(sheet_names),
            'sheet_names': sheet_names,
            'sheets_info': {}
        }

        for sheet in sheet_names:
            df = self.load_sheet(sheet)
            summary['sheets_info'][sheet] = {
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist()
            }

        return summary