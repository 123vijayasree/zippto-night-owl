import duckdb, pandas as pd, streamlit as st
from run import build

st.set_page_config(page_title="Zippto Night Owl", layout="wide")

@st.cache_data
def load():
    c = build()
    o = c.execute("""SELECT o.city, o.period, o.store_id, o.customer_id, o.ts_ist, o.gmv, o.refund, o.net_revenue,
        o.rider_cost, o.delivered_minutes<=o.promised_minutes AS on_time, e.experiment_group AS grp
        FROM orders o LEFT JOIN experiment e USING(customer_id) WHERE since_launch""").df()
    n = c.execute("SELECT * FROM night_cost").df()
    u = c.execute("SELECT experiment_group AS grp, count(*) AS users FROM experiment GROUP BY 1").df()
    return o, n, u

o, night_cost, users = load()
st.title("Zippto Night Owl: are night orders making money?")
st.caption("Since launch: 28 Sep to 22 Nov 2026. Delivered, cleaned orders. Night = 00:00 to 04:00 IST.")
cities = st.multiselect("City", sorted(o.city.unique()), default=sorted(o.city.unique()))
if not cities:
    st.stop()
f = o[o.city.isin(cities)]
night, day = f[f.period == "night"], f[f.period == "day"]
store = night_cost[night_cost.city.isin(cities)].store_cost.sum()

def cm(d, fixed=0):
    return ((d.net_revenue - d.rider_cost - 7).sum() - fixed) / len(d)

a, b, c, d = st.columns(4)
a.metric("Night margin per order", f"₹{cm(night, store):.2f}")
b.metric("Day margin per order", f"₹{cm(day):.2f}")
c.metric("Night share of orders", f"{len(night)/len(f):.1%}")
d.metric("Net GMV", f"₹{(f.gmv-f.refund).sum()/1e7:.2f} Cr")

st.subheader("Night vs day")
g = f.groupby("period")
st.dataframe(pd.DataFrame({"Orders": g.size(), "AOV ₹": g.gmv.mean().round(2),
    "On-time %": (g.on_time.mean()*100).round(2), "Refund %": (g.refund.sum()/g.gmv.sum()*100).round(3)}))

st.subheader("Night margin per order by city (₹)")
st.bar_chart(pd.Series({c_: cm(night[night.city == c_], night_cost[night_cost.city == c_].store_cost.sum()) for c_ in cities}))

st.subheader("Free delivery experiment")
st.caption("The city filter applies to orders. Per-user figures are shown for all cities together.")
all_night = o[o.period == "night"]
x = users.set_index("grp")
x["Night orders per user"] = all_night.groupby("grp").size() / x.users
x["Margin per user before store cost ₹"] = all_night.assign(m=all_night.net_revenue-all_night.rider_cost-7).groupby("grp").m.sum() / x.users
st.dataframe(x.round(4))
st.markdown("**Weekly night orders by group** (the lift fades)")
w = night.assign(week=night.ts_ist.dt.to_period("W").dt.start_time).groupby(["week", "grp"]).size().unstack()
st.line_chart(w)
