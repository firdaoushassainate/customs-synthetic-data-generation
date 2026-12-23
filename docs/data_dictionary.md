# Data dictionary and provenance

## Provenance

Both committed CSVs were freshly regenerated in an isolated working copy using the original final rule-based prototype, not extracted from any ADII system. The seed is 42 and date interval is calendar year 2025 (fictional observations). Two CSVs generated before and after the refactor were compared byte-for-byte. No operator names, tax registration numbers, addresses, account details, real declaration identifiers or other person-specific fields are included.

All numerical values and categorical probabilities are artificial. Country labels are standard-looking country codes; merchandise, regime, transport and office tokens are experimental labels. They must not be interpreted as an official codebook or statistical distribution. Inclusion of the project-specific codebook is still subject to intellectual-property and confidentiality review before publication.

Both CSVs are UTF-8 with BOM and semicolon-delimited. Use `pd.read_csv(path, sep=";", encoding="utf-8-sig")`.

## Declarations (1,000 rows in the default reference)

| Field | Meaning |
|---|---|
| id_declaration | Generated declaration identifier; unique within this reference |
| date_enregistrement | Random fictional date within the simulation period |
| code_regime_douanier | Experimental regime token |
| code_bureau_douane | Experimental office token |
| pays_provenance | Synthetic country of provenance category |
| code_mode_transport | Synthetic transport-mode token |
| valeur_totale_declaree_mad | Rounded sum of associated item values in fictional MAD |

## Articles (2,096 rows in the default reference)

| Field | Meaning |
|---|---|
| id_article | Generated article identifier |
| id_declaration | Synthetic link to exactly one declaration |
| code_marchandise | Synthetic merchandise-category token |
| pays_origine_article | Synthetic origin category |
| poids_net_article_kg | Positive simulated net weight in kilograms |
| valeur_article_mad | Positive simulated article value in fictional MAD |

The conceptual relationship is one declaration to one or more articles; identifiers are excluded from the machine-learning comparison.

The benchmark outputs contain only the four nonidentifier article variables. They are generated at runtime rather than committed to the repository.
