-- One row per order_id; all timestamps in IST
CREATE OR REPLACE TABLE dedup AS
SELECT * EXCLUDE (created_at, city),
  CASE WHEN created_at LIKE '%Z'
       THEN CAST(rtrim(replace(created_at,'T',' '),'Z') AS TIMESTAMP) + INTERVAL '330 minutes'
       ELSE CAST(created_at AS TIMESTAMP) END AS ts_ist,
  CASE lower(trim(city))
       WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
       WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
       WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
       WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad' END AS city
FROM raw_orders
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY source_system) = 1;

CREATE OR REPLACE TABLE refunds AS
SELECT replace(order_id,'-R','') AS order_id, -sum(gmv) AS refund
FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;

-- Refunds take the ORIGINAL order's time (night/day and launch)
CREATE OR REPLACE TABLE orders AS
SELECT d.*, coalesce(r.refund,0) AS refund,
  CASE WHEN hour(ts_ist) < 4 THEN 'night' ELSE 'day' END AS period,
  ts_ist >= TIMESTAMP '2026-09-28' AS since_launch,
  0.22*(gmv-discount) + delivery_fee AS net_revenue,
  c.rider_cost_per_order AS rider_cost
FROM dedup d
LEFT JOIN refunds r USING (order_id)
JOIN rider_cost c ON c.hour = hour(d.ts_ist)
WHERE status='DELIVERED' AND NOT is_test;

-- 2300 per night-enabled store per night since launch, even with no orders
CREATE OR REPLACE TABLE night_cost AS
SELECT city, count(*) * 2300.0 *
  (SELECT date_diff('day', DATE '2026-09-28', max(CAST(ts_ist AS DATE))) + 1 FROM orders) AS store_cost
FROM stores WHERE night_enabled GROUP BY city;
