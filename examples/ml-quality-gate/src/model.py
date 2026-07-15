"""Minimal ML model implementation."""

from sklearn.linear_model import LinearRegression
import numpy as np


class SimpleRegressionModel:
    """A simple linear regression wrapper."""

    def __init__(self):
        self.model = LinearRegression()
        self.is_trained = False

    def train(self, X, y):
        """Train the model."""
        self.model.fit(X, y)
        self.is_trained = True

    def predict(self, X):
        """Make predictions."""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        return self.model.predict(X)

    def score(self, X, y):
        """Compute R^2 score."""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        return self.model.score(X, y)
