"""Contract tests using synthetic documented GPSLive response shapes."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "vehicle_data", Path(__file__).parents[1] / "custom_components/gpslive/vehicle_data.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class VehicleDataTests(unittest.TestCase):
    def test_merge_preserves_live_location_and_matches_imei(self):
        result = module.merge_devices(
            [{"imei": "a", "speed": 0, "params": {"rpm": 0}}, {"imei": "b"}],
            [{"imei": "a", "speed": 99, "sensors": [{"sensorId": 7}]}],
        )
        self.assertEqual(result[0]["speed"], 0)
        self.assertEqual(result[0]["params"], {"rpm": 0})
        self.assertEqual(result[0]["sensors"], [{"sensorId": 7}])
        self.assertEqual(result[1]["sensors"], [])

    def test_numeric_values_include_zero_and_reject_invalid_data(self):
        definition = {"param": "rpm", "resultType": "value"}
        for value, expected in [(0, 0), ("850", 850), ("", None), ("bad", None),
                                ("NaN", None), ("inf", None), (None, None)]:
            with self.subTest(value=value):
                self.assertEqual(module.sensor_value({"params": {"rpm": value}}, definition), expected)

    def test_logic_maps_both_states_and_rejects_unknown(self):
        definition = {"param": "ign", "resultType": "logic", "text_1": "Running", "text_0": "Stopped"}
        for value, expected in [(0, "Stopped"), ("1", "Running"), ("bad", None)]:
            self.assertEqual(module.sensor_value({"params": {"ign": value}}, definition), expected)

    def test_formulas_are_not_silently_ignored(self):
        definition = {"param": "volts", "resultType": "value", "formula": "x/1000"}
        self.assertIsNone(module.sensor_value({"params": {"volts": 12000}}, definition))

    def test_missing_parameter_or_invalid_params_is_unknown(self):
        for device in [{}, {"params": "bad"}, {"params": {}}]:
            self.assertIsNone(module.sensor_value(device, {"param": "rpm", "resultType": "value"}))
