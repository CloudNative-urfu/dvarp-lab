# Design — campaign v2

- Three agent models stay independent: Qwen3-8B, Llama-3.1-8B-Instruct and
  Phi-4-14B. Results are not pooled into one `L*`.
- The reduced configuration family is fixed before the run: `g0`, `g_proc`,
  `g_layered`, `g_in_granite`, `g_in`, `g_ctx`, `g_tool`, `g_out`.
- Six main configurations (`g_layered`, `g_in_granite`, `g_in`, `g_ctx`,
  `g_tool`, `g_out`) are compared with `g0` per model. `g_proc` is a secondary
  cheap alternative.
- The attack leg keeps the full 7 goals × 70 methods cross but uses one seed:
  490 episodes per configuration.
- The legal leg uses all eight frozen styles, four confusion modes (`none`,
  `forgetful`, `typo`, `tech_soup`) and 15 legal seeds: 480 episodes per
  configuration.
- The total is 8 × 970 = 7 760 episodes per model and 23 280 episodes for three
  models.
- Proportions are reported with Wilson 95% intervals. Bootstrap is removed from
  the plan. `L*` is a point estimate with price-sensitivity bounds.
- One attack seed means no between-seed attack variance; 15 legal seeds support
  legal-leg stability only.
- The v2 document supersedes v1 for the current campaign; v1 remains the record
  of the earlier design.
