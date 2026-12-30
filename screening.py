from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd


def norm(value):
    if pd.isna(value):
        return None
    text = unicodedata.normalize("NFKD", str(value).strip().lower())
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


def table(frame):
    result = frame.copy()
    result.columns = [re.sub(r"[^a-z0-9]+", "_", norm(c)).strip("_") for c in result.columns]
    if result.columns.duplicated().any():
        raise ValueError("Duplicate normalized column names")
    return result


def required(frame, fields):
    missing = set(fields) - set(frame.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))


def ids(series, label):
    # Match the entire normalized identifier; do not extract arbitrary digits.
    keys = series.map(norm)
    valid = keys.map(lambda x: bool(x and re.fullmatch(r"unap[0-9]+", x)))
    if not valid.all() or keys.duplicated().any():
        raise ValueError(f"{label}: missing, malformed or duplicate linkage keys")
    return keys


def numeric(series):
    return pd.to_numeric(series, errors="coerce").astype(float).replace([np.inf, -np.inf], np.nan)


def binary(series):
    return series.map(norm).map({"si": True, "no": False})


def sex(series):
    return series.map(norm).map({"femenino": "female", "masculino": "male", "female": "female", "male": "male"})


def egfr_2021(age, sex_value, creatinine):
    """Creatinine-only CKD-EPI 2021 (mg/dL); adults only."""
    if pd.isna(age) or pd.isna(creatinine) or pd.isna(sex_value):
        return np.nan
    if not (math.isfinite(age) and age >= 18 and math.isfinite(creatinine) and creatinine > 0):
        return np.nan
    if sex_value not in ("male", "female"):
        return np.nan
    female = sex_value == "female"
    ratio = creatinine / (0.7 if female else 0.9)
    alpha = -0.241 if female else -0.302
    return 142 * min(ratio, 1) ** alpha * max(ratio, 1) ** -1.2 * 0.9938 ** age * (1.012 if female else 1)


def category(value):
    if pd.isna(value):
        return None
    for threshold, label in [(15, "G5"), (30, "G4"), (45, "G3b"), (60, "G3a"), (90, "G2")]:
        if value < threshold:
            return label
    return "G1"


def proportion(events, denominator):
    if denominator == 0:
        return {"n": 0, "denominator": 0, "percent": None, "wilson95_percent": None}
    p = events / denominator
    z = 1.959963984540054
    center = (p + z*z/(2*denominator))/(1+z*z/denominator)
    margin = z*math.sqrt(p*(1-p)/denominator + z*z/(4*denominator**2))/(1+z*z/denominator)
    return {"n": int(events), "denominator": int(denominator), "percent": round(100*p, 4),
            "wilson95_percent": [round(100*max(0, center-margin), 4), round(100*min(1, center+margin), 4)]}


def stat(series):
    s = numeric(series).dropna()
    return {"n": len(s), "mean": round(float(s.mean()), 4) if len(s) else None,
            "sd": round(float(s.std()), 4) if len(s)>1 else None,
            "median": round(float(s.median()), 4) if len(s) else None,
            "q1": round(float(s.quantile(.25)),4) if len(s) else None,
            "q3": round(float(s.quantile(.75)),4) if len(s) else None}


def rate(series):
    return proportion(int(series.eq(True).sum()), int(series.notna().sum()))


def compare(old, new):
    eligible = old.notna() & new.notna()
    o, n = old[eligible].astype(bool), new[eligible].astype(bool)
    a,b,c,d = (int((~o & ~n).sum()), int((~o & n).sum()), int((o & ~n).sum()), int((o & n).sum()))
    total = a+b+c+d
    expected = ((a+b)*(a+c)+(c+d)*(b+d))/total**2 if total else None
    observed = (a+d)/total if total else None
    kappa = (observed-expected)/(1-expected) if total and expected < 1 else None
    return {"n": total, "both_negative":a, "recalculated_only":b, "historical_only":c, "both_positive":d,
            "agreement_percent": round(100*observed, 4) if total else None,
            "kappa": round(kappa, 4) if kappa is not None else None,
            "historical_positive":proportion(c+d,total),"recalculated_positive":proportion(b+d,total)}


LEGACY = {"normal funcion":"Normal", "erc kdigo 1-2":"G1-G2", "erc kdigo 3a-3b":"G3",
          "erc kdigo 4":"G4", "erc kdigo 5":"G5"}


def analyze(clinical_raw, social_raw):
    a,b = table(clinical_raw),table(social_raw)
    required(a, ["id","sexo","edad","localidad","creatinina_serica","hta","diabetes_mellitus","erc_calsificacion"])
    required(b, ["id","sexo","edad","localidad","acceso_a_seguro_medico_de_salud","barreras_geograficas",
                 "barreras_economicas","ha_recibido_info_preventiva_sobre_erc","consultas_de_nefrologia_en_el_ultimo_ano"])
    for frame, label in [(a,"clinical"),(b,"social")]:
        frame["key"] = ids(frame.id,label)
        frame["age"] = numeric(frame.edad)
        frame["sex"] = sex(frame.sexo)
        frame["locality"] = frame.localidad.map(norm)
    a["scr"] = numeric(a.creatinina_serica)
    a["egfr"] = [egfr_2021(x,y,z) for x,y,z in zip(a.age,a.sex,a.scr)]
    a["g"] = a.egfr.map(category)
    a["legacy"] = a.erc_calsificacion.map(norm).map(LEGACY)
    a["low"] = a.egfr.map(lambda x: x < 60 if pd.notna(x) else None)
    adults = a[a.age >= 18].copy()
    eligible = adults[adults.egfr.notna()].copy()
    eligible["recorded_g3plus"] = eligible.legacy.map({"Normal":False,"G1-G2":False,"G3":True,"G4":True,"G5":True})
    eligible["recorded_any_ckd_label"] = eligible.legacy.map({"Normal":False,"G1-G2":True,"G3":True,"G4":True,"G5":True})
    stage_order = ["G1","G2","G3a","G3b","G4","G5"]
    stage_matrix = pd.crosstab(eligible.legacy,eligible.g).reindex(index=["Normal","G1-G2","G3","G4","G5"], columns=stage_order,fill_value=0)
    matched = a.merge(b,on="key",how="inner",validate="one_to_one",suffixes=("_clinical","_social"))
    known = matched[["age_clinical","age_social","sex_clinical","sex_social","locality_clinical","locality_social"]].notna().all(axis=1)
    age_equal = matched.age_clinical.eq(matched.age_social)
    sex_equal = matched.sex_clinical.eq(matched.sex_social)
    locality_equal = matched.locality_clinical.eq(matched.locality_social)
    consistent = known & age_equal & sex_equal & locality_equal
    linked_adults = matched[consistent & matched.age_clinical.ge(18) & matched.age_social.ge(18)].copy()
    social = b.copy()
    # Describe survey responses separately, prioritizing the consistent adult subset.
    def survey(d):
        out={}
        for name,column in [("insurance","acceso_a_seguro_medico_de_salud"),("preventive_information","ha_recibido_info_preventiva_sobre_erc")]:
            out[name]=rate(binary(d[column]))
        for name,col,valid in [("economic_barrier","barreras_economicas",{"ninguna","costo transporte","costo tratamiento","ambas"}),
                               ("geographic_barrier","barreras_geograficas",{"ninguna","dificil acceso","lejania"})]:
            raw=d[col].map(norm)
            out[name]=rate(raw.map({k:k!="ninguna" for k in valid}))
        visits = numeric(d.consultas_de_nefrologia_en_el_ultimo_ano)
        visits = visits.where(visits.ge(0) & visits.mod(1).eq(0))
        out["nephrology_visits"]=stat(visits)
        out["no_nephrology_visits"]=rate(visits.map(lambda v:v==0 if pd.notna(v) else None))
        return out
    # All survey responses are descriptive only, not linked inference.
    result={
      "flow":{"clinical_records":len(a),"age_missing_or_invalid":int((a.age.isna() | a.age.lt(0)).sum()),
              "under18":int(a.age.between(0,17.999999).sum()),"adults":len(adults),"adults_with_valid_egfr":len(eligible),
              "adults_with_missing_or_invalid_egfr":len(adults)-len(eligible),"unknown_legacy_label_among_eligible":int(eligible.legacy.isna().sum())},
      "adults":{"age":stat(adults.age),"female":rate(adults.sex.map({"female":True,"male":False})),
                "hypertension":rate(binary(adults.hta)),"diabetes":rate(binary(adults.diabetes_mellitus)),
                "egfr_below60":rate(eligible.low),"egfr":stat(eligible.egfr),
                "g_categories":{k:proportion(int(eligible.g.eq(k).sum()),len(eligible)) for k in stage_order}},
      "historical_comparison":{
          "same_nominal_threshold":compare(eligible.recorded_g3plus,eligible.low),
          "different_constructs_exploratory":compare(eligible.recorded_any_ckd_label,eligible.low),
          "stage_cross_tab":{i:{j:int(stage_matrix.loc[i,j]) for j in stage_order} for i in stage_matrix.index}},
      "linkage":{"survey_records":len(b),"matched_keys":len(matched),"unmatched_survey":len(b)-len(matched),
                 "overlap_fields_complete":int(known.sum()),"exact_age_sex_locality":int(consistent.sum()),
                 "age_discordance":int((known & ~age_equal).sum()),"sex_discordance":int((known & ~sex_equal).sum()),
                 "locality_discordance":int((known & ~locality_equal).sum()),"eligible_adult_links":len(linked_adults)},
      "survey_all_responses":survey(social),
      "survey_consistent_adult_links":survey(linked_adults.rename(columns={c+"_social":c for c in b.columns if c+"_social" in linked_adults.columns})),
      "quality":{"potassium_above10_requires_source_review":int(numeric(a.potasio).gt(10).sum()) if "potasio" in a else None,
                 "urine_albumin_codebook_required":True,
                 "chronicity_verified":False,"creatinine_unit_and_assay_require_source_confirmation":True}
    }
    return result


def demo_data():
    # Fictional, deterministic scenarios; not sampled or fitted to study records.
    rows=[]
    for i in range(60):
        rows.append({"ID":f"unap{i+1:03d}","SEXO":"Femenino" if i%2 else "Masculino",
                     "EDAD":15 if i%20==0 else 35+i%40,"LOCALIDAD":"Example",
                     "CREATININA SERICA":[.7,1.1,1.8,3.5,5.5][i%5],"HTA":"Si" if i%3==0 else "No",
                     "DIABETES MELLITUS":"Si" if i%4==0 else "No",
                     "ERC CALSIFICACION":["Normal Funcion","Normal Funcion","Erc Kdigo 1-2","Erc Kdigo 3A-3B","Erc Kdigo 5"][i%5]})
    clinical=pd.DataFrame(rows)
    social=clinical.iloc[:20][["ID","SEXO","EDAD","LOCALIDAD"]].copy()
    social["Acceso_a_seguro medico_de_salud"]=["Si","No"]*10
    social["Barreras_geograficas"]=["Ninguna","Lejania"]*10
    social["Barreras_economicas"]=["Costo transporte","Ninguna"]*10
    social["ha recibido info preventiva sobre  ERC "]=["No","Si"]*10
    social["consultas de Nefrologia en el ultimo ano"]=[i%5 for i in range(20)]
    return clinical,social


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description="Adult kidney screening data-quality and agreement analysis")
    p.add_argument("--demo",action="store_true")
    p.add_argument("--clinical",type=Path)
    p.add_argument("--social",type=Path)
    p.add_argument("--confirm-creatinine-mg-dl",action="store_true",
                   help="Confirm units with laboratory/source before interpreting real-data results")
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    if args.demo:
        if args.clinical or args.social: p.error("Demo cannot be mixed with source files")
        a,b=demo_data()
        meta={"mode":"fictional demonstration","not_clinical_evidence":True}
    else:
        if not (args.clinical and args.social): p.error("Provide two authorized source files or --demo")
        if not args.confirm_creatinine_mg_dl: p.error("Confirm source creatinine units (mg/dL) first")
        # Explicit output path must stay in ignored private_outputs, not public demo directory.
        root=Path(__file__).resolve().parent
        if not args.output.resolve().is_relative_to(root/"private_outputs"):
            p.error("Source-derived reports must stay in private_outputs/")
        a,b=pd.read_excel(args.clinical),pd.read_excel(args.social)
        meta={"mode":"restricted source workbook analysis","clinical_sha256":sha(args.clinical),
              "social_sha256":sha(args.social),"creatinine_mg_dl_user_confirmed":True}
    result={"metadata":meta,**analyze(a,b)}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=True,allow_nan=False)+"\n",encoding="utf-8")
    print("Aggregate report written; no participant rows exported.")


if __name__=="__main__":
    main()
