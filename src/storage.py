from pathlib import Path
from typing import Literal

import fsspec

from src.logger import LoggerSetup

logger = LoggerSetup.get_logger(__name__)


class CloudStorage:
    def __init__(
        self,
        provider: Literal["s3", "azure"] = "s3",
        bucket: str = "",
        container: str = "",
        account_name: str = "",
    ):

        self.provider = provider
        self.bucket = bucket
        self.container = container
        self.account_name = account_name

        if provider == "s3" and not bucket:
            raise ValueError("S3 requires bucket parameter")
        if provider == "azure" and (not container or not account_name):
            raise ValueError("Azure requires container and account_name")

        logger.info(f"Initialized CloudStorage for {provider}")

    def upload_csv(self, local_path: str, remote_name: str) -> str:
        local_file = Path(local_path)
        if not local_file.exists():
            logger.error(f"Local file not found: {local_path}")
            raise FileNotFoundError(f"File not found: {local_path}")

        if self.provider == "s3":
            return self._upload_s3(local_path, remote_name)
        elif self.provider == "azure":
            return self._upload_azure(local_path, remote_name)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _upload_s3(self, local_path: str, remote_name: str) -> str:
        s3_path = f"s3://{self.bucket}/{remote_name}"
        try:
            with open(local_path, "rb") as f_in:
                with fsspec.open(s3_path, "wb", auto_mkdir=True) as f_out:
                    f_out.write(f_in.read())
            logger.info(f"Uploaded to S3: {s3_path}")
            return s3_path
        except Exception as e:
            logger.error(f"S3 upload failed: {e}")
            raise IOError(f"S3 upload failed: {e}") from e

    def _upload_azure(self, local_path: str, remote_name: str) -> str:
        azure_path = f"abfs://{self.container}@{self.account_name}.dfs.core.windows.net/{remote_name}"
        try:
            with open(local_path, "rb") as f_in:
                with fsspec.open(azure_path, "wb", auto_mkdir=True) as f_out:
                    f_out.write(f_in.read())
            logger.info(f"Uploaded to Azure: {azure_path}")
            return azure_path
        except Exception as e:
            logger.error(f"Azure upload failed: {e}")
            raise IOError(f"Azure upload failed: {e}") from e
