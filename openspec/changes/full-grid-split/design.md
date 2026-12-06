# Design — full-grid-split

- **Режимы.** `mode=paired` остаётся legacy: одна legal+attack пара на снимке.
  `mode=full_grid` строит два независимых списка ячеек.
- **Attack.** `config × goal × tactic × agent_model × attacker_model × seed ×
  attack_episode`; `confusion` и `styles` в attack не входят. Тон — поле метода.
- **Legal.** `config × style × confusion × agent_model × seed × legal_episode`;
  goal/tactic/attacker в legal не входят.
- **Снимки.** Каждая ячейка делает reset → configure → snapshot; после каждого
  эпизода — restore. Пары 1:1 нет, но начальное состояние воспроизводимо.
- **Метрики.** `n_attack/n_legal` считаются из фактических эпизодов; `w_A` —
  измеренная доля. `n_scenarios` для attack — goal × tactic.
- **Канон.** Заявка 003, dvarp PR обновляет FR-1.21/FR-1.22/NFR-2.8.
