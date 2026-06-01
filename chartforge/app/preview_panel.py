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
