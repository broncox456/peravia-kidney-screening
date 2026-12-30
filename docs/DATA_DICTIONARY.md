# Source schema and verification

Two Excel source workbooks are read locally (clinical screening and sociodemographic survey). Column names are normalized for accents, punctuation and whitespace. Relevant input fields:

| Clinical column | Meaning / handling |
| --- | --- |
| ID | Full UNAP linkage identifier; unique, never exported |
| SEXO | Recorded sex, used only for the specified equation |
| EDAD | Age in years; adult analysis only |
| LOCALIDAD | Used for linkage verification, not published |
| CREATININA SERICA | Serum creatinine, presumed mg/dL pending laboratory/source confirmation |
| HTA; DIABETES MELLITUS | Recorded diagnoses; yes/no/unknown |
| ERC CALSIFICACION | Historical ordinal category; not confirmation of CKD |
| POTASIO | Values above 10 flagged for verification, not automatically corrected |
| ALBUMINURIA + | Original ordinal code not used without codebook |

| Survey column | Meaning / handling |
| --- | --- |
| ID; SEXO; EDAD; LOCALIDAD | Linkage, checked against clinical values |
| Acceso_a_seguro medico_de_salud | Reported insurance access, yes/no |
| Barreras_geográficas | None, distance or difficult access |
| Barreras_económicas | None, transport cost, treatment cost or both |
| ha recibido info preventiva sobre ERC | Reported receipt of preventive information |
| consultas de Nefrologia en el ultimo ano | Nonnegative integer visits |

Clinical and survey files have a separate collection history. Before final research interpretation, confirm the screening protocol, enrollment and recruitment dates, inclusion/exclusion, sampling and survey selection, identity-key correspondence, units and measurement methods, consent and ethics documentation (including minors if applicable), and the original renal classification algorithm. Record SHA-256 checksums of unchanged source workbooks in restricted outputs. Do not infer unrecorded chronicity or invent missing documentation.

The fixture data in the public repository are created programmatically and contain no source rows.
