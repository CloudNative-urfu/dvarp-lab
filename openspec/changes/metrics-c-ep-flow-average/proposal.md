# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/143

ECO-27 was left as a docs-only lab-gap after #143. That is wrong: `C_ep` is
already a flow-average cost in lab, but `ΔNet` multiplied it by `w_A` again.
The same double discount was carried into the real frame via `p_att/w_A`.

# What Changes

- `C_ep` is fixed as the average agent cost per episode of the mixed flow:
  `C_ep = w_A·C_ep_attack + w_L·C_ep_legal`.
- The lab-frame `ΔNet` member is unweighted: `agent_cost = ΔC_ep`.
- The real frame uses the channel breakdown:
  `agent_cost = p_att·ΔC_ep_attack + (1−p_att)·ΔC_ep_legal`.
- `C_ep_attack` and `C_ep_legal` are published as diagnostic metrics.
- `attack_service` is renamed to `agent_cost` in the break-even terms.
- Canon `dvarp` gets the corrected formula and definition; no frozen values
  change and no campaign rerun is needed.

# Capabilities

### Modified Capabilities
- `metrics-svc`: flow-average agent cost enters `ΔNet` once; real-frame
  reweighting uses the attack/legal channel breakdown.

# Impact

- `metric_results` numbers change for runs with non-zero agent cost.
- Raw data and collection are unchanged; existing runs can be recomputed.
- No changes to `frozen/` values or the frozen lock.
