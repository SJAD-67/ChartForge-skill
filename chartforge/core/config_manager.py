"""User preferences persistence via QSettings."""
import json
from PyQt6.QtCore import QSettings


class ConfigManager:
    def __init__(self, org="ChartForge", app="ChartForge"):
        self._settings = QSettings(org, app)

    def set(self, key, value):
        if isinstance(value, bool):
            self._settings.setValue(key, "true" if value else "false")
        elif isinstance(value, (int, float)):
            self._settings.setValue(key, str(value))
        else:
            self._settings.setValue(key, str(value))

    def get(self, key, default=""):
        val = self._settings.value(key, str(default))
        return val if val is not None else str(default)

    def get_int(self, key, default=0):
        val = self._settings.value(key)
        if val is None:
            return default
        try:
            return int(val)
        except (ValueError, TypeError):
            return default

    def get_bool(self, key, default=False):
        val = self._settings.value(key)
        if val is None:
            return default
        if isinstance(val, bool):
            return val
        return str(val).lower() == "true"

    def add_recent_file(self, filepath):
        files = self._read_recent_files()
        if filepath in files:
            files.remove(filepath)
        files.insert(0, filepath)
        files = files[:10]
        self._settings.setValue("recent/files", json.dumps(files))

    def get_recent_files(self):
        return self._read_recent_files()

    def clear_recent_files(self):
        self._settings.setValue("recent/files", json.dumps([]))

    def _read_recent_files(self):
        val = self._settings.value("recent/files")
        if val is None or val == "":
            return []
        try:
            return json.loads(val)
        except (json.JSONDecodeError, TypeError):
            return []
