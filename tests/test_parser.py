import tempfile
from pathlib import Path

import pandas as pd
import pytest

from src.parser import XMLParser


def get_sample_xml():
    return """<?xml version="1.0" encoding="UTF-8"?>
    <BizData xmlns="urn:ieee:std:iso:iec:61162:-1:amd1:2015-12">
        <FinInstrm>
            <FinInstrmGnlAttrbts>
                <Id>ID001</Id>
                <FullNm>Apple Inc</FullNm>
                <ClssfctnTp>EQUITY</ClssfctnTp>
                <CmmdtyDerivInd>false</CmmdtyDerivInd>
                <NtnlCcy>USD</NtnlCcy>
            </FinInstrmGnlAttrbts>
            <Issr>ISSUER1</Issr>
        </FinInstrm>
        <FinInstrm>
            <FinInstrmGnlAttrbts>
                <Id>ID002</Id>
                <FullNm>Bond Corp</FullNm>
                <ClssfctnTp>BOND</ClssfctnTp>
                <CmmdtyDerivInd>true</CmmdtyDerivInd>
                <NtnlCcy>EUR</NtnlCcy>
            </FinInstrmGnlAttrbts>
            <Issr>ISSUER2</Issr>
        </FinInstrm>
    </BizData>"""


def test_parser_init():
    parser = XMLParser()
    assert parser is not None


def test_parse_xml():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as f:
        f.write(get_sample_xml())
        path = Path(f.name)

    try:
        parser = XMLParser()
        instruments = parser.parse_xml_file(path)
        assert len(instruments) == 2
        assert instruments[0]["FinInstrmGnlAttrbts.Id"] == "ID001"
    finally:
        path.unlink()


def test_parse_missing_file():
    parser = XMLParser()
    with pytest.raises(FileNotFoundError):
        parser.parse_xml_file(Path("missing.xml"))


def test_to_dataframe():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as f:
        f.write(get_sample_xml())
        path = Path(f.name)

    try:
        parser = XMLParser()
        df = parser.parse_multiple_files([path])
        assert len(df) == 2
        assert "FinInstrmGnlAttrbts.Id" in df.columns
    finally:
        path.unlink()


def test_dataframe_has_columns():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as f:
        f.write(get_sample_xml())
        path = Path(f.name)

    try:
        parser = XMLParser()
        df = parser.parse_multiple_files([path])
        assert "FinInstrmGnlAttrbts.FullNm" in df.columns
        assert "Issr" in df.columns
    finally:
        path.unlink()


def test_validate_dataframe():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as f:
        f.write(get_sample_xml())
        path = Path(f.name)

    try:
        parser = XMLParser()
        df = parser.parse_multiple_files([path])
        assert XMLParser.validate_dataframe(df) is True
    finally:
        path.unlink()


def test_empty_dataframe_fails():
    df = pd.DataFrame()
    assert XMLParser.validate_dataframe(df) is False
