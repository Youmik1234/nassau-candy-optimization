from pathlib import Path
import sys
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ui_inputs import prepare_text_columns


DATA = ROOT / "data" / "processed"


class EditableTemplateTextColumnTests(unittest.TestCase):
    def test_all_blank_text_columns_are_normalized_for_streamlit(self):
        cases = {
            "factory_capacity_template.csv": ["Capacity_Period"],
            "product_factory_compatibility_template.csv": [
                "Required_Equipment",
                "Validation_Source",
            ],
            "road_freight_transit_template.csv": [
                "Freight Currency",
                "Service Level",
                "Source / Carrier Quote",
                "Quote Date",
            ],
        }

        for filename, columns in cases.items():
            with self.subTest(filename=filename):
                source = pd.read_csv(DATA / filename)
                prepared = prepare_text_columns(source, columns)
                for column in columns:
                    self.assertTrue(pd.api.types.is_object_dtype(prepared[column].dtype))
                    self.assertFalse(prepared[column].isna().any())
                    self.assertTrue(prepared[column].map(lambda value: isinstance(value, str)).all())


    def test_missing_text_column_is_reported(self):
        frame = pd.DataFrame({"Existing": ["value"]})
        with self.assertRaisesRegex(ValueError, "Editable text column is missing"):
            prepare_text_columns(frame, ["Missing"])


if __name__ == "__main__":
    unittest.main()
