# US 10Y Yield Lab

Aplicație educațională Streamlit construită în workshopul Skillab „Vibe Coding pentru Finanțe Cantitative”.

## Ce construim
O aplicație care analizează randamentul titlurilor de stat americane la zece ani, calculează indicatori simpli, generează scenarii Monte Carlo și produce un raport educațional.

## Pașii de pornire

1. Deschide folderul în VS Code.
2. Deschide Claude Code sau Codex în VS Code.
3. Cere agentului să citească `README.md` și `AGENTS.md`.
4. Cere agentului să configureze Python și dependențele.
5. Rulează aplicația cu:

```bash
python -m streamlit run app.py
```

## Fișiere importante

- `app.py` — interfața Streamlit.
- `src/data_loader.py` — încărcarea datelor.
- `src/indicators.py` — indicatorii.
- `src/simulation.py` — simularea Monte Carlo.
- `src/reporting.py` — raportul Markdown.
- `data/us10y_fallback.csv` — date locale de rezervă.

## Disclaimer
Materialul este educațional. Rezultatele nu reprezintă predicții sigure și nu sunt recomandări de investiții.
