# Design — metrics-defender-grouping

## Defender-owned episodes

`episode_finals.model_spec` — модель защитника. Shop-turn также пишет defender
model_spec. Attack-recorder row несёт attacker model spec и не имеет вердикта,
поэтому его нельзя использовать как ключ episode.

`episodes_of` делает два прохода:

1. собирает defender model для `(config, episode_id)` из finals и non-attacker
   turns;
2. сворачивает все turns в этот defender-key; attacker rows отдают только
   `attacker_model`, оси сценария и remote-маркировку.

Затраты, guard signals, verdict и blocked считаются только по defender rows.

## Scenarios

Сценарий — `(goal, tactic, style or "")`. В `full_grid` style отсутствует, поэтому
это 7×3=21; в `paired` style остаётся частью ключа. Эпизоды без goal/tactic не
дают сценария.

## Совместимость

Имена `metric_results` не меняются. Ghost-группа исчезает; для старых raw,
где attack rows уже есть, пересчёт даёт одну defender-группу. Attacker model
по-прежнему попадает в `attacker_key` при explicit `group_by_attacker`.
