import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# ── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Crane Maintenance Dashboard",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CUSTOM CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0f1117; }
section[data-testid="stSidebar"] { background: #161b22 !important; border-right: 1px solid #30363d; }
#MainMenu, header, footer { visibility: hidden; }

.metric-card {
  background: linear-gradient(135deg,#1c2333 0%,#161b22 100%);
  border: 1px solid #30363d; border-radius: 12px;
  padding: 20px 24px; position: relative; overflow: hidden;
}
.metric-card::before {
  content:''; position:absolute; top:0; left:0; right:0; height:3px;
}
.metric-card.blue::before  { background: linear-gradient(90deg,#58a6ff,#1f6feb); }
.metric-card.green::before { background: linear-gradient(90deg,#3fb950,#238636); }
.metric-card.amber::before { background: linear-gradient(90deg,#d29922,#9e6a03); }
.metric-card.red::before   { background: linear-gradient(90deg,#f85149,#b91c1c); }
.metric-card.purple::before{ background: linear-gradient(90deg,#a371f7,#6e40c9); }
.metric-card .label {
  font-size:11px; font-weight:600; letter-spacing:0.08em;
  text-transform:uppercase; color:#8b949e; margin-bottom:6px;
}
.metric-card .value {
  font-family:'Space Grotesk',sans-serif;
  font-size:30px; font-weight:700; color:#e6edf3; line-height:1.1;
}
.metric-card .sub { font-size:12px; color:#8b949e; margin-top:4px; }

.section-header {
  font-family:'Space Grotesk',sans-serif;
  font-size:17px; font-weight:700; color:#e6edf3;
  margin:28px 0 14px; letter-spacing:-0.02em;
  display:flex; align-items:center; gap:10px;
}
.section-header::before {
  content:''; display:inline-block; width:4px; height:18px;
  background:#58a6ff; border-radius:2px; flex-shrink:0;
}

.alert-red {
  background:#1a0a0a; border:1px solid #b91c1c;
  border-left:4px solid #f85149; border-radius:8px;
  padding:14px 18px; margin:6px 0;
}
.alert-amber {
  background:#1f1208; border:1px solid #9e6a03;
  border-left:4px solid #d29922; border-radius:8px;
  padding:14px 18px; margin:6px 0;
}
.alert-red h4   { color:#f85149; font-size:13px; font-weight:600; margin:0 0 4px; }
.alert-amber h4 { color:#d29922; font-size:13px; font-weight:600; margin:0 0 4px; }
.alert-red p, .alert-amber p { color:#8b949e; font-size:12px; margin:0; }

.crane-pill {
  display:flex; align-items:center; gap:10px;
  background:#1c2333; border:1px solid #30363d;
  border-radius:10px; padding:10px 14px; margin:4px 0;
}
.crane-dot { width:9px; height:9px; border-radius:50%; flex-shrink:0; }
.crane-dot.g { background:#3fb950; box-shadow:0 0 6px #3fb950; }
.crane-dot.a { background:#d29922; box-shadow:0 0 6px #d29922; }
.crane-name  { font-weight:600; color:#e6edf3; font-size:13px; }
.crane-stat  { font-size:11px; color:#8b949e; margin-left:auto; }

.stTabs [data-baseweb="tab-list"] {
  background:#161b22; border-radius:10px; padding:4px;
  border:1px solid #30363d; gap:2px;
}
.stTabs [data-baseweb="tab"] {
  background:transparent; color:#8b949e;
  border-radius:8px; font-weight:500; font-size:13px;
}
.stTabs [aria-selected="true"] {
  background:#1f6feb !important; color:#fff !important;
}
</style>
""", unsafe_allow_html=True)

# ── DATA LOADING ───────────────────────────────────────────────────────────────
MONTH_ORDER = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]

@st.cache_data
def load_data():
    bd  = pd.read_csv("breakdown_log.csv")
    oee = pd.read_csv("oee_produksi.csv")
    sp  = pd.read_csv("spare_parts.csv")
    mt  = pd.read_csv("mtbf_mttr.csv")

    bd["Tanggal"] = pd.to_datetime(bd["Tanggal"])

    oee["_sort"] = oee["Bulan"].str.split().str[0].apply(
        lambda x: MONTH_ORDER.index(x) if x in MONTH_ORDER else 99)
    oee = oee.sort_values("_sort").drop(columns=["_sort"])

    mt = mt[mt["Crane ID"] != "TOTAL"].copy()
    return bd, oee, sp, mt

bd, oee, sp, mt = load_data()

# ── CHART DEFAULTS ─────────────────────────────────────────────────────────────
CL = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#8b949e", size=12),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
    xaxis=dict(gridcolor="#21262d", linecolor="#30363d", zerolinecolor="#21262d"),
    yaxis=dict(gridcolor="#21262d", linecolor="#30363d", zerolinecolor="#21262d"),
)
C = dict(blue="#58a6ff", green="#3fb950", amber="#d29922",
         red="#f85149", purple="#a371f7",
         cranes=["#58a6ff","#3fb950","#d29922","#f85149","#a371f7"])

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:16px 0 20px">
      <div style="font-family:'Space Grotesk',sans-serif;font-size:20px;font-weight:700;color:#e6edf3;">
        🏗️ CraneMaint
      </div>
      <div style="font-size:11px;color:#8b949e;letter-spacing:0.05em;">MAINTENANCE INTELLIGENCE</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("**Filter**")
    all_cranes = sorted(bd["Crane ID"].unique())
    sel_cranes = st.multiselect("Crane Unit", all_cranes, default=all_cranes)

    all_cats = sorted(bd["Kategori Kerusakan"].unique())
    sel_cats = st.multiselect("Kategori", all_cats, default=all_cats)

    bulan_sorted = [m for m in MONTH_ORDER if m in bd["Bulan"].unique()]
    sel_bulan = st.multiselect("Bulan", bulan_sorted, default=bulan_sorted)

    st.markdown("---")
    st.markdown('<div style="font-size:12px;font-weight:600;color:#e6edf3;margin-bottom:8px;">Status Crane</div>', unsafe_allow_html=True)
    pending_by_crane = bd[bd["Status"] == "Pending"].groupby("Crane ID").size()
    for crane in all_cranes:
        p = pending_by_crane.get(crane, 0)
        cls = "a" if p > 0 else "g"
        txt = f"{p} pending" if p > 0 else "Normal"
        st.markdown(f"""
        <div class="crane-pill">
          <div class="crane-dot {cls}"></div>
          <div class="crane-name">{crane}</div>
          <div class="crane-stat">{txt}</div>
        </div>""", unsafe_allow_html=True)

# ── FILTER ─────────────────────────────────────────────────────────────────────
fbd = bd[
    bd["Crane ID"].isin(sel_cranes) &
    bd["Kategori Kerusakan"].isin(sel_cats) &
    bd["Bulan"].isin(sel_bulan)
]

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:8px 0 4px">
  <div style="font-family:'Space Grotesk',sans-serif;font-size:26px;font-weight:700;
              color:#e6edf3;letter-spacing:-0.03em;">Crane Maintenance Dashboard</div>
  <div style="font-size:13px;color:#8b949e;margin-top:4px;">
    Data historis 2024 · Heavy Crane HC-01 s/d HC-05
  </div>
</div>
<hr style="border-color:#30363d;margin:14px 0 22px">
""", unsafe_allow_html=True)

# ── KPI CARDS ──────────────────────────────────────────────────────────────────
total_bd    = len(fbd)
total_down  = fbd["Total Downtime (Jam)"].sum()
total_biaya = fbd["Biaya Material (Rp)"].sum()
pending_ct  = (fbd["Status"] == "Pending").sum()
avg_oee     = oee["OEE (%)"].mean()

k1,k2,k3,k4,k5 = st.columns(5)
cards = [
    (k1, "blue",   "Total Breakdown",   f"{total_bd}",           "kejadian sepanjang 2024"),
    (k2, "amber",  "Total Downtime",    f"{total_down:,.1f} Jam","jam operasional hilang"),
    (k3, "red",    "Biaya Material",    f"Rp {total_biaya/1e6:,.1f}M","total pengeluaran"),
    (k4, "purple", "Pending Repairs",   f"{pending_ct}",         "menunggu penyelesaian"),
    (k5, "green",  "Rata-rata OEE",     f"{avg_oee:.1f}%",       "Overall Equipment Effectiveness"),
]
for col, color, label, value, sub in cards:
    with col:
        st.markdown(f"""
        <div class="metric-card {color}">
          <div class="label">{label}</div>
          <div class="value">{value}</div>
          <div class="sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊  Overview & Tren",
    "🔧  Analisis Breakdown",
    "📈  OEE & Produksi",
    "🗄️  Spare Parts & MTBF",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    # Alerts
    kritis = sp[sp["Status Stok"] == "Kritis"]
    rendah = sp[sp["Status Stok"] == "Rendah"]
    for _, r in kritis.iterrows():
        st.markdown(f"""
        <div class="alert-red">
          <h4>⚠️ STOK KRITIS — {r['Nama Part']}</h4>
          <p>Stok: {r['Stok (Unit)']} unit (min: {r['Stok Minimum']}) · Supplier: {r['Supplier']} · Lead time: {r['Lead Time (Hari)']} hari</p>
        </div>""", unsafe_allow_html=True)
    if not rendah.empty:
        names = ", ".join(rendah["Nama Part"].tolist())
        st.markdown(f"""
        <div class="alert-amber">
          <h4>⚡ Stok Hampir Habis</h4>
          <p>{names} — segera lakukan pemesanan ulang</p>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns([3,2])

    with c1:
        st.markdown('<div class="section-header">Tren Breakdown per Bulan</div>', unsafe_allow_html=True)
        monthly = (fbd.groupby("Bulan")
                   .agg(count=("ID","count"), downtime=("Total Downtime (Jam)","sum"))
                   .reindex([m for m in MONTH_ORDER if m in fbd["Bulan"].values])
                   .reset_index())
        fig = make_subplots(specs=[[{"secondary_y":True}]])
        fig.add_trace(go.Bar(x=monthly["Bulan"], y=monthly["count"],
            name="Jumlah Breakdown", marker_color=C["blue"],
            opacity=0.85, marker_line_width=0), secondary_y=False)
        fig.add_trace(go.Scatter(x=monthly["Bulan"], y=monthly["downtime"],
            name="Downtime (Jam)", mode="lines+markers",
            line=dict(color=C["amber"], width=2.5),
            marker=dict(size=7, color=C["amber"])), secondary_y=True)
        fig.update_layout(**CL, height=320,
            yaxis_title="Jumlah", yaxis2_title="Jam",
            legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Distribusi per Crane</div>', unsafe_allow_html=True)
        ct = fbd["Crane ID"].value_counts().reset_index()
        ct.columns = ["Crane ID","Count"]
        fig2 = go.Figure(go.Pie(
            labels=ct["Crane ID"], values=ct["Count"], hole=0.55,
            marker=dict(colors=C["cranes"], line=dict(color="#0f1117",width=2)),
            textinfo="label+percent", textfont_size=12))
        fig2.add_annotation(text=f"<b>{ct['Count'].sum()}</b><br>Total",
            showarrow=False, font_size=16, font_color="#e6edf3")
        fig2.update_layout(**CL, height=320, showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.markdown('<div class="section-header">Biaya per Crane (Rp Juta)</div>', unsafe_allow_html=True)
        bc = (fbd.groupby("Crane ID")["Biaya Material (Rp)"]
              .sum().div(1e6).reset_index()
              .sort_values("Biaya Material (Rp)"))
        fig3 = go.Figure(go.Bar(
            y=bc["Crane ID"], x=bc["Biaya Material (Rp)"], orientation="h",
            marker_color=C["red"], opacity=0.85, marker_line_width=0,
            text=bc["Biaya Material (Rp)"].round(1).astype(str)+"M",
            textposition="outside", textfont=dict(size=11,color="#8b949e")))
        fig3.update_layout(**CL, height=260, xaxis_title="Rp Juta")
        st.plotly_chart(fig3, use_container_width=True)

    with c4:
        st.markdown('<div class="section-header">Tingkat Keparahan</div>', unsafe_allow_html=True)
        sev = fbd["Tingkat Keparahan"].value_counts().reset_index()
        sev.columns = ["Keparahan","Count"]
        sc = {"Tinggi":C["red"], "Sedang":C["amber"], "Rendah":C["blue"]}
        fig4 = go.Figure(go.Bar(
            x=sev["Keparahan"], y=sev["Count"],
            marker_color=[sc.get(k,"#8b949e") for k in sev["Keparahan"]],
            marker_line_width=0,
            text=sev["Count"], textposition="outside",
            textfont=dict(size=12,color="#e6edf3")))
        fig4.update_layout(**CL, height=260, showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">Komponen Paling Sering Rusak</div>', unsafe_allow_html=True)
        tk = fbd["Komponen"].value_counts().head(10).reset_index()
        tk.columns = ["Komponen","Count"]
        fig = go.Figure(go.Bar(
            y=tk["Komponen"], x=tk["Count"], orientation="h",
            marker_color=C["blue"], opacity=0.85, marker_line_width=0,
            text=tk["Count"], textposition="outside",
            textfont=dict(size=11,color="#8b949e")))
        fig.update_layout(**CL, height=360, xaxis_title="Jumlah")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Kategori vs Downtime</div>', unsafe_allow_html=True)
        kd = (fbd.groupby("Kategori Kerusakan")
              .agg(count=("ID","count"), downtime=("Total Downtime (Jam)","sum"))
              .reset_index())
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=kd["Kategori Kerusakan"], y=kd["count"],
            name="Jumlah", marker_color=C["purple"], opacity=0.85))
        fig2.add_trace(go.Bar(x=kd["Kategori Kerusakan"], y=kd["downtime"],
            name="Downtime (Jam)", marker_color=C["amber"], opacity=0.85))
        fig2.update_layout(**CL, height=360, barmode="group",
            legend=dict(orientation="h", y=1.08))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">Heatmap Breakdown Crane × Bulan</div>', unsafe_allow_html=True)
    pivot = (fbd.groupby(["Crane ID","Bulan"])["ID"]
             .count().unstack(fill_value=0)
             .reindex(columns=[m for m in MONTH_ORDER if m in fbd["Bulan"].values]))
    fig3 = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
        colorscale=[[0,"#161b22"],[0.4,"#1f4a8c"],[1,"#58a6ff"]],
        text=pivot.values, texttemplate="%{text}",
        showscale=True, colorbar=dict(thickness=12, tickfont=dict(size=10))))
    fig3.update_layout(**CL, height=230)
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<div class="section-header">Log Breakdown Detail</div>', unsafe_allow_html=True)
    col_s, col_st, col_sv = st.columns([3,2,2])
    with col_s:
        search = st.text_input("🔍 Cari ID / Komponen / Teknisi", placeholder="Ketik untuk mencari...")
    with col_st:
        sf = st.selectbox("Status", ["Semua","Selesai","Pending"])
    with col_sv:
        svf = st.selectbox("Keparahan", ["Semua","Tinggi","Sedang","Rendah"])

    tbl = fbd.copy()
    if search:
        tbl = tbl[tbl["ID"].str.contains(search,case=False) |
                  tbl["Komponen"].str.contains(search,case=False) |
                  tbl["Teknisi"].str.contains(search,case=False)]
    if sf != "Semua":   tbl = tbl[tbl["Status"]==sf]
    if svf != "Semua":  tbl = tbl[tbl["Tingkat Keparahan"]==svf]

    disp = tbl[["ID","Tanggal","Crane ID","Kategori Kerusakan","Komponen",
                "Tingkat Keparahan","Total Downtime (Jam)","Teknisi",
                "Biaya Material (Rp)","Status"]].copy()
    disp["Biaya Material (Rp)"] = disp["Biaya Material (Rp)"].apply(lambda x: f"Rp {x:,.0f}")
    st.dataframe(disp, use_container_width=True, height=360, hide_index=True)
    st.caption(f"Menampilkan {len(disp)} dari {len(fbd)} record")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    av = oee["Availability (%)"].mean()
    pf = oee["Performance (%)"].mean()
    ql = oee["Quality (%)"].mean()
    oe = oee["OEE (%)"].mean()

    g1,g2,g3,g4 = st.columns(4)
    for col, lbl, val, color, tgt in [
        (g1,"Availability", av,  "#3fb950", 95),
        (g2,"Performance",  pf,  "#58a6ff", 90),
        (g3,"Quality",      ql,  "#a371f7", 98),
        (g4,"OEE",          oe,  "#d29922", 85),
    ]:
        with col:
            fg = go.Figure(go.Indicator(
                mode="gauge+number", value=round(val,1),
                number=dict(suffix="%", font=dict(size=26,color="#e6edf3",family="Space Grotesk")),
                gauge=dict(
                    axis=dict(range=[0,100], tickfont=dict(size=9,color="#8b949e")),
                    bar=dict(color=color, thickness=0.3),
                    bgcolor="#161b22", bordercolor="#30363d",
                    steps=[dict(range=[0,tgt],color="#1c2333"),
                           dict(range=[tgt,100],color="#1a2a1a")],
                    threshold=dict(line=dict(color=color,width=2),value=tgt)),
                title=dict(text=f"<b>{lbl}</b>", font=dict(size=12,color="#8b949e"))))
            fg.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                             height=175, margin=dict(l=20,r=20,t=30,b=0))
            col.plotly_chart(fg, use_container_width=True)

    month_lbl = oee["Bulan"].str.split().str[0].str[:3]
    c1, c2 = st.columns([3,2])
    with c1:
        st.markdown('<div class="section-header">Tren OEE Bulanan</div>', unsafe_allow_html=True)
        fig = go.Figure()
        for metric, color in [("Availability (%)",C["green"]),("Performance (%)",C["blue"]),
                               ("Quality (%)",C["purple"]),("OEE (%)",C["amber"])]:
            fig.add_trace(go.Scatter(x=month_lbl, y=oee[metric],
                name=metric.replace(" (%)",""), mode="lines+markers",
                line=dict(color=color,width=2), marker=dict(size=6,color=color)))
        fig.add_hline(y=85, line_dash="dot", line_color="#f85149",
                      annotation_text="Target OEE 85%", annotation_font_size=10)
        fig.update_layout(**CL, height=330, legend=dict(orientation="h",y=1.12))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Produksi & Downtime</div>', unsafe_allow_html=True)
        fig2 = make_subplots(specs=[[{"secondary_y":True}]])
        fig2.add_trace(go.Bar(x=month_lbl, y=oee["Total Produksi (Unit)"],
            name="Produksi (Unit)", marker_color=C["blue"], opacity=0.7), secondary_y=False)
        fig2.add_trace(go.Scatter(x=month_lbl, y=oee["Total Downtime (Jam)"],
            name="Downtime (Jam)", mode="lines+markers",
            line=dict(color=C["red"],width=2)), secondary_y=True)
        fig2.update_layout(**CL, height=330, legend=dict(orientation="h",y=1.12))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">Biaya Maintenance vs OEE</div>', unsafe_allow_html=True)
    fig3 = go.Figure(go.Scatter(
        x=oee["Biaya Maintenance (Rp)"].div(1e6), y=oee["OEE (%)"],
        mode="markers+text", text=month_lbl, textposition="top center",
        marker=dict(
            size=oee["Total Downtime (Jam)"].apply(lambda x: max(x/3,8)),
            color=oee["OEE (%)"],
            colorscale=[[0,"#f85149"],[0.5,"#d29922"],[1,"#3fb950"]],
            showscale=True, colorbar=dict(title="OEE%",thickness=12),
            line=dict(color="#0f1117",width=1)),
        hovertemplate="<b>%{text}</b><br>Biaya: Rp %{x:.1f}M<br>OEE: %{y:.1f}%<extra></extra>"))
    fig3.update_layout(**CL, height=340,
        xaxis_title="Biaya Maintenance (Rp Juta)", yaxis_title="OEE (%)")
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<div class="section-header">Data OEE Lengkap</div>', unsafe_allow_html=True)
    oee_d = oee.copy()
    oee_d["Biaya Maintenance (Rp)"] = oee_d["Biaya Maintenance (Rp)"].apply(lambda x: f"Rp {x:,.0f}")
    st.dataframe(oee_d, use_container_width=True, hide_index=True, height=280)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    c1, c2 = st.columns([3,2])
    with c1:
        st.markdown('<div class="section-header">Status Stok Spare Parts</div>', unsafe_allow_html=True)
        sp_d = sp[["Kode Part","Nama Part","Kategori","Brand","Stok (Unit)",
                   "Stok Minimum","Status Stok","Harga Satuan (Rp)",
                   "Supplier","Lead Time (Hari)"]].copy()
        sp_d["Harga Satuan (Rp)"] = sp_d["Harga Satuan (Rp)"].apply(lambda x: f"Rp {x:,.0f}")
        st.dataframe(sp_d, use_container_width=True, height=420, hide_index=True)

    with c2:
        st.markdown('<div class="section-header">Distribusi Status Stok</div>', unsafe_allow_html=True)
        sc2 = sp["Status Stok"].value_counts().reset_index()
        sc2.columns = ["Status","Count"]
        scol = {"Aman":C["green"],"Rendah":C["amber"],"Kritis":C["red"]}
        fig = go.Figure(go.Pie(
            labels=sc2["Status"], values=sc2["Count"], hole=0.6,
            marker=dict(colors=[scol.get(s,"#8b949e") for s in sc2["Status"]],
                        line=dict(color="#0f1117",width=2)),
            textinfo="label+value", textfont_size=13))
        fig.update_layout(**CL, height=250, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="section-header">Stok vs Minimum</div>', unsafe_allow_html=True)
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(y=sp["Kode Part"], x=sp["Stok (Unit)"],
            name="Stok Aktual", orientation="h",
            marker_color=C["blue"], opacity=0.8))
        fig2.add_trace(go.Bar(y=sp["Kode Part"], x=sp["Stok Minimum"],
            name="Stok Minimum", orientation="h",
            marker_color=C["red"], opacity=0.5))
        fig2.update_layout(**CL, height=490, barmode="overlay",
            legend=dict(orientation="h",y=1.04), xaxis_title="Unit")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">MTBF & MTTR per Crane</div>', unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    with m1:
        fig3 = go.Figure(go.Bar(
            x=mt["Crane ID"], y=mt["MTBF (Jam)"],
            marker_color=C["green"], opacity=0.85, marker_line_width=0,
            text=mt["MTBF (Jam)"].round(1), textposition="outside",
            textfont=dict(size=12,color="#e6edf3")))
        fig3.update_layout(**CL, height=300, showlegend=False,
            title=dict(text="Mean Time Between Failures (Jam)",
                       font=dict(size=13,color="#8b949e")),
            yaxis_title="Jam")
        st.plotly_chart(fig3, use_container_width=True)

    with m2:
        fig4 = go.Figure(go.Bar(
            x=mt["Crane ID"], y=mt["MTTR (Jam)"],
            marker_color=C["amber"], opacity=0.85, marker_line_width=0,
            text=mt["MTTR (Jam)"].round(1), textposition="outside",
            textfont=dict(size=12,color="#e6edf3")))
        fig4.update_layout(**CL, height=300, showlegend=False,
            title=dict(text="Mean Time To Repair (Jam)",
                       font=dict(size=13,color="#8b949e")),
            yaxis_title="Jam")
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown('<div class="section-header">Ringkasan Keandalan Crane</div>', unsafe_allow_html=True)
    mt_d = mt.copy()
    mt_d["Availability (%)"] = (mt_d["MTBF (Jam)"] /
        (mt_d["MTBF (Jam)"] + mt_d["MTTR (Jam)"]) * 100).round(1)
    st.dataframe(mt_d, use_container_width=True, hide_index=True, height=230)
