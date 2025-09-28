import unittest
import os
import sys
from pathlib import Path
import pandas as pd
import tempfile

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.excel_loader import ExcelLoader
from src.utils import (
    validate_excel_file,
    format_dataframe_info,
    validate_data_quality,
    chunk_dataframe
)


class TestExcelLoader(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.temp_dir, "test.xlsx")

        df1 = pd.DataFrame({
            'A': [1, 2, 3],
            'B': ['x', 'y', 'z']
        })
        df2 = pd.DataFrame({
            'C': [4, 5, 6],
            'D': ['a', 'b', 'c']
        })

        with pd.ExcelWriter(self.test_file) as writer:
            df1.to_excel(writer, sheet_name='Sheet1', index=False)
            df2.to_excel(writer, sheet_name='Sheet2', index=False)

    def test_loader_initialization(self):
        loader = ExcelLoader(self.test_file)
        self.assertEqual(loader.file_path, Path(self.test_file))

    def test_get_sheet_names(self):
        loader = ExcelLoader(self.test_file)
        sheet_names = loader.get_sheet_names()
        self.assertIn('Sheet1', sheet_names)
        self.assertIn('Sheet2', sheet_names)

    def test_load_sheet(self):
        loader = ExcelLoader(self.test_file)
        df = loader.load_sheet('Sheet1')
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 3)
        self.assertIn('A', df.columns)

    def test_load_all_sheets(self):
        loader = ExcelLoader(self.test_file)
        all_sheets = loader.load_all_sheets()
        self.assertIsInstance(all_sheets, dict)
        self.assertIn('Sheet1', all_sheets)
        self.assertIn('Sheet2', all_sheets)

    def test_get_summary(self):
        loader = ExcelLoader(self.test_file)
        summary = loader.get_summary()
        self.assertEqual(summary['num_sheets'], 2)
        self.assertIn('Sheet1', summary['sheet_names'])

    def test_invalid_file(self):
        with self.assertRaises(FileNotFoundError):
            ExcelLoader("nonexistent.xlsx")

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
        os.rmdir(self.temp_dir)


class TestUtils(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.temp_dir, "test.xlsx")

        df = pd.DataFrame({
            'A': [1, 2, 3, 4, 5],
            'B': ['x', 'y', 'z', None, 'w']
        })

        df.to_excel(self.test_file, index=False)

        self.test_df = pd.DataFrame({
            'num_col': [1, 2, 3, 4, 5],
            'text_col': ['a', 'b', 'c', 'd', 'e'],
            'missing_col': [1, None, 3, None, 5]
        })

    def test_validate_excel_file(self):
        self.assertTrue(validate_excel_file(self.test_file))

    def test_validate_nonexistent_file(self):
        with self.assertRaises(FileNotFoundError):
            validate_excel_file("nonexistent.xlsx")

    def test_format_dataframe_info(self):
        info = format_dataframe_info(self.test_df, include_sample=True, sample_rows=2)
        self.assertIn("Shape:", info)
        self.assertIn("Columns:", info)
        self.assertIn("Sample Data", info)

    def test_validate_data_quality(self):
        quality = validate_data_quality(self.test_df)
        self.assertEqual(quality['total_rows'], 5)
        self.assertEqual(quality['total_columns'], 3)
        self.assertIn('num_col', quality['numeric_columns'])
        self.assertIn('text_col', quality['text_columns'])
        self.assertEqual(quality['missing_values']['missing_col'], 2)

    def test_chunk_dataframe(self):
        df = pd.DataFrame({'A': range(100)})
        chunks = chunk_dataframe(df, chunk_size=30)
        self.assertEqual(len(chunks), 4)
        self.assertEqual(len(chunks[0]), 30)
        self.assertEqual(len(chunks[-1]), 10)

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
        os.rmdir(self.temp_dir)


if __name__ == '__main__':
    unittest.main()