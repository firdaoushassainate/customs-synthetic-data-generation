"""Regression tests for the cleaned portfolio pipeline (standard unittest)."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from src.generate import generate
from src.validate import validate
from src.benchmark import COLUMNS, load_reference

ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name)
        with contextlib.redirect_stdout(io.StringIO()):
            cls.declarations, cls.articles = generate(cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_original_default_counts_and_correlation(self):
        self.assertEqual(len(self.declarations), 1000)
        self.assertEqual(len(self.articles), 2096)
        corr = self.articles[COLUMNS[2:]].corr().iloc[0, 1]
        self.assertAlmostEqual(corr, 0.530, places=3)

    def test_published_csvs_match_generated_bytes(self):
        for filename in ("articles_dum_synthetiques.csv", "declarations_dum_synthetiques.csv"):
            self.assertEqual((self.path / filename).read_bytes(),
                             (ROOT / "data/synthetic" / filename).read_bytes())

    def test_independent_validator_accepts_reference(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(validate(self.path / "dum_synthetiques.xlsx", self.path / "valid"), 0)

    def test_validator_detects_negative_weight_and_bad_total(self):
        d, a = self.declarations.copy(), self.articles.copy()
        a.loc[0, "poids_net_article_kg"] = -1.0
        d.loc[0, "valeur_totale_declaree_mad"] += 100.0
        bad = self.path / "corrupted.xlsx"
        with pd.ExcelWriter(bad, engine="openpyxl") as w:
            d.to_excel(w, sheet_name="DECLARATION_DUM", index=False)
            a.to_excel(w, sheet_name="ARTICLE_DUM", index=False)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertGreaterEqual(validate(bad, self.path / "invalid"), 2)

    def test_experiment_excludes_identifiers(self):
        frame = load_reference(self.path / "dum_synthetiques.xlsx")
        self.assertEqual(list(frame.columns), COLUMNS)
        self.assertEqual(len(frame), 2096)

    def test_seed_is_repeatable_in_same_process(self):
        with contextlib.redirect_stdout(io.StringIO()):
            d1, a1 = generate(self.path / "sample1", n=10, seed=42)
            d2, a2 = generate(self.path / "sample2", n=10, seed=42)
        pd.testing.assert_frame_equal(d1, d2)
        pd.testing.assert_frame_equal(a1, a2)

    def test_invalid_size_raises(self):
        with self.assertRaises(ValueError):
            generate(self.path / "bad", n=0)


if __name__ == "__main__":
    unittest.main()
