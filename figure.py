"""Render an aggregate G-category/threshold chart as an SVG (no individual data)."""
import argparse
import json
from pathlib import Path


def create(report):
    demo=report["metadata"]["mode"]=="fictional demonstration"
    label="FICTIONAL DEMONSTRATION | NOT STUDY RESULTS" if demo else "RESTRICTED | PROVISIONAL SOURCE ANALYSIS"
    g=report["adults"]["g_categories"]
    comparison=report["historical_comparison"]["same_nominal_threshold"]
    n=report["flow"]["adults_with_valid_egfr"]
    items=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="510" viewBox="0 0 920 510">',
           '<rect width="920" height="510" fill="#fafbfc"/>',
           '<g font-family="Arial, Helvetica, sans-serif" fill="#203442">',
           f'<text x="36" y="35" font-size="12" font-weight="bold" letter-spacing="1.4" fill="#526b76">{label}</text>',
           '<text x="36" y="68" font-size="25" font-weight="bold">Adult kidney function screening</text>',
           f'<text x="36" y="91" font-size="14" fill="#647786">Eligible eGFR records: {n} | CKD-EPI 2021</text>',
           '<rect x="30" y="115" width="480" height="340" rx="8" fill="white" stroke="#d9e2e8"/>',
           '<rect x="526" y="115" width="364" height="340" rx="8" fill="white" stroke="#d9e2e8"/>',
           '<text x="52" y="146" font-size="16" font-weight="bold">Recalculated GFR categories</text>',
           '<text x="548" y="146" font-size="16" font-weight="bold">Nominal threshold comparison</text>']
    for i,(name,v) in enumerate(g.items()):
        y=176+i*42
        pct=v["percent"] or 0
        color="#398475" if name in ("G1","G2") else "#bd7849"
        items.extend([f'<text x="52" y="{y+17}" font-size="14">{name}</text>',
                      f'<rect x="102" y="{y}" width="300" height="24" rx="3" fill="#edf1f3"/>',
                      f'<rect x="102" y="{y}" width="{3*pct:.2f}" height="24" rx="3" fill="{color}"/>',
                      f'<text x="412" y="{y+17}" font-size="13">{v["n"]} ({pct:.1f}%)</text>'])
    for i,(label2,key,color) in enumerate([("Historical G3–G5","historical_positive","#738c9d"),("Recalculated &lt;60","recalculated_positive","#bd7849")]):
        v=comparison[key]; pct=v["percent"] or 0; y=187+i*105
        items.extend([f'<text x="548" y="{y}" font-size="14">{label2}</text>',
                      f'<rect x="548" y="{y+15}" width="295" height="27" rx="3" fill="#edf1f3"/>',
                      f'<rect x="548" y="{y+15}" width="{2.95*pct:.2f}" height="27" rx="3" fill="{color}"/>',
                      f'<text x="548" y="{y+62}" font-size="17" font-weight="bold">{v["n"]}/{v["denominator"]} ({pct:.1f}%)</text>'])
    agr=comparison["agreement_percent"];kap=comparison["kappa"]
    items.extend([f'<text x="548" y="417" font-size="14">Agreement: {agr if agr is not None else "NA"}% | κ: {kap if kap is not None else "NA"}</text>',
                  '<text x="36" y="484" font-size="13" fill="#647786">Single screening eGFR is not a diagnosis of chronic kidney disease.</text>',
                  '</g></svg>'])
    return "\n".join(items)+"\n"


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=json.loads(a.input.read_text(encoding="utf-8"))
    if report["metadata"]["mode"]!="fictional demonstration" and not a.output.resolve().is_relative_to(Path(__file__).resolve().parent/"private_outputs"):
        p.error("Restricted charts must stay in private_outputs/")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(create(report),encoding="utf-8")
