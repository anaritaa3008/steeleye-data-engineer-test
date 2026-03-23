from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import pandas as pd

from src.config import CSV_COLUMNS
from src.logger import LoggerSetup

logger = LoggerSetup.get_logger(__name__)


# This class extracts the XML data and converts them to structured data
class XMLParser:
    def __init__(self):
        """Initialize the XML parser."""
        self.namespaces = {
            "": "urn:ieee:std:iso:iec:61162:-1:amd1:2015-12",
            "xsi": "http://www.w3.org/2001/XMLSchema-instance",
        }

    def parse_xml_file(self, file_path: Path) -> list[dict[str, Any]]:
        """
        Parse a single XML file and extract financial instruments.

        Args:
            file_path: Path to the XML file to parse

        Returns:
            List of dictionaries containing financial instrument data

        Raises:
            FileNotFoundError: If file doesn't exist
            ET.ParseError: If XML is malformed

        Example:
            >>> parser = XMLParser()
            >>> instruments = parser.parse_xml_file(Path("data/instruments.xml"))
            >>> len(instruments)
            150
        """
        logger.info(f"Parsing XML file: {file_path}")

        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
        except ET.ParseError as e:
            logger.error(f"Failed to parse XML file {file_path}: {e}")
            raise

        instruments = []

        # Detect namespace from root element
        ns = self._extract_namespace(root.tag)

        # Find all FinInstrm elements (with or without namespace)
        search_pattern = ".//FinInstrm" if not ns else f"./{{{ns}}}FinInstrm"
        fin_instrm_elements = root.findall(
            f".//{{{ns}}}FinInstrm" if ns else ".//FinInstrm"
        )
        logger.debug(f"Found {len(fin_instrm_elements)} FinInstrm elements")

        for fin_instrm in fin_instrm_elements:
            try:
                instrument = self._extract_instrument_data(fin_instrm, ns)
                if instrument:
                    instruments.append(instrument)
            except Exception as e:
                logger.warning(f"Failed to extract instrument data: {e}")
                continue

        logger.info(f"Extracted {len(instruments)} instruments from {file_path}")
        return instruments

    @staticmethod
    def _extract_namespace(tag: str) -> str:
        """
        Extract namespace from an XML tag.

        Args:
            tag: XML tag with potential namespace (e.g., "{http://example.com}element")

        Returns:
            Namespace URI or empty string if no namespace
        """
        if tag.startswith("{"):
            return tag.split("}")[0][1:]
        return ""

    def _extract_instrument_data(
        self, fin_instrm: ET.Element, ns: str = ""
    ) -> dict[str, Any]:
        """
        Extract data from a single FinInstrm element.

        Args:
            fin_instrm: XML element containing financial instrument data
            ns: XML namespace URI

        Returns:
            Dictionary with extracted instrument attributes

        Example:
            >>> instrument_data = parser._extract_instrument_data(element)
            >>> "FinInstrmGnlAttrbts.Id" in instrument_data
            True
        """
        instrument = {}
        ns_prefix = f"{{{ns}}}" if ns else ""

        # Find FinInstrmGnlAttrbts
        fin_instr_gnl_attrbts = fin_instrm.find(f"{ns_prefix}FinInstrmGnlAttrbts")
        if fin_instr_gnl_attrbts is not None:
            # Extract Id
            id_elem = fin_instr_gnl_attrbts.find(f"{ns_prefix}Id")
            if id_elem is not None and id_elem.text:
                instrument["FinInstrmGnlAttrbts.Id"] = id_elem.text.strip()

            # Extract FullNm (Full Name)
            full_nm_elem = fin_instr_gnl_attrbts.find(f"{ns_prefix}FullNm")
            if full_nm_elem is not None and full_nm_elem.text:
                instrument["FinInstrmGnlAttrbts.FullNm"] = full_nm_elem.text.strip()

            # Extract ClssfctnTp (Classification Type)
            clssfctn_tp_elem = fin_instr_gnl_attrbts.find(f"{ns_prefix}ClssfctnTp")
            if clssfctn_tp_elem is not None and clssfctn_tp_elem.text:
                instrument["FinInstrmGnlAttrbts.ClssfctnTp"] = (
                    clssfctn_tp_elem.text.strip()
                )

            # Extract CmmdtyDerivInd (Commodity Derivative Indicator)
            cmmdty_deriv_ind_elem = fin_instr_gnl_attrbts.find(
                f"{ns_prefix}CmmdtyDerivInd"
            )
            if cmmdty_deriv_ind_elem is not None and cmmdty_deriv_ind_elem.text:
                instrument["FinInstrmGnlAttrbts.CmmdtyDerivInd"] = (
                    cmmdty_deriv_ind_elem.text.strip()
                )

            # Extract NtnlCcy (National Currency)
            ntnl_ccy_elem = fin_instr_gnl_attrbts.find(f"{ns_prefix}NtnlCcy")
            if ntnl_ccy_elem is not None and ntnl_ccy_elem.text:
                instrument["FinInstrmGnlAttrbts.NtnlCcy"] = ntnl_ccy_elem.text.strip()

        # Find Issr (Issuer)
        issr_elem = fin_instrm.find(f"{ns_prefix}Issr")
        if issr_elem is not None and issr_elem.text:
            instrument["Issr"] = issr_elem.text.strip()

        # Only return if we have at least some data
        if instrument:
            return instrument

        logger.debug("Instrument element had no extractable data")
        return {}

    def parse_multiple_files(self, file_paths: list[Path]) -> pd.DataFrame:

        logger.info(f"Parsing {len(file_paths)} XML files")

        all_instruments = []

        for file_path in file_paths:
            try:
                instruments = self.parse_xml_file(file_path)
                all_instruments.extend(instruments)
            except Exception as e:
                logger.error(f"Failed to parse {file_path}: {e}")
                continue

        # Create DataFrame
        df = pd.DataFrame(all_instruments)

        # Ensure all required columns exist, fill missing ones with None
        for col in CSV_COLUMNS:
            if col not in df.columns:
                df[col] = None

        # Select only the columns we need and reorder
        df = df[CSV_COLUMNS]

        logger.info(f"Combined {len(df)} instruments into DataFrame")
        return df

    @staticmethod
    def validate_dataframe(df: pd.DataFrame) -> bool:

        if df.empty:
            logger.warning("DataFrame is empty")
            return False

        missing_columns = [col for col in CSV_COLUMNS if col not in df.columns]
        if missing_columns:
            logger.warning(f"Missing columns: {missing_columns}")
            return False

        logger.info(
            f"DataFrame validation successful: {len(df)} rows, {len(df.columns)} columns"
        )
        return True
