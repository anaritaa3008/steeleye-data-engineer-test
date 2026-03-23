import tempfile
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch

from src.downloader import ESMADownloader


def test_downloader_init():
    dl = ESMADownloader()
    assert dl.timeout > 0


def test_download_registry_success(monkeypatch):
    mock_response = Mock(text="<root>ok</root>", raise_for_status=Mock())

    def mock_get(*args, **kwargs):
        return mock_response

    with patch("src.downloader.requests.Session.get", mock_get):
        dl = ESMADownloader()
        result = dl.download_registry_xml()
        assert "<root>" in result


def test_parse_registry():
    xml = """<response><result>
        <doc>
            <arr name="file_type"><str>DLTINS</str></arr>
            <arr name="download_link"><str>http://example.com/file.zip</str></arr>
        </doc>
    </result></response>"""

    dl = ESMADownloader()
    files = dl.parse_registry_xml(xml)
    assert files[0]["file_type"] == "DLTINS"


def test_find_second_dltins():
    files = [
        {"file_type": "DLTINS", "url": "file1.zip"},
        {"file_type": "DLTINS", "url": "file2.zip"},
    ]
    dl = ESMADownloader()
    assert dl.find_dltins_file(files) == "file2.zip"


def test_extract_zip():
    with tempfile.TemporaryDirectory() as tmpdir:
        zip_path = Path(tmpdir) / "test.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("file.xml", "<data>test</data>")

        extract_dir = Path(tmpdir) / "extracted"
        dl = ESMADownloader()
        files = dl.extract_zip(zip_path, extract_dir)

        assert len(files) == 1
        assert (extract_dir / "file.xml").exists()


def test_get_xml_files():
    dl = ESMADownloader()
    files = [Path("a.xml"), Path("b.txt"), Path("c.xml")]
    xml_files = dl.get_xml_files(files)
    assert len(xml_files) == 2
