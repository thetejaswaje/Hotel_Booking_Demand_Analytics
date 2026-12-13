# Hotel Booking Demand Analytics

A reproducible portfolio project analyzing reservation demand and cancellations for one city hotel and one resort in Portugal (July 2015–August 2017).


## The finding
Of 119,210 eligible bookings, 44,199 were canceled (37.1%). Direct bookings canceled at 15.4% versus 36.8% for Online TA, a 21.4 percentage-point difference. This comparison is descriptive; it does not show that the booking channel caused cancellations.

![Interactive dashboard overview](reports/dashboard-preview.png)

To try the filters offline, download or clone this repository and open reports/dashboard.html. No server or account is required. The raw CSV is not checked in; the analysis script downloads it using the credited source.
## Open the results
Open `reports/dashboard.html` in a browser for the offline interactive dashboard (hotel, arrival year, and market segment filters; Overview, Cancellations, and Guest mix), or `reports/dashboard.pdf` for the five-page Matplotlib report. See `reports/metrics.json` for exact computed counts/rates and `reports/sql/` for the 14 SQLite results. `analysis.ipynb` is an optional notebook walkthrough.

## Reproduce
From this folder with Python 3.11 or newer:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analysis.py
.\.venv\Scripts\python.exe -m unittest discover -s tests
```
If the raw CSV is absent, the pipeline downloads it from TidyTuesday. See `POWER_BI.md` to rebuild the visuals in Power BI Desktop; this project does not include a .pbix file.

## Methods and limitations
- Each source row is a booking, not a unique guest or occupancy record. The publicly released data is anonymized.
- Exclude records with zero known guests; treat missing child counts as zero only for this rule. Preserve otherwise-identical rows because the public file has no booking ID. Keep an Unknown country category and exclude it from reported-country ranks.
- Cancellation rate = canceled booking rows / all eligible booking rows. Compare Direct with Online TA within the **market_segment** field, not the broader distribution_channel labels. These comparisons are observational and may reflect guest mix, lead time, or deposit rules.
- ADR charts use noncanceled bookings and limit displayed ADR to 0–1,000; this chart-specific filter does not change cancellation denominators. Neither ADR nor stay nights alone establish revenue or occupancy. Calendar-month totals are not normalized for partial years.
- Data: Nuno Antonio, Ana de Almeida, and Luis Nunes (2019), [Hotel booking demand datasets](https://doi.org/10.1016/j.dib.2018.11.126); combined CSV distributed by [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11).

## Validate the interactive report
The normal Python pipeline reproduces the dashboard from cleaned data. To rebuild only the dashboard, run `python build_dashboard.py`. To test the UI with an installed Chrome or Edge browser, run `python tests/browser_check.py`.