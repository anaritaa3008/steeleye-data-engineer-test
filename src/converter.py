import pandas as pd

from src.logger import LoggerSetup


logger = LoggerSetup.get_logger(__name__)


class CSVConverter:

    @staticmethod
    def add_a_count_column(df: pd.DataFrame) -> pd.DataFrame:
        if "FinInstrmGnlAttrbts.FullNm" not in df.columns:
            logger.error("Missing FullNm column for a_count")
            raise ValueError("FullNm column not found")

        df = df.copy()
        df["a_count"] = df["FinInstrmGnlAttrbts.FullNm"].str.count("a")
        logger.info("Added a_count column")
        return df

    @staticmethod
    def add_contains_a_column(df: pd.DataFrame) -> pd.DataFrame:
        if "a_count" not in df.columns:
            logger.error("Missing a_count column for contains_a")
            raise ValueError("a_count column not found, run add_a_count_column first")

        df = df.copy()
        df["contains_a"] = df["a_count"].apply(lambda x: "YES" if x > 0 else "NO")
        logger.info("Added contains_a column")
        return df

    @staticmethod
    def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
        df = CSVConverter.add_a_count_column(df)
        df = CSVConverter.add_contains_a_column(df)
        logger.info("All derived columns added")
        return df
