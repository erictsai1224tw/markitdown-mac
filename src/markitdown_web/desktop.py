import base64
import subprocess
import zipfile
from pathlib import Path

from .converter import convert_bytes

_STATIC_DIR = Path(__file__).parent / "static"


def _zip_entries(results: list) -> list:
    """Map successful conversion results to unique (entry_name, markdown) pairs.

    Names collide when two source files share a basename (report.pdf and
    report.docx both -> report.md); disambiguate later collisions with a
    numeric suffix so no entry is silently overwritten.
    """
    entries = []
    used = {}
    for r in results:
        if r.get("error") is not None or r.get("markdown") is None:
            continue
        base = r["filename"].rsplit(".", 1)[0] or r["filename"]
        name = base + ".md"
        if name in used:
            used[name] += 1
            name = f"{base} ({used[name]}).md"
        else:
            used[name] = 0
        entries.append((name, r["markdown"]))
    return entries


class Api:
    """Methods exposed to the page as window.pywebview.api.<name>."""

    def __init__(self) -> None:
        self.window = None  # set by main() after the window is created

    def convert(self, files: list) -> list:
        """files: [{"name": str, "data": <base64 str>}] -> conversion results."""
        results = []
        for f in files:
            raw = base64.b64decode(f["data"])
            results.append(convert_bytes(f["name"], raw))
        return results

    def copy(self, text: str) -> bool:
        subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
        return True

    def save_markdown(self, default_name: str, text: str) -> bool:
        path = self._ask_save_path(default_name)
        if not path:
            return False
        Path(path).write_text(text, encoding="utf-8")
        return True

    def save_all_zip(self, results: list) -> bool:
        path = self._ask_save_path("markdown.zip")
        if not path:
            return False
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            for name, markdown in _zip_entries(results):
                zf.writestr(name, markdown)
        return True

    def _ask_save_path(self, default_name: str):
        import webview

        result = self.window.create_file_dialog(
            webview.SAVE_DIALOG, save_filename=default_name
        )
        if not result:
            return None
        # Older pywebview returns a tuple/list; newer returns a str.
        return result[0] if isinstance(result, (list, tuple)) else result


def main() -> None:
    import webview

    api = Api()
    html_uri = (_STATIC_DIR / "index.html").as_uri()
    window = webview.create_window(
        "MarkItDown", url=html_uri, js_api=api, width=960, height=720
    )
    api.window = window
    webview.start()


if __name__ == "__main__":
    main()
