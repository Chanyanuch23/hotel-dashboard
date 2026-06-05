import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Hotel Sales Performance",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════
# THEME
# ══════════════════════════════════════════════════════
PRIMARY    = "#2050A4"
PRIMARY_DK = "#163580"
PRIMARY_LT = "#EBF0FA"
ACCENT     = "#E87722"
GREEN      = "#1A7A4A"
RED        = "#C0392B"
YELLOW     = "#F0C330"
GREY       = "#6B7280"
BG         = "#F4F6FA"
WHITE      = "#FFFFFF"
TEXT       = "#1A1A2E"

st.markdown(f"""
<style>
    /* App background */
    .stApp {{ background-color: {BG}; }}

    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background-color: {PRIMARY_DK} !important;
        width: 200px !important;
    }}
    section[data-testid="stSidebar"] * {{
        color: white !important;
    }}
    section[data-testid="stSidebar"] .stRadio label {{
        background: transparent;
        color: white !important;
        font-weight: 500;
        font-size: 13px;
        padding: 8px 12px;
        border-radius: 6px;
        display: block;
    }}
    section[data-testid="stSidebar"] .stRadio label:hover {{
        background: rgba(255,255,255,0.15) !important;
    }}

    /* Remove streamlit default padding */
    .block-container {{ padding-top: 1rem; padding-bottom: 1rem; }}

    /* Hide default header */
    header[data-testid="stHeader"] {{ background: transparent; }}

    /* Selectbox */
    .stSelectbox label {{ color: {TEXT} !important; font-size: 12px; font-weight: 600; }}

    /* Divider */
    hr {{ border-color: #E0E4EF; margin: 8px 0; }}

    /* Plotly chart border */
    .js-plotly-plot {{ border-radius: 8px; }}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════
@st.cache_data
def load_data():
    fd  = pd.read_csv("PowerBI_Data/fact_booking_detail.csv")
    fs  = pd.read_csv("PowerBI_Data/fact_booking_summary.csv")
    inv = pd.read_csv("PowerBI_Data/fact_room_inventory.csv")
    dh  = pd.read_csv("PowerBI_Data/dim_hotel.csv")
    dc  = pd.read_csv("PowerBI_Data/dim_country.csv")

    for col in ["stay_date","arrival_date","departure_date","book_date"]:
        fd[col] = pd.to_datetime(fd[col], errors="coerce")
    for col in ["arrival_date","departure_date","book_date"]:
        fs[col] = pd.to_datetime(fs[col], errors="coerce")
    inv["relative_date"] = pd.to_datetime(inv["relative_date"], errors="coerce")

    fd = fd.merge(dh[["hotel_code","hotel_name","dim_brand","dim_cluster","country"]], on="hotel_code", how="left")
    fd = fd.merge(dc[["country_code","country_name"]].rename(columns={"country_code":"guestcountry"}), on="guestcountry", how="left")
    fd["is_revenue"] = fd["staystatus"] == "CHECKED OUT"
    fd["yearmonth"]  = fd["stay_date"].dt.strftime("%Y-%m")
    fd["year"]       = fd["stay_date"].dt.year
    fd["day_name"]   = fd["stay_date"].dt.day_name()
    fd["month_name"] = fd["stay_date"].dt.strftime("%b")
    fd["month_num"]  = fd["stay_date"].dt.month

    fs = fs.merge(dh[["hotel_code","hotel_name","dim_brand","dim_cluster"]], on="hotel_code", how="left")
    fs = fs.merge(dc[["country_code","country_name"]].rename(columns={"country_code":"guestcountry"}), on="guestcountry", how="left")
    fs["year"] = fs["arrival_date"].dt.year

    inv = inv.merge(dh[["hotel_code","hotel_name"]], on="hotel_code", how="left")
    inv["yearmonth"] = inv["relative_date"].dt.strftime("%Y-%m")

    return fd, fs, inv

fd, fs, inv = load_data()
co = fd[fd["is_revenue"] == True].copy()

# ══════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════
def fmt_thb(val):
    if pd.isna(val): return "N/A"
    if abs(val) >= 1_000_000_000: return f"{val/1_000_000_000:.2f}B"
    if abs(val) >= 1_000_000:     return f"{val/1_000_000:.1f}M"
    if abs(val) >= 1_000:         return f"{val/1_000:.1f}K"
    return f"{val:,.0f}"

def chart_layout(height=300, title=""):
    return dict(
        title=dict(text=title, font=dict(size=13, color=TEXT, family="Arial"), x=0),
        height=height,
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(family="Arial", size=11, color=TEXT),
        margin=dict(l=8, r=8, t=40, b=8),
        xaxis=dict(showgrid=False, zeroline=False, linecolor="#E0E4EF"),
        yaxis=dict(showgrid=True, gridcolor="#F0F2F8", zeroline=False),
    )

def kpi_card(col, label, value, sublabel=""):
    sub_html = f'<p style="margin:2px 0 0;font-size:11px;color:{GREY}">{sublabel}</p>' if sublabel else ""
    col.markdown(f"""
    <div style="background:{WHITE};border-radius:6px;padding:18px 20px;
                box-shadow:0 1px 4px rgba(0,0,0,0.08);border-left:4px solid {PRIMARY};">
        <p style="margin:0;font-size:11px;color:{GREY};font-weight:600;
                  text-transform:uppercase;letter-spacing:0.5px">{label}</p>
        <p style="margin:6px 0 0;font-size:26px;font-weight:700;
                  color:{PRIMARY};line-height:1.1;font-family:Arial">{value}</p>
        {sub_html}
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div style="padding:16px 8px 20px">
        <p style="margin:0;font-size:11px;color:rgba(255,255,255,0.6);
                  text-transform:uppercase;letter-spacing:1px">Hotel Group</p>
        <h3 style="margin:4px 0 0;color:white;font-size:16px;font-weight:700">
            Sale Performance</h3>
    </div>""", unsafe_allow_html=True)

    page = st.radio("", [
        "Overview",
        "Source Market",
        "Revenue Management",
        "YoY & Booking Quality"
    ], label_visibility="collapsed")

    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:11px;color:rgba(255,255,255,0.5);text-transform:uppercase;letter-spacing:1px;padding:0 4px">Filters</p>', unsafe_allow_html=True)

    hotels   = ["All"] + sorted(co["hotel_name"].dropna().unique().tolist())
    sel_hotel = st.selectbox("Hotel", hotels, key="hotel")

    years    = ["All"] + sorted(co["year"].dropna().astype(int).unique().tolist())
    sel_year  = st.selectbox("Year", years, key="year")

    channels = ["All"] + sorted(co["booking_channel"].dropna().unique().tolist())
    sel_chan  = st.selectbox("Channel", channels, key="channel")

# ── Apply filters ─────────────────────────────────────
def filter_df(df, date_col="stay_date"):
    d = df.copy()
    if sel_hotel != "All" and "hotel_name" in d.columns:
        d = d[d["hotel_name"] == sel_hotel]
    if sel_year != "All" and date_col in d.columns:
        d = d[d[date_col].dt.year == int(sel_year)]
    if sel_chan != "All" and "booking_channel" in d.columns:
        d = d[d["booking_channel"] == sel_chan]
    return d

fco  = filter_df(co)
ffs  = filter_df(fs, "arrival_date")
finv = inv.copy()
if sel_hotel != "All": finv = finv[finv["hotel_name"] == sel_hotel]
if sel_year  != "All": finv = finv[finv["relative_date"].dt.year == int(sel_year)]

# ── KPIs ─────────────────────────────────────────────
total_rrev  = fco["rrev_thb"].sum()
total_trev  = fco["trev_thb"].sum()
total_rns   = fco["rns"].sum()
total_avail = finv["room_available"].sum()
total_bkgs  = ffs["booking_id"].nunique()
cancel_rate = ffs["is_cancelled"].mean() * 100
occ_rate    = (total_rns / total_avail * 100) if total_avail > 0 else 0
adr         = (total_rrev / total_rns)         if total_rns  > 0 else 0
revpar      = (total_rrev / total_avail)        if total_avail > 0 else 0

# ══════════════════════════════════════════════════════
# PAGE HEADER
# ══════════════════════════════════════════════════════
page_titles = {
    "Overview"              : "Sales Dashboard — Overview",
    "Source Market"         : "Sales Dashboard — Source Market",
    "Revenue Management"    : "Sales Dashboard — Revenue Management",
    "YoY & Booking Quality" : "Sales Dashboard — YoY Performance",
}
st.markdown(f"""
<div style="background:{WHITE};border-radius:8px;padding:16px 24px;
            margin-bottom:16px;box-shadow:0 1px 4px rgba(0,0,0,0.06)">
    <h2 style="margin:0;color:{PRIMARY};font-size:22px;font-weight:700;font-family:Arial">
        {page_titles[page]}</h2>
    <p style="margin:4px 0 0;color:{GREY};font-size:12px">
        UAE · Oman · Qatar &nbsp;|&nbsp; Currency: THB (฿)</p>
</div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ══════════════════════════════════════════════════════
if page == "Overview":

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    kpi_card(c1, "Total Revenue",      fmt_thb(total_trev), "THB")
    kpi_card(c2, "Total Room Revenue", fmt_thb(total_rrev), "THB")
    kpi_card(c3, "Occupancy Rate",     f"{occ_rate:.1f}%",  "Room Nights / Available")
    kpi_card(c4, "RevPAR",             fmt_thb(revpar),     "THB")
    kpi_card(c5, "ADR",                fmt_thb(adr),        "Average Daily Rate")
    kpi_card(c6, "Cancellation Rate",  f"{cancel_rate:.1f}%", f"{int(ffs['is_cancelled'].sum())} bookings")

    st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)

    # Row 2
    col1, col2 = st.columns([3, 1])
    with col1:
        monthly = fco.groupby("yearmonth").agg(rrev=("rrev_thb","sum"), rns=("rns","sum")).reset_index().sort_values("yearmonth")
        inv_m   = finv.groupby("yearmonth")["room_available"].sum().reset_index()
        monthly = monthly.merge(inv_m, on="yearmonth", how="left")
        monthly["occ"] = (monthly["rns"] / monthly["room_available"] * 100).clip(0, 100)

        fig1 = go.Figure()
        fig1.add_bar(x=monthly["yearmonth"], y=monthly["rrev"],
                     name="Room Revenue", marker_color=PRIMARY, opacity=0.9)
        fig1.add_scatter(x=monthly["yearmonth"], y=monthly["occ"],
                         name="Occupancy %", mode="lines+markers",
                         line=dict(color=ACCENT, width=2),
                         marker=dict(size=5), yaxis="y2")
        layout1 = chart_layout(320, "Total Room Revenue and Occupancy Rate by Month")
        layout1.pop("yaxis", None)
        fig1.update_layout(
            **layout1,
            yaxis=dict(title="Revenue (THB)", showgrid=True, gridcolor="#F0F2F8", zeroline=False, tickformat=",.0f"),
            yaxis2=dict(title="Occupancy (%)", overlaying="y", side="right",
                        ticksuffix="%", range=[0,100], showgrid=False),
            legend=dict(orientation="h", y=1.12, font=dict(size=11)),
            bargap=0.3,
        )
        st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar": False})

    with col2:
        status_cnt = ffs.groupby("staystatus")["booking_id"].count().reset_index()
        smap = {"CHECKED OUT":"Completed","CANCELLED":"Cancelled",
                "RESERVED":"Upcoming","NO SHOW":"No Show","CHECKED IN":"In-house"}
        status_cnt["group"] = status_cnt["staystatus"].map(smap).fillna(status_cnt["staystatus"])
        fig_d = px.pie(status_cnt, values="booking_id", names="group", hole=0.55,
                       color="group",
                       color_discrete_map={"Completed":GREEN,"Cancelled":RED,
                                           "Upcoming":ACCENT,"No Show":GREY,"In-house":PRIMARY})
        fig_d.update_traces(textinfo="percent", textfont_size=11)
        fig_d.update_layout(**chart_layout(320, "Bookings by Status"), showlegend=True,
                            legend=dict(orientation="v", font=dict(size=10)))
        st.plotly_chart(fig_d, use_container_width=True, config={"displayModeBar": False})

    # Row 3
    col3, col4 = st.columns(2)
    with col3:
        rev_hotel = fco.groupby("hotel_name")["rrev_thb"].sum().reset_index().sort_values("rrev_thb")
        fig3 = px.bar(rev_hotel, x="rrev_thb", y="hotel_name", orientation="h",
                      color_discrete_sequence=[PRIMARY])
        fig3.update_layout(**chart_layout(230, "Total Room Revenue by Property"),
                           xaxis_title="Revenue (THB)", yaxis_title="")
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    with col4:
        rev_cluster = fco.groupby("dim_cluster")["trev_thb"].sum().reset_index().sort_values("trev_thb")
        fig4 = px.bar(rev_cluster, x="trev_thb", y="dim_cluster", orientation="h",
                      color_discrete_sequence=[ACCENT])
        fig4.update_layout(**chart_layout(230, "Total Revenue by Cluster"),
                           xaxis_title="Revenue (THB)", yaxis_title="")
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

# ══════════════════════════════════════════════════════
# PAGE 2 — SOURCE MARKET
# ══════════════════════════════════════════════════════
elif page == "Source Market":

    clean_co = fco[fco["country_name"].notna() & ~fco["country_name"].isin(["Unknown"])].copy()
    clean_fs = ffs[ffs["country_name"].notna() & ~ffs["country_name"].isin(["Unknown"])].copy()

    top_rev  = clean_co.groupby("country_name")["rrev_thb"].sum().sort_values(ascending=False)
    top1     = top_rev.index[0] if len(top_rev) > 0 else "N/A"
    total_b2 = clean_fs["booking_id"].nunique()
    dir_rate = clean_fs[clean_fs["booking_channel"].isin(["Online Direct","Property"])]["booking_id"].nunique() / total_b2 * 100 if total_b2 > 0 else 0
    ota_rate = clean_fs[clean_fs["booking_channel"]=="OTA"]["booking_id"].nunique() / total_b2 * 100 if total_b2 > 0 else 0

    c1,c2,c3,c4 = st.columns(4)
    kpi_card(c1, "Top Source Market",    top1,                 "by Room Revenue")
    kpi_card(c2, "Direct Booking Rate",  f"{dir_rate:.1f}%",   "Online Direct + Property")
    kpi_card(c3, "OTA Dependency",       f"{ota_rate:.1f}%",   "% of Total Bookings")
    kpi_card(c4, "Average ADR",          fmt_thb(adr),         "THB")

    st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        t10 = top_rev.head(10).reset_index(); t10.columns=["country_name","rrev_thb"]
        fig1 = px.bar(t10.sort_values("rrev_thb"), x="rrev_thb", y="country_name",
                      orientation="h", color_discrete_sequence=[PRIMARY])
        fig1.update_layout(**chart_layout(320, "Top 10 Source Markets by Room Revenue"),
                           xaxis_title="Room Revenue (THB)", yaxis_title="")
        st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar": False})

    with col2:
        t10_rns = clean_co.groupby("country_name")["rns"].sum().sort_values(ascending=False).head(10).reset_index()
        fig2 = px.bar(t10_rns.sort_values("rns"), x="rns", y="country_name",
                      orientation="h", color_discrete_sequence=[ACCENT])
        fig2.update_layout(**chart_layout(320, "Top 10 Source Markets by Room Nights"),
                           xaxis_title="Room Nights", yaxis_title="")
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    col3, col4 = st.columns(2)
    with col3:
        top10_names = top_rev.head(10).index.tolist()
        ch_mix = clean_fs[clean_fs["country_name"].isin(top10_names)].groupby(
            ["country_name","booking_channel"])["booking_id"].count().reset_index()
        fig3 = px.bar(ch_mix, x="country_name", y="booking_id", color="booking_channel",
                      barmode="stack",
                      color_discrete_map={"OTA":PRIMARY,"Online Direct":ACCENT,"Property":GREEN})
        fig3.update_layout(**chart_layout(280, "Channel Mix by Top 10 Source Markets"),
                           xaxis_title="", yaxis_title="Bookings",
                           legend=dict(orientation="h", y=1.12, font=dict(size=10)))
        fig3.update_xaxes(tickangle=-30)
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    with col4:
        cancel_m = clean_fs[clean_fs["country_name"].isin(top10_names)].groupby("country_name").agg(
            total=("booking_id","count"), cancelled=("is_cancelled","sum")).reset_index()
        cancel_m["rate"] = cancel_m["cancelled"] / cancel_m["total"] * 100
        avg_c = cancel_m["rate"].mean()
        fig4 = px.bar(cancel_m.sort_values("rate", ascending=True), x="rate", y="country_name",
                      orientation="h", color_discrete_sequence=[RED])
        fig4.add_vline(x=avg_c, line_dash="dash", line_color=GREY, line_width=1.5,
                       annotation_text=f"Avg {avg_c:.1f}%", annotation_font_size=10)
        fig4.update_layout(**chart_layout(280, "Cancellation Rate by Source Market (Top 10)"),
                           xaxis_title="Cancellation Rate (%)", yaxis_title="")
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

# ══════════════════════════════════════════════════════
# PAGE 3 — REVENUE MANAGEMENT
# ══════════════════════════════════════════════════════
elif page == "Revenue Management":

    avg_los  = ffs[ffs["is_cancelled"]==False]["length_of_stay"].mean()
    avg_lead = ffs[ffs["lead_time_days"]>=0]["lead_time_days"].mean()
    ota_rns  = fco[fco["booking_channel"]=="OTA"]["rns"].sum()
    ota_shr  = ota_rns / total_rns * 100 if total_rns > 0 else 0

    c1,c2,c3,c4 = st.columns(4)
    kpi_card(c1, "ADR",                   fmt_thb(adr),         "Average Daily Rate (THB)")
    kpi_card(c2, "Avg Length of Stay",    f"{avg_los:.1f}",     "nights per booking")
    kpi_card(c3, "Avg Lead Time",         f"{avg_lead:.0f}",    "days in advance")
    kpi_card(c4, "OTA Share",             f"{ota_shr:.1f}%",    "% of Room Nights")

    st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)

    # Occupancy Heatmap
    occ_d  = fco.groupby(["hotel_name","yearmonth"])["rns"].sum().reset_index()
    inv_m2 = finv.groupby(["hotel_name","yearmonth"])["room_available"].sum().reset_index()
    occ_p  = occ_d.merge(inv_m2, on=["hotel_name","yearmonth"], how="left")
    occ_p["occ"] = (occ_p["rns"] / occ_p["room_available"] * 100).clip(0,100).round(1)
    hm = occ_p.pivot(index="hotel_name", columns="yearmonth", values="occ").fillna(0)
    fig_hm = px.imshow(hm, color_continuous_scale=[[0,RED],[0.5,YELLOW],[1,GREEN]],
                       zmin=0, zmax=100, text_auto=".0f")
    fig_hm.update_layout(**chart_layout(200, "Occupancy Rate Heatmap — Property x Month"),
                         coloraxis_colorbar=dict(title="%", ticksuffix="%"))
    fig_hm.update_traces(textfont_size=10)
    st.plotly_chart(fig_hm, use_container_width=True, config={"displayModeBar": False})

    col1, col2 = st.columns(2)
    with col1:
        adr_ch = fco.groupby("booking_channel").apply(
            lambda x: x["rrev_thb"].sum() / x["rns"].sum() if x["rns"].sum() > 0 else 0).reset_index()
        adr_ch.columns = ["booking_channel","adr"]
        fig5 = px.bar(adr_ch, x="booking_channel", y="adr",
                      color="booking_channel",
                      color_discrete_map={"OTA":PRIMARY,"Online Direct":ACCENT,"Property":GREEN})
        fig5.update_layout(**chart_layout(270, "ADR by Booking Channel"),
                           yaxis_title="ADR (THB)", xaxis_title="", showlegend=False)
        st.plotly_chart(fig5, use_container_width=True, config={"displayModeBar": False})

    with col2:
        los_order = ["1 night","2-3 nights","4-7 nights","8-14 nights","15+ nights"]
        los_d = ffs[ffs["is_cancelled"]==False].groupby("los_bucket")["booking_id"].count().reset_index()
        los_d["los_bucket"] = pd.Categorical(los_d["los_bucket"], categories=los_order, ordered=True)
        los_d = los_d.sort_values("los_bucket")
        fig6 = px.bar(los_d, x="los_bucket", y="booking_id",
                      color_discrete_sequence=[PRIMARY])
        fig6.update_layout(**chart_layout(270, "Length of Stay Distribution"),
                           yaxis_title="Bookings", xaxis_title="")
        st.plotly_chart(fig6, use_container_width=True, config={"displayModeBar": False})

    col3, col4 = st.columns(2)
    with col3:
        lead_order = ["Same day","1-7 days","8-30 days","31-90 days","91-180 days","180+ days"]
        lead_d = ffs.groupby("lead_time_bucket")["booking_id"].count().reset_index()
        lead_d["lead_time_bucket"] = pd.Categorical(lead_d["lead_time_bucket"], categories=lead_order, ordered=True)
        lead_d = lead_d.sort_values("lead_time_bucket")
        fig7 = px.bar(lead_d, x="booking_id", y="lead_time_bucket",
                      orientation="h", color_discrete_sequence=[ACCENT])
        fig7.update_layout(**chart_layout(270, "Booking Lead Time Distribution"),
                           xaxis_title="Bookings", yaxis_title="")
        st.plotly_chart(fig7, use_container_width=True, config={"displayModeBar": False})

    with col4:
        dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        dow = fco.groupby("day_name")["rrev_thb"].sum().reset_index()
        dow["day_name"] = pd.Categorical(dow["day_name"], categories=dow_order, ordered=True)
        dow = dow.sort_values("day_name")
        fig8 = px.bar(dow, x="day_name", y="rrev_thb",
                      color_discrete_sequence=[PRIMARY])
        fig8.update_layout(**chart_layout(270, "Room Revenue by Day of Week"),
                           yaxis_title="Revenue (THB)", xaxis_title="")
        st.plotly_chart(fig8, use_container_width=True, config={"displayModeBar": False})

# ══════════════════════════════════════════════════════
# PAGE 4 — YoY & BOOKING QUALITY
# ══════════════════════════════════════════════════════
elif page == "YoY & Booking Quality":

    yoy = co.groupby("year").agg(rrev=("rrev_thb","sum"), trev=("trev_thb","sum"), rns=("rns","sum")).reset_index()
    # Match inventory only to months that have booking data
    co_months = co.groupby(["year","yearmonth"]).size().reset_index()[["year","yearmonth"]]
    inv2 = inv[["yearmonth","room_available"]].copy()
    inv_matched = co_months.merge(inv2, on="yearmonth", how="left")
    yi = inv_matched.groupby("year")["room_available"].sum().reset_index()
    yi.columns = ["year","room_available"]
    yoy = yoy.merge(yi, on="year", how="left")
    yoy["occ"]    = (yoy["rns"]  / yoy["room_available"] * 100).clip(0,100)
    yoy["adr"]    = (yoy["rrev"] / yoy["rns"])
    yoy["revpar"] = (yoy["rrev"] / yoy["room_available"])

    # Scorecard
    st.markdown(f'<h4 style="color:{TEXT};font-family:Arial;margin:0 0 8px">KPI Scorecard — 2025 vs 2026</h4>', unsafe_allow_html=True)
    if len(yoy) >= 2 and 2025 in yoy["year"].values and 2026 in yoy["year"].values:
        y25 = yoy[yoy["year"]==2025].iloc[0]
        y26 = yoy[yoy["year"]==2026].iloc[0]
        sc = pd.DataFrame({
            "KPI":["Total Room Revenue","Total Revenue","Occupancy Rate","ADR","RevPAR"],
            "2025":[fmt_thb(y25["rrev"]),fmt_thb(y25["trev"]),f"{y25['occ']:.1f}%",fmt_thb(y25["adr"]),fmt_thb(y25["revpar"])],
            "2026":[fmt_thb(y26["rrev"]),fmt_thb(y26["trev"]),f"{y26['occ']:.1f}%",fmt_thb(y26["adr"]),fmt_thb(y26["revpar"])],
            "YoY Growth":[
                f"{(y26['rrev']-y25['rrev'])/y25['rrev']*100:+.1f}%",
                f"{(y26['trev']-y25['trev'])/y25['trev']*100:+.1f}%",
                f"{(y26['occ']-y25['occ']):+.1f}pp",
                f"{(y26['adr']-y25['adr'])/y25['adr']*100:+.1f}%",
                f"{(y26['revpar']-y25['revpar'])/y25['revpar']*100:+.1f}%",
            ]
        })
        st.dataframe(sc.set_index("KPI"), use_container_width=True, height=210)

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        ym = co.groupby(["year","month_name","month_num"])["rrev_thb"].sum().reset_index().sort_values("month_num")
        fig_yoy = px.bar(ym, x="month_name", y="rrev_thb", color="year", barmode="group",
                         color_discrete_map={2025:"#A8BDE8", 2026:PRIMARY})
        fig_yoy.update_layout(**chart_layout(290, "Room Revenue — 2025 vs 2026 by Month"),
                              yaxis_title="Revenue (THB)", xaxis_title="",
                              legend_title="Year", legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig_yoy, use_container_width=True, config={"displayModeBar": False})

    with col2:
        rev_status = fs.groupby("staystatus")["total_rrev_thb"].sum().reset_index()
        smap2 = {"CHECKED OUT":GREEN,"CANCELLED":RED,"RESERVED":ACCENT,"NO SHOW":GREY,"CHECKED IN":PRIMARY}
        fig_rs = px.bar(rev_status, x="staystatus", y="total_rrev_thb",
                        color="staystatus", color_discrete_map=smap2)
        fig_rs.update_layout(**chart_layout(290, "Revenue by Booking Status"),
                             yaxis_title="Revenue (THB)", xaxis_title="", showlegend=False)
        st.plotly_chart(fig_rs, use_container_width=True, config={"displayModeBar": False})

    col3, col4 = st.columns(2)
    with col3:
        ct = co.groupby(["yearmonth","booking_channel"])["rns"].sum().reset_index()
        fig_ct = px.bar(ct, x="yearmonth", y="rns", color="booking_channel", barmode="stack",
                        color_discrete_map={"OTA":PRIMARY,"Online Direct":ACCENT,"Property":GREEN})
        fig_ct.update_layout(**chart_layout(270, "Monthly Channel Trend (Room Nights)"),
                             xaxis_title="", yaxis_title="Room Nights",
                             legend=dict(orientation="h", y=1.12, font=dict(size=10)))
        st.plotly_chart(fig_ct, use_container_width=True, config={"displayModeBar": False})

    with col4:
        los_y = fs[fs["is_cancelled"]==False].groupby(fs["arrival_date"].dt.year)["length_of_stay"].mean().reset_index()
        lead_y = fs[fs["lead_time_days"]>=0].groupby(fs["arrival_date"].dt.year)["lead_time_days"].mean().reset_index()
        los_y.columns = ["year","avg_los"]; lead_y.columns = ["year","avg_lead"]
        merged = los_y.merge(lead_y, on="year")
        fig_bl = go.Figure()
        fig_bl.add_bar(x=merged["year"].astype(str), y=merged["avg_los"], name="Avg LOS (nights)", marker_color=PRIMARY)
        fig_bl.add_bar(x=merged["year"].astype(str), y=merged["avg_lead"]/10, name="Lead Time / 10 (days)", marker_color=ACCENT)
        fig_bl.update_layout(**chart_layout(270, "Avg LOS vs Lead Time by Year"),
                             barmode="group", legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig_bl, use_container_width=True, config={"displayModeBar": False})

# Footer
st.markdown(f"""
<div style="text-align:center;padding:12px;color:{GREY};font-size:11px;
            font-family:Arial;margin-top:8px">
    Hotel Sales Performance &nbsp;|&nbsp; 2025–2026 &nbsp;|&nbsp; Currency: THB (฿)
</div>""", unsafe_allow_html=True)
