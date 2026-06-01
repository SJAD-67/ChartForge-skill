"""Template engine — chart config JSON save/load."""
import os
import json


class TemplateEngine:
    def __init__(self, templates_dir=None):
        if templates_dir is None:
            templates_dir = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "resources", "templates"
            )
        self._dir = templates_dir
        os.makedirs(self._dir, exist_ok=True)

    def _path(self, name):
        safe_name = "".join(c for c in name if c.isalnum() or c in "_- ")
        return os.path.join(self._dir, f"{safe_name}.json")

    def save(self, name, config):
        path = self._path(name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

    def load(self, name):
        path = self._path(name)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Template not found: {name}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_templates(self):
        if not os.path.exists(self._dir):
            return []
        return [
            os.path.splitext(f)[0]
            for f in os.listdir(self._dir)
            if f.endswith(".json")
        ]

    def delete(self, name):
        path = self._path(name)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False
