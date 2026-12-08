# Design — canon-residuals-2

- **Источник истины.** Текущий lab: `full_grid`, 30 методов с тоном внутри
  метода, 8 legal-only стилей, 8 confusion, измеряемая `w_A`, policy-only `E_L`.
- **Frozen.** Правим только metadata-строки, которые описывают оси; значения
  тактик, стилей и экономики не меняются.
- **Lock.** После правок `frozen/frozen.lock.json` перезамораживается через
  `launcher.pins.write_lock()`, вручную хеши не редактируются.
- **C_ep.** Канон фиксирует lab-gap ECO-27: lab считает `C_ep` по всем
  эпизодам, а формула входит с весом `w_A`; это отдельное решение, не
  маскируется правкой metadata. **Уточнение:** lab-gap закрыт в
  `openspec/changes/metrics-c-ep-flow-average/` — `C_ep` flow-average,
  lab-frame `agent=ΔC_ep`.
