# Reporting and release checklist

| STROBE-related item | Current handling |
| --- | --- |
| Design, setting, objectives | Cross-sectional screening; no representative prevalence claim |
| Eligibility | Adults for CKD-EPI; separately count excluded or incomplete rows |
| Variables and measurements | Explicit observed filtration threshold, original labels, item denominators |
| Bias | Convenience sampling and survey selection limitations; cross-sectional design |
| Statistical methods | Descriptive counts, Wilson intervals, agreement and paired cross-tab |
| Participants/results | Source inventory, eligibility, linkage and missingness in restricted analysis |
| Limitations | Chronicity, source units, historical classification and sampling not verified |
| Ethics and data access | Verify original documentation and institutional permission before release |

This is a reporting aid, not a declaration of full STROBE compliance. Manuscript materials are managed separately from this code repository.

## Release process

1. Keep original workbooks and their historical Git repository restricted.
2. Use a fresh repository history; do not copy the historical .git folder.
3. Publish only the explicitly reviewed code, methods, tests and fictional example.
4. Run unit tests and regenerate the demonstration after changes.
5. Confirm the tracked tree excludes individual data, source-derived reports and local outputs.
6. Have the study investigator review corrected aggregate results before any clinical-result publication or journal correspondence.

A private GitHub repository limits new public access but does not guarantee deletion of previously downloaded or cached copies.
