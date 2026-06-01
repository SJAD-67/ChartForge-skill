"""Left panel: file drop zone, column list, axis mapping."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QComboBox, QGroupBox, QPushButton, QHBoxLayout,
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QDragEnterEvent, QDropEvent


class DataPanel(QWidget):
    data_loaded = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(220)
        self.setMaximumWidth(320)
        self._loader = None
        self._setup_ui()

    def set_data_loader(self, loader):
        self._loader = loader

    def _section_label(self, text):
        """Create a bold section header."""
        label = QLabel(text)
        label.setStyleSheet("font-weight: bold; font-size: 12px; color: #333;")
        return label

    def _hint_label(self, text):
        """Create a small gray hint."""
        label = QLabel(text)
        label.setStyleSheet("font-size: 11px; color: #999;")
        label.setWordWrap(True)
        return label

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(12)

        # ── ① Drop / Import ────────────────────────────
        step1 = QLabel("① 导入数据")
        step1.setStyleSheet("font-weight: bold; font-size: 12px; color: #1976d2;")
        layout.addWidget(step1)

        self.drop_label = QLabel("📂 拖拽 CSV / Excel 到此处\n或点击菜单「文件 → 导入数据」")
        self.drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #bbb;
                border-radius: 8px;
                padding: 18px 12px;
                color: #888;
                background: #fafafa;
                font-size: 12px;
            }
        """)
        self.drop_label.setMinimumHeight(64)
        self.drop_label.setAcceptDrops(True)
        self.drop_label.dragEnterEvent = self._drag_enter
        self.drop_label.dropEvent = self._drop
        layout.addWidget(self.drop_label)

        # ── ② Column overview ──────────────────────────
        step2 = QLabel("② 数据列")
        step2.setStyleSheet("font-weight: bold; font-size: 12px; color: #1976d2;")
        layout.addWidget(step2)

        self.column_list = QListWidget()
        self.column_list.setMaximumHeight(100)
        self.column_list.setStyleSheet("font-size: 12px;")
        layout.addWidget(self.column_list)

        self.col_hint = self._hint_label("尚未加载数据")
        layout.addWidget(self.col_hint)

        # ── ③ Axis mapping ─────────────────────────────
        step3 = QLabel("③ 坐标轴映射")
        step3.setStyleSheet("font-weight: bold; font-size: 12px; color: #1976d2;")
        layout.addWidget(step3)

        # X axis
        layout.addWidget(QLabel("X 轴（横轴）"))
        self.x_combo = QComboBox()
        self.x_combo.setStyleSheet("font-size: 12px; padding: 3px;")
        self.x_combo.currentTextChanged.connect(self._emit_data_loaded)
        layout.addWidget(self.x_combo)

        # Y axis — with checkboxes + select-all toggle
        y_header = QHBoxLayout()
        y_header.addWidget(QLabel("Y 轴（纵轴，可多选 ☑）"))
        y_header.addStretch()
        self.select_all_btn = QPushButton("全选")
        self.select_all_btn.setFixedSize(50, 20)
        self.select_all_btn.setStyleSheet("font-size: 10px; padding: 1px;")
        self.select_all_btn.clicked.connect(self._toggle_select_all)
        self.select_all_btn.setEnabled(False)
        y_header.addWidget(self.select_all_btn)
        layout.addLayout(y_header)

        self.y_list = QListWidget()
        self.y_list.setMaximumHeight(90)
        self.y_list.setStyleSheet("font-size: 12px;")
        self.y_list.itemChanged.connect(self._on_y_check_changed)
        layout.addWidget(self.y_list)

        self.y_hint = self._hint_label("☑ 勾选一个或多个列作为 Y 轴数据")
        layout.addWidget(self.y_hint)

        # Group (optional)
        g_header = QHBoxLayout()
        g_header.addWidget(QLabel("分组（可选）"))
        g_header.addStretch()
        g_header.addWidget(self._hint_label("用于分组柱状 / 分组散点"))
        layout.addLayout(g_header)

        self.group_combo = QComboBox()
        self.group_combo.setStyleSheet("font-size: 12px; padding: 3px;")
        self.group_combo.addItem("(无 — 不分组)", None)
        self.group_combo.currentTextChanged.connect(self._emit_data_loaded)
        layout.addWidget(self.group_combo)

        layout.addStretch()

    # ── Data loading ────────────────────────────────────

    def on_data_loaded(self):
        if self._loader is None:
            return
        columns = self._loader.get_columns()
        row_n, col_n = self._loader.row_count, self._loader.column_count

        # Update drop zone
        fname = self._loader.filepath or ""
        import os
        short = os.path.basename(fname) if fname else ""
        self.drop_label.setText(f"✅ {short}\n{row_n} 行 × {col_n} 列")
        self.drop_label.setStyleSheet("""
            QLabel {
                border: 2px solid #4caf50;
                border-radius: 8px;
                padding: 18px 12px;
                color: #2e7d32;
                background: #e8f5e9;
                font-size: 12px;
            }
        """)

        # Column list
        self.column_list.clear()
        for c in columns:
            item = QListWidgetItem(f"  {c}")
            self.column_list.addItem(item)
        self.col_hint.setText(f"共 {col_n} 列，{row_n} 行数据")

        # X combo
        self.x_combo.blockSignals(True)
        self.x_combo.clear()
        self.x_combo.addItems(columns)
        self.x_combo.blockSignals(False)

        # Y list — with checkboxes
        self.y_list.blockSignals(True)
        self.y_list.clear()
        for c in columns:
            item = QListWidgetItem(c)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            self.y_list.addItem(item)
        self.y_list.blockSignals(False)

        self.select_all_btn.setEnabled(True)

        # Group combo
        self.group_combo.blockSignals(True)
        self.group_combo.clear()
        self.group_combo.addItem("(无 — 不分组)", None)
        self.group_combo.addItems(columns)
        self.group_combo.blockSignals(False)

        self.data_loaded.emit()

    # ── Getters ─────────────────────────────────────────

    def get_x_column(self):
        return self.x_combo.currentText() if self.x_combo.count() > 0 else None

    def get_y_columns(self):
        checked = []
        for i in range(self.y_list.count()):
            item = self.y_list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                checked.append(item.text())
        return checked if checked else None

    def get_group_column(self):
        text = self.group_combo.currentText()
        return text if text and "(无" not in text else None

    # ── Y-axis select-all toggle ───────────────────────

    def _toggle_select_all(self):
        # If all checked → uncheck all; else → check all
        all_checked = all(
            self.y_list.item(i).checkState() == Qt.CheckState.Checked
            for i in range(self.y_list.count())
        )
        new_state = Qt.CheckState.Unchecked if all_checked else Qt.CheckState.Checked
        self.y_list.blockSignals(True)
        for i in range(self.y_list.count()):
            self.y_list.item(i).setCheckState(new_state)
        self.y_list.blockSignals(False)
        self.select_all_btn.setText("全不选" if new_state == Qt.CheckState.Checked else "全选")
        self._emit_data_loaded()

    def _on_y_check_changed(self, item):
        # Update select-all button text
        checked_count = sum(
            1 for i in range(self.y_list.count())
            if self.y_list.item(i).checkState() == Qt.CheckState.Checked
        )
        total = self.y_list.count()
        if checked_count == 0:
            self.select_all_btn.setText("全选")
        elif checked_count == total:
            self.select_all_btn.setText("全不选")
        else:
            self.select_all_btn.setText(f"{checked_count}/{total}")
        self._emit_data_loaded()

    # ── Drag & Drop ─────────────────────────────────────

    def _drag_enter(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def _drop(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            filepath = urls[0].toLocalFile()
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
