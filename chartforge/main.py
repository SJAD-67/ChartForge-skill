"""ChartForge — 论文图表自动生成桌面应用."""
import sys
from PyQt6.QtWidgets import QApplication
import matplotlib
matplotlib.use("QtAgg")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ChartForge")
    app.setStyle("Fusion")
    from app.main_window import MainWindow
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
