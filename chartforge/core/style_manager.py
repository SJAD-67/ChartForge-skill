"""Chart style configuration: colors, fonts, grid, legend."""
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
