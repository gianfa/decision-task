#!/usr/bin/env python3
"""Training script for the toy ML model."""

import csv
from pathlib import Path
import sys

import numpy as np

from model import SimpleRegressionModel


def load_data(csv_path):
    """Load data from CSV file."""
    X = []
    y = []

    with open(csv_path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                x1 = float(row["x1"])
                x2 = float(row["x2"])
                target = float(row["target"])
                X.append([x1, x2])
                y.append(target)
            except (ValueError, KeyError) as e:
                print(f"Warning: Skipped row due to {e}")

    return np.array(X), np.array(y)


def main():
    data_path = Path(__file__).parent.parent / "data" / "sample.csv"

    if not data_path.exists():
        print(f"Error: {data_path} not found")
        sys.exit(1)

    print(f"Loading data from {data_path}")
    X, y = load_data(data_path)

    print(f"Loaded {len(X)} samples with {X.shape[1]} features")

    model = SimpleRegressionModel()
    model.train(X, y)
    score = model.score(X, y)

    print(f"Training complete. R^2 score: {score:.4f}")


if __name__ == "__main__":
    main()
