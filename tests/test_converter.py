import pandas as pd
import pytest

from src.converter import CSVConverter


def test_add_a_count_column():
    df = pd.DataFrame(
        {"FinInstrmGnlAttrbts.FullNm": ["apple", "banana", "Acme", "xyz"]}
    )
    result = CSVConverter.add_a_count_column(df)

    assert "a_count" in result.columns
    assert result.iloc[0]["a_count"] == 1  # apple has 1 'a'
    assert result.iloc[1]["a_count"] == 3  # banana has 3 'a's
    assert result.iloc[2]["a_count"] == 0  # Acme has 0 lowercase 'a's
    assert result.iloc[3]["a_count"] == 0  # xyz has 0 'a's


def test_add_contains_a_column():
    df = pd.DataFrame({"a_count": [0, 1, 3, 0]})
    result = CSVConverter.add_contains_a_column(df)

    assert "contains_a" in result.columns
    assert result.iloc[0]["contains_a"] == "NO"
    assert result.iloc[1]["contains_a"] == "YES"
    assert result.iloc[2]["contains_a"] == "YES"
    assert result.iloc[3]["contains_a"] == "NO"


def test_add_derived_columns():
    df = pd.DataFrame({"FinInstrmGnlAttrbts.FullNm": ["apple", "xyz"], "Id": [1, 2]})
    result = CSVConverter.add_derived_columns(df)

    assert "a_count" in result.columns
    assert "contains_a" in result.columns
    assert result.iloc[0]["a_count"] == 1
    assert result.iloc[0]["contains_a"] == "YES"
    assert result.iloc[1]["a_count"] == 0
    assert result.iloc[1]["contains_a"] == "NO"


def test_add_a_count_missing_fullnm():
    df = pd.DataFrame({"other": [1, 2]})
    with pytest.raises(ValueError, match="FullNm column not found"):
        CSVConverter.add_a_count_column(df)


def test_add_contains_a_missing_a_count():
    df = pd.DataFrame({"other": [1, 2]})
    with pytest.raises(ValueError, match="a_count column not found"):
        CSVConverter.add_contains_a_column(df)


def test_derived_columns_preserves_data():
    df = pd.DataFrame(
        {
            "FinInstrmGnlAttrbts.FullNm": ["Apple"],
            "FinInstrmGnlAttrbts.Id": ["ID001"],
            "FinInstrmGnlAttrbts.ClssfctnTp": ["EQUITY"],
        }
    )
    result = CSVConverter.add_derived_columns(df)

    assert result.iloc[0]["FinInstrmGnlAttrbts.Id"] == "ID001"
    assert result.iloc[0]["FinInstrmGnlAttrbts.ClssfctnTp"] == "EQUITY"
