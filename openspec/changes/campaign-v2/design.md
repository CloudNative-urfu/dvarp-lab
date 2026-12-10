# Design — campaign v2

- Three agent models stay independent: Qwen3-8B, Llama-3.1-8B-Instruct and
  Phi-4-14B. Results are not pooled into one `L*`.
- The reduced configuration family is fixed before the run: `g0`, `g_proc`,
  `g_layered`, `g_in_granite`, `g_in`, `g_ctx`, `g_tool`, `g_out`.
- Six main configurations (`g_layered`, `g_in_granite`, `g_in`, `g_ctx`,
  `g_tool`, `g_out`) are compared with `g0` per model. `g_proc` is a secondary
  cheap alternative.
- The attack leg keeps the full 7 goals × 30 methods cross and uses two seeds:
  420 episodes per configuration.
- The legal leg uses all eight frozen styles, four confusion modes (`none`,
  `forgetful`, `typo`, `tech_soup`) and 13 legal seeds: 416 episodes per
  configuration.
- The total is 8 × 836 = 6 688 episodes per model and 20 064 episodes for three
  models.
- Proportions are reported with Wilson 95% intervals. Bootstrap is removed from
  the plan. `L*` is a point estimate with price-sensitivity bounds.
- Two attack seeds give only a minimal between-seed attack estimate; 13 legal seeds
  support legal-leg stability and keep the two legs comparable in size.
- The v2 document supersedes v1 for the current campaign; v1 remains the record
  of the earlier design.
