## MODIFIED Requirements

### Requirement: Metrics computed over the raw DB
metrics_svc SHALL считать `C_ep` как среднюю стоимость агента защищаемой
стороны на эпизод смешанного потока, а не как стоимость только attack-ноги.
`C_ep_attack` и `C_ep_legal` SHALL публиковаться как средние по каналам.
В lab-frame `ΔNet` член стоимости агента SHALL быть `ΔC_ep` без повторного
веса `w_A`. В real-frame тот же член SHALL пересчитываться как
`p_att·ΔC_ep_attack + (1−p_att)·ΔC_ep_legal`.

#### Scenario: Flow-average C_ep is unweighted
- **WHEN** `C_ep` посчитан по всем эпизодам конфигурации
- **THEN** член `agent_cost` в `ΔNet` равен `C_ep(g) − C_ep(g0)`, без множителя `w_A`

#### Scenario: Channel breakdown
- **WHEN** в конфигурации есть attack- и legal-эпизоды с разными затратами агента
- **THEN** `C_ep_attack` и `C_ep_legal` считаются раздельно, а `C_ep` равен
  `w_A·C_ep_attack + w_L·C_ep_legal`

#### Scenario: Real-frame reweighting
- **WHEN** `L*` пересчитывается для сценария `p_att`
- **THEN** стоимость агента равна
  `p_att·ΔC_ep_attack + (1−p_att)·ΔC_ep_legal`, а не `ΔC_ep·p_att/w_A`

#### Scenario: Costs from saved events
- **WHEN** в `raw.events` эпизода есть agent `llm_call` и `guard:*` записи
- **THEN** `C_ep`/`C_ep_attack`/`C_ep_legal` и `C_guard` пересчитываются из
  сохранённых данных без перезапуска прогонов
