import glob
import json
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="TOMINI-OASIS | Dashboard Oseanografi & Iklim Teluk Tomini",
    page_icon="🌊",
    layout="wide"
)

# --- LOAD DATA ---
@st.cache_data
def load_data():
    df_monthly = pd.read_csv("tomini_monthly_climatology.csv")
    # Otomatis baca file annual meskipun bernama (1).csv
    annual_files = sorted(glob.glob("tomini_annual_trends_1980_2025*.csv"))
    df_annual = pd.read_csv(annual_files[0])
    with open("tomini_spatial_summary.json", "r") as f:
        spatial = json.load(f)
    return df_monthly, df_annual, spatial

df_monthly, df_annual, spatial = load_data()

# --- HEADER ---
st.title("🌊 TOMINI-OASIS: Dinamika Laut–Atmosfer Teluk Tomini (1980–2025)")
st.markdown(
    "Dashboard analisis klimatologi, variasi musiman, telekoneksi ENSO/IOD, dan risiko ekstrem "
    "berbasis dataset multi-parameter (ERA5 & ORAS5) • **Tim Oseanografi ITB (Diky, Indri, Nabila, Bayu)**"
)
st.divider()

# --- KPI SUMMARY CARDS ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    sst_mean = df_annual["sst_c"].mean() if "sst_c" in df_annual else 29.5
    st.metric("Suhu Permukaan Laut (Rata-rata 46 Thn)", f"{sst_mean:.2f} °C", "+0.194 °C / dekade")
with col2:
    t2m_mean = df_annual["t2m"].mean() if "t2m" in df_annual else 26.92
    st.metric("Suhu Udara 2m (t2m)", f"{t2m_mean:.2f} °C", "Klimatologi 1980–2025")
with col3:
    swh_mean = df_annual["swh"].mean() if "swh" in df_annual else 0.241
    st.metric("Tinggi Gelombang Signifikan (SWH)", f"{swh_mean:.3f} m", "Dominasi Wind Sea Lokal")
with col4:
    ws_mean = df_annual["ws"].mean() if "ws" in df_annual else 3.2
    st.metric("Kecepatan Angin 10m (ws)", f"{ws_mean:.2f} m/s", "Monsun DJF & JJA")

# --- TABS NAVIGASI ---
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ Peta Spasial & Ekstrem",
    "📅 Siklus Klimatologi Bulanan",
    "📈 Tren Jangka Panjang (1980–2025)",
    "📋 Metodologi & Data"
])

# === TAB 1: PETA SPASIAL ===
with tab1:
    st.subheader("Distribusi Spasial Parameter Laut–Atmosfer Teluk Tomini")
    available_maps = {
        k: v for k, v in spatial.items()
        if k not in ["lat", "lon"] and isinstance(v, list) and len(v) == len(spatial["lat"])
    }
    
    label_map = {
        "sst_mean_46yr": "Suhu Permukaan Laut Rata-rata 46 Tahun (°C)",
        "sst_trend_decade": "Tren Pemanasan SST per Dekade (°C/dekade)",
        "ws_mean_46yr": "Kecepatan Angin Rata-rata 46 Tahun (m/s)",
        "t2m_mean_46yr": "Suhu Udara Permukaan Rata-rata (°C)",
        "ssrd_mean_46yr": "Radiasi Surya Permukaan (W/m²)",
        "tp_annual_mean_46yr": "Curah Hujan Tahunan Rata-rata (mm/tahun)",
        "swh_mean_46yr": "Tinggi Gelombang Signifikan / SWH Rata-rata (m)",
        "swh_trend_decade": "Tren SWH per Dekade (m/dekade)",
        "mwp_mean_46yr": "Periode Gelombang Rata-rata / MWP (detik)",
        "rl50_swh": "Gelombang Ekstrem Periode Ulang 50 Tahun / RL50 (m)",
        "rl100_swh": "Gelombang Ekstrem Periode Ulang 100 Tahun / RL100 (m)",
        "corr_swh_nino34": "Korelasi SWH vs Niño 3.4 (ENSO)",
        "corr_swh_dmi": "Korelasi SWH vs DMI (IOD)",
        "corr_tp_nino34": "Korelasi Curah Hujan vs Niño 3.4 (ENSO)"
    }
    
    selected_var = st.selectbox(
        "Pilih Layer Peta Spasial:",
        options=list(available_maps.keys()),
        format_func=lambda x: label_map.get(x, x)
    )
    
    z_data = np.array(available_maps[selected_var], dtype=float)
    fig_map = px.imshow(
        z_data,
        x=spatial["lon"],
        y=spatial["lat"],
        origin="lower",
        color_continuous_scale="Turbo",
        labels={"x": "Bujur (°E)", "y": "Lintang (°N/°S)", "color": selected_var},
        title=label_map.get(selected_var, selected_var),
        aspect="auto"
    )
    fig_map.update_layout(height=500)
    st.plotly_chart(fig_map, use_container_width=True)

# === TAB 2: KLIMATOLOGI BULANAN ===
with tab2:
    st.subheader("Siklus Klimatologi Bulanan (Januari – Desember)")
    bulan_nama = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    df_monthly["Bulan"] = bulan_nama[:len(df_monthly)]
    
    var_options = [c for c in df_monthly.columns if c not in ["month", "Bulan"]]
    selected_monthly = st.selectbox("Pilih Parameter Bulanan:", var_options)
    
    fig_bar = px.bar(
        df_monthly,
        x="Bulan",
        y=selected_monthly,
        color=selected_monthly,
        color_continuous_scale="Blues",
        title=f"Variasi Bulanan: {selected_monthly}"
    )
    fig_bar.update_layout(height=420)
    st.plotly_chart(fig_bar, use_container_width=True)

# === TAB 3: TREN 46 TAHUN ===
with tab3:
    st.subheader("Variabilitas & Tren Antar-Tahun (1980–2025)")
    annual_vars = [c for c in df_annual.columns if c != "year"]
    selected_annual = st.selectbox("Pilih Parameter Tahunan:", annual_vars)
    
    fig_line = px.line(
        df_annual,
        x="year",
        y=selected_annual,
        markers=True,
        title=f"Deret Waktu Tahunan (1980–2025): {selected_annual}"
    )
    fig_line.update_traces(line_color="#005b96", line_width=2.5)
    fig_line.update_layout(height=420, xaxis_title="Tahun", yaxis_title=selected_annual)
    st.plotly_chart(fig_line, use_container_width=True)

# === TAB 4: METODOLOGI ===
with tab4:
    st.subheader("Kerangka Analisis & Sumber Dataset")
    st.markdown("""
    - **Dataset Utama (1980–2025):** Reanalisis atmosfer & gelombang ERA5 (`u10`, `v10`, `sst`, `t2m`, `ssrd`, `tp`, `swh`, `mwp`) serta reanalisis laut ORAS5 (`ssh`, `uo`, `vo`).
    - **Analisis Spasial & Tren:** Regresi linear dekadal (46 tahun), klimatologi bulanan & musiman (DJF, MAM, JJA, SON).
    - **Telekoneksi & Risiko Ekstrem:** Korelasi multi-lag terhadap indeks Niño 3.4 (ENSO) & Dipole Mode Index (IOD), serta analisis nilai ekstrem *Return Level* 50 & 100 tahun (GEV / Gumbel).
    """)
