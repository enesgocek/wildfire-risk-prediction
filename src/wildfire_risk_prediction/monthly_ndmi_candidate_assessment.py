"""Decode a frozen candidate's output without changing its trained model."""

from wildfire_risk_prediction.monthly_ndmi_experiments import restore_ndmi


class DecodedPredictor:
    def __init__(self, model, mode):
        self.model, self.mode = model, mode

    def predict(self, X, *, iteration_range):
        raw = self.model.predict(X, iteration_range=iteration_range)
        return restore_ndmi(raw, X, self.mode)
