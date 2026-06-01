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
