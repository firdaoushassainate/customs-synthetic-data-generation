# Synthetic Customs Data Generation & Evaluation

**Rule-based relational data generation · Statistical validation · Gaussian Copula vs. CTGAN**

Completed engineering internship project by **Firdaous Hassainate** (ENSIAS, D2S — Data and Software Science), hosted by the **Administration des Douanes et Impôts Indirects (ADII), Morocco**, in summer 2026. This portfolio edition presents a research prototype inspired by the Déclaration Unique des Marchandises (DUM), not an operational customs system or an official ADII data product.

## Overview

Access to transactional customs data is restricted, yet realistic-looking tabular data can be useful when prototyping analytical tools, testing data pipelines or conducting educational experiments. This project investigated how to generate internally consistent synthetic declarations and article records **without using real transaction records**, then examined whether statistical and neural tabular synthesizers could reproduce the characteristics of the constructed reference.

The work combines a rule-based generator, independent data validation and a comparative generative-model experiment. It is a feasibility and evaluation study rather than a production deployment, a supervised prediction task or a demonstration of privacy protection.

## Objectives and contribution

- Analyze a simplified DUM-inspired business model and translate it into linked declaration and article tables.
- Generate fictional records using controlled categorical distributions, conditional relationships, positive numeric values and deterministic aggregates.
- Validate record integrity, domains, referential consistency and monetary totals in an independent script.
- Compare Gaussian Copula and Conditional Tabular GAN (CTGAN) on a common four-variable synthetic reference.
- Interpret global statistical quality alongside a specific business-relevant relationship.

## Methodology and architecture

The internship followed a staged analysis–design–implementation–validation approach.

```mermaid
flowchart TD
    A[Experimental DUM-inspired assumptions] --> B[Rule-based Python generator]
    B --> C[Declarations and articles]
    C --> D[Independent validation]
    D --> E[Four-variable synthetic article reference]
    E --> F[Gaussian Copula]
    E --> G[CTGAN]
    F --> H[Statistical evaluation against synthetic reference]
    G --> H
```

### 1. Build a synthetic reference

The generator uses a simplified one-to-many declaration–article relationship. Weighted categorical sampling and conditional distributions create coherent combinations for the prototype; the probabilities are manually assigned research assumptions, **not official Moroccan customs statistics or operational rules**.

For each article, weight is sampled from a category-dependent log-normal distribution. The value is calculated from the generated weight and a category-dependent synthetic unit price with multiplicative variation. Declaration value is the rounded sum of its individual article values. With seed 42 the reference contains **1,000 declarations and 2,096 articles**.

The reference is produced entirely by code. See [data dictionary and provenance](docs/data_dictionary.md).

### 2. Independently validate the reference

A separate script reads the generated Excel workbook and checks duplicate IDs, missing values, permitted categorical values, positive numeric amounts, declaration references, article presence, and consistency of the declaration total (one-cent tolerance). It also exports frequency tables, conditional cross-tabulations and descriptive statistics, and calculates the Pearson weight–value correlation.

The original run detected no anomalies under its implemented checks. This indicates consistency with those tests, not operational DUM compliance or representativeness.

### 3. Compare two tabular synthesizers

Both models receive the same 2,096 synthetic article rows using only these four features:

| Feature | Type |
|---|---|
| `code_marchandise` | Categorical |
| `pays_origine_article` | Categorical |
| `poids_net_article_kg` | Numerical |
| `valeur_article_mad` | Numerical |

Technical identifiers are excluded. Each model generates the same number of new rows as the reference. Gaussian Copula uses statistical marginal distributions and a dependency model; CTGAN learns a conditional generator and discriminator from tabular data. The original CTGAN configuration uses **300 epochs on CPU**. The model experiments are single-table: they do not generate the relational declaration structure.

### 4. Evaluate statistical fidelity

- **Column Shapes** (SDMetrics): marginal distribution similarity.
- **Column Pair Trends** (SDMetrics): aggregate similarity of pairwise relationships.
- **Overall quality**: combined statistical score (not predictive accuracy).
- **Targeted Pearson correlation**: compare weight–value correlation and absolute error relative to the synthetic reference.
- **Sanity checks**: nonpositive weights/values and previously unseen categorical values.

## Reported internship results

The numbers below are transcribed from the internship documentation and defense materials; they compare model outputs to the **synthetic reference**, not real customs data.

| Metric | Gaussian Copula | CTGAN |
|---|---:|---:|
| Column Shapes | **95.26%** | 93.45% |
| Column Pair Trends | 73.02% | **77.26%** |
| Overall quality | 84.14% | **85.36%** |
| Weight–value correlation (reference: 0.530) | 0.600 | 0.196 |
| Absolute correlation error | **0.070** | 0.334 |

![Historical benchmark: CTGAN has a slightly higher overall score, whereas Gaussian Copula is closer to the reference weight–value correlation](results/benchmark_comparison.png)

CTGAN achieved a 1.22 percentage-point advantage in overall statistical quality, but Gaussian Copula better preserved the targeted weight–value relationship. This illustrates why a single aggregate metric is insufficient when a specific dependency matters for downstream use.

In the portfolio verification run, Gaussian Copula reproduced the historical rounded scores, while CTGAN obtained 83.66% overall with the same 300-epoch protocol. This reverses the historical overall ranking and highlights training variability. See [verification details](docs/reproducibility.md).

The chart is a new portfolio visualization reconstructed from [the reported values](results/reported_metrics.csv), rather than an internal ADII screenshot. Rerun metrics are recorded separately in `outputs/benchmark/` and may vary with dependency versions, training randomness and hardware.

## Technologies

| Technology | Use |
|---|---|
| Python | Generation and evaluation workflow; original environment Python 3.11.9 |
| NumPy | Weighted random sampling, log-normal distributions |
| pandas | Data manipulation, validation and descriptive statistics |
| openpyxl | Excel exports and workbook input |
| SDV 1.38.0 | GaussianCopulaSynthesizer and CTGANSynthesizer |
| SDMetrics | Statistical quality reports via SDV |
| Matplotlib | New portfolio result visualization |

The original internship did not require a database connection, external API, or production system integration for this prototype.

## Installation

From the repository root, using a supported Python 3.11 or 3.12 installation:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install -r requirements-base.txt
```

The base requirements are sufficient to generate, validate and run the regression tests. To run the model benchmark and redraw the chart, also install the full dependencies:

```bash
python -m pip install -r requirements.txt
```

CTGAN uses PyTorch. On CPU-only Linux, installing an appropriate CPU build of PyTorch before the full requirements avoids unnecessary GPU dependencies; the tested environment used PyTorch 2.5.1+cpu. See [reproducibility](docs/reproducibility.md) for exact verified environment information and scope.

## Usage

Run all commands from the repository root after activation.

```bash
# 1. Generate the same deterministic synthetic reference (seed 42)
python -m src.generate

# 2. Validate the workbook (nonzero exit code on anomalies)
python -m src.validate

# 3. Fit both models and write new quality summaries; CTGAN can take minutes
python -m src.benchmark --model both --epochs 300

# 4. Run regression tests (does not require SDV)
python -m unittest discover -s tests -v

# 5. Recreate the historical result figure (full requirements)
python -m src.plot_reported_results
```

Use `python -m src.generate --help`, `python -m src.validate --help` or `python -m src.benchmark --help` for alternate paths, seed, size and model selection. Note that a different seed or row count changes the benchmark and should not be expected to match the historical results.

Default generated output:

- `outputs/reference/`: two CSV tables and the Excel reference.
- `outputs/validation/`: independent validation workbook.
- `outputs/benchmark/`: model-specific CSV, Excel and JSON evaluation files.

These outputs are ignored by Git. The included synthetic CSVs reproduce the default generator and are provided for inspection; they are not the original operational data.

## Documentation

The final defended internship documents are available in their original PDF format, **in French**:

| Document | Contents |
|---|---|
| [Final internship report (French, PDF)](docs/internship_report_FR.pdf) | Full academic report: context, data modeling, generation, validation, modeling experiment, results and limitations; includes an English abstract. |
| [Final defense presentation (French, PDF)](docs/defense_presentation_FR.pdf) | The 19-slide presentation summarizing the project and original experimental results. |

Both PDFs are preserved as provided by the author; the English README and reproducibility notes describe the separate post-defense portfolio verification.

## Repository structure

```text
customs-synthetic-data-generation/
├── README.md
├── .gitignore
├── requirements-base.txt
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── generate.py
│   ├── validate.py
│   ├── benchmark.py
│   └── plot_reported_results.py
├── tests/
│   └── test_pipeline.py
├── data/synthetic/
│   ├── declarations_dum_synthetiques.csv
│   └── articles_dum_synthetiques.csv
├── results/
│   ├── reported_metrics.csv
│   └── benchmark_comparison.png
└── docs/
    ├── data_dictionary.md
    ├── reproducibility.md
    ├── internship_report_FR.pdf
    └── defense_presentation_FR.pdf
```

## Limitations

1. **No real transactional data for validating representativeness.** The benchmark evaluates fidelity to an artificial reference. It cannot establish that the generated data reflect actual customs transactions.
2. **Manually defined initial assumptions.** Category probabilities, weight distributions and unit-price parameters were defined for this prototype, not inferred from authorized historical data.
3. **Four-variable experimental scope.** The SDV comparison is single-table and assesses only two categorical and two numerical article attributes.
4. **No formal privacy guarantees.** The use of synthetic records alone does not demonstrate differential privacy, anonymity or resistance to disclosure attacks. This study does not perform such a privacy evaluation.

The comparison also uses one original CTGAN configuration and one reference sample; it does not establish model superiority across seeds, hyperparameters or datasets.

## Future work

- With authorization and appropriate governance, calibrate assumptions against approved aggregate statistics or a secure reference sample.
- Repeat experiments over multiple seeds and training configurations and quantify variation.
- Explore multi-table synthesis that preserves declaration–article relationships.
- Extend feature coverage and test domain-specific consistency and downstream analytical utility.
- Add a formal privacy threat model and appropriate privacy-risk assessment if real records are ever used.

## Author and acknowledgments

**Firdaous Hassainate** — Engineering student, ENSIAS, D2S. The work was completed as a first-year summer internship at ADII (2026) and defended at ENSIAS.

Thank you to the host internship supervisor and ENSIAS academic jury for their guidance and feedback.

The original internship methodology and reported results are retained. This post-defense portfolio edition adds code organization, path-safe command-line interfaces, consolidated benchmarking, regression tests, English documentation and a redrawn chart, prepared with AI-assisted editing. The final internship report and defense presentation are provided in French. Original working drafts, private notes, and intermediate materials are excluded. The host organization is acknowledged as the internship setting; this academic portfolio is not an official ADII product or endorsement.
