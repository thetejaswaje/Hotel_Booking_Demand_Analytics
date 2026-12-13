-- 01 Overall KPIs
SELECT COUNT(*) AS bookings, SUM(is_canceled) AS cancellations, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct, ROUND(AVG(adr),2) AS mean_adr FROM bookings;

-- 02 KPIs by hotel
SELECT hotel, COUNT(*) AS bookings, SUM(is_canceled) AS cancellations, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings GROUP BY hotel ORDER BY bookings DESC;

-- 03 Arrival month volume and cancellation rate
SELECT month, COUNT(*) AS bookings, SUM(is_canceled) AS cancellations, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings GROUP BY month ORDER BY month;

-- 04 Distribution channels
SELECT distribution_channel, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings GROUP BY distribution_channel ORDER BY bookings DESC;

-- 05 Market segments, including Online TA
SELECT market_segment, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings GROUP BY market_segment ORDER BY bookings DESC;

-- 06 Lead-time bands
SELECT lead_band, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings GROUP BY lead_band ORDER BY MIN(lead_time);

-- 07 Deposit types
SELECT deposit_type, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings GROUP BY deposit_type ORDER BY bookings DESC;

-- 08 Seasonal ADR by arrival month, observed noncanceled stays only
SELECT month, hotel, ROUND(AVG(adr),2) AS mean_adr, COUNT(*) AS noncanceled_bookings FROM bookings WHERE is_canceled=0 AND adr>=0 AND adr<=1000 GROUP BY month,hotel ORDER BY month,hotel;

-- 09 Top reported guest countries
SELECT country, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings WHERE country<>'Unknown' GROUP BY country ORDER BY bookings DESC,country LIMIT 10;

-- 10 Customer types and repeat status
SELECT customer_type,is_repeated_guest,COUNT(*) AS bookings,ROUND(100.0*AVG(is_canceled),2) AS cancellation_pct FROM bookings GROUP BY customer_type,is_repeated_guest ORDER BY bookings DESC;

-- 11 Monthly hotel mix with a join
WITH totals AS (SELECT month,COUNT(*) n FROM bookings GROUP BY month), hotels AS (SELECT month,hotel,COUNT(*) n FROM bookings GROUP BY month,hotel)
SELECT h.month,h.hotel,h.n AS bookings,ROUND(100.0*h.n/t.n,2) AS monthly_mix_pct FROM hotels h JOIN totals t ON h.month=t.month ORDER BY h.month,h.hotel;

-- 12 Month-over-month demand with LAG
WITH m AS (SELECT month,COUNT(*) AS n FROM bookings GROUP BY month), p AS (SELECT month,n,LAG(n) OVER (ORDER BY month) AS previous FROM m)
SELECT month,n AS bookings,previous,ROUND(100.0*(n-previous)/NULLIF(previous,0),2) AS mom_pct FROM p ORDER BY month;

-- 13 Segment ranks within each hotel
WITH s AS (SELECT hotel,market_segment,COUNT(*) AS n FROM bookings GROUP BY hotel,market_segment)
SELECT hotel,market_segment,n AS bookings,DENSE_RANK() OVER(PARTITION BY hotel ORDER BY n DESC) AS volume_rank FROM s ORDER BY hotel,volume_rank,market_segment;

-- 14 Room-type changes, noncanceled booking nights and ADR exposure
SELECT hotel,COUNT(*) AS noncanceled_bookings,SUM(stay_nights) AS booked_nights,ROUND(100.0*AVG(CASE WHEN reserved_room_type!=assigned_room_type THEN 1.0 ELSE 0.0 END),2) AS room_changed_pct FROM bookings WHERE is_canceled=0 GROUP BY hotel ORDER BY hotel;
