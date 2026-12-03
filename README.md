# Home Assistant agent tools

Gespreksagent-tools voor Home Assistant, buiten de configuratie om beheerd.

Deze repo bevat de **functies** (custom functions) die wij aan gespreksagenten geven, als
YAML-bestand met een versienummer. Toepassen gaat met één commando; niets wordt met de hand
in de Home Assistant-interface aangepast.

## Waarom

Home Assistant geeft een gespreksagent met de taal-API "Home Assistant" drie gereedschappen:
een template renderen, diensten zoeken en een dienst aanroepen. Sommige integraties leveren die
niet (of niet volledig). Dan is een eigen functielijst nodig. Die lijst hoort in versiebeheer,
niet in een configuratieveld dat niemand terug kan vinden.

## Inhoud

| bestand | wat |
|---|---|
| `functions/beheer.yaml` | de functieset voor een beheeragent: overzicht, zoeken, details, diensten, uitvoeren, historie |
| `scripts/apply_functions.py` | past een functiebestand toe op een subentry van `extended_openai_conversation` |
| `CHANGELOG.md` | wat er per versie veranderde |

## Gebruiken

```bash
export HA_URL="http://homeassistant.local:8123"
export HA_TOKEN="..."          # langlevend token, alleen in je omgeving
python3 scripts/apply_functions.py --agent Beheer --file functions/beheer.yaml
```

Het script zoekt de subentry met die naam, opent de bewerkstroom, vervangt alleen het veld
`functions` en laat alle andere instellingen staan. Het print nooit een token.

## Valkuilen (bewust gedocumenteerd)

1. Het `functions`-veld wordt door de integratie als **Jinja-template** gevalideerd. YAML zet
   enkele quotes om naar dubbele, en dan faalt de validatie. Schrijf `value_template` daarom als
   blokscalar (`|-`).
2. `max` is in Home Assistant een filter, geen variabele. Gebruik een eigen parameternaam.
3. `response_variable` werkt alleen bij diensten die response-data ondersteunen (zoals
   `recorder.get_history`), niet bij gewone diensten.

## Licentie

MIT.
