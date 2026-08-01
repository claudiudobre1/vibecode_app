from pathlib import Path
import matplotlib.pyplot as plt
import streamlit as st

from src.data_loader import load_yield_data, validate_yield_data
from src.indicators import add_indicators
from src.simulation import simulate_bootstrap
from src.reporting import build_report, DISCLAIMER

st.set_page_config(page_title="US 10Y Yield Lab", layout="wide")
st.title("US 10Y Yield Lab")
st.caption("Aplicație educațională de analiză, simulare și raportare pentru randamentul titlurilor de stat americane la zece ani.")
st.warning(DISCLAIMER)

with st.sidebar:
    st.header("Setări")
    n_scenarios = st.slider("Număr scenarii", 100, 2000, 500, 100)
    horizon_days = st.slider("Orizont simulare, zile", 10, 90, 30, 5)
    seed = st.number_input("Seed", 0, 100000, 42, 1)

raw_df, metadata = load_yield_data(Path("data/us10y_fallback.csv"))
messages = validate_yield_data(raw_df)
if raw_df.empty or not {"Date", "Yield"}.issubset(raw_df.columns):
    st.error("Datele nu pot fi analizate. Verifică sursa și formatul fișierului.")
    for message in messages:
        st.error(message)
    st.stop()

df = add_indicators(raw_df)
latest = df.dropna(subset=["Yield"]).iloc[-1]

st.subheader("1. Date istorice")
col1, col2, col3 = st.columns(3)
col1.metric("Ultima valoare", f"{latest['Yield']:.2f}%")
col2.metric("Ultima dată", str(latest["Date"].date()))
col3.metric("Sursă", metadata.get("source", "necunoscută"))
for message in messages:
    st.warning(message)
if metadata.get("fallback_used") == "yes":
    st.info("Descărcarea FRED nu a fost disponibilă; aplicația folosește datele locale de rezervă.")
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(df["Date"], df["Yield"], label="US 10Y yield")
ax.plot(df["Date"], df["MA20"], label="MA20", alpha=0.85)
ax.plot(df["Date"], df["MA60"], label="MA60", alpha=0.85)
ax.set_title("Randamentul US 10-Year Treasury")
ax.set_ylabel("Randament (%)")
ax.set_xlabel("Data")
ax.legend()
ax.grid(True, alpha=0.25)
st.pyplot(fig)
plt.close(fig)

st.subheader("2. Indicatori")
indicator_col1, indicator_col2, indicator_col3, indicator_col4, indicator_col5 = st.columns(5)
indicator_col1.metric("MA20", f"{latest['MA20']:.2f}%")
indicator_col2.metric("MA60", f"{latest['MA60']:.2f}%")
indicator_col3.metric("RSI14", f"{latest['RSI14']:.1f}")
indicator_col4.metric("Volatilitate 20 zile", f"{latest['VolatilityBps20']:.2f} bps")
indicator_col5.metric("Variație zilnică", f"{latest['ChangeBps']:.2f} bps")

indicator_fig, (rsi_ax, volatility_ax) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
rsi_ax.plot(df["Date"], df["RSI14"], color="tab:purple", label="RSI14")
rsi_ax.axhline(70, color="tab:red", linestyle="--", alpha=0.6)
rsi_ax.axhline(30, color="tab:green", linestyle="--", alpha=0.6)
rsi_ax.set_ylabel("RSI (0–100)")
rsi_ax.grid(True, alpha=0.25)
volatility_ax.plot(df["Date"], df["VolatilityBps20"], color="tab:orange")
volatility_ax.set_ylabel("Volatilitate (bps)")
volatility_ax.set_xlabel("Data")
volatility_ax.grid(True, alpha=0.25)
st.pyplot(indicator_fig)
plt.close(indicator_fig)

with st.expander("Cum se interpretează indicatorii?"):
    st.markdown(
        """
- **Randament (%)** este valoarea observată a randamentului US 10Y, exprimată în procente.
- **Variație zilnică (bps)** este diferența față de observația precedentă înmulțită cu 100. Astfel, o mișcare de la 4,00% la 4,05% înseamnă +5 bps.
- **MA20 și MA60** sunt mediile aritmetice ale randamentului din ultimele 20, respectiv 60 de observații. Se adună ultimele N randamente și suma se împarte la N.
- **RSI14** este calculat pe 14 observații cu formula `RSI = 100 − 100 / (1 + RS)`, unde RS este media variațiilor pozitive împărțită la media absolută a variațiilor negative. Scala este 0–100; pragurile 30 și 70 sunt repere descriptive, nu semnale de investiții.
- **Volatilitatea pe 20 de zile** este abaterea standard a ultimelor 20 de variații zilnice și este exprimată în basis points. O valoare mai mare indică variații istorice mai dispersate, nu o direcție viitoare.
"""
    )
st.dataframe(
    df[["Date", "Yield", "ChangeBps", "MA20", "MA60", "RSI14", "VolatilityBps20"]].tail(10),
    column_config={
        "Date": st.column_config.DateColumn("Data"),
        "Yield": st.column_config.NumberColumn("Randament (%)", format="%.2f"),
        "ChangeBps": st.column_config.NumberColumn("Variație (bps)", format="%.2f"),
        "MA20": st.column_config.NumberColumn("MA20 (%)", format="%.2f"),
        "MA60": st.column_config.NumberColumn("MA60 (%)", format="%.2f"),
        "RSI14": st.column_config.NumberColumn("RSI14 (0–100)", format="%.1f"),
        "VolatilityBps20": st.column_config.NumberColumn("Volatilitate 20 zile (bps)", format="%.2f"),
    },
    use_container_width=True,
)

st.subheader("3. Simulare Monte Carlo")
st.info("Scenariile bootstrap reutilizează variațiile istorice și nu reprezintă predicții ale randamentelor viitoare.")
paths, percentiles = simulate_bootstrap(
    float(latest["Yield"]),
    df["ChangeBps"],
    int(n_scenarios),
    int(horizon_days),
    int(seed),
)
final_percentiles = percentiles.iloc[-1]
p5_col, p50_col, p95_col = st.columns(3)
p5_col.metric(f"P5 la ziua {horizon_days}", f"{final_percentiles['P5']:.2f}%")
p50_col.metric(f"P50 la ziua {horizon_days}", f"{final_percentiles['P50']:.2f}%")
p95_col.metric(f"P95 la ziua {horizon_days}", f"{final_percentiles['P95']:.2f}%")

simulation_fig, simulation_ax = plt.subplots(figsize=(10, 5))
for column in paths.columns[1:31]:
    simulation_ax.plot(paths["Day"], paths[column], color="tab:blue", alpha=0.12, linewidth=0.8)
simulation_ax.fill_between(
    percentiles["Day"], percentiles["P5"], percentiles["P95"],
    color="tab:blue", alpha=0.2, label="Interval P5–P95",
)
simulation_ax.plot(percentiles["Day"], percentiles["P50"], color="black", linewidth=2, label="Mediană P50")
simulation_ax.set_title("Scenarii bootstrap pentru randamentul US 10Y")
simulation_ax.set_xlabel("Zi de simulare")
simulation_ax.set_ylabel("Randament (%)")
simulation_ax.legend()
simulation_ax.grid(True, alpha=0.25)
st.pyplot(simulation_fig)
plt.close(simulation_fig)
st.dataframe(percentiles, use_container_width=True)

st.subheader("4. Raport")
report = build_report(
    df=df,
    percentiles=percentiles,
    n_scenarios=int(n_scenarios),
    horizon_days=int(horizon_days),
    seed=int(seed),
    metadata=metadata,
)
st.markdown(report)
st.download_button("Descarcă raportul Markdown", data=report, file_name="us10y_yield_report.md", mime="text/markdown")
