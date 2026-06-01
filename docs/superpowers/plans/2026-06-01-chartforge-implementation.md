# ChartForge Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build ChartForge — a PyQt6 desktop app that imports CSV/Excel data, configures 13 chart types, previews them in real-time, and exports publication-quality static images (PNG/SVG/TIFF/PDF).

**Architecture:** Three-layer design — GUI layer (PyQt6, 5 panels), Business Logic layer (6 core modules), Rendering layer (matplotlib/seaborn). Data flows: CSV/Excel → pandas DataFrame → ChartBuilder → matplotlib Figure → preview in GUI → export to file.

**Tech Stack:** Python 3.10+, PyQt6, pandas, matplotlib, seaborn, openpyxl, pytest

**Source spec:** `docs/superpowers/specs/2026-06-01-chartforge-design.md`

---

## File Structure

```
E:/测试项目2/chartforge/
├── main.py                    # Entry point
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main_window.py         # Assembles 3-panel layout
│   ├── data_panel.py          # Left: file drop, column list, axis mapping
│   ├── preview_panel.py       # Center: matplotlib canvas
│   ├── config_panel.py        # Right: chart type, style, export settings
│   └── toolbar.py             # Top: import/export/template buttons
├── core/
│   ├── __init__.py
│   ├── config_manager.py      # User prefs persistence (QSettings wrapper)
│   ├── data_loader.py         # CSV/Excel → pandas DataFrame
│   ├── style_manager.py       # Color palettes, fonts, grid, legend
│   ├── chart_builder.py       # 13 chart type builders
│   ├── exporter.py            # Figure → PNG/SVG/TIFF/PDF
│   └── template.py            # Chart config JSON save/load
├── resources/
│   ├── templates/             # Bundled template JSON files
│   └── fonts/                 # Bundled Chinese fonts
└── tests/
    ├── fixtures/
    │   ├── sample.csv         # Time series test data
    │   └── sample.xlsx        # Multi-column test data
    ├── test_data_loader.py
    ├── test_chart_builder.py
    ├── test_exporter.py
    ├── test_style_manager.py
    ├── test_template.py
    └── test_config_manager.py
```

---

### Task 1: Project Scaffold

**Files:**
- Create: `chartforge/requirements.txt`
- Create: `chartforge/core/__init__.py`
- Create: `chartforge/app/__init__.py`
- Create: `chartforge/main.py` (skeleton)
- Create: `chartforge/tests/__init__.py`
- Create: `chartforge/tests/fixtures/sample.csv`
- Create: `chartforge/tests/fixtures/sample.xlsx`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p chartforge/{core,app,resources/{templates,fonts},tests/fixtures}
```

- [ ] **Step 2: Write requirements.txt**

```text
PyQt6>=6.5.0
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0
openpyxl>=3.1.0
pytest>=7.0.0
```

Write to `chartforge/requirements.txt`.

- [ ] **Step 3: Write __init__.py files**

Write empty `chartforge/core/__init__.py`, `chartforge/app/__init__.py`, `chartforge/tests/__init__.py`.

- [ ] **Step 4: Write main.py skeleton**

```python
"""ChartForge — 论文图表自动生成桌面应用."""
import sys
from PyQt6.QtWidgets import QApplication


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ChartForge")
    # Main window will be connected in Task 13
    from app.main_window import MainWindow
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

Write to `chartforge/main.py`.

- [ ] **Step 5: Create test fixture CSV**

```csv
year,city,ndvi,ndbi,eco_index
2021,池州,0.62,0.18,0.74
2022,池州,0.65,0.16,0.77
2023,池州,0.68,0.14,0.81
2024,池州,0.71,0.12,0.84
2025,池州,0.73,0.11,0.86
```

Write to `chartforge/tests/fixtures/sample.csv`.

- [ ] **Step 6: Create test fixture Excel**

Use pandas to create the Excel file:

```bash
cd chartforge && python -c "
import pandas as pd
df = pd.DataFrame({
    'year': [2021, 2022, 2023, 2024, 2025],
    'city': ['池州'] * 5,
    'ndvi': [0.62, 0.65, 0.68, 0.71, 0.73],
    'ndbi': [0.18, 0.16, 0.14, 0.12, 0.11],
    'lstd': [28.5, 27.8, 27.1, 26.3, 25.6],
    'rsei': [0.58, 0.63, 0.69, 0.76, 0.82]
})
df.to_excel('tests/fixtures/sample.xlsx', index=False)
print('Excel fixture created')
"
```

- [ ] **Step 7: Install dependencies and verify**

```bash
cd chartforge && pip install -r requirements.txt
```

- [ ] **Step 8: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: project scaffold with requirements and test fixtures"
```

---

### Task 2: ConfigManager

**Files:**
- Create: `chartforge/core/config_manager.py`
- Create: `chartforge/tests/test_config_manager.py`

ConfigManager wraps QSettings to persist user preferences: window geometry, recent files, last-used export settings.

- [ ] **Step 1: Write failing tests**

```python
"""Tests for ConfigManager."""
import tempfile
import os
from PyQt6.QtCore import QSettings
from core.config_manager import ConfigManager


class TestConfigManager:
    def test_set_and_get_string(self):
        cm = ConfigManager()
        cm.set("export/dpi", "300")
        assert cm.get("export/dpi", "150") == "300"

    def test_get_default_when_key_missing(self):
        cm = ConfigManager()
        assert cm.get("nonexistent/key", "default_val") == "default_val"

    def test_set_and_get_int(self):
        cm = ConfigManager()
        cm.set("export/dpi", 300)
        assert cm.get_int("export/dpi", 150) == 300

    def test_set_and_get_bool(self):
        cm = ConfigManager()
        cm.set("ui/dark_mode", True)
        assert cm.get_bool("ui/dark_mode", False) is True

    def test_recent_files_list(self):
        cm = ConfigManager()
        cm.add_recent_file("/path/to/data.csv")
        cm.add_recent_file("/path/to/data2.xlsx")
        files = cm.get_recent_files()
        assert len(files) == 2
        assert files[0] == "/path/to/data2.xlsx"  # newest first

    def test_recent_files_max_10(self):
        cm = ConfigManager()
        for i in range(15):
            cm.add_recent_file(f"/path/file_{i}.csv")
        files = cm.get_recent_files()
        assert len(files) == 10

    def test_clear_recent_files(self):
        cm = ConfigManager()
        cm.add_recent_file("/path/to/data.csv")
        cm.clear_recent_files()
        assert cm.get_recent_files() == []
```

Write to `chartforge/tests/test_config_manager.py`.

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd chartforge && python -m pytest tests/test_config_manager.py -v
```

Expected: all FAIL (ConfigManager not implemented).

- [ ] **Step 3: Implement ConfigManager**

```python
"""User preferences persistence via QSettings."""
import json
from PyQt6.QtCore import QSettings


class ConfigManager:
    def __init__(self, org="ChartForge", app="ChartForge"):
        self._settings = QSettings(org, app)

    def set(self, key, value):
        if isinstance(value, bool):
            self._settings.setValue(key, "true" if value else "false")
        elif isinstance(value, (int, float)):
            self._settings.setValue(key, str(value))
        else:
            self._settings.setValue(key, str(value))

    def get(self, key, default=""):
        val = self._settings.value(key, str(default))
        return val if val else str(default)

    def get_int(self, key, default=0):
        val = self._settings.value(key)
        if val is None:
            return default
        try:
            return int(val)
        except (ValueError, TypeError):
            return default

    def get_bool(self, key, default=False):
        val = self._settings.value(key)
        if val is None:
            return default
        if isinstance(val, bool):
            return val
        return str(val).lower() == "true"

    def add_recent_file(self, filepath):
        files = self._read_recent_files()
        if filepath in files:
            files.remove(filepath)
        files.insert(0, filepath)
        files = files[:10]
        self._settings.setValue("recent/files", json.dumps(files))

    def get_recent_files(self):
        return self._read_recent_files()

    def clear_recent_files(self):
        self._settings.setValue("recent/files", json.dumps([]))

    def _read_recent_files(self):
        val = self._settings.value("recent/files")
        if val is None or val == "":
            return []
        try:
            return json.loads(val)
        except (json.JSONDecodeError, TypeError):
            return []
```

Write to `chartforge/core/config_manager.py`.

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd chartforge && python -m pytest tests/test_config_manager.py -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add ConfigManager with QSettings persistence"
```

---

### Task 3: DataLoader

**Files:**
- Create: `chartforge/core/data_loader.py`
- Create: `chartforge/tests/test_data_loader.py`

DataLoader reads CSV/Excel files, detects encoding, returns pandas DataFrame with column names.

- [ ] **Step 1: Write failing tests**

```python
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
```

Write to `chartforge/tests/test_data_loader.py`.

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd chartforge && python -m pytest tests/test_data_loader.py -v
```

Expected: all FAIL.

- [ ] **Step 3: Implement DataLoader**

```python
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
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        ext = os.path.splitext(filepath)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format: {ext}. "
                f"Supported formats: {', '.join(self.SUPPORTED_EXTENSIONS)}"
            )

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
```

Write to `chartforge/core/data_loader.py`.

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd chartforge && python -m pytest tests/test_data_loader.py -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add DataLoader with CSV/Excel support"
```

---

### Task 4: StyleManager

**Files:**
- Create: `chartforge/core/style_manager.py`
- Create: `chartforge/tests/test_style_manager.py`

StyleManager provides color palettes, font configuration, grid/legend defaults for academic publication charts.

- [ ] **Step 1: Write failing tests**

```python
"""Tests for StyleManager."""
import matplotlib
matplotlib.use("Agg")

from core.style_manager import StyleManager


class TestStyleManager:
    def test_get_palette_names(self):
        sm = StyleManager()
        names = sm.get_palette_names()
        assert "学术蓝" in names
        assert "自然绿" in names
        assert len(names) >= 5

    def test_get_palette_colors(self):
        sm = StyleManager()
        colors = sm.get_palette("学术蓝")
        assert isinstance(colors, list)
        assert len(colors) > 0
        assert all(c.startswith("#") for c in colors)

    def test_unknown_palette_returns_default(self):
        sm = StyleManager()
        colors = sm.get_palette("不存在的配色")
        assert isinstance(colors, list)
        assert len(colors) > 0

    def test_get_font_names(self):
        sm = StyleManager()
        fonts = sm.get_font_names()
        assert "SimSun" in fonts or "Microsoft YaHei" in fonts

    def test_apply_style_returns_dict(self):
        sm = StyleManager()
        style = sm.build_style(
            palette_name="学术蓝",
            font_size=10,
            show_grid=True,
            legend_position="best",
        )
        assert isinstance(style, dict)
        assert "palette" in style
        assert "font_size" in style
        assert style["show_grid"] is True
        assert style["legend_position"] == "best"

    def test_default_figure_size(self):
        sm = StyleManager()
        style = sm.build_style()
        assert style["figure_size"] == (6.0, 4.0)
```

Write to `chartforge/tests/test_style_manager.py`.

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd chartforge && python -m pytest tests/test_style_manager.py -v
```

Expected: all FAIL.

- [ ] **Step 3: Implement StyleManager**

```python
"""Chart style configuration: colors, fonts, grid, legend."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


class StyleManager:
    PALETTES = {
        "学术蓝": ["#1565C0", "#42A5F5", "#90CAF9", "#BBDEFB", "#E3F2FD",
                    "#0D47A1", "#1976D2", "#1E88E5", "#2196F3", "#64B5F6"],
        "自然绿": ["#2E7D32", "#66BB6A", "#A5D6A7", "#C8E6C9", "#E8F5E9",
                    "#1B5E20", "#388E3C", "#43A047", "#4CAF50", "#81C784"],
        "暖橙": ["#E65100", "#FF9800", "#FFB74D", "#FFCC80", "#FFF3E0",
                  "#BF360C", "#F57C00", "#FB8C00", "#FFA726", "#FFCC80"],
        "典雅紫": ["#4A148C", "#AB47BC", "#CE93D8", "#E1BEE7", "#F3E5F5",
                    "#311B92", "#7B1FA2", "#9C27B0", "#BA68C8", "#E1BEE7"],
        "学术红": ["#B71C1C", "#EF5350", "#EF9A9A", "#FFCDD2", "#FFEBEE",
                    "#7F0000", "#C62828", "#D32F2F", "#E53935", "#FF8A80"],
        "灰度": ["#212121", "#616161", "#9E9E9E", "#BDBDBD", "#E0E0E0",
                  "#000000", "#424242", "#757575", "#BDBDBD", "#F5F5F5"],
    }

    DEFAULT_PALETTE = "学术蓝"

    FONT_FAMILIES = {
        "zh": ["SimSun", "Microsoft YaHei", "SimHei", "KaiTi"],
        "en": ["Times New Roman", "Arial", "Helvetica"],
    }

    def get_palette_names(self):
        return list(self.PALETTES.keys())

    def get_palette(self, name=None):
        if name is None:
            name = self.DEFAULT_PALETTE
        return self.PALETTES.get(name, self.PALETTES[self.DEFAULT_PALETTE])

    def get_font_names(self):
        fonts = []
        for fam_list in self.FONT_FAMILIES.values():
            for f in fam_list:
                try:
                    from matplotlib.font_manager import findfont
                    if findfont(f, fallback_to_default=False):
                        fonts.append(f)
                except Exception:
                    pass
        if not fonts:
            fonts = ["sans-serif"]
        return fonts

    def build_style(
        self,
        palette_name=None,
        font_size=10,
        font_family=None,
        show_grid=True,
        grid_alpha=0.3,
        legend_position="best",
        figure_size=(6.0, 4.0),
        dpi=100,
    ):
        palette = self.get_palette(palette_name)

        if font_family is None:
            available = self.get_font_names()
            font_family = available[0] if available else "sans-serif"

        return {
            "palette": palette,
            "font_size": font_size,
            "font_family": font_family,
            "show_grid": show_grid,
            "grid_alpha": grid_alpha,
            "legend_position": legend_position,
            "figure_size": figure_size,
            "dpi": dpi,
        }

    def apply_to_figure(self, ax, style):
        """Apply style dict to an existing matplotlib Axes."""
        if style.get("show_grid"):
            ax.grid(True, alpha=style.get("grid_alpha", 0.3), linestyle="--")
        if style.get("legend_position") and ax.get_legend():
            ax.legend(loc=style["legend_position"], fontsize=style.get("font_size", 10))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
```

Write to `chartforge/core/style_manager.py`.

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd chartforge && python -m pytest tests/test_style_manager.py -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add StyleManager with 6 color palettes"
```

---

### Task 5: ChartBuilder — Line, Area, Bar Charts

**Files:**
- Create: `chartforge/core/chart_builder.py`
- Modify: `chartforge/tests/test_chart_builder.py` (append to existing)

ChartBuilder takes a DataFrame + chart config and returns a matplotlib Figure. This task covers time-series and bar chart types.

- [ ] **Step 1: Write tests for line, area, and bar charts**

```python
"""Tests for ChartBuilder."""
import matplotlib
matplotlib.use("Agg")
import pandas as pd
import pytest
from core.chart_builder import ChartBuilder
from core.style_manager import StyleManager

FIXTURE_DF = pd.DataFrame({
    "year": [2021, 2022, 2023, 2024, 2025],
    "city": ["池州"] * 5,
    "ndvi": [0.62, 0.65, 0.68, 0.71, 0.73],
    "ndbi": [0.18, 0.16, 0.14, 0.12, 0.11],
    "eco_index": [0.74, 0.77, 0.81, 0.84, 0.86],
})

MULTI_CITY_DF = pd.DataFrame({
    "year": [2021, 2021, 2022, 2022, 2023, 2023],
    "city": ["池州", "安庆", "池州", "安庆", "池州", "安庆"],
    "rsei": [0.58, 0.62, 0.63, 0.66, 0.69, 0.71],
})


class TestChartBuilder:
    def setup_method(self):
        self.builder = ChartBuilder()
        self.style = StyleManager().build_style()

    def test_build_line_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="line",
            x="year",
            y="ndvi",
            style=self.style,
        )
        assert fig is not None
        assert len(fig.axes) == 1

    def test_build_multi_line_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="line",
            x="year",
            y=["ndvi", "ndbi"],
            style=self.style,
        )
        assert fig is not None

    def test_build_area_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="area",
            x="year",
            y="ndvi",
            style=self.style,
        )
        assert fig is not None

    def test_build_stacked_area_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="area",
            x="year",
            y=["ndvi", "ndbi"],
            style=self.style,
            stacked=True,
        )
        assert fig is not None

    def test_build_bar_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="bar",
            x="year",
            y="ndvi",
            style=self.style,
        )
        assert fig is not None

    def test_build_grouped_bar_chart(self):
        fig = self.builder.build(
            df=MULTI_CITY_DF,
            chart_type="grouped_bar",
            x="year",
            y="rsei",
            group="city",
            style=self.style,
        )
        assert fig is not None

    def test_build_stacked_bar_chart(self):
        fig = self.builder.build(
            df=MULTI_CITY_DF,
            chart_type="stacked_bar",
            x="year",
            y="rsei",
            group="city",
            style=self.style,
        )
        assert fig is not None

    def test_invalid_chart_type_raises(self):
        with pytest.raises(ValueError, match="Unknown chart type"):
            self.builder.build(FIXTURE_DF, "invalid_type", x="year", y="ndvi")

    def test_missing_required_columns_raises(self):
        with pytest.raises(ValueError, match="not found in DataFrame"):
            self.builder.build(FIXTURE_DF, "line", x="nonexistent", y="ndvi")
```

Write to `chartforge/tests/test_chart_builder.py`.

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd chartforge && python -m pytest tests/test_chart_builder.py -v
```

Expected: all FAIL.

- [ ] **Step 3: Implement ChartBuilder (part 1)**

```python
"""Chart builder — 13 chart types from DataFrame + config → matplotlib Figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
import pandas as pd
import numpy as np


class ChartBuilder:
    CHART_TYPES = [
        "line", "area", "bar", "grouped_bar", "stacked_bar",
        "scatter", "bubble", "box", "violin", "heatmap",
        "radar", "donut", "combo",
    ]

    def build(self, df, chart_type, x=None, y=None, group=None,
              style=None, title="", xlabel="", ylabel="", **kwargs):
        if chart_type not in self.CHART_TYPES:
            raise ValueError(
                f"Unknown chart type: {chart_type}. "
                f"Available: {', '.join(self.CHART_TYPES)}"
            )

        if style is None:
            style = {}

        figsize = style.get("figure_size", (8.0, 5.0))
        dpi = style.get("dpi", 100)
        palette = style.get("palette", None)
        font_family = style.get("font_family", "sans-serif")

        plt.rcParams["font.family"] = font_family
        plt.rcParams["font.size"] = style.get("font_size", 10)

        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)

        if chart_type == "line":
            self._draw_line(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "area":
            self._draw_area(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "bar":
            self._draw_bar(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "grouped_bar":
            self._draw_grouped_bar(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "stacked_bar":
            self._draw_stacked_bar(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "scatter":
            self._draw_scatter(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "bubble":
            self._draw_bubble(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "box":
            self._draw_box(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "violin":
            self._draw_violin(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "heatmap":
            self._draw_heatmap(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "radar":
            self._draw_radar(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "donut":
            self._draw_donut(ax, df, x, y, group, palette, style, kwargs)
        elif chart_type == "combo":
            self._draw_combo(ax, df, x, y, group, palette, style, kwargs)

        self._apply_labels(ax, title, xlabel, ylabel, style)
        self._apply_style(ax, style)
        fig.tight_layout()
        return fig

    def _validate_columns(self, df, x, y):
        """Check that x and y columns exist in DataFrame."""
        for col in [x] if isinstance(x, str) else [x]:
            if col is not None and col not in df.columns:
                raise ValueError(f"Column '{col}' not found in DataFrame")
        y_cols = y if isinstance(y, list) else [y]
        for col in y_cols:
            if col is not None and col not in df.columns:
                raise ValueError(f"Column '{col}' not found in DataFrame")

    def _apply_labels(self, ax, title, xlabel, ylabel, style):
        fontsize = style.get("font_size", 10)
        if title:
            ax.set_title(title, fontsize=fontsize + 2, fontweight="bold")
        if xlabel:
            ax.set_xlabel(xlabel, fontsize=fontsize)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=fontsize)

    def _apply_style(self, ax, style):
        if style.get("show_grid"):
            ax.grid(True, alpha=style.get("grid_alpha", 0.3), linestyle="--")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # ── Line & Area ──────────────────────────────────────────

    def _draw_line(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        y_cols = y if isinstance(y, list) else [y]
        colors = palette[:len(y_cols)] if palette else None
        for i, col in enumerate(y_cols):
            color = colors[i] if colors else None
            ax.plot(df[x], df[col], marker="o", linewidth=1.5,
                    label=col, color=color)
        ax.legend(fontsize=style.get("font_size", 10) - 1)

    def _draw_area(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        y_cols = y if isinstance(y, list) else [y]
        stacked = kwargs.get("stacked", False)
        colors = palette[:len(y_cols)] if palette else None
        ax.stackplot(df[x], *[df[c] for c in y_cols],
                     labels=y_cols, colors=colors, alpha=0.7)
        ax.legend(fontsize=style.get("font_size", 10) - 1)

    # ── Bar Charts ───────────────────────────────────────────

    def _draw_bar(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        colors = palette[:len(df)] if palette else None
        ax.bar(df[x].astype(str), df[y], color=colors or palette[0])

    def _draw_grouped_bar(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        if group is None:
            return self._draw_bar(ax, df, x, y, group, palette, style, kwargs)
        groups = df[group].unique()
        x_vals = df[x].unique()
        n_groups = len(groups)
        width = 0.8 / n_groups
        x_idx = np.arange(len(x_vals))
        for i, g in enumerate(groups):
            subset = df[df[group] == g]
            vals = [subset[subset[x] == xv][y].values[0]
                    if xv in subset[x].values else 0
                    for xv in x_vals]
            color = palette[i] if palette and i < len(palette) else None
            ax.bar(x_idx + i * width, vals, width, label=str(g), color=color)
        ax.set_xticks(x_idx + width * (n_groups - 1) / 2)
        ax.set_xticklabels([str(v) for v in x_vals])
        ax.legend(fontsize=style.get("font_size", 10) - 1)

    def _draw_stacked_bar(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        if group is None:
            return self._draw_bar(ax, df, x, y, group, palette, style, kwargs)
        groups = df[group].unique()
        x_vals = df[x].unique()
        bottom = np.zeros(len(x_vals))
        for i, g in enumerate(groups):
            subset = df[df[group] == g]
            vals = [subset[subset[x] == xv][y].values[0]
                    if xv in subset[x].values else 0
                    for xv in x_vals]
            color = palette[i] if palette and i < len(palette) else None
            ax.bar([str(v) for v in x_vals], vals, bottom=bottom,
                   label=str(g), color=color)
            bottom += np.array(vals)
        ax.legend(fontsize=style.get("font_size", 10) - 1)
```

Write to `chartforge/core/chart_builder.py` (this is part 1 — remaining chart types go in Task 6).

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd chartforge && python -m pytest tests/test_chart_builder.py -v
```

Expected: 9/10 PASS (scatter/bubble/box/violin/heatmap/radar/donut/combo will fail since not yet implemented — the invalid type test will pass).

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add ChartBuilder with line, area, and bar chart types"
```

---

### Task 6: ChartBuilder — Scatter, Box, Violin, Heatmap, Radar, Donut, Combo

**Files:**
- Modify: `chartforge/core/chart_builder.py` (append remaining chart methods)
- Modify: `chartforge/tests/test_chart_builder.py` (append tests)

- [ ] **Step 1: Append tests for remaining chart types**

```python
    def test_build_scatter_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="scatter",
            x="ndvi",
            y="ndbi",
            style=self.style,
        )
        assert fig is not None

    def test_build_bubble_chart(self):
        df = FIXTURE_DF.copy()
        fig = self.builder.build(
            df=df,
            chart_type="bubble",
            x="ndvi",
            y="ndbi",
            size="eco_index",
            style=self.style,
        )
        assert fig is not None

    def test_build_box_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="box",
            y=["ndvi", "ndbi", "eco_index"],
            style=self.style,
        )
        assert fig is not None

    def test_build_violin_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="violin",
            y=["ndvi", "ndbi", "eco_index"],
            style=self.style,
        )
        assert fig is not None

    def test_build_heatmap_chart(self):
        corr_df = FIXTURE_DF[["ndvi", "ndbi", "eco_index"]]
        fig = self.builder.build(
            df=corr_df,
            chart_type="heatmap",
            style=self.style,
        )
        assert fig is not None

    def test_build_radar_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="radar",
            x="year",
            y=["ndvi", "ndbi", "eco_index"],
            style=self.style,
        )
        assert fig is not None

    def test_build_donut_chart(self):
        summary_df = FIXTURE_DF.groupby("city")["eco_index"].mean().reset_index()
        fig = self.builder.build(
            df=summary_df,
            chart_type="donut",
            x="city",
            y="eco_index",
            style=self.style,
        )
        assert fig is not None

    def test_build_combo_chart(self):
        fig = self.builder.build(
            df=FIXTURE_DF,
            chart_type="combo",
            x="year",
            y=["ndvi", "eco_index"],
            style=self.style,
        )
        assert fig is not None
```

Append to `chartforge/tests/test_chart_builder.py` (inside the TestChartBuilder class, after the existing tests).

- [ ] **Step 2: Run tests to verify they fail for new types**

```bash
cd chartforge && python -m pytest tests/test_chart_builder.py::TestChartBuilder::test_build_scatter_chart -v
```

Expected: FAIL with ValueError (scatter not yet handled — actually, the build method will get to scatter and call _draw_scatter which doesn't exist yet, causing AttributeError).

- [ ] **Step 3: Implement remaining chart methods**

Append to `chartforge/core/chart_builder.py` (add these methods inside the ChartBuilder class, after `_draw_stacked_bar`):

```python
    # ── Scatter & Bubble ─────────────────────────────────────

    def _draw_scatter(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        if group and group in df.columns:
            for i, g in enumerate(df[group].unique()):
                subset = df[df[group] == g]
                color = palette[i] if palette and i < len(palette) else None
                ax.scatter(subset[x], subset[y], label=str(g),
                           color=color, alpha=0.7, s=40)
            ax.legend(fontsize=style.get("font_size", 10) - 1)
        else:
            ax.scatter(df[x], df[y], color=palette[0] if palette else None,
                       alpha=0.7, s=40)

    def _draw_bubble(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        size_col = kwargs.get("size")
        if size_col and size_col in df.columns:
            sizes = df[size_col] * 200 / df[size_col].max()
        else:
            sizes = 80
        ax.scatter(df[x], df[y], s=sizes, color=palette[0] if palette else None,
                   alpha=0.6, edgecolors="white", linewidth=0.5)

    # ── Statistical Charts ───────────────────────────────────

    def _draw_box(self, ax, df, x, y, group, palette, style, kwargs):
        y_cols = y if isinstance(y, list) else [y]
        data = [df[c].dropna() for c in y_cols]
        bp = ax.boxplot(data, labels=y_cols, patch_artist=True)
        for i, patch in enumerate(bp["boxes"]):
            if palette and i < len(palette):
                patch.set_facecolor(palette[i])

    def _draw_violin(self, ax, df, x, y, group, palette, style, kwargs):
        y_cols = y if isinstance(y, list) else [y]
        data = [df[c].dropna().values for c in y_cols]
        vp = ax.violinplot(data, showmeans=True, showmedians=True)
        for i, body in enumerate(vp["bodies"]):
            if palette and i < len(palette):
                body.set_facecolor(palette[i])
                body.set_alpha(0.6)
        ax.set_xticks(range(1, len(y_cols) + 1))
        ax.set_xticklabels(y_cols)

    # ── Heatmap ──────────────────────────────────────────────

    def _draw_heatmap(self, ax, df, x, y, group, palette, style, kwargs):
        numeric_df = df.select_dtypes(include=[np.number])
        corr = numeric_df.corr()
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
                    center=0, square=True, linewidths=0.5, ax=ax,
                    cbar_kws={"shrink": 0.8})

    # ── Radar ────────────────────────────────────────────────

    def _draw_radar(self, ax, df, x, y, group, palette, style, kwargs):
        y_cols = y if isinstance(y, list) else [y]
        categories = y_cols
        N = len(categories)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]  # close the circle

        ax = plt.gca()
        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories)

        x_vals = df[x].unique() if x and x in df.columns else [None]
        for i, xv in enumerate(x_vals):
            if xv is not None:
                row = df[df[x] == xv]
            else:
                row = df
            values = [row[c].values[0] if c in row.columns else 0
                      for c in y_cols]
            values += values[:1]
            color = palette[i] if palette and i < len(palette) else palette[0]
            ax.plot(angles, values, "o-", linewidth=1.5, color=color,
                    label=str(xv) if xv is not None else "")
            ax.fill(angles, values, alpha=0.15, color=color)
        if x_vals[0] is not None:
            ax.legend(fontsize=style.get("font_size", 10) - 1)

    # ── Donut ────────────────────────────────────────────────

    def _draw_donut(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        labels = df[x].astype(str).tolist()
        values = df[y].tolist()
        wedges, texts = ax.pie(
            values, labels=labels, colors=palette[:len(labels)],
            startangle=90, pctdistance=0.85,
        )
        # Create donut hole
        centre_circle = plt.Circle((0, 0), 0.55, fc="white")
        ax.add_artist(centre_circle)
        # Add percentage labels
        total = sum(values)
        for i, (wedge, val) in enumerate(zip(wedges, values)):
            pct = val / total * 100
            angle = (wedge.theta2 - wedge.theta1) / 2 + wedge.theta1
            x_pos = 0.7 * np.cos(np.radians(angle))
            y_pos = 0.7 * np.sin(np.radians(angle))
            ax.text(x_pos, y_pos, f"{pct:.1f}%", ha="center", va="center",
                    fontsize=style.get("font_size", 10) - 1, fontweight="bold")
        ax.set_aspect("equal")

    # ── Combo (Bar + Line, dual Y-axis) ───────────────────────

    def _draw_combo(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        y_cols = y if isinstance(y, list) else [y]
        if len(y_cols) < 2:
            self._draw_bar(ax, df, x, y_cols[0], group, palette, style, kwargs)
            return

        # First Y column → bars (left axis)
        ax.bar(df[x].astype(str), df[y_cols[0]],
               color=palette[0] if palette else None,
               alpha=0.7, label=y_cols[0])

        # Second Y column → line (right axis)
        ax2 = ax.twinx()
        ax2.plot(df[x].astype(str), df[y_cols[1]],
                 color=palette[1] if palette and len(palette) > 1 else "red",
                 marker="s", linewidth=2, label=y_cols[1])

        # Merge legends
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2,
                  fontsize=style.get("font_size", 10) - 1)
```

- [ ] **Step 4: Run all ChartBuilder tests**

```bash
cd chartforge && python -m pytest tests/test_chart_builder.py -v
```

Expected: all 17 tests PASS.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: complete ChartBuilder with all 13 chart types"
```

---

### Task 7: ExportEngine

**Files:**
- Create: `chartforge/core/exporter.py`
- Create: `chartforge/tests/test_exporter.py`

ExportEngine saves matplotlib Figures to PNG/SVG/TIFF/PDF with configurable DPI and dimensions.

- [ ] **Step 1: Write tests for ExportEngine**

```python
"""Tests for ExportEngine."""
import os
import tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest
from core.exporter import ExportEngine


class TestExportEngine:
    def setup_method(self):
        self.exporter = ExportEngine()
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.ax.plot([1, 2, 3], [4, 5, 6])
        self.tmpdir = tempfile.mkdtemp()

    def test_export_png(self):
        path = os.path.join(self.tmpdir, "test.png")
        result = self.exporter.export(self.fig, path, dpi=150)
        assert result == path
        assert os.path.exists(path)
        assert os.path.getsize(path) > 0

    def test_export_svg(self):
        path = os.path.join(self.tmpdir, "test.svg")
        result = self.exporter.export(self.fig, path)
        assert os.path.exists(result)

    def test_export_tiff(self):
        path = os.path.join(self.tmpdir, "test.tiff")
        result = self.exporter.export(self.fig, path, dpi=150)
        assert os.path.exists(result)

    def test_export_pdf(self):
        path = os.path.join(self.tmpdir, "test.pdf")
        result = self.exporter.export(self.fig, path)
        assert os.path.exists(result)

    def test_export_creates_directory(self):
        path = os.path.join(self.tmpdir, "subdir", "test.png")
        result = self.exporter.export(self.fig, path, dpi=72)
        assert os.path.exists(result)

    def test_export_with_transparent_background(self):
        path = os.path.join(self.tmpdir, "transparent.png")
        self.exporter.export(self.fig, path, transparent=True)
        assert os.path.exists(path)

    def test_export_with_custom_size(self):
        path = os.path.join(self.tmpdir, "custom.png")
        self.fig.set_size_inches(10, 8)
        self.exporter.export(self.fig, path, dpi=150)
        assert os.path.exists(path)

    def test_unsupported_format_raises(self):
        path = os.path.join(self.tmpdir, "test.xyz")
        with pytest.raises(ValueError, match="Unsupported export format"):
            self.exporter.export(self.fig, path)

    def teardown_method(self):
        plt.close(self.fig)
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)
```

Write to `chartforge/tests/test_exporter.py`.

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd chartforge && python -m pytest tests/test_exporter.py -v
```

Expected: all FAIL.

- [ ] **Step 3: Implement ExportEngine**

```python
"""Figure exporter — matplotlib Figure → PNG/SVG/TIFF/PDF."""
import os
import matplotlib
matplotlib.use("Agg")


class ExportEngine:
    FORMAT_CONFIG = {
        ".png": {"format": "png", "pil_kwargs": {}},
        ".svg": {"format": "svg", "pil_kwargs": {}},
        ".tiff": {"format": "tiff", "pil_kwargs": {"compression": "lzw"}},
        ".tif": {"format": "tiff", "pil_kwargs": {"compression": "lzw"}},
        ".pdf": {"format": "pdf", "pil_kwargs": {}},
    }

    def export(self, fig, filepath, dpi=300, transparent=False):
        ext = os.path.splitext(filepath)[1].lower()
        if ext not in self.FORMAT_CONFIG:
            raise ValueError(
                f"Unsupported export format: {ext}. "
                f"Supported: {', '.join(self.FORMAT_CONFIG.keys())}"
            )

        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)

        save_kwargs = {
            "dpi": dpi,
            "bbox_inches": "tight",
            "pad_inches": 0.1,
        }

        if ext == ".png" and transparent:
            save_kwargs["transparent"] = True

        fig.savefig(filepath, **save_kwargs)
        return filepath
```

Write to `chartforge/core/exporter.py`.

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd chartforge && python -m pytest tests/test_exporter.py -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add ExportEngine for PNG/SVG/TIFF/PDF export"
```

---

### Task 8: TemplateEngine

**Files:**
- Create: `chartforge/core/template.py`
- Create: `chartforge/tests/test_template.py`

TemplateEngine saves/loads chart configurations as JSON files.

- [ ] **Step 1: Write tests**

```python
"""Tests for TemplateEngine."""
import os
import tempfile
import json
import pytest
from core.template import TemplateEngine


class TestTemplateEngine:
    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp()
        self.engine = TemplateEngine(templates_dir=self.tmpdir)

    def test_save_and_load_template(self):
        config = {
            "chart_type": "line",
            "x": "year",
            "y": ["ndvi"],
            "style": {"palette_name": "学术蓝"},
        }
        self.engine.save("test_template", config)
        loaded = self.engine.load("test_template")
        assert loaded["chart_type"] == "line"
        assert loaded["x"] == "year"

    def test_list_templates(self):
        self.engine.save("t1", {"chart_type": "bar"})
        self.engine.save("t2", {"chart_type": "line"})
        names = self.engine.list_templates()
        assert "t1" in names
        assert "t2" in names

    def test_delete_template(self):
        self.engine.save("to_delete", {"chart_type": "bar"})
        assert self.engine.delete("to_delete") is True
        assert "to_delete" not in self.engine.list_templates()

    def test_delete_nonexistent_returns_false(self):
        assert self.engine.delete("nonexistent") is False

    def test_load_nonexistent_raises(self):
        with pytest.raises(FileNotFoundError):
            self.engine.load("nonexistent")

    def test_overwrite_template(self):
        self.engine.save("overwrite", {"version": 1})
        self.engine.save("overwrite", {"version": 2})
        loaded = self.engine.load("overwrite")
        assert loaded["version"] == 2

    def test_template_extension_added(self):
        self.engine.save("mytemplate", {"chart_type": "bar"})
        files = os.listdir(self.tmpdir)
        assert any(f.startswith("mytemplate") and f.endswith(".json") for f in files)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)
```

Write to `chartforge/tests/test_template.py`.

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd chartforge && python -m pytest tests/test_template.py -v
```

Expected: all FAIL.

- [ ] **Step 3: Implement TemplateEngine**

```python
"""Template engine — chart config JSON save/load."""
import os
import json


class TemplateEngine:
    def __init__(self, templates_dir=None):
        if templates_dir is None:
            templates_dir = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "resources", "templates"
            )
        self._dir = templates_dir
        os.makedirs(self._dir, exist_ok=True)

    def _path(self, name):
        safe_name = "".join(c for c in name if c.isalnum() or c in "_- ")
        return os.path.join(self._dir, f"{safe_name}.json")

    def save(self, name, config):
        path = self._path(name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

    def load(self, name):
        path = self._path(name)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Template not found: {name}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_templates(self):
        if not os.path.exists(self._dir):
            return []
        return [
            os.path.splitext(f)[0]
            for f in os.listdir(self._dir)
            if f.endswith(".json")
        ]

    def delete(self, name):
        path = self._path(name)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False
```

Write to `chartforge/core/template.py`.

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd chartforge && python -m pytest tests/test_template.py -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add TemplateEngine for chart config save/load"
```

---

### Task 9: GUI — MainWindow + Toolbar

**Files:**
- Create: `chartforge/app/main_window.py`
- Create: `chartforge/app/toolbar.py`

MainWindow sets up the QMainWindow with menu bar, 3-panel splitter layout, and status bar. Toolbar provides top action buttons.

- [ ] **Step 1: Implement Toolbar**

```python
"""Top toolbar with import/export/template buttons."""
from PyQt6.QtWidgets import QToolBar, QWidget
from PyQt6.QtGui import QAction
from PyQt6.QtCore import pyqtSignal


class ChartForgeToolbar(QToolBar):
    import_triggered = pyqtSignal()
    export_triggered = pyqtSignal()
    save_template_triggered = pyqtSignal()
    load_template_triggered = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__("工具栏", parent)
        self.setMovable(False)
        self._setup_actions()

    def _setup_actions(self):
        import_action = QAction("📂 导入数据", self)
        import_action.triggered.connect(self.import_triggered.emit)
        self.addAction(import_action)

        save_tpl_action = QAction("💾 保存模板", self)
        save_tpl_action.triggered.connect(self.save_template_triggered.emit)
        self.addAction(save_tpl_action)

        load_tpl_action = QAction("📋 加载模板", self)
        load_tpl_action.triggered.connect(self.load_template_triggered.emit)
        self.addAction(load_tpl_action)

        self.addSeparator()

        export_action = QAction("🖼 导出图片", self)
        export_action.triggered.connect(self.export_triggered.emit)
        self.addAction(export_action)
```

Write to `chartforge/app/toolbar.py`.

- [ ] **Step 2: Implement MainWindow skeleton**

```python
"""Main window — assembles 3-panel layout with toolbar and status bar."""
from PyQt6.QtWidgets import (
    QMainWindow, QSplitter, QStatusBar, QMessageBox,
)
from PyQt6.QtCore import Qt, QTimer
from app.toolbar import ChartForgeToolbar
from app.data_panel import DataPanel
from app.preview_panel import PreviewPanel
from app.config_panel import ConfigPanel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ChartForge — 论文图表自动生成")
        self.setMinimumSize(1100, 650)
        self.resize(1280, 750)

        self._data_loader = None
        self._chart_builder = None
        self._style_manager = None
        self._template_engine = None
        self._exporter = None

        self._setup_ui()
        self._init_core_modules()
        self._connect_signals()

    def _setup_ui(self):
        # Toolbar
        self.toolbar = ChartForgeToolbar(self)
        self.addToolBar(self.toolbar)

        # Central splitter with 3 panels
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.data_panel = DataPanel()
        splitter.addWidget(self.data_panel)

        self.preview_panel = PreviewPanel()
        splitter.addWidget(self.preview_panel)

        self.config_panel = ConfigPanel()
        splitter.addWidget(self.config_panel)

        # Proportional sizes: 220 / stretch / 280
        splitter.setSizes([220, 780, 280])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 0)

        self.setCentralWidget(splitter)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("🟢 就绪 — 请导入 CSV 或 Excel 数据文件")

        # Menu bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu("文件(&F)")
        file_menu.addAction("导入数据...", self._on_import)
        file_menu.addAction("导出图片...", self._on_export)
        file_menu.addSeparator()
        file_menu.addAction("退出", self.close)

        template_menu = menubar.addMenu("模板(&T)")
        template_menu.addAction("保存当前配置为模板...", self._on_save_template)
        template_menu.addAction("加载模板...", self._on_load_template)

        help_menu = menubar.addMenu("帮助(&H)")
        help_menu.addAction("关于 ChartForge", self._on_about)

    def _init_core_modules(self):
        from core.data_loader import DataLoader
        from core.chart_builder import ChartBuilder
        from core.style_manager import StyleManager
        from core.template import TemplateEngine
        from core.exporter import ExportEngine
        from core.config_manager import ConfigManager

        self._data_loader = DataLoader()
        self._chart_builder = ChartBuilder()
        self._style_manager = StyleManager()
        self._template_engine = TemplateEngine()
        self._exporter = ExportEngine()
        self._config_manager = ConfigManager()

        # Pass to panels
        self.data_panel.set_data_loader(self._data_loader)
        self.config_panel.set_style_manager(self._style_manager)

        # Populate template list in config panel
        templates = self._template_engine.list_templates()
        self.config_panel.set_template_list(templates)

    def _connect_signals(self):
        self.toolbar.import_triggered.connect(self._on_import)
        self.toolbar.export_triggered.connect(self._on_export)
        self.toolbar.save_template_triggered.connect(self._on_save_template)
        self.toolbar.load_template_triggered.connect(self._on_load_template)

        # Debounced refresh: config change → rebuild chart → preview
        self._refresh_timer = QTimer()
        self._refresh_timer.setSingleShot(True)
        self._refresh_timer.setInterval(300)  # 300ms debounce
        self._refresh_timer.timeout.connect(self._refresh_chart)

        self.config_panel.config_changed.connect(self._on_config_changed)
        self.data_panel.data_loaded.connect(self._on_data_loaded)

    def _on_import(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "导入数据", "",
            "数据文件 (*.csv *.xlsx *.xls);;CSV (*.csv);;Excel (*.xlsx *.xls)"
        )
        if path:
            try:
                self._data_loader.load(path)
                self.data_panel.on_data_loaded()
                self.status_bar.showMessage(
                    f"✅ 已加载: {path}  |  "
                    f"{self._data_loader.row_count} 行 × {self._data_loader.column_count} 列"
                )
                self._config_manager.add_recent_file(path)
            except Exception as e:
                QMessageBox.critical(self, "导入失败", str(e))

    def _on_export(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self, "导出图片", "chart.png",
            "PNG (*.png);;SVG (*.svg);;TIFF (*.tiff);;PDF (*.pdf)"
        )
        if path:
            try:
                fig = self.preview_panel.get_current_figure()
                if fig is None:
                    QMessageBox.warning(self, "提示", "请先生成图表后再导出")
                    return
                dpi = self.config_panel.get_export_dpi()
                self._exporter.export(fig, path, dpi=dpi)
                self.status_bar.showMessage(f"✅ 已导出: {path}")
            except Exception as e:
                QMessageBox.critical(self, "导出失败", str(e))

    def _on_save_template(self):
        from PyQt6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, "保存模板", "模板名称:")
        if ok and name:
            config = self.config_panel.get_current_config()
            self._template_engine.save(name, config)
            self.config_panel.set_template_list(
                self._template_engine.list_templates()
            )
            self.status_bar.showMessage(f"💾 模板已保存: {name}")

    def _on_load_template(self):
        from PyQt6.QtWidgets import QInputDialog, QMessageBox
        templates = self._template_engine.list_templates()
        if not templates:
            QMessageBox.information(self, "提示", "没有已保存的模板")
            return
        name, ok = QInputDialog.getItem(
            self, "加载模板", "选择模板:", templates, 0, False
        )
        if ok and name:
            config = self._template_engine.load(name)
            self.config_panel.apply_config(config)
            self.status_bar.showMessage(f"📋 模板已加载: {name}")

    def _on_about(self):
        QMessageBox.about(
            self, "关于 ChartForge",
            "ChartForge v1.0\n\n论文图表自动生成工具\n"
            "支持 13 种图表类型，导出 PNG/SVG/TIFF/PDF\n\n"
            "适用领域：生态环境评价、地理学、遥感科学"
        )

    def _on_data_loaded(self):
        self._schedule_refresh()

    def _on_config_changed(self):
        self._schedule_refresh()

    def _schedule_refresh(self):
        self._refresh_timer.stop()
        self._refresh_timer.start()

    def _refresh_chart(self):
        df = self._data_loader.get_dataframe()
        if df is None or df.empty:
            return
        try:
            config = self.config_panel.get_current_config()
            style = self._style_manager.build_style(
                palette_name=config.get("palette_name"),
                font_size=config.get("font_size", 10),
                show_grid=config.get("show_grid", True),
                legend_position=config.get("legend_position", "best"),
            )
            fig = self._chart_builder.build(
                df=df,
                chart_type=config.get("chart_type", "line"),
                x=config.get("x_column"),
                y=config.get("y_columns"),
                group=config.get("group_column"),
                style=style,
                title=config.get("title", ""),
                xlabel=config.get("xlabel", ""),
                ylabel=config.get("ylabel", ""),
            )
            self.preview_panel.set_figure(fig)
        except Exception as e:
            self.status_bar.showMessage(f"⚠ 渲染错误: {e}")
```

Write to `chartforge/app/main_window.py`.

- [ ] **Step 3: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add MainWindow and Toolbar"
```

---

### Task 10: GUI — DataPanel

**Files:**
- Create: `chartforge/app/data_panel.py`

- [ ] **Step 1: Implement DataPanel**

```python
"""Left panel: file drop zone, column list, axis mapping."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, QComboBox,
    QGroupBox, QPushButton,
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QDragEnterEvent, QDropEvent


class DataPanel(QWidget):
    data_loaded = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(200)
        self.setMaximumWidth(300)
        self._loader = None
        self._setup_ui()

    def set_data_loader(self, loader):
        self._loader = loader

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Drop zone
        drop_label = QLabel("📂 拖拽 CSV / Excel 到此处\n或使用菜单栏「导入数据」")
        drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                border-radius: 8px;
                padding: 20px;
                color: #888;
                background: #fafafa;
            }
        """)
        drop_label.setMinimumHeight(70)
        drop_label.setAcceptDrops(True)
        drop_label.dragEnterEvent = self._drag_enter
        drop_label.dropEvent = self._drop
        layout.addWidget(drop_label)

        # Column list
        col_group = QGroupBox("列名")
        col_layout = QVBoxLayout(col_group)
        self.column_list = QListWidget()
        self.column_list.setMaximumHeight(120)
        col_layout.addWidget(self.column_list)
        layout.addWidget(col_group)

        # Axis mapping
        map_group = QGroupBox("坐标轴映射")
        map_layout = QVBoxLayout(map_group)

        map_layout.addWidget(QLabel("X 轴"))
        self.x_combo = QComboBox()
        self.x_combo.currentTextChanged.connect(self._emit_data_loaded)
        map_layout.addWidget(self.x_combo)

        map_layout.addWidget(QLabel("Y 轴（可多选）"))
        self.y_list = QListWidget()
        self.y_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.y_list.setMaximumHeight(80)
        self.y_list.itemSelectionChanged.connect(self._emit_data_loaded)
        map_layout.addWidget(self.y_list)

        map_layout.addWidget(QLabel("分组（可选）"))
        self.group_combo = QComboBox()
        self.group_combo.addItem("(无)", None)
        self.group_combo.currentTextChanged.connect(self._emit_data_loaded)
        map_layout.addWidget(self.group_combo)

        layout.addWidget(map_group)
        layout.addStretch()

    def on_data_loaded(self):
        if self._loader is None:
            return
        columns = self._loader.get_columns()
        # Update column list
        self.column_list.clear()
        self.column_list.addItems(columns)
        # Update combos
        self.x_combo.clear()
        self.x_combo.addItems(columns)
        self.y_list.clear()
        self.y_list.addItems(columns)
        self.group_combo.clear()
        self.group_combo.addItem("(无)", None)
        self.group_combo.addItems(columns)
        self.data_loaded.emit()

    def get_x_column(self):
        return self.x_combo.currentText() if self.x_combo.count() > 0 else None

    def get_y_columns(self):
        selected = self.y_list.selectedItems()
        return [item.text() for item in selected] if selected else None

    def get_group_column(self):
        text = self.group_combo.currentText()
        return text if text and text != "(无)" else None

    def _drag_enter(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def _drop(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            filepath = urls[0].toLocalFile()
            # Signal MainWindow to load; it's connected via MainWindow._on_import
            # We delegate by finding the parent MainWindow
            main_win = self.window()
            if hasattr(main_win, '_data_loader'):
                try:
                    main_win._data_loader.load(filepath)
                    self.on_data_loaded()
                    main_win.status_bar.showMessage(
                        f"✅ 已加载: {filepath}  |  "
                        f"{main_win._data_loader.row_count} 行 × "
                        f"{main_win._data_loader.column_count} 列"
                    )
                    main_win._config_manager.add_recent_file(filepath)
                except Exception as e:
                    from PyQt6.QtWidgets import QMessageBox
                    QMessageBox.critical(self, "导入失败", str(e))

    def _emit_data_loaded(self):
        self.data_loaded.emit()
```

Write to `chartforge/app/data_panel.py`.

- [ ] **Step 2: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add DataPanel with drag-drop and axis mapping"
```

---

### Task 11: GUI — PreviewPanel

**Files:**
- Create: `chartforge/app/preview_panel.py`

- [ ] **Step 1: Implement PreviewPanel**

```python
"""Center panel: embeds matplotlib Figure in PyQt for real-time preview."""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy
from PyQt6.QtCore import Qt
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class PreviewPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_figure = None
        self._canvas = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        self._placeholder = QLabel("📈 图表预览区\n导入数据后将在此实时渲染")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setStyleSheet("color: #aaa; font-size: 14px;")
        layout.addWidget(self._placeholder)

    def set_figure(self, fig):
        """Replace the displayed figure with a new one."""
        self._current_figure = fig

        # Remove old canvas
        if self._canvas:
            self.layout().removeWidget(self._canvas)
            self._canvas.deleteLater()
            self._canvas = None

        # Hide placeholder
        self._placeholder.setVisible(False)

        # Create new canvas
        self._canvas = FigureCanvas(fig)
        self._canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.layout().addWidget(self._canvas)
        self._canvas.draw()

    def get_current_figure(self):
        return self._current_figure

    def clear(self):
        if self._canvas:
            self.layout().removeWidget(self._canvas)
            self._canvas.deleteLater()
            self._canvas = None
        self._current_figure = None
        self._placeholder.setVisible(True)
```

Write to `chartforge/app/preview_panel.py`.

- [ ] **Step 2: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add PreviewPanel with matplotlib canvas embedding"
```

---

### Task 12: GUI — ConfigPanel

**Files:**
- Create: `chartforge/app/config_panel.py`

- [ ] **Step 1: Implement ConfigPanel**

```python
"""Right panel: chart type, color palette, labels, export settings."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QComboBox, QGroupBox,
    QSpinBox, QDoubleSpinBox, QCheckBox, QLineEdit, QPushButton,
    QScrollArea,
)
from PyQt6.QtCore import pyqtSignal


class ConfigPanel(QWidget):
    config_changed = pyqtSignal()

    CHART_TYPES = {
        "时空变化": [
            ("line", "📈 折线图"),
            ("area", "📉 面积图"),
        ],
        "统计对比": [
            ("bar", "📊 柱状图"),
            ("grouped_bar", "📊 分组柱状"),
            ("stacked_bar", "📊 堆叠柱状"),
            ("box", "📦 箱线图"),
            ("violin", "🎻 小提琴图"),
            ("radar", "🕸 雷达图"),
            ("donut", "🍩 环图"),
        ],
        "相关性分析": [
            ("scatter", "⬤ 散点图"),
            ("bubble", "🫧 气泡图"),
            ("heatmap", "🔥 热力图"),
        ],
        "综合展示": [
            ("combo", "🔗 组合图"),
        ],
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(240)
        self.setMaximumWidth(320)
        self._style_manager = None
        self._setup_ui()

    def set_style_manager(self, sm):
        self._style_manager = sm
        if sm:
            self.palette_combo.clear()
            self.palette_combo.addItems(sm.get_palette_names())

    def set_template_list(self, names):
        pass  # Templates handled via MainWindow dialogs

    def _setup_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Chart type
        type_group = QGroupBox("📈 图表类型")
        type_layout = QVBoxLayout(type_group)
        self.chart_type_combo = QComboBox()
        for category, types in self.CHART_TYPES.items():
            for type_id, type_label in types:
                self.chart_type_combo.addItem(type_label, type_id)
        self.chart_type_combo.currentIndexChanged.connect(self.config_changed.emit)
        type_layout.addWidget(self.chart_type_combo)
        layout.addWidget(type_group)

        # Style
        style_group = QGroupBox("🎨 样式设置")
        style_layout = QVBoxLayout(style_group)

        style_layout.addWidget(QLabel("配色方案"))
        self.palette_combo = QComboBox()
        self.palette_combo.currentTextChanged.connect(self.config_changed.emit)
        style_layout.addWidget(self.palette_combo)

        style_layout.addWidget(QLabel("字号"))
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(6, 24)
        self.font_size_spin.setValue(10)
        self.font_size_spin.valueChanged.connect(self.config_changed.emit)
        style_layout.addWidget(self.font_size_spin)

        style_layout.addWidget(QLabel("图例位置"))
        self.legend_combo = QComboBox()
        self.legend_combo.addItems(["best", "upper right", "upper left",
                                     "lower right", "lower left", "right"])
        self.legend_combo.currentTextChanged.connect(self.config_changed.emit)
        style_layout.addWidget(self.legend_combo)

        self.grid_check = QCheckBox("显示网格")
        self.grid_check.setChecked(True)
        self.grid_check.toggled.connect(self.config_changed.emit)
        style_layout.addWidget(self.grid_check)

        layout.addWidget(style_group)

        # Labels
        label_group = QGroupBox("🏷 标注")
        label_layout = QVBoxLayout(label_group)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("图表标题")
        self.title_edit.textChanged.connect(self.config_changed.emit)
        label_layout.addWidget(QLabel("标题"))
        label_layout.addWidget(self.title_edit)

        self.xlabel_edit = QLineEdit()
        self.xlabel_edit.setPlaceholderText("X 轴标签")
        self.xlabel_edit.textChanged.connect(self.config_changed.emit)
        label_layout.addWidget(QLabel("X 轴标签"))
        label_layout.addWidget(self.xlabel_edit)

        self.ylabel_edit = QLineEdit()
        self.ylabel_edit.setPlaceholderText("Y 轴标签")
        self.ylabel_edit.textChanged.connect(self.config_changed.emit)
        label_layout.addWidget(QLabel("Y 轴标签"))
        label_layout.addWidget(self.ylabel_edit)

        layout.addWidget(label_group)

        # Export settings
        export_group = QGroupBox("📤 导出设置")
        export_layout = QVBoxLayout(export_group)

        export_layout.addWidget(QLabel("DPI"))
        self.dpi_combo = QComboBox()
        self.dpi_combo.addItems(["300", "600", "1200"])
        self.dpi_combo.setCurrentText("300")
        export_layout.addWidget(self.dpi_combo)

        layout.addWidget(export_group)
        layout.addStretch()

        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def get_current_config(self):
        return {
            "chart_type": self.chart_type_combo.currentData(),
            "palette_name": self.palette_combo.currentText(),
            "font_size": self.font_size_spin.value(),
            "show_grid": self.grid_check.isChecked(),
            "legend_position": self.legend_combo.currentText(),
            "title": self.title_edit.text(),
            "xlabel": self.xlabel_edit.text(),
            "ylabel": self.ylabel_edit.text(),
            # These are filled from DataPanel in MainWindow._refresh_chart:
            "x_column": None,
            "y_columns": None,
            "group_column": None,
        }

    def apply_config(self, config):
        """Load a saved template config into the UI widgets."""
        idx = self.chart_type_combo.findData(config.get("chart_type", "line"))
        if idx >= 0:
            self.chart_type_combo.setCurrentIndex(idx)
        idx = self.palette_combo.findText(config.get("palette_name", ""))
        if idx >= 0:
            self.palette_combo.setCurrentIndex(idx)
        self.font_size_spin.setValue(config.get("font_size", 10))
        self.grid_check.setChecked(config.get("show_grid", True))
        idx = self.legend_combo.findText(config.get("legend_position", "best"))
        if idx >= 0:
            self.legend_combo.setCurrentIndex(idx)
        self.title_edit.setText(config.get("title", ""))
        self.xlabel_edit.setText(config.get("xlabel", ""))
        self.ylabel_edit.setText(config.get("ylabel", ""))

    def get_export_dpi(self):
        return int(self.dpi_combo.currentText())
```

Write to `chartforge/app/config_panel.py`.

- [ ] **Step 2: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: add ConfigPanel with chart type, style, label, and export settings"
```

---

### Task 13: Wire Up and First Run

**Files:**
- Modify: `chartforge/main.py` (already written, verify it's correct)

- [ ] **Step 1: Verify main.py imports**

```python
"""ChartForge — 论文图表自动生成桌面应用."""
import sys
from PyQt6.QtWidgets import QApplication
import matplotlib
matplotlib.use("QtAgg")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ChartForge")
    app.setStyle("Fusion")
    from app.main_window import MainWindow
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

Update `chartforge/main.py` with the above content (adds Fusion style and QtAgg backend).

- [ ] **Step 2: Test imports resolve correctly**

```bash
cd chartforge && python -c "
import sys
sys.path.insert(0, '.')
from core.data_loader import DataLoader
from core.chart_builder import ChartBuilder
from core.style_manager import StyleManager
from core.template import TemplateEngine
from core.exporter import ExportEngine
from core.config_manager import ConfigManager
print('All core modules imported successfully')
"
```

Expected: "All core modules imported successfully"

- [ ] **Step 3: Launch and verify window appears**

```bash
cd chartforge && python main.py
```

Manually verify: window opens with 3-panel layout, toolbar, menu, status bar. Close window.

- [ ] **Step 4: Run full component integration smoke test**

```bash
cd chartforge && python -c "
import sys, os
sys.path.insert(0, '.')
import matplotlib
matplotlib.use('Agg')
import pandas as pd
from core.data_loader import DataLoader
from core.chart_builder import ChartBuilder
from core.style_manager import StyleManager
from core.exporter import ExportEngine
from core.template import TemplateEngine

# Full pipeline test without GUI
loader = DataLoader()
df = loader.load('tests/fixtures/sample.csv')
print(f'Loaded: {loader.row_count} rows x {loader.column_count} cols')

builder = ChartBuilder()
style = StyleManager().build_style(palette_name='学术蓝')

fig = builder.build(df, 'line', x='year', y='ndvi', style=style, title='Test Chart')
print('Chart built successfully')

exporter = ExportEngine()
path = exporter.export(fig, '/tmp/chartforge_smoke_test.png', dpi=150)
print(f'Exported to: {path}')

tmpl = TemplateEngine()
tmpl.save('smoke_test', {'chart_type': 'line', 'x': 'year', 'y': ['ndvi']})
loaded = tmpl.load('smoke_test')
print(f'Template roundtrip: {loaded[\"chart_type\"]}')
tmpl.delete('smoke_test')

print('All smoke tests PASSED')
"
```

Expected: all steps print success.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "feat: wire up main.py and verify full pipeline"
```

---

### Task 14: Integration Tests

**Files:**
- Create: `chartforge/tests/test_integration.py`

- [ ] **Step 1: Write integration test**

```python
"""End-to-end integration tests without GUI."""
import os
import tempfile
import pytest
import matplotlib
matplotlib.use("Agg")
import pandas as pd
from core.data_loader import DataLoader
from core.chart_builder import ChartBuilder
from core.style_manager import StyleManager
from core.exporter import ExportEngine
from core.template import TemplateEngine


FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


class TestIntegration:
    def setup_method(self):
        self.loader = DataLoader()
        self.builder = ChartBuilder()
        self.style = StyleManager().build_style()
        self.exporter = ExportEngine()
        self.tmpdir = tempfile.mkdtemp()

    def test_csv_to_png_pipeline(self):
        """Full pipeline: CSV → DataFrame → Chart → PNG"""
        df = self.loader.load(os.path.join(FIXTURES, "sample.csv"))
        assert len(df) == 5

        fig = self.builder.build(df, "line", x="year", y="ndvi", style=self.style)
        assert fig is not None

        path = os.path.join(self.tmpdir, "output.png")
        result = self.exporter.export(fig, path, dpi=150)
        assert os.path.exists(result)
        assert os.path.getsize(result) > 0

    @pytest.mark.parametrize("chart_type", [
        "line", "area", "bar", "scatter", "box",
        "violin", "heatmap", "donut", "combo",
    ])
    def test_each_chart_type(self, chart_type):
        """Smoke test each chart type produces a non-null figure."""
        df = self.loader.load(os.path.join(FIXTURES, "sample.csv"))
        fig = self.builder.build(
            df, chart_type,
            x="year", y=["ndvi", "eco_index"] if chart_type != "heatmap" else None,
            style=self.style
        )
        assert fig is not None

    def test_template_roundtrip_in_pipeline(self):
        """Save config → load config → build chart with loaded config."""
        df = self.loader.load(os.path.join(FIXTURES, "sample.csv"))
        config = {"chart_type": "bar", "x": "year", "y": ["ndvi"],
                   "palette_name": "自然绿", "font_size": 12}

        tmpl = TemplateEngine(templates_dir=self.tmpdir)
        tmpl.save("integration_test", config)
        loaded = tmpl.load("integration_test")

        style = StyleManager().build_style(
            palette_name=loaded.get("palette_name"),
            font_size=loaded.get("font_size", 10),
        )
        fig = self.builder.build(
            df,
            loaded["chart_type"],
            x=loaded["x"],
            y=loaded["y"],
            style=style,
        )
        assert fig is not None

    def test_excel_to_svg_pipeline(self):
        """Excel → bar chart → SVG export."""
        df = self.loader.load(os.path.join(FIXTURES, "sample.xlsx"))
        fig = self.builder.build(df, "bar", x="year", y="rsei", style=self.style)
        path = os.path.join(self.tmpdir, "output.svg")
        self.exporter.export(fig, path)
        assert os.path.exists(path)

    def teardown_method(self):
        import matplotlib.pyplot as plt
        plt.close("all")
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)
```

Write to `chartforge/tests/test_integration.py`.

- [ ] **Step 2: Run integration tests**

```bash
cd chartforge && python -m pytest tests/test_integration.py -v
```

Expected: all PASS.

- [ ] **Step 3: Run ALL tests together**

```bash
cd chartforge && python -m pytest tests/ -v
```

Expected: all tests PASS (24+ tests).

- [ ] **Step 4: Commit**

```bash
cd chartforge && git add -A && git commit -m "test: add integration tests and verify full test suite passes"
```

---

### Task 15: PyInstaller Packaging

**Files:**
- Create: `chartforge/build.spec` (PyInstaller spec)

- [ ] **Step 1: Install PyInstaller**

```bash
pip install pyinstaller
```

- [ ] **Step 2: Write PyInstaller spec**

```python
# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for ChartForge."""

import sys
from pathlib import Path

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('resources/templates/', 'resources/templates'),
        ('resources/fonts/', 'resources/fonts'),
    ],
    hiddenimports=[
        'matplotlib',
        'matplotlib.backends.backend_qt5agg',
        'matplotlib.backends.backend_svg',
        'matplotlib.backends.backend_pdf',
        'seaborn',
        'pandas',
        'openpyxl',
        'PIL',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ChartForge',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window for GUI app
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
```

Write to `chartforge/build.spec`.

- [ ] **Step 3: Build the executable**

```bash
cd chartforge && pyinstaller build.spec --noconfirm
```

Expected: `dist/ChartForge.exe` created (may take 2-5 minutes).

- [ ] **Step 4: Verify executable exists and has reasonable size**

```bash
ls -lh chartforge/dist/ChartForge.exe 2>/dev/null || ls -lh chartforge/dist/ChartForge/ 2>/dev/null || echo "Check dist/ folder manually"
```

Size should be ~80-150MB.

- [ ] **Step 5: Commit**

```bash
cd chartforge && git add -A && git commit -m "build: add PyInstaller packaging config"
```

---

## Dependency Graph

```
Task 1 (Scaffold)
  ↓
Task 2 (ConfigManager) ──┐
Task 3 (DataLoader) ─────┤
Task 4 (StyleManager) ───┤
  ↓                      ↓
Task 5+6 (ChartBuilder)   Task 8 (TemplateEngine)
  ↓
Task 7 (ExportEngine)
  ↓
Task 9 (MainWindow + Toolbar)
  ↓
Task 10 (DataPanel) ── Task 11 (PreviewPanel) ── Task 12 (ConfigPanel)
  ↓                      (all three can run in parallel)
Task 13 (Wire up)
  ↓
Task 14 (Integration tests)
  ↓
Task 15 (Packaging)
```

Tasks 2-4 can run in parallel. Tasks 10-12 can run in parallel after Task 9.
