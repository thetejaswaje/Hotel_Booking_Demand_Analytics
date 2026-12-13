"""Rebuild a local, reproducible hotel-booking portfolio analysis."""
from pathlib import Path
import calendar
import hashlib
import json
import re
import sqlite3
import urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv"
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
PALETTE = ["#087f8c", "#36549e", "#e07a38", "#6c778d"]

def load_bookings(path):
    raw = pd.read_csv(path)
    guests = raw[["adults", "children", "babies"]].fillna(0).sum(axis=1)
    d = raw.loc[guests.gt(0)].copy()
    d["guest_count"] = guests.loc[d.index].astype(int)
    d["country"] = d["country"].fillna("Unknown")
    months = {name: i for i, name in enumerate(calendar.month_name) if i}
    d["arrival_date"] = pd.to_datetime(dict(year=d.arrival_date_year, month=d.arrival_date_month.map(months), day=d.arrival_date_day_of_month))
    d["month"] = d["arrival_date"].dt.strftime("%Y-%m")
    d["stay_nights"] = d.stays_in_weekend_nights + d.stays_in_week_nights
    d["lead_band"] = pd.cut(d.lead_time, [-1,7,30,90,180,np.inf], labels=["0–7","8–30","31–90","91–180","181+"]).astype(str)
    if not d.is_canceled.isin([0,1]).all() or d.arrival_date.isna().any():
        raise ValueError("Unexpected cancellation flag or arrival date")
    return raw, d

def rate(d, column):
    return d.groupby(column, observed=True).is_canceled.agg(bookings="size", cancellation_pct="mean").assign(cancellation_pct=lambda x: x.cancellation_pct*100)

def dashboard(d, k):
    plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.labelcolor":"#273852","axes.titlesize":12,"axes.titleweight":"bold","figure.facecolor":"#f5f8fc","axes.facecolor":"#f5f8fc","text.color":"#152940"})
    monthly = d.groupby(["month","hotel"]).size().unstack(fill_value=0)
    kpi = rate(d, "hotel")
    segments = rate(d, "market_segment").query("bookings >= 100").sort_values("cancellation_pct")
    bands = rate(d,"lead_band").reindex(["0–7","8–30","31–90","91–180","181+"])
    countries = d.loc[d.country.ne("Unknown"),"country"].value_counts().head(8).sort_values()
    adr = d.loc[d.is_canceled.eq(0)&d.adr.between(0,1000)].groupby(["month","hotel"]).adr.mean().unstack()
    names = ["Overview", "Demand trends", "Cancellations", "Seasonality and ADR", "Guest segments and geography"]
    def bars(ax, s, title, suffix=""):
        bars = ax.barh(s.index, s, color=PALETTE[0])
        ax.set_title(title,loc="left",pad=10)
        ax.bar_label(bars, labels=[f"{v:,.1f}%" if suffix else f"{v:,.0f}" for v in s], padding=4, fontsize=8)
        ax.set_xlim(0, max(s)*1.22 or 1)
    def trend(ax, table,title):
        ax.set_title(title,loc="left",pad=10)
        for c,color in zip(table,PALETTE):
            ax.plot(np.arange(len(table)),table[c],label=c,color=color,linewidth=2.3)
        ticks=np.arange(0,len(table),3)
        ax.set_xticks(ticks,table.index[ticks],rotation=28,ha="right",fontsize=8)
        ax.legend(loc="best",frameon=False)
        ax.grid(axis="y",alpha=.16)
    with PdfPages(REPORTS/"dashboard.pdf",metadata={"Title":"Hotel Booking Demand Analytics"}) as pdf:
        for i,title in enumerate(names,1):
            fig, ax = plt.subplots(1,2,figsize=(12.5,6))
            fig.subplots_adjust(left=.16,right=.95,bottom=.19,top=.73,wspace=.55)
            fig.text(.075,.9,f"0{i}  /  {title}",fontsize=25,weight="bold")
            fig.text(.075,.84,"Hotel Booking Demand Analytics  •  Portugal  •  Jul 2015 – Aug 2017",fontsize=11)
            fig.text(.075,.052,"Source: Antonio, de Almeida & Nunes (2019). Two properties; findings are descriptive, not causal.",fontsize=8)
            if i==1:
                from matplotlib.patches import FancyBboxPatch
                fig.subplots_adjust(left=.125,right=.92,bottom=.225,top=.625,wspace=.52)
                cards=[("BOOKINGS",f"{k['bookings']:,}"),("CANCELED",f"{k['canceled']:,}"),("CANCELLATION RATE",f"{k['cancellation_pct']:.1f}%")]
                for j,(label,value) in enumerate(cards):
                    x=.075+.29*j
                    fig.add_artist(FancyBboxPatch((x,.70),.265,.119,boxstyle="round,pad=0.009,rounding_size=.014",transform=fig.transFigure,facecolor="white",edgecolor="#dce5f0",linewidth=1))
                    fig.text(x+.017,.786,label,fontsize=8,weight="bold",color="#536784")
                    fig.text(x+.017,.722,value,fontsize=23,weight="bold",color="#0a6578")
                trend(ax[0],monthly,"Monthly booking demand")
                compare=pd.Series({"Direct":k["direct_pct"],"Online TA":k["online_ta_pct"]})
                bars(ax[1],compare,"Cancellation rate by market segment","%")
                fig.text(.075,.095,f"Direct bookings canceled {k['online_ta_pct']-k['direct_pct']:.1f} percentage points less often than Online TA bookings.",fontsize=10,weight="bold")
            elif i==2:
                trend(ax[0],monthly,"Bookings by arrival month")
                trend(ax[1],monthly.cumsum(),"Cumulative booking records")
            elif i==3:
                bars(ax[0],segments.cancellation_pct,"Cancellation by market segment","%")
                bars(ax[1],bands.cancellation_pct,"Cancellation by lead time (days)","%")
            elif i==4:
                trend(ax[0],adr,"Mean ADR by month (noncanceled)")
                seasonal=d.groupby(d.arrival_date.dt.month).size()
                ax[1].bar(seasonal.index,seasonal,color=PALETTE[1])
                ax[1].set_xticks(range(1,13),[calendar.month_abbr[x] for x in range(1,13)],rotation=45,ha="right",fontsize=8)
                ax[1].set_title("Bookings by calendar month*",loc="left")
                fig.text(.55,.10,"*The first and last years are partial.",fontsize=8)
            else:
                bars(ax[0],d.customer_type.value_counts().sort_values(),"Booking customer types")
                bars(ax[1],countries,"Top reported countries (ISO codes)")
            fig.savefig(REPORTS/f"page-{i}.png",dpi=128)
            pdf.savefig(fig)
            plt.close(fig)
    return names

def main():
    DATA.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    csv_path=DATA/"hotels.csv"
    if not csv_path.exists():
        with urllib.request.urlopen(SOURCE,timeout=60) as response:
            csv_path.write_bytes(response.read())
    raw,d=load_bookings(csv_path)
    seg=rate(d,"market_segment")
    k={"raw_rows":len(raw),"excluded_zero_guest":len(raw)-len(d),"bookings":len(d),"canceled":int(d.is_canceled.sum()),"cancellation_pct":round(float(d.is_canceled.mean()*100),4),"direct_pct":round(float(seg.loc["Direct","cancellation_pct"]),4),"online_ta_pct":round(float(seg.loc["Online TA","cancellation_pct"]),4),"data_sha256":hashlib.sha256(csv_path.read_bytes()).hexdigest()}
    query_file=(ROOT/"sql"/"analysis.sql").read_text(encoding="utf-8-sig")
    queries=re.findall(r"^-- (\d{2}) .*?\n(.*?);\s*(?=^-- \d{2}|\Z)",query_file,re.S|re.M)
    assert len(queries)==14, f"Expected 14 SQL queries, got {len(queries)}"
    with sqlite3.connect(REPORTS/"bookings.sqlite") as cx:
        d.to_sql("bookings",cx,if_exists="replace",index=False)
        cx.execute("CREATE INDEX IF NOT EXISTS bookings_month_hotel ON bookings(month,hotel)")
        sql_out=REPORTS/"sql"
        sql_out.mkdir(exist_ok=True)
        for number,statement in queries:
            result=pd.read_sql_query(statement,cx)
            if number=="01":
                assert int(result.bookings.iloc[0])==k["bookings"] and int(result.cancellations.iloc[0])==k["canceled"]
            result.to_csv(sql_out/f"query-{number}.csv",index=False)
    d.to_csv(REPORTS/"bookings_clean.csv",index=False)
    (REPORTS/"metrics.json").write_text(json.dumps(k,indent=2),encoding="utf-8")
    names=dashboard(d,k)
    links="".join(f'<li><a href="#p{i}">{n}</a></li>' for i,n in enumerate(names,1))
    pages="".join(f'<section id="p{i}"><h2>{n}</h2><img src="page-{i}.png" alt="{n} charts"></section>' for i,n in enumerate(names,1))
    html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Hotel Booking Demand Analytics</title><style>body{{max-width:1100px;margin:3rem auto;padding:0 1rem;background:#eef3fa;color:#142a44;font:16px system-ui}}section{{margin:2.5rem 0}}img{{max-width:100%;height:auto;border-radius:12px}}a{{color:#085b75}}nav ul{{display:flex;gap:1.5rem;flex-wrap:wrap}}p{{line-height:1.5}}</style><h1>Hotel Booking Demand Analytics</h1><p><strong>{k["bookings"]:,} bookings · {k["cancellation_pct"]:.1f}% canceled</strong></p><p>Direct market segment: {k["direct_pct"]:.1f}% canceled. Online TA: {k["online_ta_pct"]:.1f}%. These are descriptive comparisons, not causal estimates.</p><p><a href="dashboard.pdf">Five-page PDF</a> · <a href="metrics.json">Verified KPIs</a></p><nav aria-label="Dashboard pages"><ul>{links}</ul></nav>{pages}<p><a href="https://doi.org/10.1016/j.dib.2018.11.126">Original published dataset</a></p></html>'''
    (REPORTS/"dashboard-static.html").write_text(html,encoding="utf-8")
    from build_dashboard import build
    build()
    print(json.dumps(k,indent=2))

if __name__=="__main__":
    main()
