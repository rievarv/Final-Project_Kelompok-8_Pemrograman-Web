
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="EV Analytics", page_icon="⚡", layout="wide")

# STYLE
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
* {font-family:'DM Sans',sans-serif;}
.stApp {background:#F3F7F5;}
.block-container {max-width:1500px;padding:2rem 2.5rem;}
[data-testid="stSidebar"] {background:white;border-right:1px solid #E5ECE8;}
.hero {
    background:linear-gradient(120deg,#123C35,#167A62,#35A98B);
    padding:32px;border-radius:20px;color:white;margin-bottom:25px;
}
.hero h1 {font-size:40px;font-weight:800;margin:0;}
.hero p {color:#D7EEE6;margin-bottom:0;}
.kpi {
    background:white;border:1px solid #E5ECE8;border-radius:16px;
    padding:20px;min-height:130px;
}
.kpi small {color:#788A82;font-weight:700;text-transform:uppercase;}
.kpi h2 {color:#123C35;font-size:28px;margin:12px 0 4px;}
.kpi span {color:#899991;font-size:11px;}
.section {color:#167A62;font-size:12px;font-weight:800;
    letter-spacing:1.5px;margin:28px 0 12px;}
div[data-testid="stPlotlyChart"] {
    background:white;border:1px solid #E5ECE8;
    border-radius:16px;padding:10px;
}
.insight {
    background:#123C35;color:white;padding:22px;
    border-radius:16px;line-height:1.8;
}
.stDownloadButton button {
    background:#167A62;color:white;border:0;border-radius:9px;
}
</style>
""", unsafe_allow_html=True)

# LOAD DATA
@st.cache_data
def load_data():
    path = Path(__file__).resolve().parent / "Electric_Vehicle_Population_Data.csv"
    if not path.exists():
        raise FileNotFoundError(f"CSV tidak ditemukan: {path}")
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    df = df.drop_duplicates()

    for col in ["Model Year", "Electric Range", "Base MSRP"]:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in ["Make", "Model", "County", "City", "Electric Vehicle Type"]:
        if col in df:
            df[col] = df[col].fillna("Unknown").astype(str)
    return df

try:
    df = load_data()
except Exception as e:
    st.error(str(e))
    st.stop()

# SIDEBAR
st.sidebar.title("⚡ EV Analytics")
st.sidebar.caption("ELECTRIC MOBILITY DASHBOARD")
st.sidebar.divider()
st.sidebar.subheader("Filter Data")

years = sorted(df["Model Year"].dropna().astype(int).unique())
year_range = st.sidebar.select_slider(
    "Model Year", options=years, value=(years[0], years[-1])
)
county = st.sidebar.multiselect("County", sorted(df["County"].unique()))
make = st.sidebar.multiselect("Manufacturer", sorted(df["Make"].unique()))
ev_type = st.sidebar.multiselect(
    "Vehicle Type", sorted(df["Electric Vehicle Type"].unique())
)

# FILTER DATA
data = df[df["Model Year"].between(*year_range)].copy()
if county:
    data = data[data["County"].isin(county)]
if make:
    data = data[data["Make"].isin(make)]
if ev_type:
    data = data[data["Electric Vehicle Type"].isin(ev_type)]

# KPI
total = len(data)
bev = data["Electric Vehicle Type"].str.contains(
    "Battery Electric", case=False, na=False
).sum()
bev_pct = bev / total * 100 if total else 0
avg_range = data["Electric Range"].mean()
top_make = data["Make"].mode().iloc[0] if total else "-"

# HEADER
st.markdown("""
<div class="hero">
    <small style="color:#BCE8D9;font-weight:700;letter-spacing:2px;">
    ELECTRIC MOBILITY / DATA REPORT
    </small>
    <h1>The Electric Vehicle Landscape.</h1>
    <p>Explore vehicle population, manufacturers and market distribution.</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section">KEY PERFORMANCE INDICATORS</div>', unsafe_allow_html=True)

# KPI CARDS
metrics = [
    ("Total Vehicles", f"{total:,}", "🚘", "Recorded vehicles"),
    ("BEV Percentage", f"{bev_pct:.1f}%", "⚡", "Battery electric vehicles"),
    ("Average Range", f"{avg_range:,.1f} mi" if pd.notna(avg_range) else "—", "🔋", "Electric driving range"),
    ("Top Manufacturer", top_make, "🏆", "Most recorded brand")
]

cols = st.columns(4)
for col, (label, value, icon, note) in zip(cols, metrics):
    with col:
        st.markdown(f"""
        <div class="kpi">
            <small>{icon} {label}</small>
            <h2>{value}</h2>
            <span>{note}</span>
        </div>
        """, unsafe_allow_html=True)

# CHART HELPER
def chart_style(fig, height=340):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#71817B"),
        margin=dict(l=10, r=15, t=20, b=10)
    )
    return fig

def bar_chart(frame, x, y, color, height=380):
    fig = px.bar(frame, x=x, y=y, orientation="h", text=x)
    fig.update_traces(
        marker_color=color, textposition="outside",
        cliponaxis=False, texttemplate="%{text:,}"
    )
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="", gridcolor="#EAF0EC")
    fig.update_yaxes(title="", showgrid=False)
    return chart_style(fig, height)

# VEHICLE OVERVIEW
st.markdown('<div class="section">01 / VEHICLE OVERVIEW</div>', unsafe_allow_html=True)
left, right = st.columns([1.4, 1])

with left:
    st.markdown("**Vehicle Population by Year**")
    yearly = data.groupby("Model Year").size().reset_index(name="Vehicles")
    if not yearly.empty:
        fig = px.area(yearly, x="Model Year", y="Vehicles")
        fig.update_traces(
            line_color="#167A62",
            fillcolor="rgba(22,122,98,0.15)",
            line_width=3
        )
        fig.update_xaxes(title="", showgrid=False)
        fig.update_yaxes(title="", gridcolor="#EAF0EC")
        st.plotly_chart(chart_style(fig), use_container_width=True)
    else:
        st.info("Tidak ada data.")

with right:
    st.markdown("**Vehicle Type Distribution**")
    types = data["Electric Vehicle Type"].value_counts().reset_index()
    types.columns = ["Type", "Vehicles"]
    if not types.empty:
        fig = px.pie(
            types, names="Type", values="Vehicles", hole=.62,
            color_discrete_sequence=["#167A62", "#4A91D9", "#E8B44F"]
        )
        fig.update_traces(textinfo="percent")
        fig.update_layout(
            legend=dict(orientation="h", y=-.1)
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)
    else:
        st.info("Tidak ada data.")

# MARKET DISTRIBUTION
st.markdown('<div class="section">02 / MARKET DISTRIBUTION</div>', unsafe_allow_html=True)
left, right = st.columns(2)

with left:
    st.markdown("**Top 10 Manufacturers**")
    brands = data["Make"].value_counts().head(10).sort_values().reset_index()
    brands.columns = ["Manufacturer", "Vehicles"]
    if not brands.empty:
        st.plotly_chart(
            bar_chart(brands, "Vehicles", "Manufacturer", "#29A88A"),
            use_container_width=True
        )
    else:
        st.info("Tidak ada data.")

with right:
    st.markdown("**Top 10 Counties**")
    counties = data["County"].value_counts().head(10).sort_values().reset_index()
    counties.columns = ["County", "Vehicles"]
    if not counties.empty:
        st.plotly_chart(
            bar_chart(counties, "Vehicles", "County", "#4A91D9"),
            use_container_width=True
        )
    else:
        st.info("Tidak ada data.")

# INSIGHT
st.markdown('<div class="section">03 / DATA INSIGHT</div>', unsafe_allow_html=True)

if total:
    top_county = data["County"].value_counts().index[0]
    top_type = data["Electric Vehicle Type"].value_counts().index[0]
    summary = (
        f"Dari <b>{total:,} kendaraan</b> yang ditampilkan, "
        f"<b>{top_make}</b> merupakan manufacturer terbanyak. "
        f"<b>{top_county}</b> menjadi county dengan populasi EV tertinggi. "
        f"Tipe kendaraan terbanyak adalah <b>{top_type}</b>, "
        f"dengan proporsi BEV sebesar <b>{bev_pct:.1f}%</b>."
    )
else:
    summary = "Tidak ada data yang sesuai dengan filter."

st.markdown(f'<div class="insight">{summary}</div>', unsafe_allow_html=True)

# DATA EXPLORER
st.markdown('<div class="section">04 / DATA EXPLORER</div>', unsafe_allow_html=True)
st.markdown("**Vehicle Records**")

display_cols = [
    "Model Year", "Make", "Model", "County", "City",
    "Electric Vehicle Type", "Electric Range"
]
available = [c for c in display_cols if c in data.columns]

st.dataframe(data[available], use_container_width=True, height=350, hide_index=True)

st.download_button(
    "⬇ Download Filtered CSV",
    data=data.to_csv(index=False).encode("utf-8"),
    file_name="EV_filtered_data.csv",
    mime="text/csv"
)

st.divider()
st.caption("EV ANALYTICS • Electric Vehicle Population Project")
