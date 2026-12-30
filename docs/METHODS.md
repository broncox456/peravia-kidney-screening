# Analysis protocol

## Question and design

Among adults screened in primary care, describe the distribution of creatinine-based eGFR and compare the recalculated threshold with historical nominal G categories. Separately describe barriers to nephrology care among surveyed participants. The source is a cross-sectional convenience/clinical screening sample; its sampling frame, participation and selection mechanism must be confirmed against the field protocol. No population prevalence, incidence or causal effects are identified.

## Eligibility and calculation

Retain the main clinical workbook as the source inventory. Require age ≥18 years, recognized recorded sex, finite positive serum creatinine and valid units for eGFR. Do not use adult CKD-EPI for children; pediatric analysis would require suitable equation inputs and a separate protocol. Compute CKD-EPI 2021 from standardized serum creatinine in mg/dL, age and sex, using the coefficients published by Inker et al. Do not round before thresholding. G1 ≥90, G2 60–<90, G3a 45–<60, G3b 30–<45, G4 15–<30 and G5 <15 mL/min/1.73 m². These are filtration categories, not diagnoses of CKD.

The original clinical workbook does not identify the creatinine assay, IDMS traceability or measurement interval; verify these before interpreting clinical findings. A single cross-sectional measurement is not proof of chronicity. Urine albumin codes cannot be converted into ACR categories without the original instrument and units.

## Comparison

Map the historical text labels to Normal, G1–G2, G3, G4 and G5. For the primary descriptive agreement analysis, compare G3–G5 versus historical Normal/G1–G2 to recalculated eGFR <60 versus ≥60. This compares nominal thresholds, not two independently validated assays; the original algorithm and definitions require verification. Unknown labels are not coded negative. Report the paired 2×2 counts, observed agreement and Cohen's kappa. Retain the broader comparison (any historical CKD label versus low eGFR) separately, explicitly recognizing that those constructs differ. Display the full stage cross-tabulation; historical Normal and combined G1–G2 or G3 labels do not correspond one-to-one with six G categories.

## Linkage and survey

Normalize surrounding whitespace and case only for the entire UNAP identifier. Reject malformed, missing or duplicated identifiers. Require one-to-one key linkage; compare age, sex and locality without replacing either source. Complete exact matches are included in the linked adult survey description. Demographic agreement is evidence of internal consistency, not independent proof of identity; validate the linkage key against the collection protocol. All survey responses are separately described with no imputation. Unrecognized categories and missing values are excluded from item-specific denominators. Survey selection is not shown to be random; do not infer associations or extrapolate results to the clinical sample.

## Statistical reporting

Report counts and percentages, Wilson 95% intervals for proportions, and mean/SD and median/IQR for continuous variables. Wilson intervals describe binomial sampling uncertainty under an independence assumption; they do not correct selection bias, clustering or measurement error. No model fitting, significance testing or multiplicity-dependent exploratory associations are used here. The outputs retain the exact denominators, cross-tab counts and quality checks.

## References

- Inker LA et al. New Creatinine- and Cystatin C-Based Equations to Estimate GFR without Race. NEJM 2021;385:1737–1749. https://doi.org/10.1056/NEJMoa2102953
- National Kidney Foundation. CKD-EPI Creatinine Equation (2021). https://www.kidney.org/professionals/ckd-epi-creatinine-equation-2021
- National Kidney Foundation. Laboratory implementation and reference calculation values. https://www.kidney.org/recommendations-implementing-ckd-epi-2021-race-free-egfr-calculation-guidelines-clinical
- KDIGO 2024 Clinical Practice Guideline for the Evaluation and Management of CKD. https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf
- STROBE cross-sectional reporting checklist. https://www.strobe-statement.org/checklists/
