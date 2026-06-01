"""Figure exporter — matplotlib Figure -> PNG/SVG/TIFF/PDF."""
import os


class ExportEngine:
    FORMAT_CONFIG = {
        ".png": {"format": "png", "pil_kwargs": {}},
        ".svg": {"format": "svg", "pil_kwargs": {}},
        ".tiff": {"format": "tiff", "pil_kwargs": {"compression": "lzw"}},
        ".tif": {"format": "tiff", "pil_kwargs": {"compression": "lzw"}},
        ".pdf": {"format": "pdf", "pil_kwargs": {}},
    }

    def export(self, fig, filepath, dpi=300, transparent=False):
        ext = os.path.splitext(filepath)[1].lower()
        if ext not in self.FORMAT_CONFIG:
            raise ValueError(
                f"Unsupported export format: {ext}. "
                f"Supported: {', '.join(self.FORMAT_CONFIG.keys())}"
            )

        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)

        save_kwargs = {
            "dpi": dpi,
            "bbox_inches": "tight",
            "pad_inches": 0.1,
        }

        if ext == ".png" and transparent:
            save_kwargs["transparent"] = True

        fig.savefig(filepath, **save_kwargs)
        return filepath
