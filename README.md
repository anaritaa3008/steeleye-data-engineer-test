# SteelEye Data Engineer Test

This is my solution for the SteelEye data engineer technical assessment. I built a data pipeline that downloads ESMA financial instrument data, parses XML files, adds some derived columns, and can upload to cloud storage.

## What I Built

### The Pipeline
1. **Download ESMA data** - Fetches registry XML and finds DLTINS files
2. **Parse XML** - Extracts financial instrument data into pandas DataFrames
3. **Add derived columns** - Counts lowercase 'a's in names and adds YES/NO flags
4. **Upload to cloud** - Saves CSV files to S3 or Azure Blob Storage

### Code Quality Stuff
- Python 3.12 with type hints
- Tests with pytest 
- Code formatted with Black and linted with Ruff
- GitHub Actions CI that runs tests and checks on every push

## Project Structure

```
src/
├── config.py      # Settings and constants
├── logger.py      # Logging setup
├── downloader.py  # Downloads and extracts ESMA data
├── parser.py      # XML parsing to DataFrame
├── converter.py   # Adds derived columns
└── storage.py     # Cloud storage (S3/Azure)

tests/
├── test_*.py      # Unit tests for each module
└── test_integration.py  # End-to-end tests
```

## Setup

```bash
# Get the code
git clone https://github.com/anaritaa3008/steeleye-data-engineer-test.git
cd steeleye-data-engineer-test

# Set up Python environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .
```


## Testing

```bash
# Run all tests
python -m pytest tests/

# With coverage
python -m pytest tests/ --cov=src
```

