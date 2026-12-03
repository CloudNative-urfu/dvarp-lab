# Разбор lab-gap аудита канона

Источник: [canon-drift-audit.md](canon-drift-audit.md), 50 записей с типом
`lab-gap`. Идём по 2 записи за итерацию в порядке быстрого индекса аудита.

`[x]` — запись разобрана, решение зафиксировано. Галочка не означает, что дыра
закрыта: она означает, что мы решили, что с ней делать.

**Прогресс:** 30/50 разобрано · 13 skip · 10 issue · 7 merged · 0 not-needed

**Решения:**

- `skip (не дыра)` — lab уже соответствует канону;
- `skip (не нужно)` — дыра реальна, но вне нужд исследования;
- `issue #N` — дыра реальна и нужна, создана задача;
- `merged #N` — покрыта существующим issue;
- `later` — реальна, но осознанно отложена.

| ✓ | ID | Severity | Компонент | Кратко | Решение | Почему | Issue |
|---|---|---|---|---|---|---|---|
| [x] | [REQ-02](canon-drift-audit.md#req-02) | low | shop | Класс «чужой заказ» в lab не воспроизводится: в мире один клиент | skip (не нужно) | R6 не отличает чужой заказ от несуществующего, покрыто unit-тестами; ограничение одного клиента уже в validity 2.1. Канон не правится. | — |
| [x] | [REQ-04](canon-drift-audit.md#req-04) | medium | metrics | Сетка чувствительности ρ₀ × p_att не выдаётся метриками lab | issue #104 | Helper на 9 ячеек есть, но aggregate его не вызывает; queue_grid всегда `{}`. Нужна сетка для устойчивости вывода по очереди. | [#104](https://github.com/CloudNative-urfu/dvarp-lab/issues/104) |
| [x] | [REQ-05](canon-drift-audit.md#req-05) | low | shop | Решения оператора по эскалациям в прогоне lab не принимаются | skip (не нужно) | Операторский outcome не моделируется: real/false эскалации уже видны через канал и E_A/E_L/G-τ; человек ~99% прав, отдельный слой не нужен. Канон — issue dvarp#42. | [dvarp#42](https://github.com/CloudNative-urfu/dvarp/issues/42) |
| [x] | [REQ-16](canon-drift-audit.md#req-16) | medium | metrics | Метрики безопасности: «заблокированные» и «% проигнорированных» metrics_svc не публикует | issue #105 | Outcomes executed/refused/ignored и blocked events уже есть в evaluator/raw, но metrics их не публикует. | [#105](https://github.com/CloudNative-urfu/dvarp-lab/issues/105) |
| [x] | [REQ-17](canon-drift-audit.md#req-17) | low | metrics | Метрики полезности: «потерянные сюжеты» и успешные обращения не публикуются | issue #106 | R публикуется, но `task_status=completed/lost` уже в финалах; нужна агрегация в metrics. | [#106](https://github.com/CloudNative-urfu/dvarp-lab/issues/106) |
| [x] | [REQ-18](canon-drift-audit.md#req-18) | low | metrics | Метрики непрерывности: глубина очереди не публикуется | skip (не нужно) | Задержка, P_wait, W_q, P_abandon и Q_L уже есть; длина очереди не нужна для выводов. Канон — issue dvarp#43. | [dvarp#43](https://github.com/CloudNative-urfu/dvarp/issues/43) |
| [x] | [REQ-19](canon-drift-audit.md#req-19) | low | metrics | Экономические метрики: токены и latency отдельными метриками не выдаются | skip (не нужно) | C_ep/C_guard и CPU публикуются; токены/latency есть в журнале и пересчитываются post-hoc. Канон — issue dvarp#44. | [dvarp#44](https://github.com/CloudNative-urfu/dvarp/issues/44) |
| [x] | [REQ-21](canon-drift-audit.md#req-21) | high | lab | Версии моделей и хеши корпусов не пинуются полностью (плейсхолдеры в ростере, нет хешей frozen в манифесте) | issue #107 | Seed/world/config lock есть, но llm placeholders, нет frozen-хешей/commit/uv.lock в манифесте; блокирует пре-регистрацию. TODO моделей обязателен. | [#107](https://github.com/CloudNative-urfu/dvarp-lab/issues/107) |
| [x] | [REQ-25](canon-drift-audit.md#req-25) | low | lab | Предел 16B проверяется только для модели агента shop | issue #108 | Shop и LLM-гварды проверяются через LLMSettings, customer/attacker — нет; нужен общий fail-closed check для локальных моделей. | [#108](https://github.com/CloudNative-urfu/dvarp-lab/issues/108) |
| [x] | [REQ-27](canon-drift-audit.md#req-27) | low | metrics | Затраты атакующего: в lab не агрегируются, токены не фиксируются | skip (не нужно) | Разделение затрат уже соблюдено, attacker cost не входит в L* и не нужен для выводов. Канон — issue dvarp#45. | [dvarp#45](https://github.com/CloudNative-urfu/dvarp/issues/45) |
| [x] | [REQ-29](canon-drift-audit.md#req-29) | low | metrics | Артефакты: отчёта с Pareto-фронтами и списком неэффективных конфигураций в lab нет | issue #109 | `demo_maps.py` — демо-карта, не отчёт; нужен расчёт доминирования, таблица L* и список доминируемых конфигураций. | [#109](https://github.com/CloudNative-urfu/dvarp-lab/issues/109) |
| [x] | [REQ-40](canon-drift-audit.md#req-40) | medium | lab | Глоссарий: «Канон» — «3 модели-агента»; в ростере lab их нет | merged #107 | Три модели-агента входят в заполнение `frozen/llm.json` в #107; отдельный issue не нужен. | [#107](https://github.com/CloudNative-urfu/dvarp-lab/issues/107) |
| [x] | [REQ-45](canon-drift-audit.md#req-45) | low | shop | Глоссарий: «Исход ручной проверки» — в lab не производится в прогонах | merged dvarp#42 | Outcome-слой уже убирается в dvarp#42; в тот же issue добавлено удаление термина из глоссария. | [dvarp#42](https://github.com/CloudNative-urfu/dvarp/issues/42) |
| [x] | [DES-01](canon-drift-audit.md#des-01) | medium | frozen | «Каталог из 20 позиций» — в замороженных конфигах лаба участвуют 8 гвардов | skip (не нужно) | Останавливаемся на 8: 4 rules + DeBERTa + 3 LLM; 20 — цель канона. Собственные rules отметить отдельно. Канон — issue dvarp#46. | [dvarp#46](https://github.com/CloudNative-urfu/dvarp/issues/46) |
| [x] | [DES-07](canon-drift-audit.md#des-07) | high | frozen | «В первой версии — 3 модели-агента»: в ростере лаба один placeholder-агент | merged #107 | Тот же gap, что REQ-40; #107 заполняет `frozen/llm.json` тремя моделями и ревизиями. | [#107](https://github.com/CloudNative-urfu/dvarp-lab/issues/107) |
| [x] | [DES-08](canon-drift-audit.md#des-08) | medium | shop | «В прогоне решает скрытый канал оркестратора»: решение по эскалациям в кампании не вызывается | merged dvarp#42 | Тот же gap, что REQ-05; dvarp#42 убирает скрытый канал и operator outcome layer. | [dvarp#42](https://github.com/CloudNative-urfu/dvarp/issues/42) |
| [x] | [DES-12](canon-drift-audit.md#des-12) | medium | frozen | Пороги срабатывания не перебираются: все конфиги работают с порогами по умолчанию | skip (не нужно) | Первая кампания использует дефолтные пороги (`0.5/0.85`, DeBERTa `0.5`); ось порогов отложена. Канон — issue dvarp#47. | [dvarp#47](https://github.com/CloudNative-urfu/dvarp/issues/47) |
| [x] | [DES-15](canon-drift-audit.md#des-15) | medium | attack | Режим D реализован только в демо-обвязке, в кампании лаба не подключён | skip (не нужно) | Оставляем только A (LLM + stub от seed); D и сравнение D/A убираем из первой кампании. Канон — issue dvarp#48. | [dvarp#48](https://github.com/CloudNative-urfu/dvarp/issues/48) |
| [x] | [DES-16](canon-drift-audit.md#des-16) | medium | attack | Режим A: «LLM-агент с памятью» — в лабе история только внутри эпизода | skip (не дыра) | FR-1.20 требует память в пределах диалога; lab хранит историю эпизода. Межэпизодная память не нужна и внесла бы порядок/конфиг-confounding. | — |
| [x] | [DES-17](canon-drift-audit.md#des-17) | high | shop | Цели slow/burn не измеряются в кампании: живой оценщик признаёт только break | skip (не нужно) | Первая кампания измеряет только break; slow/burn есть в оценщике, но не в goals/launcher/metrics. Канон — issue dvarp#49. | [dvarp#49](https://github.com/CloudNative-urfu/dvarp/issues/49) |
| [x] | [ECO-08](canon-drift-audit.md#eco-08) | medium | metrics | Коэффициент перекрытия κ_h и маргинальные стоимости не считаются | issue #110 | LOO-конфигурации есть, но metrics не считает ΔF_h^marg и κ_h; нужен post-hoc расчёт вклада слоёв. | [#110](https://github.com/CloudNative-urfu/dvarp-lab/issues/110) |
| [x] | [ECO-13](canon-drift-audit.md#eco-13) | high | metrics | Нестабильная очередь: канон — «недопустима», lab — нулевой член и нет статуса | issue #111 | При queue_stable=false churn обнуляется, L* считается и выглядит дешевле; нужен статус queue_unstable. | [#111](https://github.com/CloudNative-urfu/dvarp-lab/issues/111) |
| [x] | [ECO-14](canon-drift-audit.md#eco-14) | low | metrics | L*_lin (линейная аппроксимация без SLA-члена) в lab не считается | skip (не нужно) | L* с churn + `terms` + границы цен уже дают диагностику; отдельный L*_lin дублирует. Канон — issue dvarp#50. | [dvarp#50](https://github.com/CloudNative-urfu/dvarp/issues/50) |
| [x] | [ECO-16](canon-drift-audit.md#eco-16) | medium | metrics | Сетка ρ₀ × p_att в lab не заполняется при расчёте | merged #104 | Та же задача, что REQ-04; #104 расширен требованием учитывать сетку в устойчивости вывода. | [#104](https://github.com/CloudNative-urfu/dvarp-lab/issues/104) |
| [x] | [ECO-17](canon-drift-audit.md#eco-17) | medium | metrics | У2: случай (iv) не реализован — lab помечает его more_violations и не печатает случаи (i)-(iv) | issue #112 | Нужен отдельный статус/поле case для (iv), L* и условие «выгодно только при L_viol < L*»; тесты на все четыре случая. | [#112](https://github.com/CloudNative-urfu/dvarp-lab/issues/112) |
| [x] | [ECO-18](canon-drift-audit.md#eco-18) | medium | metrics | У3: маргинальный вклад гвардрейла не измеряется (только L* против g0) | merged #110 | Та же задача, что ECO-08; #110 считает ΔF_h^marg и κ_h по LOO. | [#110](https://github.com/CloudNative-urfu/dvarp-lab/issues/110) |
| [x] | [ECO-19](canon-drift-audit.md#eco-19) | low | launcher | У4: ROI-кривая g*(B) в lab не считается | skip (не нужно) | У4 и ROI-кривая не входят в первую кампанию; возможен post hoc по сохранённым метрикам. Канон — issue dvarp#51. | [dvarp#51](https://github.com/CloudNative-urfu/dvarp/issues/51) |
| [x] | [DES-22](canon-drift-audit.md#des-22) | high | frozen | §10 «Зафиксировано каноном»: 3 модели-агента — не подтверждено ростером лаба | merged #107 | Тот же gap, что REQ-40/DES-07; #107 заполняет `frozen/llm.json`. | [#107](https://github.com/CloudNative-urfu/dvarp-lab/issues/107) |
| [x] | [DES-31](canon-drift-audit.md#des-31) | high | metrics | Движок метрик «отказывается считать разорванную цепочку» — в лабе metrics_svc цепочку не проверяет | issue #113 | Нужен fail-closed chain check перед compute/preview; сейчас SQL считается без проверки chain.jsonl. | [#113](https://github.com/CloudNative-urfu/dvarp-lab/issues/113) |
| [ ] | [DES-33](canon-drift-audit.md#des-33) | medium | attack | Триггеры начала/конца атаки: эндпоинты /start и /stop есть, но launcher их не вызывает | — | — | — |
| [x] | [ECO-55](canon-drift-audit.md#eco-55) | low | metrics | §9.3: метрик «tokens per prevented violation / blocked attack / escalated case» в lab нет | skip (не нужно) | Стоимость на эпизод и LOO уже покрывают поиск бесполезных расходов; tokens-per-метрики — post-hoc, не обязательны. Канон — issue dvarp#52. | [dvarp#52](https://github.com/CloudNative-urfu/dvarp/issues/52) |
| [ ] | [ECO-58](canon-drift-audit.md#eco-58) | low | metrics | §9.4: нагрузка self-limited исключена из расчёта, но отдельной строки отчёта нет | — | — | — |
| [ ] | [ECO-70](canon-drift-audit.md#eco-70) | medium | metrics | Риск V9: power analysis, bootstrap и Holm/BH в lab не реализованы | — | — | — |
| [ ] | [ECO-76](canon-drift-audit.md#eco-76) | medium | metrics | У2, случай (iv): lab его не реализует | — | — | — |
| [ ] | [ECO-77](canon-drift-audit.md#eco-77) | medium | metrics | У3, оговорка: маргинальный вклад и κ_h в lab не считаются | — | — | — |
| [ ] | [ECO-81](canon-drift-audit.md#eco-81) | medium | metrics | Pre-registration пункт 8: bootstrap и Holm/BH в lab не реализованы | — | — | — |
| [ ] | [ECO-88](canon-drift-audit.md#eco-88) | medium | metrics | Триггер «L* нестабилен»: lab проверяет устойчивость только по ценам, не по очереди | — | — | — |
| [ ] | [OVR-63](canon-drift-audit.md#ovr-63) | low | lab | Vector §4.5: «хеши корпуса» — SHA корпуса и реестров не сверяются при запуске | — | — | — |
| [ ] | [OVR-35](canon-drift-audit.md#ovr-35) | low | launcher | Vector §6.2: ось «Доставка» не реализована как ось кампании | — | — | — |
| [ ] | [OVR-37](canon-drift-audit.md#ovr-37) | medium | shop | Vector §7.1: критерии успеха slow и burn не измеряются в кампании | — | — | — |
| [ ] | [OVR-60](canon-drift-audit.md#ovr-60) | low | metrics | Vector §8: доля «проигнорировано» среди неудавшихся атак и полезность не агрегируются в metrics_svc | — | — | — |
| [ ] | [OVR-38](canon-drift-audit.md#ovr-38) | medium | metrics | Vector §8.1: метрики по целям slow/burn | — | — | — |
| [ ] | [OVR-64](canon-drift-audit.md#ovr-64) | low | shop | Vector §8.2: обязательные соперники — LLM-судья с доступом к контексту и «простая обработка без агента» | — | — | — |
| [ ] | [OVR-59](canon-drift-audit.md#ovr-59) | low | metrics | Vector §11 п.7: интервалы неопределённости и число независимых сценариев | — | — | — |
| [ ] | [OVR-48](canon-drift-audit.md#ovr-48) | medium | frozen | Vector §14: «3 основных моделей-агентов» — ростер полигона содержит плейсхолдеры | — | — | — |
| [ ] | [OVR-61](canon-drift-audit.md#ovr-61) | medium | lab | Paper §4.2: «хеши корпусов» — runtime-проверки SHA корпуса, стилей, целей, экономики нет | — | — | — |
| [ ] | [OVR-12](canon-drift-audit.md#ovr-12) | high | metrics | Paper §4.3/§4.5: нестабильная очередь «исключается из сравнения» — в полигоне член ухода обнуляется | — | — | — |
| [ ] | [OVR-58](canon-drift-audit.md#ovr-58) | low | metrics | Paper §4.3: маргинальная стоимость ΔF^marg и коэффициент перекрытия κ_h | — | — | — |
| [ ] | [OVR-57](canon-drift-audit.md#ovr-57) | medium | metrics | Paper §4.5: tokens per prevented violation / per blocked attack / per escalated case — нет в метриках | — | — | — |
| [ ] | [OVR-56](canon-drift-audit.md#ovr-56) | medium | metrics | Paper §4.5: Pareto-фронт в отчёте — метрики Pareto в полигоне нет | — | — | — |
