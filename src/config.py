from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# data source configuration - needed for dowloading the XML
ESMA_BASE_URL = (
    "https://registers.esma.europa.eu/solr/esma_registers_firds_files/select"
)
ESMA_QUERY_PARAMS = {
    "q": "*",
    "fq": "publication_date:[2021-01-17T00:00:00Z TO 2021-01-19T23:59:59Z]",
    "wt": "xml",
    "indent": "true",
    "start": "0",
    "rows": "100",
}

# File handling
TEMP_DIR = DATA_DIR / "temp"
TEMP_DIR.mkdir(exist_ok=True)

# Logging configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = (
    "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
)
LOG_FILE = LOGS_DIR / "application.log"

# needed for converting to csv w/ required headers
CSV_COLUMNS = [
    "FinInstrmGnlAttrbts.Id",
    "FinInstrmGnlAttrbts.FullNm",
    "FinInstrmGnlAttrbts.ClssfctnTp",
    "FinInstrmGnlAttrbts.CmmdtyDerivInd",
    "FinInstrmGnlAttrbts.NtnlCcy",
    "Issr",
]

# Request timeout in seconds
REQUEST_TIMEOUT = 30
