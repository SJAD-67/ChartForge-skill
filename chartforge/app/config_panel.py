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
