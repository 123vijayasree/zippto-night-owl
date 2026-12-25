-- Q1 Delivered orders after cleaning
SELECT count(*) AS delivered_orders FROM orders;
-- Q2 Net GMV by city since launch
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
-- Q3 Night share since launch
SELECT round(100.0*count(*) FILTER (period='night')/count(*),2) AS night_pct FROM orders WHERE since_launch;
-- Q4 Average order value
SELECT period, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q5 On-time %
SELECT period, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q6 Contribution margin per order
SELECT period, round((sum(net_revenue-rider_cost-7)
   - CASE WHEN period='night' THEN (SELECT sum(store_cost) FROM night_cost) ELSE 0 END)/count(*),2) AS cm_per_order
FROM orders WHERE since_launch GROUP BY period ORDER BY period;
-- Q7 Night margin per order by city (most negative first)
SELECT o.city, round((sum(net_revenue-rider_cost-7)-any_value(n.store_cost))/count(*),2) AS night_cm_per_order
FROM orders o JOIN night_cost n USING (city) WHERE since_launch AND period='night' GROUP BY o.city ORDER BY 2;
-- Q8 Night repeat rate
SELECT round(100.0*count(*) FILTER (n>=2)/count(*),2) AS repeat_pct FROM
 (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND period='night' GROUP BY 1);
-- Q9 Refund rate
SELECT period, round(100.0*sum(refund)/sum(gmv),3) AS refund_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q10 Duplicate order rows removed
SELECT (SELECT count(*) FROM raw_orders) - (SELECT count(*) FROM dedup) AS duplicates_removed;
-- Q11 Raw rows stamped in UTC
SELECT count(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z';
-- Q12 Experiment: night orders per assigned user
WITH x AS (
 SELECT e.experiment_group g, count(DISTINCT e.customer_id) users, count(o.order_id) orders,
        count(o.order_id)*1.0/count(DISTINCT e.customer_id) per_user
 FROM experiment e LEFT JOIN orders o
   ON o.customer_id=e.customer_id AND o.since_launch AND o.period='night'
 GROUP BY 1)
SELECT g, users, orders, round(per_user,4) AS night_orders_per_user,
  round(100*(per_user/(SELECT per_user FROM x WHERE g='control')-1),2) AS lift_pct
FROM x ORDER BY g;
