"""Top toolbar with import/export/template buttons."""
from PyQt6.QtWidgets import QToolBar, QWidget
from PyQt6.QtGui import QAction
from PyQt6.QtCore import pyqtSignal


class ChartForgeToolbar(QToolBar):
    import_triggered = pyqtSignal()
    export_triggered = pyqtSignal()
    save_template_triggered = pyqtSignal()
    load_template_triggered = pyqtSignal()
    generate_triggered = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__("工具栏", parent)
        self.setMovable(False)
        self._setup_actions()

    def _setup_actions(self):
        import_action = QAction("📂 导入数据", self)
        import_action.triggered.connect(self.import_triggered.emit)
        self.addAction(import_action)

        self.addSeparator()

        generate_action = QAction("🔄 生成图表", self)
        generate_action.triggered.connect(self.generate_triggered.emit)
        self.addAction(generate_action)

        self.addSeparator()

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
