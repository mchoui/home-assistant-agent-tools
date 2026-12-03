# Changelog

## 1.1.0 — 2026-12-03

- Full English rewrite of the repository: documentation, code, comments and the function set.
- `functions/beheer.yaml` replaced by `functions/admin.yaml` with English function names:
  `ha_overview`, `ha_entities`, `ha_entity_info`, `ha_services`, `ha_call_service`, `ha_history`.
- Templates now return English output text.
- Fixed the WebSocket reader: the first frame could be lost during the handshake, which made
  every second run fail.

## 1.0.0 — 2026-12-03

First release. Function set for the admin agent: overview, entity search, entity details,
service catalogue, generic service call and history. Tested on Home Assistant 2026.12.
