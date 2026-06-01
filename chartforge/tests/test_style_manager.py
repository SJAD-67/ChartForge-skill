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
