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
        self.setWindowTitle("图表制作器 1.0")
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

        tools_menu = menubar.addMenu("工具(&O)")
        tools_menu.addAction("清理缓存文件...", self._on_cleanup)

        help_menu = menubar.addMenu("帮助(&H)")
        help_menu.addAction("关于 图表制作器", self._on_about)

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
        self.toolbar.generate_triggered.connect(self._on_generate)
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

    def _on_generate(self):
        """Explicit chart generation triggered by toolbar button."""
        self._refresh_timer.stop()
        self._refresh_chart()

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
            # Include axis mappings from DataPanel
            config["x_column"] = self.data_panel.get_x_column()
            config["y_columns"] = self.data_panel.get_y_columns()
            config["group_column"] = self.data_panel.get_group_column()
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
            self, "关于 图表制作器",
            "图表制作器 1.0\n\n"
            "论文图表自动生成工具\n"
            "支持 13 种图表类型，导出 PNG/SVG/TIFF/PDF\n\n"
            "作者：SJAD（SJAD-67）\n"
            "GitHub：https://github.com/SJAD-67"
        )

    def _on_cleanup(self):
        """Clean up cache files and reset settings."""
        from PyQt6.QtWidgets import QMessageBox
        import shutil
        import tempfile
        import os

        reply = QMessageBox.question(
            self, "清理缓存",
            "将清除以下内容：\n"
            "  • 已保存的图表模板\n"
            "  • 用户偏好设置（恢复默认）\n"
            "  • 临时生成文件\n\n"
            "确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            # Clear templates
            templates = self._template_engine.list_templates()
            for name in templates:
                self._template_engine.delete(name)

            # Clear QSettings
            from PyQt6.QtCore import QSettings
            settings = QSettings("ChartForge", "ChartForge")
            settings.clear()
            settings.sync()

            # Clear temp chartforge files
            tmpdir = tempfile.gettempdir()
            for f in os.listdir(tmpdir):
                if f.startswith("chartforge"):
                    path = os.path.join(tmpdir, f)
                    try:
                        if os.path.isfile(path):
                            os.remove(path)
                    except Exception:
                        pass

            self.config_panel.set_template_list([])
            self.status_bar.showMessage("✅ 缓存已清理，设置已重置")
        except Exception as e:
            QMessageBox.warning(self, "清理失败", str(e))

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
            # Get axis mappings from DataPanel (not ConfigPanel)
            x_column = self.data_panel.get_x_column()
            y_columns = self.data_panel.get_y_columns()
            group_column = self.data_panel.get_group_column()

            if not y_columns:
                self.status_bar.showMessage("⚠ 请先在左侧面板选择 Y 轴数据列")
                return

            style = self._style_manager.build_style(
                palette_name=config.get("palette_name"),
                font_size=config.get("font_size", 10),
                show_grid=config.get("show_grid", True),
                legend_position=config.get("legend_position", "best"),
            )
            fig = self._chart_builder.build(
                df=df,
                chart_type=config.get("chart_type", "line"),
                x=x_column,
                y=y_columns[0] if len(y_columns) == 1 else y_columns,
                group=group_column,
                style=style,
                title=config.get("title", ""),
                xlabel=config.get("xlabel", ""),
                ylabel=config.get("ylabel", ""),
            )
            self.preview_panel.set_figure(fig)
            self.status_bar.showMessage(
                f"✅ 渲染完成 | 类型: {config.get('chart_type', 'line')} | "
                f"X: {x_column} | Y: {y_columns}"
            )
        except Exception as e:
            self.status_bar.showMessage(f"⚠ 渲染错误: {e}")
