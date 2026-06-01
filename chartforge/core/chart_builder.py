"""Chart builder — 13 chart types from DataFrame + config → matplotlib Figure."""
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

        if chart_type == "radar":
            fig = plt.figure(figsize=figsize, dpi=dpi)
            ax = fig.add_subplot(111, polar=True)
        else:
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
        try:
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
        except KeyError:
            pass  # Polar axes don't have top/right spines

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
        y_cols = y if isinstance(y, list) else [y]
        x_vals = df[x].astype(str)
        n = len(y_cols)
        colors = palette[:n] if palette else None
        for i, col in enumerate(y_cols):
            color = colors[i] if colors else None
            ax.bar(x_vals, df[col], color=color, alpha=0.7, label=col if n > 1 else None)
        if n > 1:
            ax.legend(fontsize=style.get("font_size", 10) - 1)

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

    # ── Scatter & Bubble ─────────────────────────────────────

    def _draw_scatter(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        y_cols = y if isinstance(y, list) else [y]
        if group and group in df.columns:
            for i, g in enumerate(df[group].unique()):
                subset = df[df[group] == g]
                color = palette[i] if palette and i < len(palette) else None
                ax.scatter(subset[x], subset[y_cols[0]], label=str(g),
                           color=color, alpha=0.7, s=40)
            ax.legend(fontsize=style.get("font_size", 10) - 1)
        else:
            for i, col in enumerate(y_cols):
                color = palette[i] if palette and i < len(palette) else None
                ax.scatter(df[x], df[col], label=col if len(y_cols) > 1 else None,
                           color=color, alpha=0.7, s=40)
            if len(y_cols) > 1:
                ax.legend(fontsize=style.get("font_size", 10) - 1)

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

        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=style.get("font_size", 9))

        x_vals = df[x].unique() if x and x in df.columns else [None]
        all_values = []
        for i, xv in enumerate(x_vals):
            if xv is not None:
                row = df[df[x] == xv]
            else:
                row = df
            values = [float(row[c].values[0]) if c in row.columns else 0.0
                      for c in y_cols]
            values += values[:1]
            all_values.extend(values[:-1])
            color = palette[i] if palette and i < len(palette) else palette[0]
            ax.plot(angles, values, "o-", linewidth=1.5, color=color,
                    label=str(xv) if xv is not None else "")
            ax.fill(angles, values, alpha=0.15, color=color)

        # Auto-scale radial axis to data range
        if all_values:
            vmax = max(all_values)
            vmin = min(all_values)
            margin = (vmax - vmin) * 0.2 if vmax != vmin else max(vmax * 0.1, 0.5)
            ax.set_ylim(max(0, vmin - margin), vmax + margin)

        # Legend outside the polar circle (right side)
        if x_vals[0] is not None:
            ax.legend(
                fontsize=style.get("font_size", 10) - 1,
                loc="upper left",
                bbox_to_anchor=(1.15, 1.05),
                borderaxespad=0,
            )

    # ── Donut ────────────────────────────────────────────────

    def _draw_donut(self, ax, df, x, y, group, palette, style, kwargs):
        self._validate_columns(df, x, y)
        y_col = y if isinstance(y, str) else y[0]
        labels = df[x].astype(str).tolist()
        values = df[y_col].tolist()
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
