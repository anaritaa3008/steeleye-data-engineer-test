import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.storage import CloudStorage


def test_storage_init_s3():
    storage = CloudStorage(provider="s3", bucket="my-bucket")
    assert storage.provider == "s3"
    assert storage.bucket == "my-bucket"


def test_storage_init_azure():
    storage = CloudStorage(provider="azure", container="data", account_name="myaccount")
    assert storage.provider == "azure"
    assert storage.container == "data"
    assert storage.account_name == "myaccount"


def test_storage_init_s3_missing_bucket():
    with pytest.raises(ValueError, match="S3 requires bucket"):
        CloudStorage(provider="s3")


def test_storage_init_azure_missing_container():
    with pytest.raises(ValueError, match="Azure requires container"):
        CloudStorage(provider="azure", account_name="account")


def test_upload_csv_file_not_found():
    storage = CloudStorage(provider="s3", bucket="test")
    with pytest.raises(FileNotFoundError):
        storage.upload_csv("/nonexistent/file.csv", "output.csv")


@patch("src.storage.fsspec.open")
def test_upload_csv_s3(mock_fsspec):
    mock_file = MagicMock()
    mock_fsspec.return_value.__enter__ = MagicMock(return_value=mock_file)
    mock_fsspec.return_value.__exit__ = MagicMock(return_value=None)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write("id,name\n1,test")
        path = Path(f.name)

    try:
        storage = CloudStorage(provider="s3", bucket="test-bucket")
        result = storage.upload_csv(str(path), "instruments.csv")

        assert result == "s3://test-bucket/instruments.csv"
        mock_fsspec.assert_called_with(
            "s3://test-bucket/instruments.csv", "wb", auto_mkdir=True
        )
    finally:
        path.unlink()


@patch("src.storage.fsspec.open")
def test_upload_csv_azure(mock_fsspec):
    mock_file = MagicMock()
    mock_fsspec.return_value.__enter__ = MagicMock(return_value=mock_file)
    mock_fsspec.return_value.__exit__ = MagicMock(return_value=None)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write("id,name\n1,test")
        path = Path(f.name)

    try:
        storage = CloudStorage(
            provider="azure", container="data", account_name="myaccount"
        )
        result = storage.upload_csv(str(path), "instruments.csv")

        assert "abfs://" in result
        assert "myaccount" in result
        mock_fsspec.assert_called()
    finally:
        path.unlink()


@patch("src.storage.fsspec.open")
def test_upload_csv_s3_failure(mock_fsspec):
    mock_fsspec.side_effect = IOError("Connection failed")

    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write("id,name\n1,test")
        path = Path(f.name)

    try:
        storage = CloudStorage(provider="s3", bucket="test")
        with pytest.raises(IOError, match="S3 upload failed"):
            storage.upload_csv(str(path), "output.csv")
    finally:
        path.unlink()
