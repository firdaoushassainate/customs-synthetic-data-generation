"""Compare two SDV single-table synthesizers on a rule-generated reference.

This consolidates the internship's GaussianCopula and CTGAN scripts; the
four-column experiment, equal sample size, constraints, and 300 CTGAN epochs
are preserved. Outputs are new runs, not the archived defense metrics.
"""
import argparse
import json
import time
from pathlib import Path

import pandas as pd

from src.validate import distribution_pct

COLUMNS = [
    "code_marchandise",
    "pays_origine_article",
    "poids_net_article_kg",
    "valeur_article_mad",
]
NUMERICAL = COLUMNS[2:]


def load_reference(workbook: Path) -> pd.DataFrame:
    """Read the four experimental variables, excluding relationship IDs."""
    frame = pd.read_excel(workbook, sheet_name="ARTICLE_DUM")[COLUMNS].copy()
    if frame.empty or frame.isna().any().any():
        raise ValueError("Reference must be nonempty and complete")
    for col in COLUMNS[:2]:
        frame[col] = frame[col].astype(str)
    return frame


def run_model(reference: pd.DataFrame, model: str, output: Path, epochs: int = 300) -> dict:
    """Fit a single model, sample an equal-size table, and export its evaluation."""
    from sdv.metadata import Metadata
    from sdv.single_table import GaussianCopulaSynthesizer, CTGANSynthesizer
    from sdv.evaluation.single_table import evaluate_quality

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    metadata = Metadata.detect_from_dataframe(data=reference, table_name="ARTICLE_DUM")
    settings = dict(metadata=metadata, enforce_min_max_values=True, enforce_rounding=True)
    if model == "gaussian_copula":
        synthesizer = GaussianCopulaSynthesizer(**settings)
        csv_name, workbook_name, sheet, prefix = (
            "articles_gaussiancopula.csv", "resultats_gaussiancopula.xlsx",
            "GAUSSIAN_COPULA", "GC",
        )
    elif model == "ctgan":
        if epochs < 1:
            raise ValueError("epochs must be positive")
        synthesizer = CTGANSynthesizer(
            **settings, epochs=epochs, verbose=False, enable_gpu=False
        )
        csv_name, workbook_name, sheet, prefix = (
            "articles_ctgan.csv", "resultats_ctgan.xlsx", "CTGAN", "CTGAN",
        )
    else:
        raise ValueError(f"Unknown model: {model}")

    print(f"Training {model} on {len(reference)} synthetic reference rows...")
    start = time.perf_counter()
    synthesizer.fit(data=reference)
    fit_seconds = time.perf_counter() - start
    start = time.perf_counter()
    synthetic = synthesizer.sample(num_rows=len(reference))
    sample_seconds = time.perf_counter() - start

    checks = {
        "nonpositive_weight": int((synthetic[NUMERICAL[0]] <= 0).sum()),
        "nonpositive_value": int((synthetic[NUMERICAL[1]] <= 0).sum()),
        "unknown_category": int((~synthetic[COLUMNS[0]].isin(reference[COLUMNS[0]])).sum()),
        "unknown_origin": int((~synthetic[COLUMNS[1]].isin(reference[COLUMNS[1]])).sum()),
    }
    # SDV's argument is named real_data, but the input is entirely synthetic.
    quality = evaluate_quality(real_data=reference, synthetic_data=synthetic, metadata=metadata)
    properties = {
        row["Property"]: float(row["Score"]) * 100
        for _, row in quality.get_properties().iterrows()
    }
    corr_reference = float(reference[NUMERICAL].corr().iloc[0, 1])
    corr_synthetic = float(synthetic[NUMERICAL].corr().iloc[0, 1])
    summary = {
        "model": model,
        "reference_rows": len(reference),
        "sample_rows": len(synthetic),
        "epochs": epochs if model == "ctgan" else None,
        "fit_seconds": fit_seconds,
        "sample_seconds": sample_seconds,
        "column_shapes_pct": properties.get("Column Shapes"),
        "column_pair_trends_pct": properties.get("Column Pair Trends"),
        "overall_quality_pct": float(quality.get_score()) * 100,
        "reference_weight_value_correlation": corr_reference,
        "synthetic_weight_value_correlation": corr_synthetic,
        "absolute_correlation_error": abs(corr_synthetic - corr_reference),
        **checks,
    }
    synthetic.to_csv(output / csv_name, sep=";", index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(output / workbook_name, engine="openpyxl") as writer:
        reference.to_excel(writer, sheet_name="REFERENCE", index=False)
        synthetic.to_excel(writer, sheet_name=sheet, index=False)
        pd.DataFrame(summary.items(), columns=["metric", "value"]).to_excel(
            writer, sheet_name="RESUME", index=False
        )
        for column, suffix in zip(COLUMNS[:2], ("Marchandise", "Origine")):
            distribution_pct(reference[column]).to_excel(writer, sheet_name=f"Ref_{suffix}")
            distribution_pct(synthetic[column]).to_excel(writer, sheet_name=f"{prefix}_{suffix}")
        reference[NUMERICAL].describe().round(2).to_excel(writer, sheet_name="Stats_Reference")
        synthetic[NUMERICAL].describe().round(2).to_excel(writer, sheet_name=f"Stats_{prefix}")
    (output / f"{model}_summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("outputs/reference/dum_synthetiques.xlsx"))
    parser.add_argument("--output", type=Path, default=Path("outputs/benchmark"))
    parser.add_argument("--model", choices=["both", "gaussian_copula", "ctgan"], default="both")
    parser.add_argument("--epochs", type=int, default=300, help="CTGAN only; use 300 for the original protocol")
    args = parser.parse_args()
    reference = load_reference(args.input)
    models = ("gaussian_copula", "ctgan") if args.model == "both" else (args.model,)
    for model in models:
        run_model(reference, model, args.output, args.epochs)


if __name__ == "__main__":
    main()
