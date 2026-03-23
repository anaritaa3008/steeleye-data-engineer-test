import tempfile
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch

from src.downloader import ESMADownloader
from src.parser import XMLParser


SAMPLE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<BizData xmlns="urn:ieee:std:iso:iec:61162:-1:amd1:2015-12">
    <FinInstrm>
        <FinInstrmGnlAttrbts>
            <Id>ID001</Id>
            <FullNm>Acme Apple</FullNm>
            <ClssfctnTp>DERIVATIVE</ClssfctnTp>
            <CmmdtyDerivInd>false</CmmdtyDerivInd>
            <NtnlCcy>USD</NtnlCcy>
        </FinInstrmGnlAttrbts>
        <Issr>ACME</Issr>
    </FinInstrm>
    <FinInstrm>
        <FinInstrmGnlAttrbts>
            <Id>ID002</Id>
            <FullNm>Bond Annual</FullNm>
            <ClssfctnTp>BOND</ClssfctnTp>
            <CmmdtyDerivInd>true</CmmdtyDerivInd>
            <NtnlCcy>EUR</NtnlCcy>
        </FinInstrmGnlAttrbts>
        <Issr>BOND_CO</Issr>
    </FinInstrm>
</BizData>"""


def test_extract_and_parse():
    with tempfile.TemporaryDirectory() as tmpdir:
        zip_path = Path(tmpdir) / "test.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("instruments.xml", SAMPLE_XML)

        extract_dir = Path(tmpdir) / "extracted"
        extract_dir.mkdir()
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        parser = XMLParser()
        df = parser.parse_multiple_files([extract_dir / "instruments.xml"])

        assert len(df) == 2
        assert "ID001" in df["FinInstrmGnlAttrbts.Id"].values


@patch("src.downloader.requests.Session.get")
def test_registry_to_dltins(mock_get):
    xml = """<response><result>
        <doc>
            <arr name="file_type"><str>DLTINS</str></arr>
            <arr name="download_link"><str>http://example.com/dltins1.zip</str></arr>
        </doc>
        <doc>
            <arr name="file_type"><str>DLTINS</str></arr>
            <arr name="download_link"><str>http://example.com/dltins2.zip</str></arr>
        </doc>
    </result></response>"""

    mock_get.return_value = Mock(text=xml, raise_for_status=Mock())

    dl = ESMADownloader()
    registry = dl.download_registry_xml()
    files = dl.parse_registry_xml(registry)
    dltins = dl.find_dltins_file(files)

    assert dltins == "http://example.com/dltins2.zip"


def test_xml_to_dataframe():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as f:
        f.write(SAMPLE_XML)
        path = Path(f.name)

    try:
        parser = XMLParser()
        df = parser.parse_multiple_files([path])

        assert len(df) == 2
        assert df.iloc[0]["FinInstrmGnlAttrbts.Id"] == "ID001"
        assert df.iloc[1]["FinInstrmGnlAttrbts.NtnlCcy"] == "EUR"
    finally:
        path.unlink()
