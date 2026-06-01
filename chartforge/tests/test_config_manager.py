"""Tests for ConfigManager."""
import tempfile
import os
import uuid
from PyQt6.QtCore import QSettings
from core.config_manager import ConfigManager


def _make_cm():
    """Create an isolated ConfigManager for testing."""
    uid = str(uuid.uuid4())[:8]
    return ConfigManager(org=f"ChartForgeTest_{uid}", app="Test")


class TestConfigManager:
    def test_set_and_get_string(self):
        cm = _make_cm()
        cm.set("export/dpi", "300")
        assert cm.get("export/dpi", "150") == "300"

    def test_get_default_when_key_missing(self):
        cm = _make_cm()
        assert cm.get("nonexistent/key", "default_val") == "default_val"

    def test_set_and_get_int(self):
        cm = _make_cm()
        cm.set("export/dpi", 300)
        assert cm.get_int("export/dpi", 150) == 300

    def test_set_and_get_bool(self):
        cm = _make_cm()
        cm.set("ui/dark_mode", True)
        assert cm.get_bool("ui/dark_mode", False) is True

    def test_recent_files_list(self):
        cm = _make_cm()
        cm.add_recent_file("/path/to/data.csv")
        cm.add_recent_file("/path/to/data2.xlsx")
        files = cm.get_recent_files()
        assert len(files) == 2
        assert files[0] == "/path/to/data2.xlsx"  # newest first

    def test_recent_files_max_10(self):
        cm = _make_cm()
        for i in range(15):
            cm.add_recent_file(f"/path/file_{i}.csv")
        files = cm.get_recent_files()
        assert len(files) == 10

    def test_clear_recent_files(self):
        cm = _make_cm()
        cm.add_recent_file("/path/to/data.csv")
        cm.clear_recent_files()
        assert cm.get_recent_files() == []
