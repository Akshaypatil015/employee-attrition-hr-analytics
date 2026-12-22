"""Unit tests for data validation and cleaning functions in src/load_clean.py."""

from __future__ import annotations

import pandas as pd
import pytest

from src.load_clean import (
    add_analysis_bands,
    clean_data,
    find_constant_columns,
    find_id_columns,
    validate_required_columns,
)


def _sample_raw_df() -> pd.DataFrame:
    """Create a small, realistic raw DataFrame matching key IBM HR columns."""
    return pd.DataFrame(
        {
            "Age": [24, 34, 46, 58],
            "Attrition": ["Yes", "No", "No", "Yes"],
            "OverTime": ["Yes", "No", "No", "Yes"],
            "Department": ["Sales", "Research & Development", "Human Resources", "Sales"],
            "JobRole": [
                "Sales Representative",
                "Research Scientist",
                "Human Resources",
                "Sales Executive",
            ],
            "MonthlyIncome": [2200, 4800, 8500, 14000],
            "YearsAtCompany": [1, 3, 7, 12],
            "WorkLifeBalance": [1, 3, 4, 2],
            "JobSatisfaction": [2, 4, 3, 1],
            "EmployeeNumber": [101, 102, 103, 104],
            "EmployeeCount": [1, 1, 1, 1],
            "StandardHours": [80, 80, 80, 80],
            "Over18": ["Y", "Y", "Y", "Y"],
        }
    )


def test_validate_required_columns_passes() -> None:
    """Validation succeeds when all required columns are present."""
    df = _sample_raw_df()
    validate_required_columns(df)


def test_validate_required_columns_raises_on_missing() -> None:
    """Validation raises ValueError listing any missing required columns."""
    df = _sample_raw_df().drop(columns=["OverTime", "MonthlyIncome"])
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_required_columns(df)


def test_find_constant_columns_detects_expected() -> None:
    """Constant columns with a single unique value are detected accurately."""
    df = _sample_raw_df()
    const_cols = find_constant_columns(df)
    assert set(const_cols) == {"EmployeeCount", "StandardHours", "Over18"}


def test_find_id_columns_detects_employee_number() -> None:
    """Unique integer ID columns containing 'number' or 'id' are detected."""
    df = _sample_raw_df()
    id_cols = find_id_columns(df)
    assert "EmployeeNumber" in id_cols


def test_clean_data_drops_duplicates_and_constants() -> None:
    """clean_data removes exact duplicate rows and drops constant columns."""
    df = _sample_raw_df()
    df_with_dup = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    cleaned = clean_data(df_with_dup)

    assert len(cleaned) == len(df)
    assert "EmployeeCount" not in cleaned.columns
    assert "StandardHours" not in cleaned.columns
    assert "Over18" not in cleaned.columns


def test_clean_data_strips_whitespace_and_encodes_flags() -> None:
    """Whitespace is stripped and Attrition/OverTime are mapped to 1/0 integers."""
    df = _sample_raw_df()
    df["Attrition"] = [" Yes ", "No ", " No", "Yes"]
    df["OverTime"] = ["Yes ", " No", "No", " Yes "]

    cleaned = clean_data(df)
    assert cleaned["AttritionFlag"].tolist() == [1, 0, 0, 1]
    assert cleaned["OverTimeFlag"].tolist() == [1, 0, 0, 1]
    assert cleaned["Attrition"].tolist() == ["Yes", "No", "No", "Yes"]


def test_clean_data_raises_on_invalid_attrition_value() -> None:
    """Unexpected labels in Attrition raise a ValueError instead of silent NaNs."""
    df = _sample_raw_df()
    df.loc[0, "Attrition"] = "Maybe"
    with pytest.raises(ValueError, match="Unexpected values in Attrition"):
        clean_data(df)


def test_add_analysis_bands_and_high_risk_flag() -> None:
    """Age, income, tenure bands and HighRiskFlag are assigned accurately."""
    df = _sample_raw_df()
    banded = add_analysis_bands(df)

    assert banded["AgeGroup"].tolist() == ["18-25", "26-35", "46-55", "56+"]
    assert banded["IncomeBand"].tolist() == [
        "Low (<3k)",
        "Lower-Mid (3k-6k)",
        "Upper-Mid (6k-10k)",
        "High (10k+)",
    ]
    assert banded["TenureBand"].tolist() == ["0-1 yr", "2-3 yrs", "7-10 yrs", "10+ yrs"]
    # Only row 0 has OverTime=Yes, Low (<3k), and Tenure <= 3 yrs
    assert banded["HighRiskFlag"].tolist() == [1, 0, 0, 0]
