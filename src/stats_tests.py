"""Statistical hypothesis tests and publication-ready charts for HR attrition.

Performs:
  1. Chi-square test of independence: Attrition vs OverTime (+ Cramér's V)
  2. Welch's two-sample t-test: MonthlyIncome for leavers vs stayers (+ Cohen's d)
  3. Chi-square test of independence: Attrition vs Department (+ Cramér's V)
  4. Chi-square test of independence: Attrition vs JobRole (+ Cramér's V)
  5. Optional logistic regression (standardized numeric + key categorical drivers)
     to rank attrition drivers by odds ratio.

Also generates 6 labeled PNG charts in ``outputs/``:
  - attrition_by_overtime.png
  - attrition_by_job_role.png
  - attrition_by_income_band.png
  - attrition_by_tenure.png
  - attrition_by_work_life_balance.png
  - correlation_heatmap.png
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for scripts and CI
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
CLEAN_CSV_PATH: Path = PROJECT_ROOT / "data" / "processed" / "hr_attrition_clean.csv"
OUTPUTS_DIR: Path = PROJECT_ROOT / "outputs"
ALPHA: float = 0.05

# Consistent, colorblind-friendly palette
COLOR_PRIMARY: str = "#1F4E78"   # Deep steel blue
COLOR_ACCENT: str = "#C0392B"    # Muted crimson for attrition highlight
COLOR_NEUTRAL: str = "#7F8C8D"   # Slate gray

logger = logging.getLogger(__name__)


def cramers_v(contingency_table: pd.DataFrame) -> float:
    """Compute bias-uncorrected Cramér's V effect size for a chi-square test.

    Args:
        contingency_table: Observed count matrix from ``pd.crosstab``.

    Returns:
        Cramér's V value in [0, 1].
    """
    chi2, _, _, _ = stats.chi2_contingency(contingency_table)
    n = contingency_table.to_numpy().sum()
    min_dim = min(contingency_table.shape) - 1
    if min_dim <= 0 or n == 0:
        return 0.0
    return float(np.sqrt(chi2 / (n * min_dim)))


def cohens_d_welch(group1: np.ndarray, group2: np.ndarray) -> float:
    """Compute Cohen's d using the pooled average variance for Welch's t-test.

    Args:
        group1: Numeric values for group 1 (e.g., leavers).
        group2: Numeric values for group 2 (e.g., stayers).

    Returns:
        Signed Cohen's d (group1 mean - group2 mean divided by pooled SD).
    """
    var1 = np.var(group1, ddof=1)
    var2 = np.var(group2, ddof=1)
    pooled_sd = np.sqrt((var1 + var2) / 2.0)
    if pooled_sd == 0:
        return 0.0
    return float((np.mean(group1) - np.mean(group2)) / pooled_sd)


def interpret_cramers_v(v: float, df_min: int) -> str:
    """Return a plain-English effect size label for Cramér's V."""
    # Standard Cohen (1988) guideline thresholds scaled by min(r-1, c-1)
    if df_min <= 1:
        small, medium, large = 0.10, 0.30, 0.50
    elif df_min == 2:
        small, medium, large = 0.07, 0.21, 0.35
    else:
        small, medium, large = 0.06, 0.17, 0.29

    if v < small:
        return "negligible"
    if v < medium:
        return "small"
    if v < large:
        return "medium"
    return "large"


def run_chi_square_test(df: pd.DataFrame, feature: str, target: str = "Attrition") -> dict[str, Any]:
    """Run a chi-square test of independence between a categorical feature and Attrition.

    Args:
        df: Cleaned HR DataFrame.
        feature: Categorical column to test.
        target: Binary target column name (default 'Attrition').

    Returns:
        Dictionary containing test statistics, assumption check, effect size, and decision.
    """
    table = pd.crosstab(df[feature], df[target])
    chi2, p_val, dof, expected = stats.chi2_contingency(table)
    v = cramers_v(table)
    min_expected = float(expected.min())
    assumption_ok = bool(min_expected >= 5.0)
    df_min = min(table.shape) - 1

    return {
        "test": f"Chi-square: {target} vs {feature}",
        "h0": f"{target} and {feature} are independent (no association).",
        "h1": f"{target} and {feature} are associated (not independent).",
        "statistic": float(chi2),
        "dof": int(dof),
        "p_value": float(p_val),
        "effect_size_name": "Cramér's V",
        "effect_size": float(v),
        "effect_label": interpret_cramers_v(v, df_min),
        "min_expected_count": min_expected,
        "assumption_met": assumption_ok,
        "reject_h0": bool(p_val < ALPHA),
    }


def run_welch_income_test(df: pd.DataFrame) -> dict[str, Any]:
    """Run Welch's two-sample t-test comparing MonthlyIncome of leavers vs stayers.

    Args:
        df: Cleaned HR DataFrame.

    Returns:
        Dictionary containing means, t-statistic, p-value, Cohen's d, and assumption notes.
    """
    leavers = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"].to_numpy(dtype=float)
    stayers = df.loc[df["Attrition"] == "No", "MonthlyIncome"].to_numpy(dtype=float)

    t_stat, p_val = stats.ttest_ind(leavers, stayers, equal_var=False)
    d = cohens_d_welch(leavers, stayers)
    abs_d = abs(d)
    effect_label = "negligible" if abs_d < 0.2 else "small" if abs_d < 0.5 else "medium" if abs_d < 0.8 else "large"

    # Levene's test to document why Welch's t-test is preferred over Student's t-test
    levene_stat, levene_p = stats.levene(leavers, stayers)

    return {
        "test": "Welch t-test: MonthlyIncome (Leavers vs Stayers)",
        "h0": "Mean MonthlyIncome is equal for leavers and stayers.",
        "h1": "Mean MonthlyIncome differs between leavers and stayers.",
        "n_leavers": int(len(leavers)),
        "n_stayers": int(len(stayers)),
        "mean_leavers": float(np.mean(leavers)),
        "mean_stayers": float(np.mean(stayers)),
        "std_leavers": float(np.std(leavers, ddof=1)),
        "std_stayers": float(np.std(stayers, ddof=1)),
        "statistic": float(t_stat),
        "p_value": float(p_val),
        "effect_size_name": "Cohen's d",
        "effect_size": float(d),
        "effect_label": effect_label,
        "levene_stat": float(levene_stat),
        "levene_p": float(levene_p),
        "equal_variance_plausible": bool(levene_p >= ALPHA),
        "reject_h0": bool(p_val < ALPHA),
    }


def run_logistic_regression_drivers(df: pd.DataFrame) -> pd.DataFrame:
    """Fit a simple interpretable logistic regression to rank attrition drivers by odds ratio.

    Numeric predictors are standardized (mean 0, std 1) so each numeric odds ratio
    represents the multiplicative change in attrition odds for a 1-standard-deviation
    increase, holding other predictors constant. Categorical predictors are one-hot
    encoded with the first level dropped as reference.

    Args:
        df: Cleaned HR DataFrame.

    Returns:
        DataFrame sorted by absolute log-odds containing feature, coefficient, and odds ratio.
    """
    numeric_features = [
        "Age",
        "MonthlyIncome",
        "YearsAtCompany",
        "TotalWorkingYears",
        "JobSatisfaction",
        "WorkLifeBalance",
        "EnvironmentSatisfaction",
        "DistanceFromHome",
    ]
    categorical_features = ["OverTime", "MaritalStatus", "BusinessTravel", "Department"]

    X = df[numeric_features + categorical_features]
    y = df["AttritionFlag"].to_numpy()

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            ("cat", OneHotEncoder(drop="first", sparse_output=False), categorical_features),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    pipeline.fit(X, y)

    feature_names = pipeline.named_steps["preprocessor"].get_feature_names_out()
    coefs = pipeline.named_steps["model"].coef_[0]
    odds_ratios = np.exp(coefs)

    results_df = pd.DataFrame(
        {
            "feature": [name.replace("num__", "").replace("cat__", "") for name in feature_names],
            "coefficient": coefs,
            "odds_ratio": odds_ratios,
            "abs_coef": np.abs(coefs),
        }
    ).sort_values("abs_coef", ascending=False)

    return results_df.drop(columns=["abs_coef"]).reset_index(drop=True)


def run_all_stats_tests(df: pd.DataFrame) -> tuple[list[dict[str, Any]], pd.DataFrame]:
    """Run all hypothesis tests and logistic regression driver ranking."""
    results = [
        run_chi_square_test(df, "OverTime"),
        run_welch_income_test(df),
        run_chi_square_test(df, "Department"),
        run_chi_square_test(df, "JobRole"),
    ]
    odds_df = run_logistic_regression_drivers(df)
    return results, odds_df


def _setup_plot_style() -> None:
    """Apply a clean, presentation-ready Matplotlib/Seaborn style."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["figure.dpi"] = 150
    plt.rcParams["axes.titleweight"] = "bold"
    plt.rcParams["axes.edgecolor"] = "#CCCCCC"


def _rate_table(df: pd.DataFrame, group_col: str, order: list[str] | None = None) -> pd.DataFrame:
    """Compute headcount, attrition count, and attrition rate (%) by a group column."""
    summary = (
        df.groupby(group_col, as_index=False)
        .agg(total=("AttritionFlag", "count"), leavers=("AttritionFlag", "sum"))
    )
    summary["attrition_rate_pct"] = summary["leavers"] / summary["total"] * 100.0
    if order is not None:
        summary[group_col] = pd.Categorical(summary[group_col], categories=order, ordered=True)
        summary = summary.sort_values(group_col)
    else:
        summary = summary.sort_values("attrition_rate_pct", ascending=True)
    return summary


def generate_charts(df: pd.DataFrame, outputs_dir: Path = OUTPUTS_DIR) -> list[Path]:
    """Generate and save all 6 required analytical PNG charts to ``outputs/``.

    Args:
        df: Cleaned HR DataFrame.
        outputs_dir: Target directory for PNG charts.

    Returns:
        List of saved chart file paths.
    """
    outputs_dir.mkdir(parents=True, exist_ok=True)
    _setup_plot_style()
    overall_rate = df["AttritionFlag"].mean() * 100.0
    saved_paths: list[Path] = []

    # 1. Attrition by OverTime
    ot_summary = _rate_table(df, "OverTime", order=["No", "Yes"])
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(
        ot_summary["OverTime"],
        ot_summary["attrition_rate_pct"],
        color=[COLOR_PRIMARY, COLOR_ACCENT],
        width=0.55,
    )
    ax.axhline(overall_rate, color=COLOR_NEUTRAL, linestyle="--", linewidth=1.2, label=f"Overall avg ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, ot_summary.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.8,
            f"{row['attrition_rate_pct']:.1f}%\n(n={row['leavers']}/{row['total']})",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_title("Attrition Rate by Overtime Status", fontsize=14, pad=12)
    ax.set_xlabel("Works Overtime")
    ax.set_ylabel("Attrition Rate (%)")
    ax.set_ylim(0, max(ot_summary["attrition_rate_pct"]) * 1.28)
    ax.legend(frameon=True)
    sns.despine()
    path = outputs_dir / "attrition_by_overtime.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    saved_paths.append(path)

    # 2. Attrition by Job Role (horizontal bar for readability)
    role_summary = _rate_table(df, "JobRole")
    fig, ax = plt.subplots(figsize=(9, 6))
    colors = [COLOR_ACCENT if r >= overall_rate else COLOR_PRIMARY for r in role_summary["attrition_rate_pct"]]
    bars = ax.barh(role_summary["JobRole"], role_summary["attrition_rate_pct"], color=colors)
    ax.axvline(overall_rate, color=COLOR_NEUTRAL, linestyle="--", linewidth=1.2, label=f"Overall avg ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, role_summary.iterrows()):
        ax.text(
            bar.get_width() + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{row['attrition_rate_pct']:.1f}% ({row['leavers']}/{row['total']})",
            va="center",
            fontsize=9,
        )
    ax.set_title("Attrition Rate by Job Role", fontsize=14, pad=12)
    ax.set_xlabel("Attrition Rate (%)")
    ax.set_ylabel("")
    ax.set_xlim(0, max(role_summary["attrition_rate_pct"]) * 1.26)
    ax.legend(loc="lower right", frameon=True)
    sns.despine()
    path = outputs_dir / "attrition_by_job_role.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    saved_paths.append(path)

    # 3. Attrition by Income Band
    income_order = ["Low (<3k)", "Lower-Mid (3k-6k)", "Upper-Mid (6k-10k)", "High (10k+)"]
    inc_summary = _rate_table(df, "IncomeBand", order=income_order)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        inc_summary["IncomeBand"],
        inc_summary["attrition_rate_pct"],
        color=[COLOR_ACCENT if r >= overall_rate else COLOR_PRIMARY for r in inc_summary["attrition_rate_pct"]],
        width=0.6,
    )
    ax.axhline(overall_rate, color=COLOR_NEUTRAL, linestyle="--", linewidth=1.2, label=f"Overall avg ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, inc_summary.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.6,
            f"{row['attrition_rate_pct']:.1f}%\n(n={row['leavers']}/{row['total']})",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    ax.set_title("Attrition Rate by Monthly Income Band", fontsize=14, pad=12)
    ax.set_xlabel("Monthly Income Band (USD)")
    ax.set_ylabel("Attrition Rate (%)")
    ax.set_ylim(0, max(inc_summary["attrition_rate_pct"]) * 1.28)
    ax.legend(frameon=True)
    sns.despine()
    path = outputs_dir / "attrition_by_income_band.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    saved_paths.append(path)

    # 4. Attrition by Tenure Band
    tenure_order = ["0-1 yr", "2-3 yrs", "4-6 yrs", "7-10 yrs", "10+ yrs"]
    ten_summary = _rate_table(df, "TenureBand", order=tenure_order)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.bar(
        ten_summary["TenureBand"],
        ten_summary["attrition_rate_pct"],
        color=[COLOR_ACCENT if r >= overall_rate else COLOR_PRIMARY for r in ten_summary["attrition_rate_pct"]],
        width=0.6,
    )
    ax.axhline(overall_rate, color=COLOR_NEUTRAL, linestyle="--", linewidth=1.2, label=f"Overall avg ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, ten_summary.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.6,
            f"{row['attrition_rate_pct']:.1f}%\n(n={row['leavers']}/{row['total']})",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    ax.set_title("Attrition Rate by Tenure at Company", fontsize=14, pad=12)
    ax.set_xlabel("Years at Company Band")
    ax.set_ylabel("Attrition Rate (%)")
    ax.set_ylim(0, max(ten_summary["attrition_rate_pct"]) * 1.28)
    ax.legend(frameon=True)
    sns.despine()
    path = outputs_dir / "attrition_by_tenure.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    saved_paths.append(path)

    # 5. Attrition by Work-Life Balance
    wlb_order = ["1 - Bad", "2 - Good", "3 - Better", "4 - Best"]
    wlb_summary = _rate_table(df, "WorkLifeBalanceLabel", order=wlb_order)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        wlb_summary["WorkLifeBalanceLabel"],
        wlb_summary["attrition_rate_pct"],
        color=[COLOR_ACCENT if r >= overall_rate else COLOR_PRIMARY for r in wlb_summary["attrition_rate_pct"]],
        width=0.6,
    )
    ax.axhline(overall_rate, color=COLOR_NEUTRAL, linestyle="--", linewidth=1.2, label=f"Overall avg ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, wlb_summary.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.6,
            f"{row['attrition_rate_pct']:.1f}%\n(n={row['leavers']}/{row['total']})",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    ax.set_title("Attrition Rate by Work-Life Balance Rating", fontsize=14, pad=12)
    ax.set_xlabel("Work-Life Balance Rating")
    ax.set_ylabel("Attrition Rate (%)")
    ax.set_ylim(0, max(wlb_summary["attrition_rate_pct"]) * 1.28)
    ax.legend(frameon=True)
    sns.despine()
    path = outputs_dir / "attrition_by_work_life_balance.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    saved_paths.append(path)

    # 6. Correlation Heatmap of numeric features + AttritionFlag + OverTimeFlag
    corr_cols = [
        "AttritionFlag",
        "OverTimeFlag",
        "Age",
        "MonthlyIncome",
        "TotalWorkingYears",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsWithCurrManager",
        "JobLevel",
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "WorkLifeBalance",
        "DistanceFromHome",
        "StockOptionLevel",
    ]
    corr_matrix = df[corr_cols].corr()
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    fig, ax = plt.subplots(figsize=(11, 8.5))
    sns.heatmap(
        corr_matrix,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        linewidths=0.5,
        cbar_kws={"shrink": 0.8},
        ax=ax,
    )
    ax.set_title("Correlation Heatmap of Key HR Metrics & Attrition", fontsize=14, pad=12)
    path = outputs_dir / "correlation_heatmap.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    saved_paths.append(path)

    logger.info("Generated %d charts in %s", len(saved_paths), outputs_dir)
    return saved_paths


def print_test_report(results: list[dict[str, Any]], odds_df: pd.DataFrame) -> None:
    """Print a readable summary of all statistical tests and odds ratios."""
    print("\n" + "=" * 72)
    print("STATISTICAL HYPOTHESIS TESTS (alpha = 0.05)")
    print("=" * 72)
    for res in results:
        print(f"\n--- {res['test']} ---")
        print(f"H0: {res['h0']}")
        print(f"H1: {res['h1']}")
        if "dof" in res:
            print(f"chi2 = {res['statistic']:.4f}, dof = {res['dof']}, p-value = {res['p_value']:.4e}")
            print(f"{res['effect_size_name']} = {res['effect_size']:.4f} ({res['effect_label']})")
            print(f"Assumption (min expected count >= 5): min = {res['min_expected_count']:.2f} -> {'MET' if res['assumption_met'] else 'NOT MET'}")
        else:
            print(f"Leavers mean = ${res['mean_leavers']:,.2f} (n={res['n_leavers']}, sd=${res['std_leavers']:,.2f})")
            print(f"Stayers mean = ${res['mean_stayers']:,.2f} (n={res['n_stayers']}, sd=${res['std_stayers']:,.2f})")
            print(f"Welch t = {res['statistic']:.4f}, p-value = {res['p_value']:.4e}")
            print(f"{res['effect_size_name']} = {res['effect_size']:.4f} ({res['effect_label']})")
            print(f"Levene variance test: F = {res['levene_stat']:.4f}, p = {res['levene_p']:.4e} (equal var plausible: {res['equal_variance_plausible']})")
        print(f"Decision: {'REJECT H0' if res['reject_h0'] else 'FAIL TO REJECT H0'} at alpha = {ALPHA}")

    print("\n" + "=" * 72)
    print("LOGISTIC REGRESSION — ODDS RATIOS (Top Attrition Drivers)")
    print("=" * 72)
    print(odds_df.to_string(index=False, formatters={"coefficient": "{:.4f}".format, "odds_ratio": "{:.4f}".format}))


def main() -> None:
    """Load cleaned data, run statistical tests, print report, and save PNG charts."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    if not CLEAN_CSV_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned data not found at {CLEAN_CSV_PATH}. Run src/load_clean.py first."
        )
    df = pd.read_csv(CLEAN_CSV_PATH)
    results, odds_df = run_all_stats_tests(df)
    print_test_report(results, odds_df)
    generate_charts(df, OUTPUTS_DIR)


if __name__ == "__main__":
    main()
