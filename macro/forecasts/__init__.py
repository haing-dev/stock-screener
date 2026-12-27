"""MONITOR_PROTOCOL.md part 4 (monitor-3.0.0): scored forecasts, scenario box, situation ledger, monthly read.

Modules: events (frozen list, hashes), cal (NYSE calendar and the cycle clock), data (stores, value rules), resolve
(event comparisons, frozen choices, past-origin outcomes), baselines (usual and trend rates), sheet (data sheet),
prompts (packs), ai (Claude CLI runs, validity), ledger (append-only files), score (Brier, the deciding tests,
labels), scenario (scenario box), situations_ledger (2.16 as 4.10), read (monthly read), fetch (forecast-data),
cycle (orchestration, the workflow steps). Nothing in parts 1-3 or gm/ imports this package."""
CODE_VERSION = "forecasts-1.1.1"   # 1.1.1: recheck R5-R8 (board in the read pack, banned forms in the prompt, limit line)
PROTOCOL_VERSION = "monitor-3.0.0"
