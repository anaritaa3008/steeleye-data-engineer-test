"""
Data downloader module for ESMA registers.

This module handles downloading and extracting financial instrument data
from the ESMA (European Securities and Markets Authority) registers.
Implements retry logic and comprehensive error handling.
"""

import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Optional
from xml.etree import ElementTree as ET

import requests

from src.config import ESMA_BASE_URL, ESMA_QUERY_PARAMS, REQUEST_TIMEOUT, TEMP_DIR
from src.logger import LoggerSetup

logger = LoggerSetup.get_logger(__name__)


# This class completes the download workflow:
# 1. Download the registry XML from ESMA
# 2. Parse the registry to find the DLTINS file URL
# 3. Download the zip file containing the DLTINS data
# 4. Extract the XML files from the zip
class ESMADownloader:

    def __init__(self, timeout: int = REQUEST_TIMEOUT, max_retries: int = 3):

        self.timeout = timeout  # HTTP request timeout in seconds
        self.max_retries = (
            max_retries  # Maximum number of retry attempts for failed requests
        )
        self.session = requests.Session()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.session.close()

    def download_registry_xml(self) -> str:

        logger.info("Downloading ESMA registry XML")

        retries = 0
        while retries < self.max_retries:
            try:
                response = self.session.get(
                    ESMA_BASE_URL,
                    params=ESMA_QUERY_PARAMS,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                logger.debug(
                    f"Successfully downloaded registry (attempt {retries + 1})"
                )
                return response.text

            except requests.RequestException as e:
                retries += 1
                logger.warning(
                    f"Failed to download registry (attempt {retries}/{self.max_retries}): {e}"
                )
                if retries >= self.max_retries:
                    logger.error("Max retries exceeded for registry download")
                    raise

        raise requests.RequestException("Failed to download registry after retries")

    def parse_registry_xml(self, xml_content: str) -> list[dict]:

        logger.info("Parsing ESMA registry XML")

        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as e:
            logger.error(f"Failed to parse registry XML: {e}")
            raise

        files_list = []

        # Iterate through all doc elements in the response
        for doc in root.findall(".//doc"):
            file_type = None
            url = None

            # Extract file_type and download URL
            for arr in doc.findall("arr"):
                arr_name = arr.get("name")

                if arr_name == "file_type":
                    file_type_elem = arr.find("str")
                    if file_type_elem is not None and file_type_elem.text:
                        file_type = file_type_elem.text.strip()

                elif arr_name == "download_link":
                    url_elem = arr.find("str")
                    if url_elem is not None and url_elem.text:
                        url = url_elem.text.strip()

            if url and file_type:
                files_list.append(
                    {
                        "url": url,
                        "file_type": file_type,
                    }
                )
                logger.debug(f"Found {file_type} file: {url[:50]}...")

        logger.info(f"Parsed registry: found {len(files_list)} files")
        return files_list

    def find_dltins_file(self, files: list[dict]) -> Optional[str]:

        logger.info("Searching for DLTINS files")

        dltins_count = 0
        for file_info in files:
            if file_info.get("file_type") == "DLTINS":
                dltins_count += 1
                logger.debug(f"Found DLTINS file #{dltins_count}")

                if dltins_count == 2:
                    logger.info(f"Found second DLTINS file: {file_info['url'][:50]}...")
                    return file_info["url"]

        logger.warning(
            f"Could not find second DLTINS file (found {dltins_count} DLTINS files)"
        )
        return None

    def download_file(self, url: str, destination: Path) -> None:

        logger.info(f"Downloading file: {url[:60]}...")

        retries = 0
        while retries < self.max_retries:
            try:
                response = self.session.get(
                    url,
                    timeout=self.timeout,
                    stream=True,
                )
                response.raise_for_status()

                # Write file in chunks
                total_size = 0
                with open(destination, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            total_size += len(chunk)

                logger.info(
                    f"Successfully downloaded {total_size} bytes to {destination}"
                )
                return

            except (requests.RequestException, IOError) as e:
                retries += 1
                logger.warning(
                    f"Download attempt {retries}/{self.max_retries} failed: {e}"
                )
                if retries >= self.max_retries:
                    logger.error("Max retries exceeded for file download")
                    raise

    def extract_zip(self, zip_path: Path, extract_dir: Path) -> list[Path]:

        logger.info(f"Extracting zip file: {zip_path}")

        extracted_files = []

        try:
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                # Validate zip integrity
                bad_file = zip_ref.testzip()
                if bad_file is not None:
                    logger.error(f"Corrupted file in zip: {bad_file}")
                    raise zipfile.BadZipFile(f"Corrupted file: {bad_file}")

                # Extract all files
                extract_dir.mkdir(parents=True, exist_ok=True)
                zip_ref.extractall(extract_dir)

                for file_name in zip_ref.namelist():
                    file_path = extract_dir / file_name
                    if file_path.is_file():
                        extracted_files.append(file_path)
                        logger.debug(f"Extracted: {file_name}")

            logger.info(f"Successfully extracted {len(extracted_files)} files from zip")
            return extracted_files

        except (zipfile.BadZipFile, IOError) as e:
            logger.error(f"Failed to extract zip file: {e}")
            raise

    def get_xml_files(self, file_list: list[Path]) -> list[Path]:

        xml_files = [f for f in file_list if f.suffix.lower() == ".xml"]
        logger.info(f"Found {len(xml_files)} XML files in extracted content")
        return xml_files

    def download_and_extract(self) -> list[Path]:

        logger.info("Starting complete download and extraction workflow")

        try:
            # Download and parse registry
            registry_xml = self.download_registry_xml()
            files_list = self.parse_registry_xml(registry_xml)

            # Find DLTINS file
            dltins_url = self.find_dltins_file(files_list)
            if not dltins_url:
                raise ValueError("Could not find second DLTINS file in registry")

            # Download zip file
            zip_path = TEMP_DIR / "dltins.zip"
            self.download_file(dltins_url, zip_path)

            # Extract zip
            extract_dir = TEMP_DIR / "extracted"
            extracted_files = self.extract_zip(zip_path, extract_dir)

            # Get XML files
            xml_files = self.get_xml_files(extracted_files)
            if not xml_files:
                raise ValueError("No XML files found in extracted content")

            logger.info(
                f"Download and extraction complete: {len(xml_files)} XML files ready"
            )
            return xml_files

        except Exception as e:
            logger.error(f"Download and extraction workflow failed: {e}")
            raise

    def cleanup(self) -> None:

        logger.info("Cleaning up temporary files")
        if TEMP_DIR.exists():
            try:
                shutil.rmtree(TEMP_DIR)
                logger.info("Temporary files cleaned up successfully")
            except Exception as e:
                logger.warning(f"Failed to cleanup temporary files: {e}")
