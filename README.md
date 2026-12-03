# Home Assistant agent tools

Conversation-agent tools for Home Assistant, managed outside the Home Assistant configuration.

This repository holds the **custom functions** given to Home Assistant conversation agents,
as a versioned YAML file. Applying them takes one command; nothing is edited by hand in the
Home Assistant UI.

## Why

With the "Home Assistant" LLM API, Home Assistant gives a conversation agent three tools:
render a template, search services, and call a service. Some integrations do not provide them
(or not completely). In that case a custom function list is needed. That list belongs in version
control, not in a configuration field that nobody can find afterwards.

## Contents

| file | what |
|---|---|
| `functions/admin.yaml` | function set for an admin agent: overview, search, details, services, call, history |
| `scripts/apply_functions.py` | applies a function file to a subentry of `extended_openai_conversation` |
| `CHANGELOG.md` | what changed per version |

## Usage

```bash
export HA_URL="http://homeassistant.local:8123"
export HA_TOKEN="..."          # long-lived token, only in your environment
python3 scripts/apply_functions.py --agent Beheer --file functions/admin.yaml
```

The script looks up the subentry by its title, opens the edit flow, replaces only the
`functions` field and leaves all other settings untouched. It never prints a token.

## Pitfalls (documented on purpose)

1. The `functions` field is validated by the integration as a **Jinja template**. YAML turns
   single quotes into doubled ones, which breaks that validation. Therefore write
   `value_template` as a block scalar (`|-`).
2. In Home Assistant, `max` is a filter, not a variable. Use your own parameter name.
3. `response_variable` only works for services that support response data (such as
   `recorder.get_history`), not for regular services.

## Language policy

All content in this repository is written in **English** — code, comments, documentation and
commit messages. This is a standing rule, not a preference.

## Licence

MIT.
