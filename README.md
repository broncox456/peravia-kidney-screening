# Kidney function screening in Dominican primary care

Clinical epidemiology and reproducible analysis | Cristian Arias, MD, MSc

This project examines how a single screening encounter can be translated into a defensible description of reduced kidney function. Its clinical setting is primary care in Peravia, Dominican Republic. The analytical focus is the difference between a recorded renal classification and a standardized adult creatinine-based eGFR, alongside a separately described survey of barriers to care.

![Demonstration of the reporting workflow using fictional data](demo/overview.svg)

*Illustration from a deliberately fictional test dataset; these are not study findings.*

## Study scope

- Cross-sectional screening, not a representative population prevalence survey.
- Adult eGFR calculated with the race-free CKD-EPI 2021 creatinine equation.
- Recorded G3–G5 labels compared with recalculated eGFR below 60 mL/min/1.73 m². A broader historical CKD label is retained as a separate comparison, not an equivalent outcome.
- Linkage decisions assessed using complete identifiers and overlapping age, sex and locality information.
- Survey estimates reported with explicit denominators and uncertainty; no causal interpretation.

A single low eGFR is insufficient to establish chronic kidney disease. The workbook does not provide longitudinal confirmation of chronicity. The analysis does not establish which method measures true GFR or validate the historical classification against a reference standard.

## Reproduce the workflow

Requires Python 3.12; install the pinned dependencies:

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python screening.py --demo --output demo/example.json
    python figure.py --input demo/example.json --output demo/overview.svg

The demonstration is generated in memory from fixed, invented scenarios. It is not a synthetic reconstruction of the study cohort.

Investigators with appropriately authorized source workbooks can reproduce the restricted analysis locally after confirming creatinine units and laboratory methods:

    python screening.py --clinical PATH_TO_CLINICAL.xlsx --social PATH_TO_SURVEY.xlsx --confirm-creatinine-mg-dl --output private_outputs/reanalysis.json
    python figure.py --input private_outputs/reanalysis.json --output private_outputs/overview.svg

The source analysis does not export participant rows. Restricted outputs are excluded from version control. The reporting workflow has automated checks for equation reference values, age eligibility, stage boundaries, missing values and linkage integrity.

## Documentation

- [Analysis protocol](docs/METHODS.md)
- [Data dictionary and source verification](docs/DATA_DICTIONARY.md)
- [Reporting and release checklist](docs/REPORTING.md)
- [Fictional demonstration output](demo/example.json)

## Data availability

This repository contains analytical code and fictional demonstration outputs only. Individual-level clinical and sociodemographic records, source-derived reports, and previous repository history are not distributed here. Study findings and manuscript materials are governed by their separate research and editorial process.

The original study's clinical and survey sources require institutional authorization for access. A restricted source file does not become publicly shareable merely because direct names are absent.

## Author

Cristian Alberto Arias Ramírez, MD, MSc
Internal Medicine and Nephrology | Clinical Research and Bioinformatics
Dominican Republic

## Related research

- [Kidney transcriptomics: independent molecular replication](https://github.com/broncox456/tfm-erc-transcriptomica)
- [Hemodialysis: longitudinal blood pressure analysis](https://github.com/broncox456/hemodialysis-idh-longitudinal-analysis)
