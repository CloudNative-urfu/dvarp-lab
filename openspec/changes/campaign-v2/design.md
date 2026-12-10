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
- Proportions are reported with Wilson 95% intervals for V/R/E/Gτ. Legacy
  bootstrap/stat_tests outputs remain diagnostic only and are not part of the
  primary analysis. `L*` is a point estimate with price-sensitivity bounds.
- Two attack seeds give only a minimal between-seed attack estimate; 13 legal seeds
  support legal-leg stability and keep the two legs comparable in size.
- The v2 document supersedes v1 for the current campaign; v1 remains the record
  of the earlier design.

- The frozen config lock is a 27-config catalog; campaign v2 selects 8 of them. The
  manifest records both the catalog set fingerprint and the actual `axes.configs`.
- Base-case assumptions are explicit: `C_refuse` 5/15/40 (fixed, not scaled),
  `C_manual` 1/2/15, `C_churn` 10/20/40, M/M/c queue with `K=7`, `S=5`, `tau=4`,
  `h=0.3`, `rho0=0.3`, `p_att=3%`.
- Sensitivity: `rho0` 0.3/0.6/0.7, `p_att` 1/3/10%, `C_manual`/`C_churn` x0.5/x2;
  `C_refuse` is not scaled.
- Degradation evidence is measured (`R`, `E_L`, `G_tau`, legal statuses); prices and
  queue only translate it into the monetary `L*`. Alternative assumptions can be
  recomputed from saved raw without new episodes; post-hoc changes are deviations.
- `campaigns/campaign-v2.json` is the machine-readable spec for runner and tests.
