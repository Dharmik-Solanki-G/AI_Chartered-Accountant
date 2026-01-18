import pandas as pd
import pdfplumber
import tabula
import os
from typing import List, Dict, Optional

class StatementParser:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.file_ext = os.path.splitext(file_path)[1].lower()

    def parse(self) -> List[Dict]:
        if self.file_ext == '.csv':
            return self._parse_csv()
        elif self.file_ext in ['.xls', '.xlsx']:
            return self._parse_excel()
        elif self.file_ext == '.pdf':
            return self._parse_pdf()
        else:
            raise ValueError(f"Unsupported file format: {self.file_ext}")

    def _parse_csv(self) -> List[Dict]:
        df = pd.read_csv(self.file_path)
        return df.to_dict(orient='records')

    def _parse_excel(self) -> List[Dict]:
        df = pd.read_excel(self.file_path)
        return df.to_dict(orient='records')

    def _parse_pdf(self) -> List[Dict]:
        """
        Attempt to extract tables from PDF using tabula-py, handling potential Java dependencies.
        Fallback to pdfplumber if tabula fails or returns empty.
        """
        try:
            # multiple_tables=True, pages='all'
            dfs = tabula.read_pdf(self.file_path, pages='all', multiple_tables=True)
            if not dfs:
                print("Tabula found no tables, trying pdfplumber...")
                return self._parse_pdf_plumber()
            
            # Merge all found tables
            combined_df = pd.concat(dfs, ignore_index=True)
            return combined_df.to_dict(orient='records')
        except Exception as e:
            print(f"Tabula parsing failed: {e}. Falling back to pdfplumber.")
            return self._parse_pdf_plumber()

    def _parse_pdf_plumber(self) -> List[Dict]:
        data = []
        with pdfplumber.open(self.file_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    # Assuming first row is header, but this is naive
                    if not table:
                        continue
                    headers = table[0]
                    for row in table[1:]:
                        if len(row) == len(headers):
                            data.append(dict(zip(headers, row)))
        return data
