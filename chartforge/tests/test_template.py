"""Tests for TemplateEngine."""
import os
import tempfile
import json
import pytest
from core.template import TemplateEngine


class TestTemplateEngine:
    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp()
        self.engine = TemplateEngine(templates_dir=self.tmpdir)

    def test_save_and_load_template(self):
        config = {
            "chart_type": "line",
            "x": "year",
            "y": ["ndvi"],
            "style": {"palette_name": "学术蓝"},
        }
        self.engine.save("test_template", config)
        loaded = self.engine.load("test_template")
        assert loaded["chart_type"] == "line"
        assert loaded["x"] == "year"

    def test_list_templates(self):
        self.engine.save("t1", {"chart_type": "bar"})
        self.engine.save("t2", {"chart_type": "line"})
        names = self.engine.list_templates()
        assert "t1" in names
        assert "t2" in names

    def test_delete_template(self):
        self.engine.save("to_delete", {"chart_type": "bar"})
        assert self.engine.delete("to_delete") is True
        assert "to_delete" not in self.engine.list_templates()

    def test_delete_nonexistent_returns_false(self):
        assert self.engine.delete("nonexistent") is False

    def test_load_nonexistent_raises(self):
        with pytest.raises(FileNotFoundError):
            self.engine.load("nonexistent")

    def test_overwrite_template(self):
        self.engine.save("overwrite", {"version": 1})
        self.engine.save("overwrite", {"version": 2})
        loaded = self.engine.load("overwrite")
        assert loaded["version"] == 2

    def test_template_extension_added(self):
        self.engine.save("mytemplate", {"chart_type": "bar"})
        files = os.listdir(self.tmpdir)
        assert any(f.startswith("mytemplate") and f.endswith(".json") for f in files)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)
