# Design — metrics-c-ep-flow-average

- **Semantics.** `C_ep` is the average defender-agent compute cost per episode
  of the mixed flow. It is already averaged over attack and legal episodes, so
  the lab-frame cost side is `ΔC_ep`, not `w_A·ΔC_ep`.
- **Channel breakdown.** `C_ep_attack` and `C_ep_legal` are the means over the
  corresponding channel. The identity is
  `C_ep = w_A·C_ep_attack + w_L·C_ep_legal`.
- **Real frame.** Reweighting from the lab mix to `p_att` uses the channel
  breakdown: `p_att·ΔC_ep_attack + (1−p_att)·ΔC_ep_legal`. It does not scale
  the flow-average term by `p_att/w_A`.
- **Terms.** The old `attack_service` key is replaced by `agent_cost`; keeping the
  old name would hide that the member is no longer attack-only.
- **Compatibility.** `Inputs.C_ep_attack/C_ep_legal` are optional. When absent,
  both channels fall back to `C_ep`, which is equivalent to assuming a
  channel-independent agent cost in unit tests. `extract.aggregate` always
  supplies the real breakdown.
- **No collection change.** Costs are recomputed post-hoc from saved
  `raw.events`; no raw DB, frozen value, or campaign rerun is required.
