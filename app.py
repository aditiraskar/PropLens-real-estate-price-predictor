import pandas as pd
import plotly.express as px
import streamlit as st
from model_utils import (ADDITIONS, AMENITIES, CITIES, LABELS, MARKET, MODEL, emi, estimate, inr, localities, verdict)

from ui import PALETTE, apply_theme, chart, page_header, section_heading, sidebar_brand, valuation

st.set_page_config(page_title="PropLens — Real Estate Analytics", page_icon="🏙️", layout="wide")
apply_theme()
sidebar_brand()
page = st.sidebar.radio("Go to", ["Price estimate & deal check", "Market explorer", "Affordability planner", "Model insights"])
st.sidebar.divider()
st.sidebar.caption(f"{len(CITIES)} MAJOR CITIES · {sum(c['listings'] for c in MARKET['cities']):,} HISTORICAL LISTINGS")
st.sidebar.caption("Includes Pune, Mumbai, Delhi, Bangalore, Chennai, Hyderabad and Kolkata.")
st.sidebar.caption("Historical data, not live market prices. Pune: 2017–2018.")


def property_inputs(key=""):
    c1, c2 = st.columns(2)
    city = c1.selectbox("City", CITIES, key=key + "city")
    loc = c2.selectbox("Locality", localities(city), key=key + "loc")
    area = c1.number_input("Built-up area (sq ft)", 250, 10000, 1000, 50, key=key + "area")
    bhk = c2.slider("Bedrooms", 1, 6, 2, key=key + "bhk")
    resale = st.radio("Type", ["New booking", "Resale"], horizontal=True, key=key + "rs") == "Resale"
    am = st.multiselect("Amenities", AMENITIES, ["CarParking", "LiftAvailable", "24X7Security"], format_func=LABELS.get, key=key + "am")
    return city, loc, area, bhk, resale, am


if page == "Price estimate & deal check":
    page_header("Price estimate & deal check", "Property valuation, asking-price comparison and amenity premiums.", "VALUATION")
    left, right = st.columns([3, 2])
    with left:
        section_heading("Property details", "01 / YOUR PROPERTY")
        args = property_inputs()
    e = estimate(*args)
    if args[0] == 'Pune':
        st.caption('Pune estimates use 2017–2018 listings, not current market valuations.')
    with right:
        valuation(inr(e["price"]), inr(e["low"]), inr(e["high"]), round(e["pps"]))
        section_heading("Deal check")
        asking = st.number_input("Asking price (lakhs)", 0.0, step=1.0)
        if asking > 0:
            v, d = verdict(asking * 1e5, e["price"])
            (st.success if v == "Great deal" else st.error if v == "Overpriced" else st.info)(
                f"**{v}** — {abs(d):.0f}% {'above' if d >= 0 else 'below'} our estimate")
    city, loc, area, bhk, resale, _ = args
    base = estimate(city, loc, area, bhk, resale, [])["price"]
    imp = pd.DataFrame([{"Amenity": LABELS[a], "Value added (₹)": estimate(city, loc, area, bhk, resale, [a])["price"] - base} for a in AMENITIES]).sort_values("Value added (₹)")
    st.divider()
    section_heading("What each amenity is worth here", "02 / AMENITY ANALYSIS")
    chart(px.bar(imp, x="Value added (₹)", y="Amenity", orientation="h", color_discrete_sequence=[PALETTE[0]]), height=430)

elif page == "Market explorer":
    page_header("Market explorer", "City benchmarks, locality comparisons and bedroom-wise pricing.", "MARKETS")
    cities = pd.DataFrame([{k: c[k] for k in ["city", "listings", "medianPrice", "medianPps", "medianArea", "resaleShare"]} for c in MARKET["cities"]])
    chart(px.bar(cities, x="city", y="medianPps", title="Median price per sq ft by city", color="city", color_discrete_sequence=PALETTE), height=340)
    city = st.selectbox("City", [c["city"] for c in MARKET["cities"]])
    if city == 'Pune':
        st.caption('Pune source: Kaggle housing property prices, collected 2017–2018.')
    c = next(x for x in MARKET["cities"] if x["city"] == city)
    m = st.columns(4)
    m[0].metric("Listings", f"{c['listings']:,}"); m[1].metric("Median price", inr(c["medianPrice"]))
    m[2].metric("Median ₹/sq ft", f"{c['medianPps']:,}"); m[3].metric("Resale share", f"{c['resaleShare']*100:.0f}%")
    locs = pd.DataFrame(c["localities"])
    min_n = st.slider("Minimum listings per locality", 1, 30, 5)
    locs = locs[locs.listings >= min_n].sort_values("pps", ascending=False)
    a, b = st.columns(2)
    chart(px.bar(locs.head(15), x="pps", y="name", orientation="h", title="Most expensive localities (₹/sq ft)", color_discrete_sequence=[PALETTE[0]]), target=a, height=490)
    chart(px.bar(locs.tail(15), x="pps", y="name", orientation="h", title="Most affordable localities (₹/sq ft)", color_discrete_sequence=[PALETTE[1]]), target=b, height=490)
    chart(px.bar(pd.DataFrame(c["byBhk"]), x="bhk", y="medianPrice", title="Median price by bedrooms", color_discrete_sequence=[PALETTE[0]]), height=340)
    section_heading("Locality price directory")
    st.dataframe(locs, use_container_width=True, hide_index=True)

elif page == "Affordability planner":
    page_header("Affordability planner", "Your home budget, comfortable monthly EMI and matching localities.", "BUDGET")
    section_heading("Your finances", "01 / BUDGET INPUTS")
    c1, c2, c3, c4 = st.columns(4)
    income = c1.number_input("Monthly take-home (₹)", 10000, 10_000_000, 150000, 5000)
    down = c2.number_input("Savings for down payment (₹)", 0, 100_000_000, 2_000_000, 100000)
    rate = c3.slider("Interest rate (%)", 6.0, 14.0, 8.5, 0.1)
    years = c4.slider("Loan tenure (years)", 5, 30, 20)
    max_emi = income * 0.4
    r, n = rate / 1200, years * 12
    loan = max_emi * ((1 + r) ** n - 1) / (r * (1 + r) ** n)
    budget = loan + down
    st.divider()
    section_heading("Your buying power", "02 / AFFORDABILITY")
    m = st.columns(3)
    m[0].metric("Comfortable EMI (40%)", inr(max_emi)); m[1].metric("Max loan", inr(loan)); m[2].metric("Home budget", inr(budget))
    area = st.slider("Home size you want (sq ft)", 400, 3000, 1000, 50)
    rows = [{"City": c["city"], "Locality": l["name"], "Est. price": l["pps"] * area, "₹/sq ft": l["pps"], "Listings": l["listings"]}
            for c in MARKET["cities"] for l in c["localities"] if l["pps"] * area <= budget and l["listings"] >= 3]
    df = pd.DataFrame(rows)
    st.subheader(f"{len(df)} localities fit your budget for a {area} sq ft home")
    if len(df):
        chart(px.histogram(df, x="City", color="City", title="Affordable localities per city", color_discrete_sequence=PALETTE), height=340)
        df["Est. price"] = df["Est. price"].map(inr)
        st.dataframe(df.sort_values("₹/sq ft", ascending=False), use_container_width=True, hide_index=True)
    st.caption(f"EMI on full budget loan: {inr(emi(loan, rate, years))}/month")
    st.caption('Pune matches use historical 2017–2018 prices, not live rates.')

else:
    page_header("Model insights", "Model performance, feature importance and training methodology.", "MODEL")
    model_city = st.selectbox('Model market', ['Original six-city model', *ADDITIONS])
    selected = ADDITIONS.get(model_city, {}).get('model', MODEL)
    m = st.columns(3)
    m[0].metric("R² (log price)", selected["metrics"]["r2"]); m[1].metric("MAPE", f"{selected['metrics']['mape']*100:.0f}%"); m[2].metric("Trees", len(selected["trees"]))
    imp = pd.DataFrame(ADDITIONS.get(model_city, {}).get('importance', MARKET["importance"])).sort_values("importance")
    imp["feature"] = imp.feature.map(lambda f: LABELS.get(f, f))
    chart(px.bar(imp, x="importance", y="feature", orientation="h", title="Feature importance (XGBoost gain)", color_discrete_sequence=[PALETTE[0]]), height=650)
    st.markdown("Target: log(price). Locality is target-encoded as median ₹/sq ft; amenities are binary flags.")
    if model_city == 'Pune':
        st.caption('Random 80/20 holdout on cleaned historical listings. Performance does not measure accuracy on current prices or unseen cities.')
