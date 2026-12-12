# Design

- `plan_units(..., split_legs=True)` assigns legal units to stands `0..15` and
  attack units to stands `16..31`; each group is balanced independently by episodes.
- `load_plan` stores `split_legs` and `stand_legs`; `--plan-only` creates the plan
  before two runners start.
- `--runner legal|attack` selects the stand range and runs only those units.
- One root, one Postgres DB, schemas `stand_00..31`, one `--merge-only` after both
  runners finish.
- Both runners share the same assistant vLLM server. Legal and attack vLLM servers
  are both active during the run.
- One A100 80GB hosts four vLLM processes. Each process needs its own
  `gpu-memory-utilization`; `max-num-seqs` alone does not allocate memory.
- Granite 3.1 8B uses `--enable-auto-tool-choice --tool-call-parser granite` and
  the HF chat template.
- Episode cap: 7 turns, 32 000 tokens, 12 requests, `max_model_len=16384`.
