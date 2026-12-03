# Changelog

## 1.0.0 — 2026-12-03

Eerste versie. Functieset voor de beheeragent:

- `ha_overzicht` — gebieden, verdiepingen, labels, entiteiten zonder gebied of label
- `ha_entiteiten` — zoeken op gebied, label of trefwoord
- `ha_entiteit_info` — status, naam, gebied, apparaat, labels, laatste wijziging, attributen
- `ha_diensten` — zoeken in een vaste catalogus van 165 diensten
- `ha_uitvoeren` — elke dienst, ook zonder doelentiteit (gebieden, labels, hernoemen)
- `ha_historie` — `recorder.get_history` over N uur

Getest op Home Assistant 2026.12 met `extended_openai_conversation` 2.0.3 en DeepSeek.
