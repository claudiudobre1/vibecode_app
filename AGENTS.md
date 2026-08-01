# AGENTS.md — reguli pentru agentul AI

## Scop
Construim o aplicație Streamlit educațională pentru analiza randamentului US 10-Year Treasury.

## Reguli de lucru
1. Inspectează proiectul înainte de modificări.
2. Propune un plan înainte de implementare.
3. Cere aprobare înainte de comenzi care modifică sistemul sau fișierele.
4. Modifică doar fișierele menționate în task.
5. Nu rescrie întregul proiect fără motiv explicit.
6. Nu ascunde erorile.
7. Explică orice eroare în limbaj simplu.
8. Nu include chei API sau date sensibile.
9. Nu prezenta rezultatele financiare ca recomandări de investiții.
10. Păstrează unitățile clare: randamentul este în procente, variațiile sunt în basis points.

## Comenzi utile
```bash
python -m venv .venv
# Windows: .\.venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Criterii generale de acceptare
- aplicația pornește fără erori;
- datele se încarcă online sau din CSV;
- graficele sunt lizibile;
- simularea afișează P5, P50 și P95;
- raportul include limitări și disclaimer educațional.
