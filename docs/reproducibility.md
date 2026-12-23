# Reproducibility and validation notes

## Source and portfolio changes

The four original defended-prototype scripts were `generateur_dum_v1.py`, `validation_dum_v1.py`, `gaussian_copula_dum.py` and `ctgan_dum.py`. In this edition their methods are represented by `src/generate.py`, `src/validate.py` and the shared `src/benchmark.py`. The earlier, broader prototype is not the experiment evaluated here.

The generator keeps the original seed, sample size, probability tables, draw order, log-normal weight and price computations, and export format. The refactor adds a resettable CLI seed, import-safe entry point, path parameters, explicit generation failure and defensive dictionary lookup. The independent validator retains the original tests and descriptive exports, with a failure exit status and configurable locations. It reads the generated workbook, not the CSVs directly. The conditional cross-tabs are descriptive rather than independent enforcement of every dependency.

The consolidated benchmark retains the original metadata detection, four-column selection, minimum/maximum and rounding settings, equal row count, CTGAN's CPU setting and 300-epoch default. It adds property-level JSON summaries, shared output logic and path arguments. The two original Excel output workbooks now share a consistent summary worksheet. The original training scripts did not explicitly set a training seed, so exact CTGAN scores are not guaranteed.

## Environment

The original report names Python 3.11.9 (Windows) and SDV 1.38.0. Not every original dependency version was recorded. The portfolio preparation uses Python 3.12.16 on Linux.

Base dependency versions are pinned to the locally verified versions. SDMetrics is constrained to 0.28.1 because a newer version (0.33.1) produced a quality-report API incompatibility with SDV 1.38.0 during verification. These pins are for creating a working portfolio environment, not a claim that all original package versions were identical.

## Verification procedure

- Run the unmodified original generator and independent validator in a private temporary folder.
- Run the refactored generator and validator, compare the CSV bytes against the originals.
- Run seven regression tests, including detection of injected invalid weight/total, identifier exclusion, repeatability and exact checked-in CSVs.
- Run each synthesizer using the same 2,096-row reference. Treat any scores from this verification run separately from the historical results in the README.
- Do not treat a passed synthetic-data validity test as proof of confidentiality or data representativeness.

Full reports, model samples and logs are generated in `outputs/` and are not source-controlled.

## Portfolio verification results (23 December 2026)

Both models completed training and sampling using the full 2,096-row reference; CTGAN used 300 CPU epochs. All seven regression tests passed, with the same declaration/article CSV bytes as the original scripts.

| Metric | Gaussian Copula rerun | CTGAN rerun |
|---|---:|---:|
| Rows sampled | 2,096 | 2,096 |
| Column Shapes | 95.26% | 91.05% |
| Column Pair Trends | 73.02% | 76.26% |
| Overall quality | 84.14% | 83.66% |
| Weight–value Pearson correlation | 0.600 | 0.188 |
| Absolute correlation error (reference 0.530) | 0.070 | 0.342 |
| Nonpositive weights/values | 0 | 0 |
| Unknown categories/origins | 0 | 0 |

Gaussian Copula reproduced the reported results to the displayed precision. CTGAN's rerun differed from the internship's 85.36% overall score, and in this run Gaussian Copula had a higher overall score. This is not a contradiction: it confirms that the original comparison is specific to that run and that conclusions require repeated experiments. These results are not a new defense claim.

Additional verified packages: SDMetrics 0.28.1, CTGAN 0.13.0, RDT 2.1.0, Copulas 0.15.0 and PyTorch 2.5.1+cpu; matplotlib 3.10.8 was used to redraw the reported-metrics figure. For Linux CPU-only verification we installed PyTorch with:
```bash
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.5.1
```
Then installed the full requirements. Other supported platforms may use different PyTorch wheels.
