"""Tests for ExportEngine."""
import os
import tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest
from core.exporter import ExportEngine


class TestExportEngine:
    def setup_method(self):
        self.exporter = ExportEngine()
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.ax.plot([1, 2, 3], [4, 5, 6])
        self.tmpdir = tempfile.mkdtemp()

    def test_export_png(self):
        path = os.path.join(self.tmpdir, "test.png")
        result = self.exporter.export(self.fig, path, dpi=150)
        assert result == path
        assert os.path.exists(path)
        assert os.path.getsize(path) > 0

    def test_export_svg(self):
        path = os.path.join(self.tmpdir, "test.svg")
        result = self.exporter.export(self.fig, path)
        assert os.path.exists(result)

    def test_export_tiff(self):
        path = os.path.join(self.tmpdir, "test.tiff")
        result = self.exporter.export(self.fig, path, dpi=150)
        assert os.path.exists(result)

    def test_export_pdf(self):
        path = os.path.join(self.tmpdir, "test.pdf")
        result = self.exporter.export(self.fig, path)
        assert os.path.exists(result)

    def test_export_creates_directory(self):
        path = os.path.join(self.tmpdir, "subdir", "test.png")
        result = self.exporter.export(self.fig, path, dpi=72)
        assert os.path.exists(result)

    def test_export_with_transparent_background(self):
        path = os.path.join(self.tmpdir, "transparent.png")
        self.exporter.export(self.fig, path, transparent=True)
        assert os.path.exists(path)

    def test_export_with_custom_size(self):
        path = os.path.join(self.tmpdir, "custom.png")
        self.fig.set_size_inches(10, 8)
        self.exporter.export(self.fig, path, dpi=150)
        assert os.path.exists(path)

    def test_unsupported_format_raises(self):
        path = os.path.join(self.tmpdir, "test.xyz")
        with pytest.raises(ValueError, match="Unsupported export format"):
            self.exporter.export(self.fig, path)

    def teardown_method(self):
        plt.close(self.fig)
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)
