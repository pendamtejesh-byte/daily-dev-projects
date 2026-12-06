import unittest

from src.train import build_pipeline, load_dataset, NUMERIC_FEATURES, CATEGORICAL_FEATURES


class ChurnPipelineTests(unittest.TestCase):
    def test_dataset_has_required_features_and_both_classes(self):
        data = load_dataset()
        for column in NUMERIC_FEATURES + CATEGORICAL_FEATURES + ["churn"]:
            self.assertIn(column, data.columns)
        self.assertEqual(set(data["churn"]), {"Yes", "No"})

    def test_pipeline_can_fit_and_predict(self):
        data = load_dataset()
        x = data[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
        y = data["churn"]
        model = build_pipeline()
        model.fit(x, y)
        predictions = model.predict(x.iloc[:3])
        self.assertEqual(len(predictions), 3)
        self.assertTrue(set(predictions).issubset({"Yes", "No"}))


if __name__ == "__main__":
    unittest.main()
