import argparse
from pathlib import Path

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Aithos SRS v3 AI pipeline")
    parser.add_argument("--data", type=Path, required=True, help="Processed daily CSV")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--electricity-price",
        type=float,
        default=None,
        help="Approved JOD/kWh tariff; omit to skip backend JSON export",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    result = run_pipeline(args.data, args.output_dir, args.electricity_price)
    print(f"Predictions: {result.prediction_rows}")
    print(f"Anomalies: {result.anomaly_rows}")
    print(f"Diesel candidates: {result.diesel_candidates}")
    print(f"Backend JSON: {result.backend_json or 'not created (tariff required)'}")


if __name__ == "__main__":
    main()

