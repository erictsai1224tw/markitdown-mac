from markitdown_web.converter import convert_bytes

# Non-text binary that no converter accepts and that fails charset detection,
# so markitdown raises and we capture it as a per-file error.
UNCONVERTIBLE_BYTES = bytes([0xFF, 0xFE, 0x00, 0x01]) * 64


def test_convert_bytes_text_returns_markdown():
    result = convert_bytes("hello.txt", b"Hello world")
    assert result["filename"] == "hello.txt"
    assert result["error"] is None
    assert "Hello world" in result["markdown"]


def test_convert_bytes_unconvertible_returns_error():
    result = convert_bytes("bad.dat", UNCONVERTIBLE_BYTES)
    assert result["filename"] == "bad.dat"
    assert result["markdown"] is None
    assert isinstance(result["error"], str) and result["error"]


def test_convert_bytes_csv_becomes_table():
    result = convert_bytes("data.csv", b"name,age\nAlice,30\n")
    assert result["error"] is None
    assert "| name | age |" in result["markdown"]
