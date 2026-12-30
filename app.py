'''
# Project Name : Self-Service Freight Planner Cockpit
# Use Case     : 6 – Self-Service Freight Planner Cockpit
# Company      : Crevavi Technologies
# Author       : Mugdha Sunil Baviskar
# Date         : 23-11-2026
# Technologies : Python, Streamlit, Pandas, NumPy, Matplotlib, CSS, CSV
# Description  : Provides an interactive freight planning interface to monitor shipment risks, compare carrier alternatives, evaluate expedited shipping options, and simulate freight planning decisions.
'''
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Freight Operations", page_icon="🚚", layout="wide")

st.markdown("""
<style>
.stApp {background:#E9EEF5;color:#172B4D}
header[data-testid="stHeader"] {background:transparent}
.block-container {padding:1.2rem 2rem 1rem;max-width:1500px}
section[data-testid="stSidebar"] {background:#172B4D}
section[data-testid="stSidebar"] * {color:#F1F5F9 !important}
section[data-testid="stSidebar"] input {color:#172B4D !important}
section[data-testid="stSidebar"] div[data-testid="stWidgetLabel"] {color:#E2E8F0 !important}
section[data-testid="stSidebar"] hr {border-color:#40516A}
h1,h2,h3,h4 {color:#172B4D !important}
p, label, .stMarkdown, .stCaption {color:#334155}
div[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #D5DFEA;padding:12px 14px;border-radius:9px}
div[data-testid="stMetricLabel"] {color:#52647B !important}
div[data-testid="stMetricValue"] {color:#172B4D !important}
div[data-testid="stMetricDelta"] {color:#23764F !important}
div[data-testid="stDataFrame"] {background:#FFFFFF;border:1px solid #D5DFEA;border-radius:9px}
.stTabs [data-baseweb="tab-list"] {gap:6px;background:#D5DFEA;padding:5px;border-radius:9px;flex-wrap:wrap}
.stTabs [data-baseweb="tab"] {background:transparent;border-radius:6px;padding:8px 13px;color:#334155}
.stTabs [aria-selected="true"] {background:#FFFFFF;color:#174A7E}
.stTabs [data-baseweb="tab-highlight"] {background:transparent}
.stButton button {background:#1D4E89;color:#FFFFFF;border:0;border-radius:7px}
.stButton button:hover {background:#163D6D;color:#FFFFFF}
.stSelectbox label,.stMultiSelect label,.stTextInput label {color:#334155 !important}
.stSelectbox div[data-baseweb="select"],.stMultiSelect div[data-baseweb="select"] {background:#FFFFFF}
div[data-testid="stVerticalBlockBorderWrapper"] {background:#F8FAFC;border:1px solid #D5DFEA;border-radius:10px}
div[data-testid="stAlert"] p {color:#24364B !important}
footer {visibility:hidden}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    s = pd.read_csv("data/shipments.csv", parse_dates=["shipment_date", "expected_delivery_date", "actual_delivery_date"])
    c = pd.read_csv("data/carriers.csv")
    return s, c

shipments, carriers = load_data()

st.sidebar.markdown("## 🚚 FREIGHT OPS")
st.sidebar.caption("Shipment planning and control")
st.sidebar.divider()
page = st.sidebar.radio("WORKSPACE", ["Overview", "Shipment Desk", "Planning Studio"])

def title(text, sub):
    st.markdown(f"<h2 style='margin:0;color:#172B4D'>{text}</h2><p style='color:#52647B;margin:3px 0 14px'>{sub}</p>", unsafe_allow_html=True)

def filters(data, key):
    a, b, c = st.columns(3)
    with a:
        regions = st.multiselect("Region", sorted(data.region.dropna().unique()), key=f"{key}_region")
    with b:
        names = st.multiselect("Carrier", sorted(data.carrier.dropna().unique()), key=f"{key}_carrier")
    with c:
        statuses = st.multiselect("Delivery Status", sorted(data.delivery_status.dropna().unique()), key=f"{key}_status")
    result = data.copy()
    if regions:
        result = result[result.region.isin(regions)]
    if names:
        result = result[result.carrier.isin(names)]
    if statuses:
        result = result[result.delivery_status.isin(statuses)]
    return result

def table(data):
    st.dataframe(data, use_container_width=True, hide_index=True)

def chart(ax):
    ax.set_facecolor("#FFFFFF")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#D5DFEA")
    ax.tick_params(colors="#334155", labelsize=9)
    ax.xaxis.label.set_color("#334155")
    ax.grid(axis="x", color="#DCE4EE", alpha=.7)
    ax.set_axisbelow(True)

def carrier_comparison(data):
    comp = data.groupby("carrier").agg(
        Shipments=("shipment_id", "count"),
        Delayed=("delivery_status", lambda x: (x == "Delayed").sum()),
        Average_Cost=("freight_cost", "mean"),
        Average_Delay=("delay_days", "mean")
    ).reset_index()
    comp["On_Time_Rate"] = ((comp.Shipments - comp.Delayed) / comp.Shipments * 100).round(1)
    return comp

def add_risk(data):
    result = data.copy()
    result["risk"] = np.select(
        [result.delay_days >= 3, result.delay_days > 0],
        ["High", "Medium"], default="Low"
    )
    return result

if page == "Overview":
    title("Freight Operations Overview", "A consolidated view of delivery performance and shipment activity")
    df = add_risk(filters(shipments, "overview"))
    total = len(df)
    delayed = (df.delivery_status == "Delayed").sum()
    ontime = 100 * (total - delayed) / total if total else 0

    a, b, c, d = st.columns(4)
    a.metric("Total Shipments", f"{total:,}")
    b.metric("On-Time Rate", f"{ontime:.1f}%")
    c.metric("Delayed Shipments", f"{delayed:,}")
    d.metric("Total Freight Cost", f"₹{df.freight_cost.sum():,.0f}")

    left, right = st.columns([1.15, 1])
    with left:
        with st.container(border=True):
            st.markdown("**Delivery Performance**")
            if total:
                delivered = total - delayed
                ontime_pct = delivered / total * 100
                delayed_pct = delayed / total * 100
                st.markdown(
                    f"<div style='display:flex;justify-content:space-between;margin:12px 0 6px;color:#23764F;font-weight:600'>"
                    f"<span>On-time delivery</span><span>{ontime_pct:.1f}%</span></div>"
                    f"<div style='background:#DCE4EE;height:15px;border-radius:8px;overflow:hidden'>"
                    f"<div style='width:{ontime_pct}%;background:#23845F;height:15px'></div></div>"
                    f"<div style='display:flex;justify-content:space-between;margin:16px 0 6px;color:#A66A16;font-weight:600'>"
                    f"<span>Delayed delivery</span><span>{delayed_pct:.1f}%</span></div>"
                    f"<div style='background:#DCE4EE;height:15px;border-radius:8px;overflow:hidden'>"
                    f"<div style='width:{delayed_pct}%;background:#D49A42;height:15px'></div></div>"
                    f"<p style='color:#52647B;font-size:12px;margin-top:14px'>"
                    f"{delivered:,} on-time shipments · {delayed:,} delayed shipments</p>",
                    unsafe_allow_html=True
                )
            else:
                st.info("No shipments match the selected filters.")

    with right:
        with st.container(border=True):
            st.markdown("**Regional Shipment Volume**")
            if total:
                region_data = df.groupby("region").size().sort_values()
                fig, ax = plt.subplots(figsize=(5, 2.5))
                ax.barh(region_data.index, region_data.values, color="#547DAF", height=.5)
                ax.set_xlabel("Shipments")
                chart(ax)
                fig.tight_layout()
                st.pyplot(fig)
                plt.close(fig)

    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.markdown("**Shipment Risk Summary**")
            counts = df.risk.value_counts()
            for level, color in [("High", "#B45353"), ("Medium", "#A66A16"), ("Low", "#23764F")]:
                st.markdown(
                    f"<div style='display:flex;justify-content:space-between;padding:5px 0;color:{color}'>"
                    f"<b>{level} Risk</b><b>{counts.get(level, 0):,}</b></div>",
                    unsafe_allow_html=True
                )

    with right:
        with st.container(border=True):
            st.markdown("**Delivery Insights**")
            avg_delay = df.loc[df.delay_days > 0, "delay_days"].mean()
            st.metric("Average Delay", f"{avg_delay:.1f} days" if pd.notna(avg_delay) else "0 days")
            st.metric("Average Freight Cost", f"₹{df.freight_cost.mean():,.0f}" if total else "₹0")

    with st.container(border=True):
        st.markdown("**Latest Shipment Records**")
        table(df.sort_values("shipment_date", ascending=False)[["shipment_id", "route", "carrier", "delivery_status", "delay_days"]].head(7))

elif page == "Shipment Desk":
    title("Shipment Desk", "Track shipments and identify records requiring attention")
    risk_tab, tracking_tab = st.tabs(["Risk Monitor", "Shipment Tracking"])

    with risk_tab:
        df = add_risk(filters(shipments, "risk"))
        risk_filter = st.multiselect("Risk Level", ["High", "Medium", "Low"], default=["High", "Medium"])
        risk_df = df[df.risk.isin(risk_filter)].sort_values("delay_days", ascending=False)
        a, b, c = st.columns(3)
        a.metric("High Risk", f"{(risk_df.risk == 'High').sum():,}")
        b.metric("Medium Risk", f"{(risk_df.risk == 'Medium').sum():,}")
        c.metric("Total to Review", f"{len(risk_df):,}")
        table(risk_df[["shipment_id", "route", "carrier", "expected_delivery_date", "actual_delivery_date", "delay_days", "risk"]])
        if not risk_df.empty:
            st.info("Review high-delay shipments first. Consider an expedite option or compare alternative carriers for future shipments.")

    with tracking_tab:
        df = filters(shipments, "tracking")
        search = st.text_input("Search shipment ID, origin, destination or route")
        result = df[
            df.shipment_id.str.contains(search, case=False, na=False) |
            df.origin.str.contains(search, case=False, na=False) |
            df.destination.str.contains(search, case=False, na=False) |
            df.route.str.contains(search, case=False, na=False)
        ]
        table(result[["shipment_id", "shipment_date", "route", "carrier", "expected_delivery_date", "actual_delivery_date", "delivery_status", "delay_days"]])
        if not result.empty:
            selected = st.selectbox("Shipment details", result.shipment_id.tolist())
            row = result[result.shipment_id == selected].iloc[0]
            a, b, c = st.columns(3)
            a.metric("Carrier", row.carrier)
            b.metric("Freight Cost", f"₹{row.freight_cost:,.0f}")
            c.metric("Delay", f"{row.delay_days} days")

elif page == "Planning Studio":
    title("Planning Studio", "Compare carriers, assess expedite options and test alternative scenarios")
    carrier_tab, expedite_tab, alternatives_tab = st.tabs(["Carrier Performance", "Expedite Planner", "Carrier Alternatives"])

    with carrier_tab:
        df = filters(shipments, "carrier_perf")
        if df.empty:
            st.warning("No shipments match the selected filters.")
        else:
            comp = carrier_comparison(df)
            table(comp.round(2))
            left, right = st.columns(2)
            with left:
                with st.container(border=True):
                    st.markdown("**Carrier On-Time Rate**")
                    p = comp.sort_values("On_Time_Rate")
                    fig, ax = plt.subplots(figsize=(5, 2.7))
                    ax.barh(p.carrier, p.On_Time_Rate, color="#23845F", height=.5)
                    ax.set_xlabel("On-time delivery (%)")
                    chart(ax)
                    fig.tight_layout()
                    st.pyplot(fig)
                    plt.close(fig)
            with right:
                with st.container(border=True):
                    st.markdown("**Average Freight Cost**")
                    p = comp.sort_values("Average_Cost")
                    fig, ax = plt.subplots(figsize=(5, 2.7))
                    ax.barh(p.carrier, p.Average_Cost, color="#547DAF", height=.5)
                    ax.set_xlabel("Average cost (₹)")
                    chart(ax)
                    fig.tight_layout()
                    st.pyplot(fig)
                    plt.close(fig)

    with expedite_tab:
        df = filters(shipments, "expedite")
        if df.empty:
            st.warning("No shipments match the selected filters.")
        else:
            selected = st.selectbox("Select shipment", df.shipment_id.tolist(), key="exp_ship")
            row = df[df.shipment_id == selected].iloc[0]
            carrier = carriers[carriers.carrier == row.carrier].iloc[0]
            charge = float(carrier.expedite_cost)
            remaining = max(0, int(row.delay_days) - 2)
            a, b, c = st.columns(3)
            a.metric("Current Freight Cost", f"₹{row.freight_cost:,.0f}")
            b.metric("Expedite Charge", f"₹{charge:,.0f}")
            c.metric("Estimated Total", f"₹{row.freight_cost + charge:,.0f}")
            st.markdown("**Scenario Assessment**")
            st.write(f"Shipment: {row.shipment_id} · Route: {row.route}")
            st.write(f"Recorded delay: {row.delay_days} days")
            st.write(f"Estimated delay after expediting: {remaining} days")
            st.caption("Simulation assumes a potential two-day reduction in delay. Actual recovery is not guaranteed.")

    with alternatives_tab:
        df = filters(shipments, "alternatives")
        if df.empty:
            st.warning("No shipments match the selected filters.")
        else:
            selected = st.selectbox("Select shipment", df.shipment_id.tolist(), key="whatif_ship")
            row = df[df.shipment_id == selected].iloc[0]
            options = carriers.copy()
            options["Estimated_Cost"] = (row.distance_km * options.cost_per_km + options.fixed_fee).round(2)
            options["Transit_Days"] = np.ceil(row.distance_km / options.transit_speed * 24).astype(int)
            options["Delay_Risk"] = (options.delay_probability * 100).round(1)
            current = options[options.carrier == row.carrier].iloc[0]
            chosen = st.selectbox("Choose carrier to compare", options.carrier.tolist(), index=options.index[options.carrier == row.carrier][0])
            alternative = options[options.carrier == chosen].iloc[0]
            st.markdown(f"**Shipment:** {row.shipment_id} · {row.route}")
            a, b, c = st.columns(3)
            change = alternative.Estimated_Cost - current.Estimated_Cost
            a.metric("Estimated Cost", f"₹{alternative.Estimated_Cost:,.0f}", f"₹{change:,.0f} vs current")
            b.metric("Transit Time", f"{alternative.Transit_Days} days")
            c.metric("Delay Risk", f"{alternative.Delay_Risk:.1f}%")
            st.markdown("**Carrier Scenario Comparison**")
            comparison = options[["carrier", "Estimated_Cost", "Transit_Days", "Delay_Risk"]].rename(columns={
                "carrier": "Carrier", "Estimated_Cost": "Estimated Cost (₹)",
                "Transit_Days": "Transit Days", "Delay_Risk": "Delay Risk (%)"
            })
            table(comparison)
            st.caption("Estimates use the assumptions in carriers.csv. They are not live carrier quotes.")
