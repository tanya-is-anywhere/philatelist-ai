import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.ai import detector
from app.ai.stress_test import check_contract, match


class TestStress(unittest.TestCase):
    def test_detector_format(self):
        box = SimpleNamespace(xyxy=[[1, 2, 8, 9]], conf=[0.8])
        with patch.object(detector, "_get_model") as get:
            get.return_value.return_value = [SimpleNamespace(boxes=[box])]
            result = detector.detect_stamps("sample.jpg")
        check_contract(result, 10, 10)
        self.assertEqual(result, [{"bbox": [1., 2., 8., 9.], "confidence": 0.8}])

    def test_duplicate_and_miss(self):
        truth = [[0, 0, 10, 10], [10, 10, 20, 20]]
        pred = [{"bbox": truth[0], "confidence": 0.95}] * 2
        self.assertEqual(match(truth, pred), [(0, 1.)])

    def test_threshold(self):
        self.assertEqual(match([[0, 0, 10, 10]],
                               [dict(bbox=[0, 0, 5, 10], confidence=0.8)]), [(0, 0.5)])

    def test_invalid_box(self):
        with self.assertRaises(ValueError):
            check_contract([dict(bbox=[1, 0, 15, 1], confidence=0.7)], 10, 10)

    def test_empty(self):
        check_contract([], 10, 10)
        self.assertEqual(match([[1, 2, 3, 4]], []), [])
