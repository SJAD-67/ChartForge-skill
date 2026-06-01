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
