import base64

from markitdown_web.desktop import Api

UNCONVERTIBLE_BYTES = bytes([0xFF, 0xFE, 0x00, 0x01]) * 64


def _payload(name, raw):
    return {"name": name, "data": base64.b64encode(raw).decode("ascii")}


def test_api_convert_handles_good_and_bad_files_in_order():
    api = Api()
    results = api.convert([
        _payload("good.txt", b"Hello world"),
        _payload("bad.dat", UNCONVERTIBLE_BYTES),
    ])
    assert [r["filename"] for r in results] == ["good.txt", "bad.dat"]
    assert results[0]["error"] is None
    assert "Hello world" in results[0]["markdown"]
    assert results[1]["markdown"] is None
    assert isinstance(results[1]["error"], str) and results[1]["error"]


from markitdown_web.desktop import _zip_entries


def test_zip_entries_skips_errors_and_empty():
    entries = _zip_entries([
        {"filename": "a.txt", "markdown": "A", "error": None},
        {"filename": "b.txt", "markdown": None, "error": "boom"},
    ])
    assert entries == [("a.md", "A")]


def test_zip_entries_disambiguates_basename_collisions():
    entries = _zip_entries([
        {"filename": "report.pdf", "markdown": "P", "error": None},
        {"filename": "report.docx", "markdown": "D", "error": None},
        {"filename": "report.csv", "markdown": "C", "error": None},
    ])
    names = [n for n, _ in entries]
    assert names == ["report.md", "report (1).md", "report (2).md"]
    assert len(set(names)) == 3
