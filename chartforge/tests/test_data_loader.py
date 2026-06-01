"""Tests for DataLoader."""
import os
import pytest
import pandas as pd
from core.data_loader import DataLoader


FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


class TestDataLoader:
    def test_load_csv(self):
        loader = DataLoader()
        df = loader.load(os.path.join(FIXTURES, "sample.csv"))
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 5
        assert list(df.columns) == ["year", "city", "ndvi", "ndbi", "eco_index"]

    def test_load_xlsx(self):
        loader = DataLoader()
        df = loader.load(os.path.join(FIXTURES, "sample.xlsx"))
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 5
        assert "rsei" in df.columns

    def test_load_nonexistent_file_raises(self):
        loader = DataLoader()
        with pytest.raises(FileNotFoundError):
            loader.load("/nonexistent/file.csv")

    def test_get_columns(self):
        loader = DataLoader()
        loader.load(os.path.join(FIXTURES, "sample.csv"))
        cols = loader.get_columns()
        assert "year" in cols
        assert "ndvi" in cols

    def test_get_numeric_columns(self):
        loader = DataLoader()
        loader.load(os.path.join(FIXTURES, "sample.csv"))
        num_cols = loader.get_numeric_columns()
        assert "ndvi" in num_cols
        assert "city" not in num_cols  # string column

    def test_get_sample_preview(self):
        loader = DataLoader()
        loader.load(os.path.join(FIXTURES, "sample.csv"))
        preview = loader.get_preview(rows=3)
        assert len(preview) == 3

    def test_unsupported_format_raises(self):
        loader = DataLoader()
        with pytest.raises(ValueError, match="Unsupported file format"):
            loader.load("/path/to/file.unsupported")

    def test_row_count(self):
        loader = DataLoader()
        loader.load(os.path.join(FIXTURES, "sample.csv"))
        assert loader.row_count == 5

    def test_column_count(self):
        loader = DataLoader()
        loader.load(os.path.join(FIXTURES, "sample.csv"))
        assert loader.column_count == 5
