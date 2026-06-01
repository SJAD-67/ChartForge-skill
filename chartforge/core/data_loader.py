"""CSV/Excel file loader with encoding detection."""
import os
import pandas as pd


class DataLoader:
    SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}

    def __init__(self):
        self._df = None
        self._filepath = None

    @property
    def row_count(self):
        return len(self._df) if self._df is not None else 0

    @property
    def column_count(self):
        return len(self._df.columns) if self._df is not None else 0

    @property
    def filepath(self):
        return self._filepath

    def load(self, filepath: str) -> pd.DataFrame:
        ext = os.path.splitext(filepath)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format: {ext}. "
                f"Supported formats: {', '.join(self.SUPPORTED_EXTENSIONS)}"
            )

        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        self._filepath = filepath

        if ext == ".csv":
            self._df = self._read_csv(filepath)
        else:
            self._df = pd.read_excel(filepath)

        return self._df

    def _read_csv(self, filepath: str) -> pd.DataFrame:
        encodings_to_try = ["utf-8", "utf-8-sig", "gbk", "gb2312", "latin-1"]
        for enc in encodings_to_try:
            try:
                return pd.read_csv(filepath, encoding=enc)
            except (UnicodeDecodeError, UnicodeError):
                continue
        raise ValueError(f"Unable to decode CSV file: {filepath}")

    def get_columns(self) -> list:
        if self._df is None:
            return []
        return list(self._df.columns)

    def get_numeric_columns(self) -> list:
        if self._df is None:
            return []
        return list(self._df.select_dtypes(include=["number"]).columns)

    def get_preview(self, rows: int = 10) -> pd.DataFrame:
        if self._df is None:
            return pd.DataFrame()
        return self._df.head(rows)

    def get_dataframe(self) -> pd.DataFrame:
        return self._df
