"""Build the offline portfolio dashboard from the existing cleaned CSV."""
from collections import defaultdict
from pathlib import Path
import csv
import json

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/"reports"
BANDS=["0–7","8–30","31–90","91–180","181+"]

def build():
    sets={k:defaultdict(lambda:[0,0,0.0,0]) for k in ("month","lead","country","customer")}
    with (REPORTS/"bookings_clean.csv").open(encoding="utf-8-sig",newline="") as fh:
        for row in csv.DictReader(fh):
            key=(row["hotel"],row["month"],row["market_segment"])
            c=int(row["is_canceled"])
            total=sets["month"][(*key,"")]
            total[0]+=1
            total[1]+=c
            adr=float(row["adr"]) if row["adr"] else float("nan")
            if not c and 0<=adr<=1000:
                total[2]+=adr
                total[3]+=1
            for dim,col in (("lead","lead_band"),("country","country"),("customer","customer_type")):
                vals=sets[dim][(*key,row[col] or "Unknown")]
                vals[0]+=1
                vals[1]+=c
    mapped={name:[[*keys,*([vals[0],vals[1],round(vals[2],4),vals[3]] if name=="month" else vals[:2])] for keys,vals in sorted(d.items())] for name,d in sets.items()}
    mapped["hotels"]=sorted({r[0] for r in mapped["month"]})
    mapped["months"]=sorted({r[1] for r in mapped["month"]})
    mapped["years"]=sorted({m[:4] for m in mapped["months"]})
    mapped["segments"]=sorted({r[2] for r in mapped["month"]})
    mapped["bands"]=BANDS
    metrics=json.loads((REPORTS/"metrics.json").read_text(encoding="utf-8"))
    for name in sets:
        assert sum(r[4] for r in mapped[name])==metrics["bookings"],name
        assert sum(r[5] for r in mapped[name])==metrics["canceled"],name
    html=(ROOT/"dashboard_template.html").read_text(encoding="utf-8")
    payload=json.dumps(mapped,separators=(",",":"),ensure_ascii=True).replace("<","\\u003c")
    assert html.count("__DATA__")==1
    target=REPORTS/"dashboard.html"
    temp=REPORTS/"dashboard-next.html"
    temp.write_text(html.replace("__DATA__",payload),encoding="utf-8")
    temp.replace(target)
    print(f"Built {target.name}: {metrics['bookings']:,} bookings, {metrics['canceled']:,} cancellations")

if __name__=="__main__":
    build()