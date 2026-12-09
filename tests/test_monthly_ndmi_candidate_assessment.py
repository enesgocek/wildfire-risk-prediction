"""A delta model must be restored before it is presented as an NDMI prediction."""

import numpy as np
import pandas as pd

from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor


def test_decoder_calls_only_predict_and_restores_past_ndmi():
    class Model:
        def predict(self, data, *, iteration_range):
            assert iteration_range == (0, 17)
            return np.array([0.04, -0.03])

    X = pd.DataFrame({"vegetation_30d_ndmi": [0.2, 0.1]})
    predicted = DecodedPredictor(Model(), "delta_from_past_30d_ndmi").predict(
        X, iteration_range=(0, 17)
    )
    np.testing.assert_allclose(predicted, [0.24, 0.07])
