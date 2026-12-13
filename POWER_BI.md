# Recreate the dashboard in Power BI Desktop

1. Run the Python pipeline, then import `reports/bookings_clean.csv` via **Get data > Text/CSV**. Rename the imported table `Bookings`.
2. Assign Date to arrival_date, Whole number to is_canceled and stay_nights, Decimal number to adr and Text to country/hotel/market_segment. Use arrival_date month-year sorted chronologically.
3. Create these measures:
```DAX
Bookings Count = COUNTROWS(Bookings)
Canceled Count = SUM(Bookings[is_canceled])
Cancellation Rate = DIVIDE([Canceled Count], [Bookings Count])
Mean Noncanceled ADR = CALCULATE(AVERAGE(Bookings[adr]), Bookings[is_canceled] = 0, Bookings[adr] >= 0, Bookings[adr] <= 1000)
```
4. Add five pages: Overview (KPI cards + hotel breakdown), Demand (arrival month by hotel), Cancellations (market segment and lead_band), Seasonality (monthly ADR and bookings), Guest mix (customer_type and top reported countries).
5. Check unfiltered cards against `reports/metrics.json`; compare Direct and Online TA using market_segment. Save locally as a new .pbix if you build it.
