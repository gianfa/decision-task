"""Tests for the toy ML model."""

import numpy as np
import pytest

from src.model import SimpleRegressionModel


def test_model_initialization():
    """Test that model initializes without errors."""
    model = SimpleRegressionModel()
    assert not model.is_trained


def test_model_training():
    """Test basic training."""
    model = SimpleRegressionModel()
    X = np.array([[1.0, 2.0], [2.0, 3.0], [3.0, 4.0]])
    y = np.array([1.5, 2.5, 3.5])

    model.train(X, y)
    assert model.is_trained


def test_model_prediction():
    """Test prediction after training."""
    model = SimpleRegressionModel()
    X_train = np.array([[1.0, 2.0], [2.0, 3.0], [3.0, 4.0]])
    y_train = np.array([1.5, 2.5, 3.5])

    model.train(X_train, y_train)

    X_test = np.array([[1.5, 2.5]])
    predictions = model.predict(X_test)

    assert len(predictions) == 1
    assert isinstance(predictions[0], (float, np.floating))


def test_prediction_before_training_fails():
    """Test that prediction before training raises error."""
    model = SimpleRegressionModel()
    X = np.array([[1.0, 2.0]])

    with pytest.raises(ValueError, match="not trained"):
        model.predict(X)
