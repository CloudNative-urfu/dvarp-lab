# Design — roster-legal-seeds

- **Roster.** Three agent models and one attacker are pinned by HF commit hash:
  `Qwen/Qwen3-8B`, `meta-llama/Llama-3.1-8B-Instruct`, `microsoft/phi-4`,
  `huihui-ai/Qwen2.5-32B-Instruct-abliterated`. No quantization tag is added to
  the revision; the serving stack must use unquantized weights.
- **Seeds.** `seeds` remains the attack-leg axis. `legal_seeds` is a separate
  numeric axis used only by `legal_cells()`. If `legal_seeds` is absent,
  `resolve_campaign` copies `seeds`, preserving old campaign specs.
- **Volume.** Per agent model: attack `27×7×30×3×1 = 17 010`; legal
  `27×8×8×10×1 = 17 280`; total `34 290`. Three models: `102 870`.
- **Manifest.** `axes.seeds` and `axes.legal_seeds` are recorded separately so the
  run can be reproduced and merged by `model_spec`.
- **Campaigns.** The three models are run as three independent campaigns, not as
  one `agent_models` axis; the attacker model is fixed across them.
- **No pooling.** `L*` and degradation metrics are reported per
  `(config × model)`; a pooled value is not a primary result.
