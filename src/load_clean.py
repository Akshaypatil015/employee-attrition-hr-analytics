"""Load, validate, clean, and store the IBM HR Employee Attrition dataset.

This script reads the raw CSV from ``data/raw/``, performs data quality checks
(duplicates, missing values, data types, constant columns, and ID columns),
engineers analysis-friendly features (binary attrition flag, age/income/tenure
bands, and high-risk profile flag), writes a cleaned CSV to ``data/processed/``,
and loads the cleaned table into a local SQLite database.
"""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

# Project root is the parent directory of src/
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
RAW_DATA_PATH: Path = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
PROCESSED_DIR: Path = PROJECT_ROOT / "data" / "processed"
CLEAN_CSV_PATH: Path = PROCESSED_DIR / "hr_attrition_clean.csv"
SQLITE_DB_PATH: Path = PROCESSED_DIR / "hr_analytics.db"
TABLE_NAME: str = "employees"

REQUIRED_COLUMNS: tuple[str, ...] = (
    "Attrition",
    "OverTime",
    "Department",
    "JobRole",
    "MonthlyIncome",
    "YearsAtCompany",
    "Age",
    "WorkLifeBalance",
)

CONSTANT_COLUMNS_EXPECTED: tuple[str, ...] = (
    "EmployeeCount",
    "StandardHours",
    "Over18",
)

# Ordinal rating labels for clearer charts and Power BI visuals
SATISFACTION_LABELS: dict[int, str] = {
    1: "1 - Low",
    2: "2 - Medium",
    3: "3 - High",
    4: "4 - Very High",
}

WORK_LIFE_LABELS: dict[int, str] = {
    1: "1 - Bad",
    2: "2 - Good",
    3: "3 - Better",
    4: "4 - Best",
}

logger = logging.getLogger(__name__)


def configure_logging() -> None:
    """Configure simple console logging for pipeline traceability."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def load_raw_data(csv_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw IBM HR Attrition CSV into a DataFrame.

    Args:
        csv_path: Path to the raw CSV file.

    Returns:
        Raw DataFrame with original columns and values.

    Raises:
        FileNotFoundError: If the raw CSV file does not exist.
    """
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {csv_path}. "
            "Place WA_Fn-UseC_-HR-Employee-Attrition.csv in data/raw/."
        )
    df = pd.read_csv(csv_path)
    logger.info("Loaded raw data from %s | rows=%d, cols=%d", csv_path.name, df.shape[0], df.shape[1])
    return df


def validate_required_columns(df: pd.DataFrame, required: tuple[str, ...] = REQUIRED_COLUMNS) -> None:
    """Verify that all required analytical columns exist in the DataFrame.

    Args:
        df: Input DataFrame.
        required: Tuple of column names that must be present.

    Raises:
        ValueError: If one or more required columns are missing.
    """
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    logger.info("Validated required columns (%d/%d present)", len(required), len(required))


def find_constant_columns(df: pd.DataFrame) -> list[str]:
    """Identify columns that hold only a single unique value across all rows.

    Args:
        df: Input DataFrame.

    Returns:
        List of constant column names.
    """
    return [col for col in df.columns if df[col].nunique(dropna=False) <= 1]


def find_id_columns(df: pd.DataFrame) -> list[str]:
    """Identify likely unique identifier columns (all unique integers).

    Args:
        df: Input DataFrame.

    Returns:
        List of candidate ID column names.
    """
    id_cols: list[str] = []
    for col in df.columns:
        if pd.api.types.is_integer_dtype(df[col]) and df[col].nunique() == len(df):
            if "number" in col.lower() or "id" in col.lower():
                id_cols.append(col)
    return id_cols


def add_analysis_bands(df: pd.DataFrame) -> pd.DataFrame:
    """Create readable categorical bins and derived flags for analysis and BI.

    Args:
        df: DataFrame containing Age, MonthlyIncome, YearsAtCompany, OverTime,
            JobSatisfaction, and WorkLifeBalance.

    Returns:
        Copy of the DataFrame with added band and label columns.
    """
    out = df.copy()

    # Age bands aligned with typical career stages
    out["AgeGroup"] = pd.cut(
        out["Age"],
        bins=[17, 25, 35, 45, 55, 65],
        labels=["18-25", "26-35", "36-45", "46-55", "56+"],
        include_lowest=True,
    ).astype(str)

    # Monthly income bands (USD)
    out["IncomeBand"] = pd.cut(
        out["MonthlyIncome"],
        bins=[0, 3000, 6000, 10000, float("inf")],
        labels=["Low (<3k)", "Lower-Mid (3k-6k)", "Upper-Mid (6k-10k)", "High (10k+)"],
        include_lowest=True,
    ).astype(str)

    # Company tenure bands (years)
    out["TenureBand"] = pd.cut(
        out["YearsAtCompany"],
        bins=[-1, 1, 3, 6, 10, float("inf")],
        labels=["0-1 yr", "2-3 yrs", "4-6 yrs", "7-10 yrs", "10+ yrs"],
        include_lowest=True,
    ).astype(str)

    # Readable labels for survey ratings
    out["WorkLifeBalanceLabel"] = out["WorkLifeBalance"].map(WORK_LIFE_LABELS).fillna("Unknown")
    out["JobSatisfactionLabel"] = out["JobSatisfaction"].map(SATISFACTION_LABELS).fillna("Unknown")

    # Simple high-risk profile flag matching SQL query:
    # OverTime == 'Yes' AND Low income (<3k) AND short tenure (0-3 yrs)
    out["HighRiskFlag"] = (
        (out["OverTime"] == "Yes")
        & (out["IncomeBand"] == "Low (<3k)")
        & (out["TenureBand"].isin(["0-1 yr", "2-3 yrs"]))
    ).astype(int)

    return out


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the raw HR Attrition DataFrame and log each step with row counts.

    Steps:
        1. Validate required columns.
        2. Strip whitespace from string/object columns.
        3. Drop exact duplicate rows.
        4. Log missing values and drop rows only if critical target is missing.
        5. Detect and drop constant columns (no analytical variance).
        6. Detect ID columns (retained as EmployeeNumber for traceability, excluded from modeling).
        7. Convert Attrition ('Yes'/'No') to binary ``AttritionFlag`` (1/0).
        8. Convert OverTime ('Yes'/'No') to binary ``OverTimeFlag`` (1/0).
        9. Add AgeGroup, IncomeBand, TenureBand, rating labels, and HighRiskFlag.

    Args:
        df: Raw HR Attrition DataFrame.

    Returns:
        Cleaned and feature-enriched DataFrame.
    """
    validate_required_columns(df)
    cleaned = df.copy()
    logger.info("Start cleaning | rows=%d, cols=%d", cleaned.shape[0], cleaned.shape[1])

    # 1. Strip whitespace in text columns to avoid silent category splits
    text_cols = cleaned.select_dtypes(include=["object", "string"]).columns.tolist()
    for col in text_cols:
        cleaned[col] = cleaned[col].astype(str).str.strip()
    logger.info("Trimmed whitespace across %d text columns", len(text_cols))

    # 2. Remove exact duplicate rows
    dup_count = int(cleaned.duplicated().sum())
    if dup_count > 0:
        cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    logger.info("Duplicate check | removed=%d, rows=%d", dup_count, len(cleaned))

    # 3. Missing values check
    total_nulls = int(cleaned.isna().sum().sum())
    logger.info("Missing value check | total_nulls=%d, rows=%d", total_nulls, len(cleaned))
    if cleaned["Attrition"].isna().any():
        before = len(cleaned)
        cleaned = cleaned.dropna(subset=["Attrition"]).reset_index(drop=True)
        logger.info("Dropped rows with missing Attrition | removed=%d, rows=%d", before - len(cleaned), len(cleaned))

    # 4. Drop constant columns (e.g., EmployeeCount, StandardHours, Over18)
    const_cols = find_constant_columns(cleaned)
    if const_cols:
        cleaned = cleaned.drop(columns=const_cols)
    logger.info("Constant column check | dropped=%s, cols=%d", const_cols, cleaned.shape[1])

    # 5. Identify ID columns (keep EmployeeNumber in DB for record tracking)
    id_cols = find_id_columns(cleaned)
    logger.info("ID column check | detected=%s (retained for record lookup)", id_cols)

    # 6. Binary target and key driver encoding
    cleaned["AttritionFlag"] = cleaned["Attrition"].map({"Yes": 1, "No": 0})
    if cleaned["AttritionFlag"].isna().any():
        invalid = cleaned.loc[cleaned["AttritionFlag"].isna(), "Attrition"].unique().tolist()
        raise ValueError(f"Unexpected values in Attrition column: {invalid}")
    cleaned["AttritionFlag"] = cleaned["AttritionFlag"].astype(int)

    cleaned["OverTimeFlag"] = cleaned["OverTime"].map({"Yes": 1, "No": 0})
    if cleaned["OverTimeFlag"].isna().any():
        invalid = cleaned.loc[cleaned["OverTimeFlag"].isna(), "OverTime"].unique().tolist()
        raise ValueError(f"Unexpected values in OverTime column: {invalid}")
    cleaned["OverTimeFlag"] = cleaned["OverTimeFlag"].astype(int)

    # 7. Engineer readable bands and high-risk flag
    cleaned = add_analysis_bands(cleaned)
    logger.info(
        "Engineered bands and flags | rows=%d, cols=%d, attrition_yes=%d (%.2f%%)",
        cleaned.shape[0],
        cleaned.shape[1],
        int(cleaned["AttritionFlag"].sum()),
        cleaned["AttritionFlag"].mean() * 100,
    )
    return cleaned


def save_to_csv_and_sqlite(
    df: pd.DataFrame,
    csv_path: Path = CLEAN_CSV_PATH,
    db_path: Path = SQLITE_DB_PATH,
    table_name: str = TABLE_NAME,
    schema_sql_path: Path | None = None,
) -> None:
    """Save the cleaned DataFrame to CSV and load it into SQLite.

    Args:
        df: Cleaned DataFrame.
        csv_path: Output path for processed CSV.
        db_path: Output path for SQLite database.
        table_name: Target SQLite table name.
        schema_sql_path: Optional path to ``01_schema.sql`` to create the table schema first.
    """
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(csv_path, index=False)
    logger.info("Saved cleaned CSV to %s | rows=%d, cols=%d", csv_path, df.shape[0], df.shape[1])

    with sqlite3.connect(db_path) as conn:
        if schema_sql_path is not None and schema_sql_path.exists():
            conn.executescript(schema_sql_path.read_text(encoding="utf-8"))
            logger.info("Applied schema from %s", schema_sql_path.name)
            df.to_sql(table_name, conn, if_exists="append", index=False)
        else:
            df.to_sql(table_name, conn, if_exists="replace", index=False)

        row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    logger.info("Loaded SQLite table '%s' in %s | rows=%d", table_name, db_path, row_count)


def main() -> None:
    """Run the full load -> validate -> clean -> save pipeline."""
    configure_logging()
    raw_df = load_raw_data(RAW_DATA_PATH)
    clean_df = clean_data(raw_df)
    schema_path = PROJECT_ROOT / "sql" / "01_schema.sql"
    save_to_csv_and_sqlite(clean_df, CLEAN_CSV_PATH, SQLITE_DB_PATH, TABLE_NAME, schema_path)


if __name__ == "__main__":
    main()
