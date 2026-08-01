DISCLAIMER = "Acest material este educațional. Nu reprezintă recomandare de investiții."


def _format_value(value, decimals: int = 2) -> str:
    try:
        if value != value:  # NaN
            return "N/A"
        return f"{float(value):.{decimals}f}"
    except (TypeError, ValueError):
        return "N/A"


def build_report(
    df=None,
    percentiles=None,
    n_scenarios: int = 500,
    horizon_days: int = 30,
    seed: int = 42,
    metadata=None,
) -> str:
    """Build a neutral educational Markdown report from the app results."""
    if df is None or getattr(df, "empty", True):
        return f"# Raport educațional\n\nNu există date disponibile pentru raport.\n\n## Disclaimer\n\n{DISCLAIMER}"

    valid_yields = df.dropna(subset=["Yield"])
    if valid_yields.empty:
        return f"# Raport educațional\n\nNu există randamente valide pentru raport.\n\n## Disclaimer\n\n{DISCLAIMER}"

    latest = valid_yields.iloc[-1]
    final_percentiles = percentiles.iloc[-1] if percentiles is not None and not percentiles.empty else {}
    source = (metadata or {}).get("source", "necunoscută")
    p5 = _format_value(final_percentiles.get("P5"))
    p50 = _format_value(final_percentiles.get("P50"))
    p95 = _format_value(final_percentiles.get("P95"))

    return f"""# Raport educațional — US 10Y Yield Lab

## Date analizate

- Perioada: {df['Date'].min().date()} – {df['Date'].max().date()}
- Sursa: {source}
- Ultima valoare observată: {_format_value(latest['Yield'])}% la {latest['Date'].date()}

## Indicatori la ultima observație

- Variație zilnică: {_format_value(latest.get('ChangeBps'))} bps
- Media mobilă 20 zile: {_format_value(latest.get('MA20'))}%
- Media mobilă 60 zile: {_format_value(latest.get('MA60'))}%
- RSI 14 zile (0–100): {_format_value(latest.get('RSI14'))}
- Volatilitate rolling 20 zile: {_format_value(latest.get('VolatilityBps20'))} bps

## Cum sunt calculați indicatorii

- **Randament (%)**: valoarea observată a randamentului US 10Y.
- **Variație zilnică (bps)**: diferența dintre randamentul curent și cel precedent, înmulțită cu 100.
- **MA20 și MA60 (%)**: media aritmetică a ultimelor 20, respectiv 60 de valori ale randamentului.
- **RSI14 (0–100)**: `100 − 100 / (1 + RS)`, unde RS este media variațiilor pozitive împărțită la media absolută a variațiilor negative din ultimele 14 observații. Pragurile 30 și 70 sunt doar repere descriptive.
- **Volatilitate rolling 20 zile (bps)**: abaterea standard a ultimelor 20 de variații zilnice în basis points.

## Scenarii bootstrap

- Număr de scenarii: {int(n_scenarios)}
- Orizont: {int(horizon_days)} zile
- Seed: {int(seed)}
- La finalul orizontului: P5 = {p5}%, P50 = {p50}%, P95 = {p95}%

## Interpretare neutră

Intervalul P5–P95 descrie distribuția scenariilor obținute prin reutilizarea variațiilor zilnice istorice. Mediana P50 este centrul acestor scenarii simulate. Aceste valori ilustrează incertitudinea din eșantionul istoric și nu reprezintă o prognoză a randamentului viitor.

## Limitări

1. Simularea presupune că variațiile istorice sunt relevante pentru perioada analizată.
2. Bootstrap-ul nu modelează explicit schimbările de regim economic sau monetar.
3. Variațiile sunt extrase independent și nu păstrează succesiunile temporale din istoric.
4. Rezultatele depind de perioada și de calitatea datelor disponibile.
5. Percentilele se modifică atunci când se schimbă seed-ul, orizontul sau numărul de scenarii.
6. Modelul nu include factori macroeconomici, lichiditate sau evenimente extraordinare.

## Disclaimer

{DISCLAIMER} Scenariile nu sunt predicții sigure, iar rezultatele nu trebuie interpretate ca recomandări de investiții.
"""
