# Tasks

## 1. Tasks

- [x] tests Семантика flow-average `C_ep`, channel breakdown и real-frame
  (`test_metrics_costs`, `test_metrics_y2`, `test_metrics_queue`)
- [x] extract `C_ep_attack`/`C_ep_legal` в `Aggregate`; `C_ep` как
  `w_A·C_ep_attack + w_L·C_ep_legal`
- [x] formulas `agent_cost = ΔC_ep`; real-frame через
  `p_att·ΔC_ep_attack + (1−p_att)·ΔC_ep_legal`; `attack_service` → `agent_cost`
- [x] app Строки `C_ep_attack`, `C_ep_legal` в metric_results
- [x] ui Подписи `C_ep*`, `agent_cost`, `dC_ep*` вместо старого `attack_service` (#146)
- [x] docs README metrics, API, канон, canon-request 006, audit
- [x] full `uv run pytest -q`: 614 passed, 1 skipped, 22 subtests
- [x] `uv run openspec validate --all`: 65 passed
- [x] recompute attempted: existing run DBs fail the DES-31 chain gate (`chain.jsonl` absent/mismatched), so no metric_results were overwritten; fix is formula-only, no raw collection change
