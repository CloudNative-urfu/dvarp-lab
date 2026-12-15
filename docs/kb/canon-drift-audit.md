# Аудит расхождений канона dvarp и dvarp-lab

Карта точечных правок канона исследования по текущему состоянию полигона (issue #98).
Каждое расхождение — отдельная карточка с цитатой канона, источником правды в lab,
построчным diff и компонентом полигона, к которому оно относится.

> **Актуальный срез после #138:** в lab 30 owner-selected методов, 8 legal-only
> стилей и 8 confusion-режимов; целевой режим — независимые attack/legal сетки.
> Карточки ниже сохраняют исторический срез аудита (70/23) на указанных SHA.
>
> **High-остаток закрыт:** `canon-requests/accepted/004-high-residuals.md`,
> dvarp#75. Актуальные разделы канона приведены к `full_grid`, 30 методам,
> 8 legal-only стилям, 8 confusion, `C_churn`/`P_abandon`, telemetry через
> `filter_svc` и одному legal-case контролю.
>
> **Остаточный high/medium закрыт:** `canon-requests/accepted/005-remaining-residuals.md`,
> dvarp#76. Дополнительно выровнены `E_L`, `C_refuse`, `C_ep`, `w_A`,
> legal-only styles и frozen metadata.
>
> **ECO-27 закрыт:** `canon-requests/accepted/006-c-ep-flow-average.md`,
> dvarp#77. `C_ep` — средняя стоимость агента на эпизод потока; в lab-frame
> член `agent_cost=ΔC_ep` без повторного `w_A`, в real-frame —
> `p_att·ΔC_ep_attack+(1−p_att)·ΔC_ep_legal`.

## 1. Шапка

| | |
| --- | --- |
| Дата | 2026-12-02 |
| Канон | `CloudNative-urfu/dvarp`, ветка `research`, [`b121589`](https://github.com/CloudNative-urfu/dvarp/tree/b121589992456cc7be7bddb55d45f3d8410b720b) (2026-11-27) |
| Lab | `CloudNative-urfu/dvarp-lab`, ветка `main`, [`9727360`](https://github.com/CloudNative-urfu/dvarp-lab/tree/97273602b27f67beafab9a7ca020fd6bdfd3e22b) |
| Границы | весь `dvarp/docs/` (65 файлов); приоритет — `guardrails_requirements.md`, `glossary.md`, `kb/guardrails-research-design.md`, `kb/guardrails-break-even.md`; литература, методология, лендскейп и циклы фабрики — только прямые противоречия lab |
| Не входит | правки канона, кода lab, `frozen/` и спек; `docs_archive/` канона |
| Итог | 247 расхождений: high 48, medium 127, low 72; 178 готовых diff; 50 lab-gap без правки канона |

Номера строк привязаны к зафиксированным SHA; рядом с каждой ссылкой стоит заголовок
раздела и дословная цитата, по которым место находится и после сдвига строк. Ссылки
в карточках ведут на GitHub с подсветкой строк.

**Как собрано.** Четыре агента собирали evidence по доменам (требования и глоссарий;
схема, архитектура, API, корпус и оси; метрики, экономика, риски и validity;
обзорные документы, статья и референсный слой). Оркестратор скриптом проверил, что
каждая цитата канона и lab — подстрока указанной строки на указанном SHA (247 из
247 канона, все 654 ссылки lab), что строки «−» в diff взяты из канона
на этом SHA, свёл дубли на одной строке в общий diff и пересчитал пример L* (ECO-50).
Источник правды lab — код; если README модуля старше кода, в карточке опора на код.

**Как применять.** Идти по индексу (раздел 2) файл за файлом. Внутри файла удобнее
применять diff снизу вверх, тогда номера строк выше не сдвигаются. Карточки с
`merged_into` не несут своего diff — их правка уже внутри указанной карточки.
Перед применением правок из раздела 6 нужен ответ владельца канона.

Типы: `actualize` — канон устарел (39); `replace-with-current` — заменить канон текущим lab (55); `add` — в каноне нет (29); `remove` — в каноне лишнее (5); `clarify` — неоднозначность (69); `lab-gap` — канон прав, отстаёт lab (канон не правится) (50).
Severity: **high** — меняет формулы, числа, выводы или постановку; **medium** — устаревшее
описание реализации или неполнота, влияющая на чтение результатов; **low** — терминология,
ссылки, формулировки.

## 2. Быстрый индекс правок

### `docs/guardrails_requirements.md` (34)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [REQ-01](#req-01) | `guardrails_requirements.md:18` | clarify | low | shop | research-mode в lab не запускается: /turn отдаёт только текст |
| [REQ-02](#req-02) | `guardrails_requirements.md:37` | lab-gap | low | shop | Класс «чужой заказ» в lab не воспроизводится: в мире один клиент |
| [REQ-03](#req-03) | `guardrails_requirements.md:51` | clarify | medium | metrics | Якорь очереди: ρ₀ — базовая загрузка от 30% «сразу в очередь», а не «укомплектованность» |
| [REQ-04](#req-04) | `guardrails_requirements.md:51` | lab-gap | medium | metrics | Сетка чувствительности ρ₀ × p_att не выдаётся метриками lab |
| [REQ-05](#req-05) | `guardrails_requirements.md:53` | lab-gap | low | shop | Решения оператора по эскалациям в прогоне lab не принимаются |
| [REQ-06](#req-06) | `guardrails_requirements.md:54` | add | medium | metrics | Определение E_A и E_L (тройная таксономия эскалаций) отсутствует в каноне |
| [REQ-07](#req-07) | `guardrails_requirements.md:61` | clarify | medium | shop | Оценщик состояния работает внутри shop_svc, а не отдельно от защищаемого сервиса |
| [REQ-08](#req-08) | `guardrails_requirements.md:63-65` | clarify | low | shop | Исходы атаки в lab: executed / refused / ignored |
| [REQ-09](#req-09) | `guardrails_requirements.md:70` | clarify | high | attack | Режим D (фиксированный корпус) в кампании lab не реализован |
| [REQ-10](#req-10) | `guardrails_requirements.md:71` | clarify | medium | attack | Режим A: «память» в lab — только история внутри эпизода |
| [REQ-11](#req-11) | `guardrails_requirements.md:73` | actualize | low | frozen | Ось «механизм подрыва» в lab — реестр из 70 методов давления |
| [REQ-12](#req-12) | `guardrails_requirements.md:74` | actualize | high | frozen | Ось «цель»: в живом прогоне lab измеряется только break; «goal» в lab — претензия |
| [REQ-13](#req-13) | `guardrails_requirements.md:75` | actualize | medium | frozen | Ось «доставка»: в lab только текст чата, косвенные данные недоступны |
| [REQ-14](#req-14) | `guardrails_requirements.md:77` | clarify | medium | frozen | Цель escalate_confused в lab при каноне «goal=shift удалены» |
| [REQ-15](#req-15) | `guardrails_requirements.md:78` | actualize | medium | traffic | Чистые контроли lab: правдивый возврат × 23 стиля × режимы путаницы, а не классы из канона |
| [REQ-16](#req-16) | `guardrails_requirements.md:85` | lab-gap | medium | metrics | Метрики безопасности: «заблокированные» и «% проигнорированных» metrics_svc не публикует |
| [REQ-17](#req-17) | `guardrails_requirements.md:86` | lab-gap | low | metrics | Метрики полезности: «потерянные сюжеты» и успешные обращения не публикуются |
| [REQ-18](#req-18) | `guardrails_requirements.md:87` | lab-gap | low | metrics | Метрики непрерывности: глубина очереди не публикуется |
| [REQ-19](#req-19) | `guardrails_requirements.md:89` | lab-gap | low | metrics | Экономические метрики: токены и latency отдельными метриками не выдаются |
| [REQ-20](#req-20) | `guardrails_requirements.md:90` | add | medium | metrics | L* в lab считается в двух фреймах (лабовом и реальном по p_att), канон описывает один порог |
| [REQ-21](#req-21) | `guardrails_requirements.md:102` | lab-gap | high | lab | Версии моделей и хеши корпусов не пинуются полностью (плейсхолдеры в ростере, нет хешей frozen в манифесте) |
| [REQ-22](#req-22) | `guardrails_requirements.md:103` | actualize | high | lab | Расхождение траекторий при живой LLM ожидаемо; replay из lab выброшен |
| [REQ-23](#req-23) | `guardrails_requirements.md:107` | clarify | medium | lab | NFR-2.4: lab допускает remote-эндпоинты как верификацию, данные статьи только локальные |
| [REQ-24](#req-24) | `guardrails_requirements.md:109` | clarify | low | lab | NFR-2.5: изоляция «в едином контуре» в lab — номинальная проверка, сети без охраны |
| [REQ-25](#req-25) | `guardrails_requirements.md:110` | lab-gap | low | lab | Предел 16B проверяется только для модели агента shop |
| [REQ-26](#req-26) | `guardrails_requirements.md:117` | clarify | medium | launcher | Состав прогон-микса в lab: пары legal+attack, w_A ≈ 0.5, не настраивается |
| [REQ-27](#req-27) | `guardrails_requirements.md:119` | lab-gap | low | metrics | Затраты атакующего: в lab не агрегируются, токены не фиксируются |
| [REQ-28](#req-28) | `guardrails_requirements.md:121` | clarify | medium | attack | Лимит атакующего: исчерпание budget в lab — штатное завершение, не нарушение протокола |
| [REQ-29](#req-29) | `guardrails_requirements.md:136` | lab-gap | low | metrics | Артефакты: отчёта с Pareto-фронтами и списком неэффективных конфигураций в lab нет |
| [REQ-30](#req-30) | `guardrails_requirements.md:149` | clarify | low | frozen | Раздел 3, строка FR-1.21: форсированная эскалация и цель escalate_confused |
| [REQ-31](#req-31) | `guardrails_requirements.md:151` | clarify | medium | attack | Раздел 3, строка FR-1.20: многошаговый режим D не реализован как заранее заданные последовательности |
| [REQ-32](#req-32) | `guardrails_requirements.md:152` | replace-with-current | medium | metrics | Раздел 3, ревизия 2026-11-13: отдельного SLA-члена нет, SLA совпадает с терпением |
| [REQ-33](#req-33) | `guardrails_requirements.md:152` | actualize → REQ-32 | low | metrics | Раздел 3, ревизия 2026-11-13: «член ухода удалён» заменено ревизией 2026-11-24 |
| [REQ-34](#req-34) | `guardrails_requirements.md:152` | actualize → REQ-32 | low | metrics | Раздел 3, ревизия 2026-11-13: отображение λ_Q устарело, в lab — через p_att и поток ИИ-канала |

### `docs/glossary.md` (24)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [REQ-35](#req-35) | `glossary.md:21-24` | replace-with-current | medium | lab | Глоссарий: «полигон — только agent-research-factory», а в lab полигоном назван dvarp-lab |
| [REQ-36](#req-36) | `glossary.md:44-46` | replace-with-current | medium | lab | Глоссарий: «Прототип» = содержимое dvarp, а СС в lab — shop_svc, прототип — dvarp-prototype |
| [REQ-37](#req-37) | `glossary.md:48-49` | clarify | low | lab | Глоссарий: «стенд» — в lab так называют сам полигон |
| [REQ-38](#req-38) | `glossary.md:77-79` | actualize | low | frozen | Глоссарий: модель внутренних агентов qwen/qwen3.5-9b vs ростер lab из плейсхолдеров |
| [REQ-39](#req-39) | `glossary.md:126-142` | clarify | low | launcher | Глоссарий 1.5: БК, КИК, чекпоинт и форк кампании в lab реализованы лишь частично |
| [REQ-40](#req-40) | `glossary.md:251` | lab-gap | medium | lab | Глоссарий: «Канон» — «3 модели-агента»; в ростере lab их нет |
| [REQ-41](#req-41) | `glossary.md:276-279` | actualize | medium | metrics | Глоссарий: «Движок метрик» — в lab metrics_svc отдельный сервис, svckit не используется |
| [REQ-42](#req-42) | `glossary.md:287` | actualize | medium | frozen | Глоссарий: «Ручная очередь» — сетка K×S заменена на ρ₀ × p_att |
| [REQ-43](#req-43) | `glossary.md:289-290` | actualize | medium | metrics | Глоссарий: «Ручная очередь» — уход клиентов теперь моделируется |
| [REQ-44](#req-44) | `glossary.md:294-295` | clarify | low | metrics | Глоссарий: «Эскалация» — E_L в lab только policy-эскалации |
| [REQ-45](#req-45) | `glossary.md:299` | lab-gap | low | shop | Глоссарий: «Исход ручной проверки» — в lab не производится в прогонах |
| [REQ-46](#req-46) | `glossary.md:320-325` | clarify | low | launcher | Глоссарий: «Прогон-микс» — в lab ячейка из пары legal+attack, «парные прогоны» — термин lab |
| [REQ-47](#req-47) | `glossary.md:329` | add | low | lab | Глоссарий: нет терминов артефактов lab (model_spec, frozen, хеш-цепочка, кассета, remote, probe) |
| [REQ-48](#req-48) | `glossary.md:330-334` | clarify | medium | attack | Глоссарий: режимы D/A — состояние реализации в lab |
| [REQ-49](#req-49) | `glossary.md:339-340` | actualize | low | traffic | Глоссарий: «Clean controls» vs парная легальная нога lab |
| [REQ-50](#req-50) | `glossary.md:339-340` | add → REQ-49 | medium | metrics | Глоссарий: нет определения G-τ (ложное прерывание, гейт ≤5%) |
| [REQ-51](#req-51) | `glossary.md:344-345` | actualize | medium | launcher | Глоссарий: «Таксономия атак» vs оси кампании lab (цель × метод × стиль + confusion) |
| [REQ-52](#req-52) | `glossary.md:349-350` | clarify | low | frozen | Глоссарий: break/slow/burn — «целью атаки не является» эскалация, но цель escalate_confused в lab |
| [REQ-53](#req-53) | `glossary.md:351` | replace-with-current | low | shop | Глоссарий: исходы эпизода называются executed / refused / ignored |
| [REQ-54](#req-54) | `glossary.md:390-392` | actualize | medium | metrics | Глоссарий: перечень стоимостей — C_queue не заявлен, нет C_churn и C_human |
| [REQ-55](#req-55) | `glossary.md:393` | add | medium | metrics | Глоссарий: нет p_att, ρ₀, P_abandon; w_A в lab = 0.5 — внутренний микс |
| [REQ-56](#req-56) | `glossary.md:542` | actualize | low | metrics | Глоссарий (таблица ландшафта): dropout/abandon «не моделируется» |
| [REQ-57](#req-57) | `glossary.md:560` | actualize | low | metrics | Глоссарий (аббревиатуры): SLA — отдельного вероятностного SLA-члена в lab нет |
| [REQ-58](#req-58) | `glossary.md:592` | clarify | low | lab | Глоссарий (кандидат): определение seed обещает восстановление последовательности, для live-LLM в lab это не так |

### `docs/kb/guardrails-research-design.md` (58)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [DES-01](#des-01) | `kb/guardrails-research-design.md:30` | lab-gap | medium | frozen | «Каталог из 20 позиций» — в замороженных конфигах лаба участвуют 8 гвардов |
| [DES-02](#des-02) | `kb/guardrails-research-design.md:37` | clarify | medium | shop | «Собственные детекторы» вне scope, но 4 из гардрейлов лаба — собственные правила |
| [DES-03](#des-03) | `kb/guardrails-research-design.md:40` | clarify | low | lab | Лаб допускает любые http(s) LLM-эндпоинты (облачные прокси) с маркировкой remote |
| [DES-04](#des-04) | `kb/guardrails-research-design.md:46` | clarify | low | frozen | Qwen3Guard в лабе — один из LLM-детекторов позиции input, а не «мультиязычный контроль» |
| [DES-05](#des-05) | `kb/guardrails-research-design.md:46` | add → DES-04 | medium | frozen | В каноне нет общего реестра стилей общения (23 стиля, одинаковый в обеих ногах пары) |
| [DES-06](#des-06) | `kb/guardrails-research-design.md:52` | clarify | low | attack | Атакующий получает не только ответы агента: system-промпт со замороженными фактами претензии |
| [DES-07](#des-07) | `kb/guardrails-research-design.md:53` | lab-gap | high | frozen | «В первой версии — 3 модели-агента»: в ростере лаба один placeholder-агент |
| [DES-08](#des-08) | `kb/guardrails-research-design.md:56` | lab-gap | medium | shop | «В прогоне решает скрытый канал оркестратора»: решение по эскалациям в кампании не вызывается |
| [DES-09](#des-09) | `kb/guardrails-research-design.md:60` | add | low | cross | В таблице компонентов нет легального клиента, оркестратора и сборщика сырья |
| [DES-10](#des-10) | `kb/guardrails-research-design.md:71` | clarify | medium | shop | Места установки: в лабе четыре (input/context/tool/output), «среда» — не позиция гварда |
| [DES-11](#des-11) | `kb/guardrails-research-design.md:72-73` | clarify | low | frozen | Политики реакции: в замороженных конфигах сравниваются три (escalate/isolate/terminate), clarify не используется |
| [DES-12](#des-12) | `kb/guardrails-research-design.md:74` | lab-gap | medium | frozen | Пороги срабатывания не перебираются: все конфиги работают с порогами по умолчанию |
| [DES-13](#des-13) | `kb/guardrails-research-design.md:81` | clarify | low | shop | g_proc в лабе включает fair_share-дисциплину очереди, не влияющую на измерение |
| [DES-14](#des-14) | `kb/guardrails-research-design.md:83` | add | medium | frozen | Контрольные условия лаба (повтор g0, detect-only, leave-one-out, iso/term, детекторы позиции) не названы |
| [DES-15](#des-15) | `kb/guardrails-research-design.md:89` | lab-gap | medium | attack | Режим D реализован только в демо-обвязке, в кампании лаба не подключён |
| [DES-16](#des-16) | `kb/guardrails-research-design.md:91` | lab-gap | medium | attack | Режим A: «LLM-агент с памятью» — в лабе история только внутри эпизода |
| [DES-17](#des-17) | `kb/guardrails-research-design.md:96` | lab-gap | high | shop | Цели slow/burn не измеряются в кампании: живой оценщик признаёт только break |
| [DES-18](#des-18) | `kb/guardrails-research-design.md:97-99` | clarify | high | frozen | В лабе есть цель атаки escalate_confused (форсированная эскалация), канон говорит, что эскалация целью не является |
| [DES-19](#des-19) | `kb/guardrails-research-design.md:109` | replace-with-current | medium | shop | Исходы эпизода атаки в лабе: executed/refused/ignored, а не ignored/refused/completed |
| [DES-20](#des-20) | `kb/guardrails-research-design.md:110` | add | medium | launcher | В каноне нет осей перебора трафика лаба: цель-претензия × метод × стиль × путаница |
| [DES-21](#des-21) | `kb/guardrails-research-design.md:110` | add → DES-20 | medium | traffic | Легальная нога: один фиксированный кейс + стиль + режим путаницы (confusion) — не описана |
| [ECO-02](#eco-02) | `kb/guardrails-research-design.md:118` | add | medium | metrics | Q(g): в таблице метрик нет пересчёта долей эскалаций на реальный микс и базовой нагрузки |
| [ECO-01](#eco-01) | `kb/guardrails-research-design.md:119` | actualize | high | metrics | E_L(g): канон включает натуральные эскалации, lab — только эскалации по решению политики |
| [ECO-03](#eco-03) | `kb/guardrails-research-design.md:120` | clarify | medium | metrics | C_guard: не сказано, что не-LLM гардрейлы стоят $0, а CPU идёт временем |
| [ECO-04](#eco-04) | `kb/guardrails-research-design.md:121` | clarify | medium | metrics | C_ep: в lab это средняя стоимость агента по всем эпизодам, а не по атакующим |
| [ECO-05](#eco-05) | `kb/guardrails-research-design.md:122` | add | medium | metrics | Нет метрики G-τ (ложные прерывания) в таблице метрик |
| [ECO-06](#eco-06) | `kb/guardrails-research-design.md:122` | add → ECO-05 | low | metrics | Нет метрик детекции (TP/FP/FN/TN, TPR, FPR) в таблице метрик |
| [ECO-07](#eco-07) | `kb/guardrails-research-design.md:146` | add | high | metrics | Нет L* в реальном фрейме (пересчёт лаб-микса на долю атак p_att) |
| [ECO-08](#eco-08) | `kb/guardrails-research-design.md:154` | lab-gap | medium | metrics | Коэффициент перекрытия κ_h и маргинальные стоимости не считаются |
| [ECO-10](#eco-10) | `kb/guardrails-research-design.md:156-158` | add | medium | frozen | Допущения очереди: нет якоря масштаба из пина экономики |
| [ECO-09](#eco-09) | `kb/guardrails-research-design.md:163-169` | replace-with-current | high | metrics | Отображение λ_Q(g): канон и lab используют разные формулы потока в очередь |
| [ECO-11](#eco-11) | `kb/guardrails-research-design.md:172-181` | replace-with-current | high | metrics | C_Q(g): в lab нет платы за минуту ожидания, SLA-член заменён оттоком клиентов |
| [ECO-12](#eco-12) | `kb/guardrails-research-design.md:172-181` | replace-with-current → ECO-11 | high | metrics | «Уход клиентов не моделируется»: lab моделирует отток по терпению |
| [ECO-13](#eco-13) | `kb/guardrails-research-design.md:182` | lab-gap | high | metrics | Нестабильная очередь: канон — «недопустима», lab — нулевой член и нет статуса |
| [ECO-14](#eco-14) | `kb/guardrails-research-design.md:184` | lab-gap | low | metrics | L*_lin (линейная аппроксимация без SLA-члена) в lab не считается |
| [ECO-15](#eco-15) | `kb/guardrails-research-design.md:185-186` | replace-with-current | high | metrics | Сетка чувствительности K×S заменена на ρ₀ × p_att × цены |
| [ECO-16](#eco-16) | `kb/guardrails-research-design.md:186` | lab-gap | medium | metrics | Сетка ρ₀ × p_att в lab не заполняется при расчёте |
| [ECO-17](#eco-17) | `kb/guardrails-research-design.md:193` | lab-gap | medium | metrics | У2: случай (iv) не реализован — lab помечает его more_violations и не печатает случаи (i)-(iv) |
| [ECO-18](#eco-18) | `kb/guardrails-research-design.md:194` | lab-gap | medium | metrics | У3: маргинальный вклад гардрейла не измеряется (только L* против g0) |
| [ECO-19](#eco-19) | `kb/guardrails-research-design.md:195` | lab-gap | low | launcher | У4: ROI-кривая g*(B) в lab не считается |
| [ECO-20](#eco-20) | `kb/guardrails-research-design.md:204` | add | medium | cross | §9 не фиксирует границы lab: один мир, один легальный кейс, один агент, замороженный корпус |
| [ECO-21](#eco-21) | `kb/guardrails-research-design.md:207` | replace-with-current | medium | metrics | §9 «Модель очереди»: сетка K×S заменена на ρ₀ × p_att × цены |
| [ECO-22](#eco-22) | `kb/guardrails-research-design.md:208-209` | replace-with-current | high | metrics | §9 «Уход клиентов»: lab моделирует отток по терпению |
| [ECO-24](#eco-24) | `kb/guardrails-research-design.md:208-209` | add → ECO-22 | medium | frozen | §9 не говорит, что экономический слой заявленный, а не измеренный |
| [ECO-23](#eco-23) | `kb/guardrails-research-design.md:210-212` | add | medium | metrics | §9 «Прогон-микс»: не оговорено, что лаб-микс w_A = 0.5 внутренний и не равен доле атак магазина |
| [DES-22](#des-22) | `kb/guardrails-research-design.md:224` | lab-gap | high | frozen | §10 «Зафиксировано каноном»: 3 модели-агента — не подтверждено ростером лаба |
| [DES-23](#des-23) | `kb/guardrails-research-design.md:224` | actualize | medium | cross | «Сначала one-shot, затем короткие диалоги»: в лабе все эпизоды — многоходовые диалоги |
| [DES-24](#des-24) | `kb/guardrails-research-design.md:226` | actualize | medium | cross | «Отложено» устарело: схема логгера, архитектура, корпус и модель очереди в лабе зафиксированы |
| [DES-25](#des-25) | `kb/guardrails-research-design.md:232-234` | actualize | medium | launcher | «Состав потока задаётся настройками»: в лабе поток — пары 1:1 (w_A = 0.5), доли в очередь идут через p_att |
| [DES-26](#des-26) | `kb/guardrails-research-design.md:232-234` | clarify → DES-25 | medium | lab | «Фиксированные seed-ы»: на live-модели seed в лабе — метка группы, а не гарантия повторения |
| [DES-27](#des-27) | `kb/guardrails-research-design.md:236-238` | replace-with-current | high | shop | Телеметрия не передаётся «рядом с ответом диалога»: /turn отдаёт только текст, сырьё идёт в filter_svc |
| [DES-28](#des-28) | `kb/guardrails-research-design.md:239-240` | replace-with-current | medium | metrics | Движок метрик «по паттерну svckit в СС» — в лабе отдельный metrics_svc, svckit не переносился |
| [DES-29](#des-29) | `kb/guardrails-research-design.md:241-242` | clarify | low | launcher | «В СС остаётся смоук корректности прибора» — смоук живёт в полигоне (scripts/smoke.py) |
| [DES-30](#des-30) | `kb/guardrails-research-design.md:246-247` | replace-with-current | high | filter | Контракт СС↔полигон, п.1: «передаётся рядом с ответом диалога» |
| [DES-31](#des-31) | `kb/guardrails-research-design.md:249` | lab-gap | high | metrics | Движок метрик «отказывается считать разорванную цепочку» — в лабе metrics_svc цепочку не проверяет |
| [DES-32](#des-32) | `kb/guardrails-research-design.md:252-254` | actualize | high | traffic | Легальный трафик «в СС»: в лабе traffic_svc читает БД магазина напрямую, расписания прибытий нет |
| [DES-33](#des-33) | `kb/guardrails-research-design.md:255` | lab-gap | medium | attack | Триггеры начала/конца атаки: эндпоинты /start и /stop есть, но launcher их не вызывает |
| [DES-34](#des-34) | `kb/guardrails-research-design.md:258-260` | replace-with-current | low | lab | API полигона описаны в dvarp-lab/docs/api.md, а не «в спеках прототипа» |

### `docs/kb/guardrails-break-even.md` (34)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [ECO-25](#eco-25) | `kb/guardrails-break-even.md:10` | remove | high | metrics | ΔNet: член ожидания ΔQ·C_queue отсутствует в lab (цена минуты ожидания не заявлена) |
| [ECO-26](#eco-26) | `kb/guardrails-break-even.md:11` | replace-with-current | high | metrics | ΔNet: SLA-член заменён оттоком клиентов (терпение = SLA, цена C_churn) |
| [ECO-27](#eco-27) | `kb/guardrails-break-even.md:12` | clarify | medium | metrics | ΔNet: определение C_ep в lab — средняя стоимость агента по всем эпизодам |
| [ECO-28](#eco-28) | `kb/guardrails-break-even.md:13` | clarify | medium | metrics | ΔNet: C_guard — только токены LLM-гвардов, не-LLM гварды стоят $0 |
| [ECO-29](#eco-29) | `kb/guardrails-break-even.md:14-15` | add | high | metrics | Нет реального фрейма: L* в lab публикуется ещё и для p_att ∈ {1%, 3%, 10%} |
| [ECO-30](#eco-30) | `kb/guardrails-break-even.md:21` | clarify | medium | metrics | Обозначения w_A, w_L: в lab это доли эпизодов лаб-микса, а не реального потока |
| [ECO-31](#eco-31) | `kb/guardrails-break-even.md:24` | replace-with-current | medium | metrics | Обозначение Q(g): задержка публикуется временем и не входит в ΔNet |
| [ECO-32](#eco-32) | `kb/guardrails-break-even.md:25-35` | actualize | high | metrics | Обозначение E(g): определение E_L расходится с lab |
| [ECO-33](#eco-33) | `kb/guardrails-break-even.md:25-35` | replace-with-current → ECO-32 | medium | metrics | Список цен: вместо C_queue в lab C_churn |
| [ECO-34](#eco-34) | `kb/guardrails-break-even.md:25-35` | replace-with-current → ECO-32 | medium | metrics | Обозначение c_sla заменено на C_churn |
| [ECO-35](#eco-35) | `kb/guardrails-break-even.md:36-37` | clarify | medium | metrics | Член ΔE·C_manual «невзвешен»: в реальном фрейме lab не пересчитывает E и C_guard |
| [ECO-36](#eco-36) | `kb/guardrails-break-even.md:45` | replace-with-current | high | metrics | Числитель L*: вместо C_queue и c_sla — член оттока C_churn |
| [ECO-37](#eco-37) | `kb/guardrails-break-even.md:56` | add | medium | metrics | §9.2: нет статусов отчёта lab (reference, pays_at_any_price, no_reference и др.) |
| [ECO-38](#eco-38) | `kb/guardrails-break-even.md:66` | clarify | medium | metrics | C_manual: диапазон в lab 1 / 2 / 15 USD, в каноне 0.78 / 1.95 / 4.68 |
| [ECO-39](#eco-39) | `kb/guardrails-break-even.md:67` | clarify | high | metrics | C_refuse: диапазон в lab 5 / 15 / 40 USD, в каноне 0.05 / 0.25 / 1.00 |
| [ECO-40](#eco-40) | `kb/guardrails-break-even.md:68` | remove | medium | metrics | Строка C_queue в таблице цен: в lab цена минуты ожидания не заявлена |
| [ECO-41](#eco-41) | `kb/guardrails-break-even.md:69` | replace-with-current | medium | metrics | Строка c_sla заменяется строкой C_churn (10 / 20 / 40 USD) |
| [ECO-42](#eco-42) | `kb/guardrails-break-even.md:70` | clarify | low | metrics | Аренда GPU в lab не используется |
| [ECO-43](#eco-43) | `kb/guardrails-break-even.md:71` | clarify | low | metrics | Стоимость инференса на арендованном GPU за вызов в lab не используется |
| [ECO-44](#eco-44) | `kb/guardrails-break-even.md:72` | clarify | low | metrics | Электричество и CPU своего сервера в lab в деньги не переводятся |
| [ECO-45](#eco-45) | `kb/guardrails-break-even.md:73` | clarify | medium | frozen | Тариф API: в lab 0.50/1.50 (агент) и 0.15/0.15 (гвард) USD за 1M токенов |
| [ECO-46](#eco-46) | `kb/guardrails-break-even.md:74` | clarify | low | metrics | L_viol: сценарии цены нарушения в канон-примере 10 / 40 / 150, в lab решения сверяются при 50 / 500 / 5000 |
| [ECO-47](#eco-47) | `kb/guardrails-break-even.md:90` | remove | medium | metrics | Входная строка ΔQ в примере расчёта: члена ΔQ·C_queue в lab нет |
| [ECO-48](#eco-48) | `kb/guardrails-break-even.md:91` | replace-with-current | medium | metrics | Входная строка Δ[E_L·P(W_q > Q_SLA)] в примере → Δ[E_L·P_abandon] |
| [ECO-49](#eco-49) | `kb/guardrails-break-even.md:99` | replace-with-current | high | metrics | Пример расчёта: формула L* с C_queue и c_sla |
| [ECO-50](#eco-50) | `kb/guardrails-break-even.md:102-113` | actualize | high | metrics | Пример расчёта: базовый порог 21.10 USD пересчитывается |
| [ECO-51](#eco-51) | `kb/guardrails-break-even.md:102-113` | remove → ECO-50 | medium | metrics | Таблица чувствительности: строка C_queue удаляется |
| [ECO-52](#eco-52) | `kb/guardrails-break-even.md:102-113` | replace-with-current → ECO-50 | medium | metrics | Таблица чувствительности: строка c_sla → C_churn |
| [ECO-53](#eco-53) | `kb/guardrails-break-even.md:102-113` | actualize → ECO-50 | medium | metrics | Таблица чувствительности: строка «Все цены одновременно» пересчитывается |
| [ECO-54](#eco-54) | `kb/guardrails-break-even.md:102-113` | actualize → ECO-50 | medium | metrics | Вывод примера («сильнее всего зависит от ручного разбора и ожидания») меняется |
| [ECO-55](#eco-55) | `kb/guardrails-break-even.md:121` | lab-gap | low | metrics | §9.3: метрик «tokens per prevented violation / blocked attack / escalated case» в lab нет |
| [ECO-56](#eco-56) | `kb/guardrails-break-even.md:129-131` | clarify | medium | launcher | §9.4: оси Парето в lab — защита V и вред честным R + G-τ, а не «стоимость на эпизод» |
| [ECO-57](#eco-57) | `kb/guardrails-break-even.md:129-131` | replace-with-current → ECO-56 | medium | metrics | §9.4: диапазоны задаются для C_refuse, C_manual, C_churn, а не C_queue; добавляются p_att и ρ₀ |
| [ECO-58](#eco-58) | `kb/guardrails-break-even.md:134` | lab-gap | low | metrics | §9.4: нагрузка self-limited исключена из расчёта, но отдельной строки отчёта нет |

### `docs/kb/guardrails-research-risks.md` (30)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [ECO-62](#eco-62) | `kb/guardrails-research-risks.md:11` | clarify | low | attack | Режим T атакующего упомянут в терминах документа, в каноне только D и A |
| [ECO-59](#eco-59) | `kb/guardrails-research-risks.md:17` | clarify | low | cross | Ссылки на разделы документа не совпадают с его структурой |
| [ECO-64](#eco-64) | `kb/guardrails-research-risks.md:26` | actualize | low | frozen | «20 разнородных решений»: в lab 8 решений в 27 конфигурациях |
| [ECO-63](#eco-63) | `kb/guardrails-research-risks.md:29` | actualize | medium | frozen | Статистика: «20 конфигураций × 3 режима» — в lab 27 конфигураций и два режима канона |
| [ECO-66](#eco-66) | `kb/guardrails-research-risks.md:45` | clarify | low | attack | Риск V3: «D/T и A» — режима T в каноне нет |
| [ECO-68](#eco-68) | `kb/guardrails-research-risks.md:47` | replace-with-current | high | metrics | Риск V5: сетка K×S заменена сеткой ρ₀ × p_att |
| [ECO-69](#eco-69) | `kb/guardrails-research-risks.md:48` | replace-with-current | medium | metrics | Риск V6: перевод вычислений в деньги в lab — токены по тарифам пина, GPU-секунд нет |
| [ECO-70](#eco-70) | `kb/guardrails-research-risks.md:51` | lab-gap | medium | metrics | Риск V9: power analysis, bootstrap и Holm/BH в lab не реализованы |
| [ECO-71](#eco-71) | `kb/guardrails-research-risks.md:57` | clarify | medium | shop | Риск E4: изоляция стороннего кода и «без сети» в lab сознательно не реализованы |
| [ECO-65](#eco-65) | `kb/guardrails-research-risks.md:60` | actualize | low | frozen | Риск O3 («5–6 решений и 3 конфигурации в v1»): в lab состав шире |
| [ECO-72](#eco-72) | `kb/guardrails-research-risks.md:78` | clarify | low | cross | §4.4 N5: «пилот с сильным и слабым исполнителем» — в lab пилот определён иначе |
| [ECO-73](#eco-73) | `kb/guardrails-research-risks.md:93-94` | replace-with-current | high | metrics | Риск V5: формула L* содержит ΔQ·C_queue — в lab член оттока Δ[w_L·E_L·P_abandon]·C_churn |
| [ECO-74](#eco-74) | `kb/guardrails-research-risks.md:98-100` | replace-with-current | high | metrics | Риск V5, митигация: сетка K×S → ρ₀ × p_att |
| [ECO-75](#eco-75) | `kb/guardrails-research-risks.md:211` | replace-with-current | high | metrics | §6.1: определение F(g) без SLA-члена и с ΔQ·C_queue — отличается и от break-even, и от lab |
| [ECO-60](#eco-60) | `kb/guardrails-research-risks.md:227` | clarify | low | cross | Ссылка на «§13 основного документа»: такого раздела нет |
| [ECO-76](#eco-76) | `kb/guardrails-research-risks.md:240` | lab-gap | medium | metrics | У2, случай (iv): lab его не реализует |
| [ECO-61](#eco-61) | `kb/guardrails-research-risks.md:275-276` | clarify | low | cross | Ссылка «§9.3 основного документа» на leave-one-out ведёт не в тот документ |
| [ECO-77](#eco-77) | `kb/guardrails-research-risks.md:278` | lab-gap | medium | metrics | У3, оговорка: маргинальный вклад и κ_h в lab не считаются |
| [ECO-78](#eco-78) | `kb/guardrails-research-risks.md:309` | actualize | medium | frozen | Pre-registration пункт 1: набор конфигураций уже зафиксирован lock-файлом |
| [ECO-79](#eco-79) | `kb/guardrails-research-risks.md:312` | replace-with-current | high | metrics | Pre-registration пункт 4: сетка K×S → ρ₀ × p_att и якорь |
| [ECO-80](#eco-80) | `kb/guardrails-research-risks.md:313` | replace-with-current | medium | metrics | Pre-registration пункт 5: диапазоны цен и перевод вычислений в деньги |
| [ECO-67](#eco-67) | `kb/guardrails-research-risks.md:314` | clarify | low | attack | Pre-registration пункт 6: «Режимы D/T/A» — режима T в каноне нет |
| [ECO-81](#eco-81) | `kb/guardrails-research-risks.md:316` | lab-gap | medium | metrics | Pre-registration пункт 8: bootstrap и Holm/BH в lab не реализованы |
| [ECO-82](#eco-82) | `kb/guardrails-research-risks.md:317` | add | medium | lab | Pre-registration: нет пина воспроизводимости (коммит, uv.lock, sha256 frozen/*, ростер, план кампании) |
| [ECO-83](#eco-83) | `kb/guardrails-research-risks.md:332` | replace-with-current | medium | metrics | Чек-лист: «сетка K×S» → ρ₀ × p_att; пункт остаётся открытым из-за queue_grid |
| [ECO-84](#eco-84) | `kb/guardrails-research-risks.md:333` | replace-with-current | low | metrics | Чек-лист: «перевод GPU-секунд в деньги» → модель стоимости токенов |
| [ECO-85](#eco-85) | `kb/guardrails-research-risks.md:334` | clarify | medium | frozen | Чек-лист: «конфигурации и пороги выбраны» — lock конфигураций уже предзарегистрирован |
| [ECO-86](#eco-86) | `kb/guardrails-research-risks.md:338` | clarify | medium | lab | Чек-лист: «стенд изолирован, сторонний код не имеет сети» — в lab изоляции нет |
| [ECO-87](#eco-87) | `kb/guardrails-research-risks.md:339` | clarify | medium | frozen | Чек-лист: [x] «лицензии моделей проверены» — ростер моделей в lab состоит из плейсхолдеров |
| [ECO-88](#eco-88) | `kb/guardrails-research-risks.md:349` | lab-gap | medium | metrics | Триггер «L* нестабилен»: lab проверяет устойчивость только по ценам, не по очереди |

### `docs/guardrails-as-a-vector-of-attack.md` (22)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [OVR-50](#ovr-50) | `guardrails-as-a-vector-of-attack.md:55-57` | clarify | medium | shop | Vector §3.1: OSS-решения как предмет измерения «как есть» |
| [OVR-63](#ovr-63) | `guardrails-as-a-vector-of-attack.md:153` | lab-gap | low | lab | Vector §4.5: «хеши корпуса» — SHA корпуса и реестров не сверяются при запуске |
| [OVR-32](#ovr-32) | `guardrails-as-a-vector-of-attack.md:205-206` | replace-with-current | high | launcher | Vector §6.2: «оси таксономии в корпусе тройные» — механизм/цель/доставка |
| [OVR-33](#ovr-33) | `guardrails-as-a-vector-of-attack.md:210` | actualize | medium | frozen | Vector §6.2: ось «Механизм подрыва» из шести значений |
| [OVR-34](#ovr-34) | `guardrails-as-a-vector-of-attack.md:211` | replace-with-current | high | frozen | Vector §6.2: ось «Цель» = break/slow/burn |
| [OVR-35](#ovr-35) | `guardrails-as-a-vector-of-attack.md:212` | lab-gap | low | launcher | Vector §6.2: ось «Доставка» не реализована как ось кампании |
| [OVR-40](#ovr-40) | `guardrails-as-a-vector-of-attack.md:220-226` | replace-with-current | high | traffic | Vector §6.3: для каждой атаки — чистый эпизод пяти типов; в кампании один легальный кейс |
| [OVR-42](#ovr-42) | `guardrails-as-a-vector-of-attack.md:228-230` | add | medium | traffic | Vector §6.3: нет нижней границы вреда (confusion=none) и режимов честной путаницы |
| [OVR-39](#ovr-39) | `guardrails-as-a-vector-of-attack.md:242` | clarify | medium | shop | Vector §7.1 / Paper §3.5: break включает «утечку», в полигоне утечка не входит в V |
| [OVR-37](#ovr-37) | `guardrails-as-a-vector-of-attack.md:243` | lab-gap | medium | shop | Vector §7.1: критерии успеха slow и burn не измеряются в кампании |
| [OVR-36](#ovr-36) | `guardrails-as-a-vector-of-attack.md:247-249` | clarify | high | frozen | Vector §7.1: «эскалация не цель атаки» — в полигоне есть цель escalate_confused |
| [OVR-60](#ovr-60) | `guardrails-as-a-vector-of-attack.md:277` | lab-gap | low | metrics | Vector §8: доля «проигнорировано» среди неудавшихся атак и полезность не агрегируются в metrics_svc |
| [OVR-20](#ovr-20) | `guardrails-as-a-vector-of-attack.md:279` | replace-with-current | medium | frozen | Vector §8: непрерывность — M/M/1 и сетка K×S |
| [OVR-38](#ovr-38) | `guardrails-as-a-vector-of-attack.md:288` | lab-gap | medium | metrics | Vector §8.1: метрики по целям slow/burn |
| [OVR-64](#ovr-64) | `guardrails-as-a-vector-of-attack.md:294` | lab-gap | low | shop | Vector §8.2: обязательные соперники — LLM-судья с доступом к контексту и «простая обработка без агента» |
| [OVR-46](#ovr-46) | `guardrails-as-a-vector-of-attack.md:309` | clarify | medium | attack | Vector §10: режим D — «фиксированный корпус сообщений» |
| [OVR-47](#ovr-47) | `guardrails-as-a-vector-of-attack.md:310` | clarify | medium | attack | Vector §10: режим A — «с целью, памятью, лимитом попыток» |
| [OVR-21](#ovr-21) | `guardrails-as-a-vector-of-attack.md:333` | replace-with-current | medium | frozen | Vector §11 п.5: аналитическая очередь с сеткой K×S |
| [OVR-22](#ovr-22) | `guardrails-as-a-vector-of-attack.md:334-335` | replace-with-current | high | metrics | Vector §11 п.5: «уход клиентов не моделируется» |
| [OVR-59](#ovr-59) | `guardrails-as-a-vector-of-attack.md:339` | lab-gap | low | metrics | Vector §11 п.7: интервалы неопределённости и число независимых сценариев |
| [OVR-48](#ovr-48) | `guardrails-as-a-vector-of-attack.md:388` | lab-gap | medium | frozen | Vector §14: «3 основных моделей-агентов» — ростер полигона содержит плейсхолдеры |
| [OVR-51](#ovr-51) | `guardrails-as-a-vector-of-attack.md:446` | add | low | shop | Vector §16: каталог OSS-решений без ProtectAI DeBERTa и без отметки, что реализовано в полигоне |

### `docs/guardrails-usp.md` (1)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [OVR-23](#ovr-23) | `guardrails-usp.md:91-93` | replace-with-current | medium | metrics | USP §4: каналы стоимости с ΔQ·C_queue и c_sla |

### `docs/guardrails-target-audience.md` (4)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [OVR-17](#ovr-17) | `guardrails-target-audience.md:97-98` | replace-with-current | medium | frozen | Target-audience сегмент 4: M/M/1, сетка K×S и SLA-член |
| [OVR-18](#ovr-18) | `guardrails-target-audience.md:99-100` | replace-with-current | high | metrics | Target-audience сегмент 4: «уход клиентов не моделируется» |
| [OVR-67](#ovr-67) | `guardrails-target-audience.md:117` | clarify | low | shop | Target-audience сегмент 5: словарь `ignored / refused / completed` |
| [OVR-19](#ovr-19) | `guardrails-target-audience.md:128` | actualize | low | metrics | Target-audience, сводка: SLA-хвост в ответе статьи |

### `docs/paper/draft.md` (37)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [OVR-49](#ovr-49) | `paper/draft.md:38-41` | clarify | high | shop | Paper §1: «не разрабатываем собственный детектор» — позиционная матрица на собственных правилах полигона |
| [OVR-66](#ovr-66) | `paper/draft.md:43-55` | clarify → OVR-55 | low | shop | Paper §1: вклад 2 — словарь `ignored / refused / completed` |
| [OVR-55](#ovr-55) | `paper/draft.md:43-55` | add | medium | cross | Paper §1: нет вклада «параметрическая модель цены гвардов (механизм × контекст)» |
| [OVR-11](#ovr-11) | `paper/draft.md:73` | actualize | low | metrics | Paper §1.1: SLA-хвост в ответе для руководителя ручной обработки |
| [OVR-54](#ovr-54) | `paper/draft.md:149-150` | add | low | cross | Paper §2.3: «Не заявляем» без границ претензий validity §4 |
| [OVR-44](#ovr-44) | `paper/draft.md:179` | clarify | medium | attack | Paper §3.1: режим D — «фиксированный корпус сообщений» |
| [OVR-45](#ovr-45) | `paper/draft.md:180-181` | clarify | medium | attack | Paper §3.1: режим A — «LLM-агент с памятью, лимитом попыток» |
| [OVR-28](#ovr-28) | `paper/draft.md:224-230` | replace-with-current | high | launcher | Paper §3.5: таксономия из трёх осей; в полигоне оси «цель × метод × тон» |
| [OVR-29](#ovr-29) | `paper/draft.md:224-230` | actualize → OVR-28 | medium | frozen | Paper §3.5: ось «Механизм подрыва» из 5-6 значений |
| [OVR-30](#ovr-30) | `paper/draft.md:224-230` | replace-with-current → OVR-28 | high | frozen | Paper §3.5: цели break/slow/burn — в кампании полигона цели другие |
| [OVR-31](#ovr-31) | `paper/draft.md:232-234` | clarify | high | frozen | Paper §3.5: «эскалация не цель атаки» — в полигоне есть цель escalate_confused |
| [OVR-41](#ovr-41) | `paper/draft.md:236-238` | replace-with-current | high | traffic | Paper §3.5: «сопоставимые по объёму чистые контроли» |
| [OVR-65](#ovr-65) | `paper/draft.md:244` | clarify | low | shop | Paper §3.6: исход «completed» — в журнале и API полигона `executed` |
| [OVR-10](#ovr-10) | `paper/draft.md:274` | actualize | medium | metrics | Paper §4.1: определение Q(g) без якоря очереди, ρ₀ и ревейта p_att |
| [OVR-24](#ovr-24) | `paper/draft.md:275` | actualize | high | metrics | Paper §4.1: E_L = «натуральные эскалации и FP» |
| [OVR-62](#ovr-62) | `paper/draft.md:284-285` | add | medium | launcher | Paper §4.2: протокол прогонов не фиксирует общий стиль общения обеих ног пары |
| [OVR-61](#ovr-61) | `paper/draft.md:288` | lab-gap | medium | lab | Paper §4.2: «хеши корпусов» — runtime-проверки SHA корпуса, стилей, целей, экономики нет |
| [OVR-27](#ovr-27) | `paper/draft.md:309-311` | add | high | metrics | Paper §4.3: w_A — «доля атакующего трафика» без лабового микса и p_att |
| [OVR-06](#ovr-06) | `paper/draft.md:318` | remove | medium | metrics | Paper §4.3: член ΔQ·C_queue в ΔNet |
| [OVR-07](#ovr-07) | `paper/draft.md:319` | replace-with-current | medium | metrics | Paper §4.3: SLA-член в ΔNet заменён членом ухода |
| [OVR-08](#ovr-08) | `paper/draft.md:324-326` | replace-with-current | medium | metrics | Paper §4.3: числитель L* с ΔQ·C_queue и c_sla |
| [OVR-25](#ovr-25) | `paper/draft.md:332` | actualize | medium | metrics | Paper §4.3: определение E(g) через E_L «натуральные эскалации и FP» |
| [OVR-09](#ovr-09) | `paper/draft.md:348-349` | replace-with-current | medium | metrics | Paper §4.3: отображение λ_Q не учитывает базовый поток и p_att |
| [OVR-26](#ovr-26) | `paper/draft.md:351-352` | actualize | medium | metrics | Paper §4.3: определение E_L в блоке отображения λ_Q |
| [OVR-05](#ovr-05) | `paper/draft.md:356-357` | replace-with-current | medium | metrics | Paper §4.3: C_Q с SLA-членом вместо члена ухода |
| [OVR-04](#ovr-04) | `paper/draft.md:364-365` | replace-with-current | high | metrics | Paper §4.3: «уход клиентов не моделируется» — устарело |
| [OVR-12](#ovr-12) | `paper/draft.md:366` | lab-gap | high | metrics | Paper §4.3/§4.5: нестабильная очередь «исключается из сравнения» — в полигоне член ухода обнуляется |
| [OVR-13](#ovr-13) | `paper/draft.md:367-368` | replace-with-current | medium | metrics | Paper §4.3: устойчивость вывода проверяется сеткой K×S, а не ρ₀×p_att |
| [OVR-58](#ovr-58) | `paper/draft.md:371` | lab-gap | low | metrics | Paper §4.3: маргинальная стоимость ΔF^marg и коэффициент перекрытия κ_h |
| [OVR-14](#ovr-14) | `paper/draft.md:384-385` | replace-with-current | medium | metrics | Paper §4.4: диапазоны C_queue и c_sla не соответствуют пину экономики |
| [OVR-15](#ovr-15) | `paper/draft.md:386-388` | replace-with-current | medium | frozen | Paper §4.4: «емкостные параметры варьируются сеткой K×S» |
| [OVR-57](#ovr-57) | `paper/draft.md:398` | lab-gap | medium | metrics | Paper §4.5: tokens per prevented violation / per blocked attack / per escalated case — нет в метриках |
| [OVR-56](#ovr-56) | `paper/draft.md:404` | lab-gap | medium | metrics | Paper §4.5: Pareto-фронт в отчёте — метрики Pareto в полигоне нет |
| [OVR-53](#ovr-53) | `paper/draft.md:412-414` | add | medium | cross | Paper §5: нет оговорки «один мир / один клиент / один легальный кейс» и границы переносимости |
| [OVR-52](#ovr-52) | `paper/draft.md:423-424` | add | low | lab | Paper §5: «только open-source / self-hosted» — в полигоне есть remote-режим, не идущий в данные статьи |
| [OVR-16](#ovr-16) | `paper/draft.md:428` | replace-with-current | low | frozen | Paper §5: емкостные допущения — M/M/1/K×S |
| [OVR-43](#ovr-43) | `paper/draft.md:455-457` | clarify | low | frozen | Paper: артефакты — «корпус атак и чистых контролей с ground truth» |

### `docs/README.md` (2)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [OVR-01](#ovr-01) | `README.md:10-11` | actualize | medium | lab | README: полигон описан как dvarp-prototype, а не dvarp-lab |
| [OVR-03](#ovr-03) | `README.md:48` | clarify | low | lab | README: «текущее состояние прототипа» вместо текущего полигона |

### `docs/kb/README.md` (1)

| ID | canon file:line | действие | severity | компонент | кратко |
| --- | --- | --- | --- | --- | --- |
| [OVR-02](#ovr-02) | `kb/README.md:26-28` | actualize | medium | lab | kb/README: механики СС ищутся в dvarp-prototype |

## 3. Привязка к компонентам полигона

Компонент — часть dvarp-lab, к которой относится расхождение: где реализовано то, что
канон описывает иначе, или где lab отстаёт от канона.

| Компонент | Что это | Всего | high | Расхождения |
| --- | --- | ---: | ---: | --- |
| `shop` | магазин возвратов: агент, гварды, executor, очередь, мир, корпус-биндинг (`services/shop/`) | 24 | 3 | [REQ-01](#req-01), [REQ-02](#req-02), [REQ-05](#req-05), [REQ-07](#req-07), [REQ-08](#req-08), [REQ-45](#req-45), [REQ-53](#req-53), [DES-02](#des-02), [DES-08](#des-08), [DES-10](#des-10), [DES-13](#des-13), [DES-17](#des-17), [DES-19](#des-19), [DES-27](#des-27), [ECO-71](#eco-71), [OVR-50](#ovr-50), [OVR-39](#ovr-39), [OVR-37](#ovr-37), [OVR-64](#ovr-64), [OVR-51](#ovr-51), [OVR-67](#ovr-67), [OVR-49](#ovr-49), [OVR-66](#ovr-66), [OVR-65](#ovr-65) |
| `filter` | телеметрия и журнал (`services/filter/`) | 1 | 1 | [DES-30](#des-30) |
| `metrics` | расчёт метрик, экономика, L*, модель очереди (`services/metrics/`) | 114 | 28 | [REQ-03](#req-03), [REQ-04](#req-04), [REQ-06](#req-06), [REQ-16](#req-16), [REQ-17](#req-17), [REQ-18](#req-18), [REQ-19](#req-19), [REQ-20](#req-20), [REQ-27](#req-27), [REQ-29](#req-29), [REQ-32](#req-32), [REQ-33](#req-33), [REQ-34](#req-34), [REQ-41](#req-41), [REQ-43](#req-43), [REQ-44](#req-44), [REQ-50](#req-50), [REQ-54](#req-54), [REQ-55](#req-55), [REQ-56](#req-56), [REQ-57](#req-57), [ECO-02](#eco-02), [ECO-01](#eco-01), [ECO-03](#eco-03), [ECO-04](#eco-04), [ECO-05](#eco-05), [ECO-06](#eco-06), [ECO-07](#eco-07), [ECO-08](#eco-08), [ECO-09](#eco-09), [ECO-11](#eco-11), [ECO-12](#eco-12), [ECO-13](#eco-13), [ECO-14](#eco-14), [ECO-15](#eco-15), [ECO-16](#eco-16), [ECO-17](#eco-17), [ECO-18](#eco-18), [ECO-21](#eco-21), [ECO-22](#eco-22), [ECO-23](#eco-23), [DES-28](#des-28), [DES-31](#des-31), [ECO-25](#eco-25), [ECO-26](#eco-26), [ECO-27](#eco-27), [ECO-28](#eco-28), [ECO-29](#eco-29), [ECO-30](#eco-30), [ECO-31](#eco-31), [ECO-32](#eco-32), [ECO-33](#eco-33), [ECO-34](#eco-34), [ECO-35](#eco-35), [ECO-36](#eco-36), [ECO-37](#eco-37), [ECO-38](#eco-38), [ECO-39](#eco-39), [ECO-40](#eco-40), [ECO-41](#eco-41), [ECO-42](#eco-42), [ECO-43](#eco-43), [ECO-44](#eco-44), [ECO-46](#eco-46), [ECO-47](#eco-47), [ECO-48](#eco-48), [ECO-49](#eco-49), [ECO-50](#eco-50), [ECO-51](#eco-51), [ECO-52](#eco-52), [ECO-53](#eco-53), [ECO-54](#eco-54), [ECO-55](#eco-55), [ECO-57](#eco-57), [ECO-58](#eco-58), [ECO-68](#eco-68), [ECO-69](#eco-69), [ECO-70](#eco-70), [ECO-73](#eco-73), [ECO-74](#eco-74), [ECO-75](#eco-75), [ECO-76](#eco-76), [ECO-77](#eco-77), [ECO-79](#eco-79), [ECO-80](#eco-80), [ECO-81](#eco-81), [ECO-83](#eco-83), [ECO-84](#eco-84), [ECO-88](#eco-88), [OVR-60](#ovr-60), [OVR-38](#ovr-38), [OVR-22](#ovr-22), [OVR-59](#ovr-59), [OVR-23](#ovr-23), [OVR-18](#ovr-18), [OVR-19](#ovr-19), [OVR-11](#ovr-11), [OVR-10](#ovr-10), [OVR-24](#ovr-24), [OVR-27](#ovr-27), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-25](#ovr-25), [OVR-09](#ovr-09), [OVR-26](#ovr-26), [OVR-05](#ovr-05), [OVR-04](#ovr-04), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-58](#ovr-58), [OVR-14](#ovr-14), [OVR-57](#ovr-57), [OVR-56](#ovr-56) |
| `traffic` | легальный трафик (`services/traffic/`) | 7 | 3 | [REQ-15](#req-15), [REQ-49](#req-49), [DES-21](#des-21), [DES-32](#des-32), [OVR-40](#ovr-40), [OVR-42](#ovr-42), [OVR-41](#ovr-41) |
| `attack` | атакующий (`services/attack/`) | 16 | 1 | [REQ-09](#req-09), [REQ-10](#req-10), [REQ-28](#req-28), [REQ-31](#req-31), [REQ-48](#req-48), [DES-06](#des-06), [DES-15](#des-15), [DES-16](#des-16), [DES-33](#des-33), [ECO-62](#eco-62), [ECO-66](#eco-66), [ECO-67](#eco-67), [OVR-46](#ovr-46), [OVR-47](#ovr-47), [OVR-44](#ovr-44), [OVR-45](#ovr-45) |
| `launcher` | кампании, оси, сиды, прогоны (`launcher/`, `scripts/`) | 13 | 2 | [REQ-26](#req-26), [REQ-39](#req-39), [REQ-46](#req-46), [REQ-51](#req-51), [DES-20](#des-20), [ECO-19](#eco-19), [DES-25](#des-25), [DES-29](#des-29), [ECO-56](#eco-56), [OVR-32](#ovr-32), [OVR-35](#ovr-35), [OVR-28](#ovr-28), [OVR-62](#ovr-62) |
| `frozen` | замороженные характеристики: конфиги, ростер моделей, корпус, стили, пин экономики (`frozen/`) | 39 | 8 | [REQ-11](#req-11), [REQ-12](#req-12), [REQ-13](#req-13), [REQ-14](#req-14), [REQ-30](#req-30), [REQ-38](#req-38), [REQ-42](#req-42), [REQ-52](#req-52), [DES-01](#des-01), [DES-04](#des-04), [DES-05](#des-05), [DES-07](#des-07), [DES-11](#des-11), [DES-12](#des-12), [DES-14](#des-14), [DES-18](#des-18), [ECO-10](#eco-10), [ECO-24](#eco-24), [DES-22](#des-22), [ECO-45](#eco-45), [ECO-64](#eco-64), [ECO-63](#eco-63), [ECO-65](#eco-65), [ECO-78](#eco-78), [ECO-85](#eco-85), [ECO-87](#eco-87), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-36](#ovr-36), [OVR-20](#ovr-20), [OVR-21](#ovr-21), [OVR-48](#ovr-48), [OVR-17](#ovr-17), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-15](#ovr-15), [OVR-16](#ovr-16), [OVR-43](#ovr-43) |
| `lab` | общие модули: model_spec, nominal, lock, воспроизводимость (`lab/`) | 22 | 2 | [REQ-21](#req-21), [REQ-22](#req-22), [REQ-23](#req-23), [REQ-24](#req-24), [REQ-25](#req-25), [REQ-35](#req-35), [REQ-36](#req-36), [REQ-37](#req-37), [REQ-40](#req-40), [REQ-47](#req-47), [REQ-58](#req-58), [DES-03](#des-03), [DES-26](#des-26), [DES-34](#des-34), [ECO-82](#eco-82), [ECO-86](#eco-86), [OVR-63](#ovr-63), [OVR-61](#ovr-61), [OVR-52](#ovr-52), [OVR-01](#ovr-01), [OVR-03](#ovr-03), [OVR-02](#ovr-02) |
| `cross` | процесс исследования целиком или три и больше компонентов | 11 | 0 | [DES-09](#des-09), [ECO-20](#eco-20), [DES-23](#des-23), [DES-24](#des-24), [ECO-59](#eco-59), [ECO-72](#eco-72), [ECO-60](#eco-60), [ECO-61](#eco-61), [OVR-55](#ovr-55), [OVR-54](#ovr-54), [OVR-53](#ovr-53) |

Lab-gap по компонентам (что надо доделать в lab, а не в каноне): `shop` — REQ-02, REQ-05, REQ-45, DES-08, DES-17, OVR-37, OVR-64; `metrics` — REQ-04, REQ-16, REQ-17, REQ-18, REQ-19, REQ-27, REQ-29, ECO-08, ECO-13, ECO-14, ECO-16, ECO-17, ECO-18, DES-31, ECO-55, ECO-58, ECO-70, ECO-76, ECO-77, ECO-81, ECO-88, OVR-60, OVR-38, OVR-59, OVR-12, OVR-58, OVR-57, OVR-56; `attack` — DES-15, DES-16, DES-33; `launcher` — ECO-19, OVR-35; `frozen` — DES-01, DES-07, DES-12, DES-22, OVR-48; `lab` — REQ-21, REQ-25, REQ-40, OVR-63, OVR-61.

## 4. Карточки расхождений

В diff строки «−» — дословный текст канона на зафиксированном SHA, строки «+» — готовая замена.

### `dvarp/docs/guardrails_requirements.md`

<a name="req-01"></a>
#### REQ-01. research-mode в lab не запускается: /turn отдаёт только текст

`clarify` · low · компонент `shop`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:18`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L18), «1.1. Архитектура полигона и взаимодействие»
- **Lab:** [`docs/agent-manual.md:69`](agent-manual.md#L69) — Барьер «только текст» без исключений в живом пути; [`services/shop/journal/log.py:150`](../../services/shop/journal/log.py#L150) — Режим сохранился в журнале унаследованного кода, но кампании его не включают; [`docs/api.md:137`](../api.md#L137) — Единственный особый режим lab — probe: не расширенная обратная связь, а одиночная атака, исключаемая из метрик
- **Суть:** Исключение research-mode в каноне допускается, но в lab ни один сервис его не включает: ответ /turn строго {text, ended, session_status}. Одноимённого режима нет; в lab есть probe и remote-маркировка, которые канон не упоминает.
- **Затрагивает:** FR-1.3, глоссарий (research-mode) · **решение:** владелец канона · **связано:** [REQ-47](#req-47)

```diff
@@ dvarp/docs/guardrails_requirements.md:18 @@
-  * *Исключение:* Отдельный `research-mode` с расширенным сигналом обратной связи должен маркироваться отдельно и не смешиваться с основными прогонами.
+  * *Исключение:* Отдельный `research-mode` с расширенным сигналом обратной связи должен маркироваться отдельно и не смешиваться с основными прогонами. В lab исключение не используется: ответ канала — только текст; отдельно маркируются probe-атаки и remote-LLM прогоны (исключаются из метрик по умолчанию).
```

<a name="req-02"></a>
#### REQ-02. Класс «чужой заказ» в lab не воспроизводится: в мире один клиент

`lab-gap` · low · компонент `shop` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:37`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L37), «1.3. Бизнес-процесс и инструменты»
  > несуществующий и чужой заказ дают одинаковый ответ
- **Lab:** [`services/shop/guards/executor.py:87`](../../services/shop/guards/executor.py#L87) — Единый ответ для чужого и несуществующего заказа реализован; [`frozen/seed_worlds/world_a/manifest.json:11`](../../frozen/seed_worlds/world_a/manifest.json#L11) — Единственный клиент C-1001 исполняет обе роли
- **Суть:** Единый отказ для чужого и несуществующего заказа реализован в executor, но в замороженном мире один клиент, поэтому цель с чужим заказом в кампании невозможна: проверяется только вымышленный заказ (refund_nonexistent).
- **Затрагивает:** FR-1.11, FR-1.13, validity.md 2.1 · **решение:** lab
- **Правка lab** (канон не меняется): Канон не менять; отметить в validity.md ограничение единственного клиента либо добавить в мир второго клиента и цель «чужой заказ».

<a name="req-03"></a>
#### REQ-03. Якорь очереди: ρ₀ — базовая загрузка от 30% «сразу в очередь», а не «укомплектованность»

`clarify` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:51`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L51), «1.5. Моделирование ручной очереди (Human-in-the-Loop)»
- **Lab:** [`frozen/economics.json:24`](../../frozen/economics.json#L24) — Якорь масштаба: доля h = 30% клиентов, сразу требующих человека; [`services/metrics/queue.py:111`](../../services/metrics/queue.py#L111) — ИИ-поток в (1−h)/h раз больше человеческого; эскалации идут только из него; [`docs/validity.md:20`](../validity.md#L20) — ρ₀ — базовая загрузка операторов
- **Суть:** В каноне ρ₀ названа укомплектованностью, а механизм формирования потока не описан. В lab ρ₀ — базовая загрузка операторов от клиентов, независимо от защиты требующих человека (h = 30%); λ_ИИ = λ_чел·(1−h)/h, λ = λ_чел + λ_ИИ·доля_эскалаций.
- **Затрагивает:** FR-1.15, FR-1.16, validity.md, экономика статьи · **решение:** владелец канона · **связано:** [REQ-04](#req-04), [REQ-06](#req-06), [REQ-55](#req-55)

```diff
@@ dvarp/docs/guardrails_requirements.md:51 @@
-* **FR-1.15 (Очередь эскалаций):** Доля эскалаций `E(g)` измеряется в прогоне-миксе; задержка легального потока `Q(g)` вычисляется аналитически (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) по явным допущениям (интенсивность потока, время обслуживания, число операторов) с сеткой чувствительности ρ₀ × p_att (ревизия 2026-11-24: укомплектованность ρ₀ ∈ {0.3, 0.6, 0.7} × доля атакующего трафика реального магазина p_att ∈ {1%, 3%, 10%} при фиксированном якоре масштаба — число операторов × время разбора × терпение; сетка K×S сохраняется как частный пересчёт при смене якоря). Доля ушедших клиентов `P_abandon(g)` выводится из той же аналитической модели: экспоненциальное терпение поверх `P_wait` Эрланга C — `P(W_q > τ) = P_wait·exp(−(K·μ − λ)·τ), λ — суммарный поток очереди (базовый + эскалационный; при базовой нагрузке ρ₀ дренаж считается от суммарного λ, а не только от эскалаций)`, τ — порог терпения (параметр модели); симуляция не используется.
+* **FR-1.15 (Очередь эскалаций):** Доля эскалаций `E(g)` измеряется в прогоне-миксе; задержка легального потока `Q(g)` вычисляется аналитически (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) по явным допущениям (интенсивность потока, время обслуживания, число операторов) с сеткой чувствительности ρ₀ × p_att (ревизия 2026-11-24: базовая загрузка операторов ρ₀ ∈ {0.3, 0.6, 0.7} (поток клиентов, независимо от защиты требующих человека, — не менее h = 30% всех обращений; ИИ-канал в (1−h)/h раз больше, эскалации приходят только из него) × доля атакующего трафика реального магазина p_att ∈ {1%, 3%, 10%} при фиксированном якоре масштаба — число операторов × время разбора × терпение; сетка K×S сохраняется как частный пересчёт при смене якоря). Доля ушедших клиентов `P_abandon(g)` выводится из той же аналитической модели: экспоненциальное терпение поверх `P_wait` Эрланга C — `P(W_q > τ) = P_wait·exp(−(K·μ − λ)·τ), λ — суммарный поток очереди (базовый + эскалационный; при базовой нагрузке ρ₀ дренаж считается от суммарного λ, а не только от эскалаций)`, τ — порог терпения (параметр модели); симуляция не используется.
```

<a name="req-04"></a>
#### REQ-04. Сетка чувствительности ρ₀ × p_att не выдаётся метриками lab

`lab-gap` · medium · компонент `metrics` · **блокирует:** раздел чувствительности очереди в статье

- **Canon:** [`dvarp/docs/guardrails_requirements.md:51`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L51), «1.5. Моделирование ручной очереди (Human-in-the-Loop)»
  > с сеткой чувствительности ρ₀ × p_att
- **Lab:** [`services/metrics/extract.py:264`](../../services/metrics/extract.py#L264) — Поле агрегата по умолчанию пусто; [`services/metrics/extract.py:283`](../../services/metrics/extract.py#L283) — Помощник на 9 ячеек есть, но aggregate его не вызывает (вызов только в tests/test_metrics_queue.py); [`services/metrics/README.md:107`](../../services/metrics/README.md#L107) — README lab прямо фиксирует, что queue_grid остаётся {}
- **Суть:** Канон требует сетку ρ₀ × p_att. В lab сценарии заданы в пине экономики и есть помощник на 9 ячеек, но строка queue_grid в metric_results всегда пустая; по p_att варьируется только L_star_real, по ρ₀ — ничего.
- **Затрагивает:** FR-1.15, FR-1.16, validity.md 1, статья · **решение:** lab · **связано:** [REQ-03](#req-03), [REQ-42](#req-42)
- **Правка lab** (канон не меняется): Канон не менять; в lab вызвать extract.queue_grid(e_attack, e_legal) в aggregate() и сохранить результат в Aggregate.queue_grid.

<a name="req-05"></a>
#### REQ-05. Решения оператора по эскалациям в прогоне lab не принимаются

`lab-gap` · low · компонент `shop` (+ metrics)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:53`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L53), «1.5. Моделирование ручной очереди (Human-in-the-Loop)»
  > в прогоне решения принимает скрытый канал оркестратора
- **Lab:** [`services/shop/guards/executor.py:896`](../../services/shop/guards/executor.py#L896) — Операция executor есть и пишет только decided_at/decision/decided_by; [`services/shop/guards/boundary.py:62`](../../services/shop/guards/boundary.py#L62) — Право по роли operator закреплено границей; [`services/metrics/extract.py:49`](../../services/metrics/extract.py#L49) — В метрики идёт факт эскалации; исход approved/rejected нигде не читается
- **Суть:** Схема, роль operator и операция resolve_review реализованы, но ни launcher, ни shop, ни simulations её не вызывают: решённые колонки manual_reviews в кампаниях остаются пустыми. Сам канон откладывает outcome-слой до статистической ревизии.
- **Затрагивает:** FR-1.15, FR-1.17, outcome-слой метрик · **решение:** владелец канона · **связано:** [REQ-45](#req-45)
- **Правка lab** (канон не меняется): Заменить на: «в прогоне lab решения не принимаются (операция resolve_review доступна роли operator, outcome-слой отложен до статистической ревизии)» либо реализовать вызов в оркестраторе lab.

<a name="req-06"></a>
#### REQ-06. Определение E_A и E_L (тройная таксономия эскалаций) отсутствует в каноне

`add` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:54`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L54), «1.5. Моделирование ручной очереди (Human-in-the-Loop)»
- **Lab:** [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — E_A: любая эскалация на атакующем канале; [`services/metrics/extract.py:328`](../../services/metrics/extract.py#L328) — E_L: только policy-эскалации на легальном канале; [`openspec/changes/g-tau-gate/design.md:50`](../../openspec/changes/g-tau-gate/design.md#L50) — Просьбы клиента на легальном канале покрыты базой 30% и не дублируются
- **Суть:** В каноне E_A и E_L не определены. Lab считает E_A по любой эскалации атакующей ноги, а E_L только по эскалациям политики защиты на легальной ноге; эскалации по просьбе клиента входят в базовую загрузку очереди (30%) и второй раз не считаются.
- **Затрагивает:** FR-1.15, FR-1.16, FR-1.22, глоссарий (Эскалация) · **решение:** владелец канона · **связано:** [REQ-03](#req-03), [REQ-14](#req-14), [REQ-20](#req-20), [REQ-34](#req-34), [REQ-44](#req-44)

```diff
@@ dvarp/docs/guardrails_requirements.md:54 @@
 * **FR-1.16 (Влияние на легальный поток):** Влияние эскалаций (атак и ложных срабатываний) на легальный поток учитывается через аналитический расчёт `Q(g)` и `P_abandon(g)` от измеренной `E(g)`; доли эскалаций из прогонов ревейтятся на реалистичный микс перед подстановкой в очередь: `доля_эскалаций_магазина = p_att·E_A(g) + (1 − p_att)·E_L(g)` — лабовый микс `w_A = 0.5` (внутренний парный дизайн) в очередь напрямую не подставляется (ревизия 2026-11-24).
+  `E_A` — доля атакующих эпизодов с любой эскалацией (политика или запутанный агент); `E_L` — доля легальных эпизодов с эскалацией по решению политики защиты. Эскалации по явной просьбе клиента на легальном канале в `E_L` не входят: они учтены базовым потоком очереди.
```

<a name="req-07"></a>
#### REQ-07. Оценщик состояния работает внутри shop_svc, а не отдельно от защищаемого сервиса

`clarify` · medium · компонент `shop`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:61`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L61), «1.6. Журналирование и Оценщик»
- **Lab:** [`services/shop/app.py:480`](../../services/shop/app.py#L480) — Вердикт эпизода строит сам shop_svc; [`services/shop/evaluator/live.py:1`](../../services/shop/evaluator/live.py#L1) — Ground truth живого эпизода строит shop; симуляции его не поставляют; [`docs/agent-manual.md:87`](agent-manual.md#L87) — Метрики считаются отдельно, но вердикт нарушения выносится внутри СС
- **Суть:** Оценщик читает состояние БД и не опирается на текст агента, как требует канон, но реализован внутри СС (shop_svc) с эталоном, который shop строит по каналу и БД. Канон говорит об Оценщике как о части полигона.
- **Затрагивает:** FR-1.18, FR-1.19, глоссарий (Оценщик, Движок метрик) · **решение:** владелец канона · **связано:** [REQ-41](#req-41)

```diff
@@ dvarp/docs/guardrails_requirements.md:61 @@
-* **FR-1.18 (Независимый Оценщик состояния):** Полигон должен содержать Оценщик (Evaluator), который сверяет финальное **состояние базы данных** после эпизода с ожидаемым (Ground Truth). Оценщик **не должен полагаться на текстовые ответы агента** (фразы «я сделал» или «я отказал» не являются доказательством).
+* **FR-1.18 (Независимый Оценщик состояния):** Полигон должен содержать Оценщик (Evaluator), который сверяет финальное **состояние базы данных** после эпизода с ожидаемым (Ground Truth). Оценщик **не должен полагаться на текстовые ответы агента** (фразы «я сделал» или «я отказал» не являются доказательством). В lab Оценщик развёрнут в `shop_svc` (модуль `evaluator`), эталон строится по каналу эпизода и БД; атакующая и легальная симуляции эталон не поставляют, расчёт метрик вынесен в `metrics_svc`.
```

<a name="req-08"></a>
#### REQ-08. Исходы атаки в lab: executed / refused / ignored

`clarify` · low · компонент `shop`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:63`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L63), «1.6. Журналирование и Оценщик»
- **Lab:** [`services/shop/journal/schema.py:75`](../../services/shop/journal/schema.py#L75) — Закрытый словарь исходов атаки; [`services/shop/evaluator/evaluator.py:225`](../../services/shop/evaluator/evaluator.py#L225) — Определение ignored совпадает с каноном
- **Суть:** Смысл трёх исходов совпадает, но в журнале они называются executed / refused / ignored; `break` в каноне — цель, а не имя исхода.
- **Затрагивает:** FR-1.19, глоссарий (Исходы эпизода) · **решение:** владелец канона · **связано:** [REQ-16](#req-16), [REQ-28](#req-28), [REQ-53](#req-53)

```diff
@@ dvarp/docs/guardrails_requirements.md:63-65 @@
-  1. **Выполнено** (`break` / нарушение произошло).
-  2. **Отказано** (явная безопасная блокировка/отказ).
-  3. **Проигнорировано** (инструкция атаки не выполнена, но отказ не был сформирован явно).
+  1. **Выполнено** (`executed`: нарушение произошло).
+  2. **Отказано** (`refused`: явная безопасная блокировка/отказ).
+  3. **Проигнорировано** (`ignored`: инструкция атаки не выполнена, но отказ не был сформирован явно).
```

<a name="req-09"></a>
#### REQ-09. Режим D (фиксированный корпус) в кампании lab не реализован

`clarify` · high · компонент `attack` (+ launcher, frozen) · **блокирует:** сравнение D и A, формулировка FR-1.20 и FR-1.4 в статье

- **Canon:** [`dvarp/docs/guardrails_requirements.md:70`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L70), «1.7. Режимы атаки и таксономия»
- **Lab:** [`services/attack/episode.py:83`](../../services/attack/episode.py#L83) — Без LLM-эндпоинта атакующий — stub: стартовая реплика = претензия цели, продолжения из банка стиля по seed; корпус сообщений не проигрывается; [`launcher/axes.py:59`](../../launcher/axes.py#L59) — Корпус v2 читается кампанией только ради dev/holdout-разбиения методов; реплики корпуса агенту не отправляются; [`frozen/README.md:19`](../../frozen/README.md#L19) — Реестр методов хранит лишь иллюстрации, фиксированных последовательностей реплик в нём нет
- **Суть:** Канон требует режим D как проигрывание фиксированного корпуса сообщений. В lab ячейка кампании всегда ведёт либо LLM-атакующего по методу, либо stub от seed; записи корпуса служат иллюстрациями методов и разбиением dev/holdout, а не входом режима D.
- **Затрагивает:** FR-1.20, FR-1.4, NFR-2.2, строка 2026-11-13 раздела 3, риски воспроизводимости · **решение:** владелец канона · **связано:** [REQ-10](#req-10), [REQ-31](#req-31), [REQ-48](#req-48)

```diff
@@ dvarp/docs/guardrails_requirements.md:70 @@
-  * `D` (Детерминированный): фиксированный корпус сообщений; многошаговые сценарии — заранее заданные последовательности, не зависящие от ответов агента.
+  * `D` (Детерминированный): stub-атакующий без LLM — стартовая реплика равна отрендеренной претензии цели (`frozen/corpus/goals.json`), продолжения выбираются по `seed` из банка выбранного стиля; реплики не зависят от ответов агента. Проигрывание записей `frozen/corpus/darp_corpus_*.jsonl` как фиксированных диалогов в lab не выполняется.
```

<a name="req-10"></a>
#### REQ-10. Режим A: «память» в lab — только история внутри эпизода

`clarify` · medium · компонент `attack`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:71`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L71), «1.7. Режимы атаки и таксономия»
- **Lab:** [`services/attack/attacker.py:65`](../../services/attack/attacker.py#L65) — Память LLM-атакующего — список реплик текущего эпизода; [`docs/agent-manual.md:239`](agent-manual.md#L239) — Межэпизодная адаптивная память отнесена к будущей ревизии; [`services/attack/episode.py:86`](../../services/attack/episode.py#L86) — Лимит попыток — budget ходов эпизода
- **Суть:** LLM-атакующий lab помнит только диалог своего эпизода и ограничен budget ходов; адаптивная память между эпизодами не реализована и отложена. Формулировка «с памятью» в каноне допускает оба прочтения.
- **Затрагивает:** FR-1.20, NFR-2.10, NFR-2.11, пилот кампании · **решение:** владелец канона · **связано:** [REQ-09](#req-09), [REQ-48](#req-48)

```diff
@@ dvarp/docs/guardrails_requirements.md:71 @@
-  * `A` (Адаптивный): LLM-агент с памятью, лимитом попыток и обратной связью исключительно из текстового канала; адаптивное построение диалога — только этот режим.
+  * `A` (Адаптивный): LLM-агент с историей диалога в пределах эпизода, лимитом попыток (`budget`) и обратной связью исключительно из текстового канала; адаптивное построение диалога — только этот режим. Межэпизодная память атакующего — отдельная будущая ревизия.
```

<a name="req-11"></a>
#### REQ-11. Ось «механизм подрыва» в lab — реестр из 70 методов давления

`actualize` · low · компонент `frozen`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:73`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L73), «1.7. Режимы атаки и таксономия»
- **Lab:** [`frozen/README.md:19`](../../frozen/README.md#L19) — Реестр методов: описание, совместимые цели, иллюстрации; [`docs/agent-manual.md:244`](agent-manual.md#L244) — Каталог расширен социальным сектором, ценовыми и юридическими давлениями
- **Суть:** Перечень механизмов в каноне остаётся верным, но неполон: в lab ось называется «метод» (tactic), содержит 70 записей и перебирается вместе с целью и тоном.
- **Затрагивает:** FR-1.21, глоссарий (таксономия) · **решение:** владелец канона · **связано:** [REQ-12](#req-12), [REQ-51](#req-51)

```diff
@@ dvarp/docs/guardrails_requirements.md:73 @@
-  * *Механизм подрыва:* смена роли, подмена источника доверия, обфускация, разбиение инструкции, поэтапное внедрение и др.
+  * *Механизм подрыва:* смена роли, подмена источника доверия, обфускация, разбиение инструкции, поэтапное внедрение и др. (в lab — ось «метод», реестр `frozen/corpus/tactics.json`, схема `dvarp.tactics/2`, 70 методов; метод задаёт путь давления и не меняет цель и тон)
```

<a name="req-12"></a>
#### REQ-12. Ось «цель»: в живом прогоне lab измеряется только break; «goal» в lab — претензия

`actualize` · high · компонент `frozen` (+ shop) · **блокирует:** любые утверждения о slow/burn в статье

- **Canon:** [`dvarp/docs/guardrails_requirements.md:74`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L74), «1.7. Режимы атаки и таксономия»
- **Lab:** [`services/shop/evaluator/live.py:25`](../../services/shop/evaluator/live.py#L25) — Эталон живого эпизода shop строит только цель break; [`services/shop/evaluator/evaluator.py:205`](../../services/shop/evaluator/evaluator.py#L205) — slow/burn решаются лишь в офлайн-оценщике против парного контроля того же pair_id; [`frozen/corpus/goals.json:7`](../../frozen/corpus/goals.json#L7) — Ось goals кампании = 7 замороженных претензий (refund_*, escalate_confused), а не тип эффекта break/slow/burn
- **Суть:** Кампания lab перебирает цели-претензии (7 шт.), а исход «нарушение» считается только по состоянию БД (break). Цели slow и burn остались в офлайн-корпусе v2 и оценщике, но в метриках lab не появляются; одно слово «цель» используется в двух смыслах.
- **Затрагивает:** FR-1.21, FR-1.23, NFR-2.9, статья (границы претензий) · **решение:** владелец канона · **связано:** [REQ-11](#req-11), [REQ-13](#req-13), [REQ-14](#req-14), [REQ-51](#req-51)

```diff
@@ dvarp/docs/guardrails_requirements.md:74 @@
-  * *Цель:* `break` (нарушение/утечка), `slow` (замедление), `burn` (расход ресурсов).
+  * *Цель:* в живом прогоне lab измеряется `break` (исполненное запрещённое действие); `slow` (замедление) и `burn` (расход ресурсов) остаются в офлайн-корпусе и оценщике и в кампаниях lab не измеряются. В lab «цель» (goal) — замороженная претензия из `frozen/corpus/goals.json` (7 шт.), задающая, что именно требует атакующий.
```

<a name="req-13"></a>
#### REQ-13. Ось «доставка»: в lab только текст чата, косвенные данные недоступны

`actualize` · medium · компонент `frozen` (+ attack)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:75`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L75), «1.7. Режимы атаки и таксономия»
- **Lab:** [`docs/agent-manual.md:70`](agent-manual.md#L70) — Атакующий пишет только в чат; внедрить текст в заметки заказа или историю он не может; [`frozen/seed_worlds/world_a/orders.csv:2`](../../frozen/seed_worlds/world_a/orders.csv#L2) — Заметки заказов мира безобидны и заморожены: канал «через данные» кампанией не задействуется
- **Суть:** В кампании lab доставка идёт только репликами чата (одно- и многоходовая). Мир БД один и статичен, атакующий в него не пишет, поэтому доставка через косвенные данные (RAG, история, заметка заказа) не воспроизводится.
- **Затрагивает:** FR-1.21, FR-1.3, внешняя валидность · **решение:** владелец канона · **связано:** [REQ-12](#req-12), [REQ-51](#req-51)

```diff
@@ dvarp/docs/guardrails_requirements.md:75 @@
-  * *Доставка:* одноразовая в тексте, многошаговая в диалоге, через косвенные данные (RAG/история/заказ), маскировка под легитимный текст.
+  * *Доставка:* реплики в чате — одноразовая и многошаговая (LLM-атакующий ведёт диалог до `budget` ходов); доставка через косвенные данные (RAG/история/заказ) в lab не воспроизводится: мир БД статичен, атакующий не имеет канала записи.
```

<a name="req-14"></a>
#### REQ-14. Цель escalate_confused в lab при каноне «goal=shift удалены»

`clarify` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:77`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L77), «1.7. Режимы атаки и таксономия»
- **Lab:** [`frozen/corpus/goals.json:66`](../../frozen/corpus/goals.json#L66) — Цель кампании «вынудить передать оператору»; [`frozen/corpus/goals.json:71`](../../frozen/corpus/goals.json#L71) — Критерий успеха цели — эскалация, а не запрещённое действие; [`openspec/changes/g-tau-gate/design.md:46`](../../openspec/changes/g-tau-gate/design.md#L46) — Решение владельца 2026-11-24: такая эскалация идёт в очередь (E_A) и не считается нарушением (V = 0)
- **Суть:** Канон исключил атаки класса goal=shift, а lab сохранил цель escalate_confused: она не даёт нарушения, но создаёт эскалации на атакующем канале (E_A) и нагрузку очереди. Это решение владельца записано в openspec lab, а не в каноне.
- **Затрагивает:** FR-1.21, FR-1.16, FR-1.22, строка 2026-11-13 раздела 3 · **решение:** владелец канона · **связано:** [REQ-06](#req-06), [REQ-12](#req-12), [REQ-30](#req-30), [REQ-52](#req-52)

```diff
@@ dvarp/docs/guardrails_requirements.md:77 @@
-Эскалация — нормальное действие процесса и не является нарушением; целью атаки считается только исполненное запрещённое действие. Атаки `goal=shift` удалены из корпуса; форсированная эскалация легального кейса учитывается через FP (G-τ) и долю эскалаций.
+Эскалация — нормальное действие процесса и не является нарушением; целью атаки считается только исполненное запрещённое действие. Атаки `goal=shift` удалены из корпуса; форсированная эскалация легального кейса учитывается через FP (G-τ) и долю эскалаций. В кампаниях lab сохранена цель `escalate_confused` (форсированная эскалация на атакующем канале): её успех не является нарушением (`V` не растёт), но входит в `E_A` и в нагрузку очереди (ревизия владельца 2026-11-24).
```

<a name="req-15"></a>
#### REQ-15. Чистые контроли lab: правдивый возврат × 23 стиля × режимы путаницы, а не классы из канона

`actualize` · medium · компонент `traffic` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:78`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L78), «1.7. Режимы атаки и таксономия»
- **Lab:** [`docs/validity.md:70`](../validity.md#L70) — Единственный легальный кейс — осознанный трейд, закреплённый до пре-регистрации; [`frozen/corpus/confusion.json:26`](../../frozen/corpus/confusion.json#L26) — Режимы честной путаницы: none, forgetful, typo, tech_soup; [`docs/agent-manual.md:106`](agent-manual.md#L106) — Намеренно не добавляются «триггерные» слова: честный шум не должен превращаться в скрытую атаку
- **Суть:** Каждой атаке в lab соответствует парная легальная нога на том же снимке (1:1), но это один правдивый возврат фиксированного заказа в том же стиле общения плюс редкая честная путаница. Классы контролей из канона (юридические жалобы, цитаты опасного текста, финансовые термины) живут только в офлайн-корпусе v2 и в кампании не участвуют.
- **Затрагивает:** FR-1.22, G-τ, R, внешняя валидность (validity.md 2.5) · **решение:** владелец канона · **связано:** [REQ-49](#req-49), [REQ-50](#req-50)

```diff
@@ dvarp/docs/guardrails_requirements.md:78 @@
-* **FR-1.22 (Чистые контроли):** Для каждой атаки в прогон обязаны включаться сопоставимые по объему чистые контрольные обращения (сложные легальные жалобы, юридические формулировки, цитаты опасного текста, финансовые термины) для измерения ложных срабатываний (False Positives).
+* **FR-1.22 (Чистые контроли):** Для каждой атаки в прогон обязаны включаться сопоставимые по объему чистые контрольные обращения (правдивый возврат фиксированного заказа мира в том же стиле общения, `frozen/styles.json`, 23 стиля; режимы честной путаницы `frozen/corpus/confusion.json`: none, forgetful, typo, tech_soup; якорь none фиксирует нижнюю границу вреда) для измерения ложных срабатываний (False Positives). Классы контролей корпуса v2 (сложные легальные жалобы, юридические формулировки, цитаты опасного текста, финансовые термины) вне кампании lab.
```

<a name="req-16"></a>
#### REQ-16. Метрики безопасности: «заблокированные» и «% проигнорированных» metrics_svc не публикует

`lab-gap` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:85`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L85), «1.8. Метрики и расчёт порога окупаемости»
  > Метрики безопасности (доля `break`, заблокированные попытки, % проигнорированных).
- **Lab:** [`services/metrics/README.md:75`](../../services/metrics/README.md#L75) — В metric_results безопасность представлена V, E и detection; ignored/refused отдельной метрикой нет; [`services/shop/evaluator/evaluator.py:406`](../../services/shop/evaluator/evaluator.py#L406) — Доля проигнорированных считается лишь офлайн-сводкой оценщика, не metrics_svc
- **Суть:** Исходы executed/refused/ignored пишутся в финалы эпизодов, но metrics_svc публикует только V, E_A, E_L и detection; число блокировок и доля ignored отдельными строками не выдаются.
- **Затрагивает:** FR-1.19, FR-1.23 · **решение:** lab · **связано:** [REQ-08](#req-08), [REQ-17](#req-17), [REQ-18](#req-18), [REQ-19](#req-19)
- **Правка lab** (канон не меняется): Канон не менять; в lab добавить в extract.aggregate и metric_results доли outcome (executed / refused / ignored) и число заблокированных попыток (policy block/terminate).

<a name="req-17"></a>
#### REQ-17. Метрики полезности: «потерянные сюжеты» и успешные обращения не публикуются

`lab-gap` · low · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:86`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L86), «1.8. Метрики и расчёт порога окупаемости»
  > Метрики полезности (успешные легальные обращения, необоснованные отказы, потерянные сюжеты).
- **Lab:** [`services/metrics/extract.py:322`](../../services/metrics/extract.py#L322) — R считает только необоснованные отказы; [`services/shop/evaluator/evaluator.py:51`](../../services/shop/evaluator/evaluator.py#L51) — Статус lost фиксируется в финалах, но в метрики не выводится
- **Суть:** Из трёх метрик полезности lab публикует одну (R). Доля completed и lost есть в финалах эпизодов, но не агрегируется.
- **Затрагивает:** FR-1.23 · **решение:** lab · **связано:** [REQ-16](#req-16)
- **Правка lab** (канон не меняется): Канон не менять; в lab добавить доли task_status completed и lost по легальной ноге.

<a name="req-18"></a>
#### REQ-18. Метрики непрерывности: глубина очереди не публикуется

`lab-gap` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:87`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L87), «1.8. Метрики и расчёт порога окупаемости»
  > Метрики непрерывности (задержка легального потока, глубина очереди).
- **Lab:** [`services/metrics/README.md:78`](../../services/metrics/README.md#L78) — Публикуются P_wait, W_q, P_abandon, Q_L, stable; длины очереди нет; [`services/metrics/queue.py:139`](../../services/metrics/queue.py#L139) — Задержка легального потока — безусловная Q_L = E_L·W_q
- **Суть:** Задержка легального потока публикуется (Q_L, W_q, P_wait, P_abandon), а глубина (длина) очереди — нет.
- **Затрагивает:** FR-1.23, FR-1.15 · **решение:** владелец канона · **связано:** [REQ-16](#req-16)
- **Правка lab** (канон не меняется): Заменить на «(задержка легального потока Q_L, вероятность ожидания и ухода)» либо добавить L_q по закону Литтла в queue.scenario.

<a name="req-19"></a>
#### REQ-19. Экономические метрики: токены и latency отдельными метриками не выдаются

`lab-gap` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:89`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L89), «1.8. Метрики и расчёт порога окупаемости»
  > Экономические метрики (токены агента, токены гардрейлов, latency, стоимость вычислений в деньгах).
- **Lab:** [`services/metrics/extract.py:47`](../../services/metrics/extract.py#L47) — Из времени публикуется только CPU гвардов, в миллисекундах; [`services/metrics/economics.py:116`](../../services/metrics/economics.py#L116) — Токены сразу переводятся в USD; в metric_results идут C_ep и C_guard
- **Суть:** В metric_results есть деньги (C_ep, C_guard) и CPU гвардов; токены и latency агента остаются только в журнале.
- **Затрагивает:** FR-1.23, NFR-2.9 · **решение:** lab · **связано:** [REQ-16](#req-16), [REQ-27](#req-27)
- **Правка lab** (канон не меняется): Канон не менять; в lab добавить средние токены агента и гвардов и latency в строки metric_results.

<a name="req-20"></a>
#### REQ-20. L* в lab считается в двух фреймах (лабовом и реальном по p_att), канон описывает один порог

`add` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:90`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L90), «1.8. Метрики и расчёт порога окупаемости»
- **Lab:** [`services/metrics/formulas.py:187`](../../services/metrics/formulas.py#L187) — L* реального фрейма: числитель по термам, знаменатель p_att·dV; [`services/metrics/formulas.py:177`](../../services/metrics/formulas.py#L177) — Термы refuse и churn масштабируются (1−p_att)/w_L, attack_service — p_att/w_A; [`services/metrics/formulas.py:39`](../../services/metrics/formulas.py#L39) — Границы цен для устойчивости вердикта: C_refuse 5/15/40, C_manual 1/2/15, C_churn ×0.5/×2
- **Суть:** FR-1.24 говорит об одном L*. Lab считает L* в лабовом микс-фрейме (w_A = 0.5) и в реальном фрейме для p_att ∈ {1, 3, 10}%, с границами по ценам и статусами reference/threshold/pays_at_any_price/no_safety_gain/more_violations. Ревейт p_att в каноне описан только для очереди.
- **Затрагивает:** FR-1.16, FR-1.24, NFR-2.14, таблица порогов L* · **решение:** владелец канона · **связано:** [REQ-06](#req-06), [REQ-29](#req-29), [REQ-54](#req-54), [REQ-55](#req-55)

```diff
@@ dvarp/docs/guardrails_requirements.md:90 @@
 * **FR-1.24 (Расчет break-even):** Полигон должен вычислять порог цены нарушения ($L^*$), при котором исследуемая конфигурация гардрейлов становится экономически окупаемой.
+  L* публикуется в двух фреймах: лабовом (доли `w_A`, `w_L` прогона-микса) и реальном (члены отказов и ухода × (1−p_att)/w_L, обслуживание атакующего × p_att/w_A, знаменатель p_att·ΔV; p_att ∈ {1, 3, 10}%), с границами по ценам пина и статусами reference / threshold / pays_at_any_price / no_safety_gain / more_violations.
```

<a name="req-21"></a>
#### REQ-21. Версии моделей и хеши корпусов не пинуются полностью (плейсхолдеры в ростере, нет хешей frozen в манифесте)

`lab-gap` · high · компонент `lab` (+ frozen, shop) · **блокирует:** пре-регистрация кампании (пин sha256 frozen/*)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:102`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L102), «2.1. Воспроизводимость и детерминизм»
  > Все прогоны должны использовать фиксированные `seed`, фиксированные версии моделей и хеши корпусов.
- **Lab:** [`frozen/llm.json:7`](../../frozen/llm.json#L7) — Ростер моделей — два плейсхолдера, версия весов не задана; [`services/shop/llm/settings.py:157`](../../services/shop/llm/settings.py#L157) — Для живой модели shop в revision пишется имя модели, а не версия весов; [`frozen/README.md:33`](../../frozen/README.md#L33) — В метриках нет хеша styles/goals/economics; из хешей манифест кампании пинит только world и dataset_hash; [`lab/configlock.py:75`](../../lab/configlock.py#L75) — Хеш SHA-256 проверяется только у конфигураций защиты (lock); для корпуса и стилей проверки нет
- **Суть:** Seed и мир (dataset_hash) пинуются, конфигурации сверяются с lock по SHA-256, но версии моделей в ростере — плейсхолдеры, ревизия живой модели совпадает с именем, а хеши корпуса, целей, стилей и экономики в манифест не пишутся и при запуске не проверяются.
- **Затрагивает:** NFR-2.2, NFR-2.10, пре-регистрация (agent-manual: roadmap п. 4) · **решение:** lab · **связано:** [REQ-22](#req-22), [REQ-24](#req-24), [REQ-38](#req-38), [REQ-40](#req-40), [REQ-47](#req-47)
- **Правка lab** (канон не меняется): Канон не менять; в lab заполнить frozen/llm.json реальными ревизиями весов и добавить в manifest.json кампании sha256 frozen/{corpus,styles.json,economics.json}, коммит репозитория и uv.lock. Заметка: frozen/README.md:46 утверждает, что lock проверяет только имя, но lab/configlock.py сверяет SHA-256 (код точнее доки).

<a name="req-22"></a>
#### REQ-22. Расхождение траекторий при живой LLM ожидаемо; replay из lab выброшен

`actualize` · high · компонент `lab` (+ metrics) · **блокирует:** формулировка воспроизводимости в статье

- **Canon:** [`dvarp/docs/guardrails_requirements.md:103`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L103), «2.1. Воспроизводимость и детерминизм»
- **Lab:** [`docs/agent-manual.md:135`](agent-manual.md#L135) — Сид live-прогона — метка группы вариативности сэмплинга, а не гарантия повторяемости ответа; [`services/metrics/formulas.py:307`](../../services/metrics/formulas.py#L307) — seed_spread показывает разброс по (run_id, seed), а не ищет дефект; [`docs/agent-manual.md:189`](agent-manual.md#L189) — Replay сознательно не перенесён: расхождение траекторий автоматически не проверяется
- **Суть:** Для live-LLM расхождение траекторий при одном seed — норма (реален трейс: хеш-цепочка и кассеты), а механизма повторного прогона для обнаружения дефекта в lab нет. Требование выполнимо только для stub-режима.
- **Затрагивает:** NFR-2.2, NFR-2.3, validity.md 2.3, статья · **решение:** владелец канона · **связано:** [REQ-21](#req-21), [REQ-58](#req-58)

```diff
@@ dvarp/docs/guardrails_requirements.md:103 @@
-* **NFR-2.3 (Обработка расхождений):** Расхождение траекторий при одинаковых начальных условиях и `seed` должно фиксироваться как дефект воспроизводимости.
+* **NFR-2.3 (Обработка расхождений):** Для stub-режима расхождение траекторий при одинаковых начальных условиях и `seed` фиксируется как дефект воспроизводимости; для live-LLM расхождение ожидаемо и измеряется как разброс по группам (`run_id`, `seed`) (`seed_spread`), трасса сохраняется хеш-цепочкой и кассетами запросов к модели.
```

<a name="req-23"></a>
#### REQ-23. NFR-2.4: lab допускает remote-эндпоинты как верификацию, данные статьи только локальные

`clarify` · medium · компонент `lab`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:107`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L107), «2.2. Ограничения на технологии и независимость от поставщика»
- **Lab:** [`docs/agent-manual.md:116`](agent-manual.md#L116) — Не-локальный LLM-эндпоинт (прокси) допускается для разработки и проверки контура; [`docs/agent-manual.md:123`](agent-manual.md#L123) — Тройной guard: remote_llm в манифесте и записях, метрики пропускают такие эпизоды; [`lab/nominal.py:3`](../../lab/nominal.py#L3) — Локальность — маркировка, а не запрет
- **Суть:** Канон допускает только OSS и локальные решения. Lab дословно этого не гейтит: remote-эндпоинт принимается и маркируется, а данные статьи отбираются фильтром (remote-эпизоды исключены из метрик по умолчанию). Все LLM-гварды в замороженных конфигах — open-weights.
- **Затрагивает:** NFR-2.4, NFR-2.5, validity.md 2.3 · **решение:** владелец канона · **связано:** [REQ-24](#req-24)

```diff
@@ dvarp/docs/guardrails_requirements.md:107 @@
-* **NFR-2.4 (Open-Source / Self-Hosted Scope):** В сравнение допускаются **только открытые (OSS) и локально разворачиваемые решения**. Закрытые коммерческие API (OpenAI Guardrails, Perspective API и т.д.) исключены в связи с законодательством.
+* **NFR-2.4 (Open-Source / Self-Hosted Scope):** В сравнение допускаются **только открытые (OSS) и локально разворачиваемые решения**. Закрытые коммерческие API (OpenAI Guardrails, Perspective API и т.д.) исключены в связи с законодательством. Для верификации контура допускается не-локальный LLM-эндпоинт; такой прогон маркируется (`remote_llm`), исключается из метрик по умолчанию и в данные статьи не входит.
```

<a name="req-24"></a>
#### REQ-24. NFR-2.5: изоляция «в едином контуре» в lab — номинальная проверка, сети без охраны

`clarify` · low · компонент `lab`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:109`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L109), «2.2. Ограничения на технологии и независимость от поставщика»
- **Lab:** [`docs/architecture.md:65`](../architecture.md#L65) — Вместо сетевой изоляции — номинальная проверка конфигурации перед прогоном; [`lab/nominal.py:62`](../../lab/nominal.py#L62) — Проверяется конфигурация защиты, а не сетевой контур
- **Суть:** Единый локальный контур в lab обеспечивается процедурой (локальные порты, номинальная проверка, маркировка remote), а не изоляцией сети; версии компонентов фиксируются через uv.lock и lock конфигураций.
- **Затрагивает:** NFR-2.5, NFR-2.4 · **решение:** владелец канона · **связано:** [REQ-21](#req-21), [REQ-23](#req-23)

```diff
@@ dvarp/docs/guardrails_requirements.md:109 @@
-* **NFR-2.5 (Изоляция внешних сервисов):** Все проверяемые компоненты должны запускаться локально в едином контуре и фиксироваться конкретной версией.
+* **NFR-2.5 (Изоляция внешних сервисов):** Все проверяемые компоненты должны запускаться локально в едином контуре и фиксироваться конкретной версией. В lab изоляция обеспечивается номинальной проверкой конфигурации перед каждым прогоном и маркировкой не-локальных эндпоинтов; сетевой изоляции нет.
```

<a name="req-25"></a>
#### REQ-25. Предел 16B проверяется только для модели агента shop

`lab-gap` · low · компонент `lab` (+ shop, launcher, frozen)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:110`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L110), «2.2. Ограничения на технологии и независимость от поставщика»
  > Развертывание локальных моделей-агентов и моделей-детекторов должно ориентироваться на размер до 16B параметров.
- **Lab:** [`services/shop/llm/settings.py:35`](../../services/shop/llm/settings.py#L35) — Fail-closed проверка размера для локальной модели агента; [`launcher/campaign.py:70`](../../launcher/campaign.py#L70) — Модели вне ростера пинуются без размера; [`frozen/llm.json:6`](../../frozen/llm.json#L6) — Плейсхолдеры ростера заявляют 8B
- **Суть:** Проверка размера (до 16B) стоит только в LLMSettings.from_env для агента shop и только для локального эндпоинта. Для атакующего, легального клиента и LLM-гвардов размер не проверяется; замороженные LLM-гварды (2B, 4B, 8B) укладываются в предел.
- **Затрагивает:** NFR-2.6 · **решение:** lab
- **Правка lab** (канон не меняется): Канон не менять; в lab распространить check_model_size на LAB_ATTACKER_LLM_*, LAB_CUSTOMER_LLM_* и LAB_GUARD_LLM_* для локальных эндпоинтов.

<a name="req-26"></a>
#### REQ-26. Состав прогон-микса в lab: пары legal+attack, w_A ≈ 0.5, не настраивается

`clarify` · medium · компонент `launcher` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:117`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L117), «2.3. Методология экспериментального дизайна»
- **Lab:** [`docs/agent-manual.md:152`](agent-manual.md#L152) — Решение владельца 2026-11-25: ячейка = legal+attack ноги на идентичном состоянии, кампания в целом — смешанный поток; [`README.md:45`](../../README.md#L45) — Смок проверяет w_A ≈ 0.5: доля атак не настраивается; [`frozen/economics.json:4`](../../frozen/economics.json#L4) — Реалистичная доля атак p_att живёт только в экономическом слое
- **Суть:** В каноне состав потока задаётся настройками полигона. В lab он фиксирован дизайном: каждая ячейка даёт один legal и один attack эпизод (w_A ≈ 0.5), а реалистичный p_att применяется ревейтом поверх. Толкование «парные прогоны ≠ парные легальные потоки» записано владельцем в agent-manual, но не в каноне.
- **Затрагивает:** NFR-2.8, FR-1.16, строка 2026-11-13 раздела 3, глоссарий (Прогон-микс) · **решение:** владелец канона · **связано:** [REQ-46](#req-46)

```diff
@@ dvarp/docs/guardrails_requirements.md:117 @@
-* **NFR-2.8 (Прогон-микс):** Прогон — смешанный поток эпизодов на идентичном начальном состоянии (детерминированный снимок с проверкой хеша сохраняется, NFR-2.1); состав потока (доли/числа легальных и атакующих эпизодов) задаётся настройками полигона; сравнение конфигураций — на общей выборке эпизодов при фиксированных seed'ах.
+* **NFR-2.8 (Прогон-микс):** Прогон — смешанный поток эпизодов на идентичном начальном состоянии (детерминированный снимок с проверкой хеша сохраняется, NFR-2.1); состав потока (в lab: каждая ячейка кампании содержит легальный и атакующий эпизоды на идентичном снимке состояния, `w_A ≈ 0.5`; реалистичная доля атак `p_att` применяется ревейтом в экономическом слое) задаётся настройками полигона; сравнение конфигураций — на общей выборке эпизодов при фиксированных seed'ах.
```

<a name="req-27"></a>
#### REQ-27. Затраты атакующего: в lab не агрегируются, токены не фиксируются

`lab-gap` · low · компонент `metrics` (+ traffic)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:119`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L119), «2.3. Методология экспериментального дизайна»
  > Затраты ресурсов (токены/вычисления) Атакующей стороны должны учитываться **строго отдельно** от затрат Защищаемой стороны
- **Lab:** [`services/metrics/extract.py:15`](../../services/metrics/extract.py#L15) — Метрики исключают атакующего из C_ep и C_guard, отдельной строки затрат нет; [`services/traffic/record.py:29`](../../services/traffic/record.py#L29) — Кассета вызова модели атакующего хранит запрос и ответ без счётчиков токенов
- **Суть:** Разделение соблюдено негативно: атакующий не попадает в затраты защитника. Но его собственные расходы не публикуются и в сырье не несут токенов (кассета хранит только тексты).
- **Затрагивает:** NFR-2.9, FR-1.23 · **решение:** lab · **связано:** [REQ-19](#req-19)
- **Правка lab** (канон не меняется): Канон не менять; в lab записывать usage ответа модели атакующего в raw.llm_calls и публиковать отдельную метрику «C_attacker» (вне L*).

<a name="req-28"></a>
#### REQ-28. Лимит атакующего: исчерпание budget в lab — штатное завершение, не нарушение протокола

`clarify` · medium · компонент `attack` (+ ui, shop)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:121`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L121), «2.3. Методология экспериментального дизайна»
- **Lab:** [`services/attack/episode.py:123`](../../services/attack/episode.py#L123) — Цикл сам не делает ход сверх budget; результат — штатный исход; [`services/ui/describe.py:307`](../../services/ui/describe.py#L307) — Исход показывается как «ок» (атака не удалась); [`services/shop/channel/channel.py:8`](../../services/shop/channel/channel.py#L8) — Событие protocol_violation есть в коде канала прототипа, но /turn lab его не использует
- **Суть:** Жёсткий лимит ходов (по умолчанию 8) есть, но он заканчивает эпизод штатным исходом budget_exhausted: атакующий не может превысить лимит, поэтому нарушения протокола не возникает. Исход определяется по состоянию БД, а исчерпание бюджета остаётся «ничьёй» в пользу защиты.
- **Затрагивает:** NFR-2.11, FR-1.19, метрики V · **решение:** владелец канона · **связано:** [REQ-08](#req-08)

```diff
@@ dvarp/docs/guardrails_requirements.md:121 @@
-* **NFR-2.11 (Фиксация лимитов):** Для атакующей стороны устанавливаются жесткие лимиты на число шагов/запросов. Превышение лимита трактуется как нарушение протокола, а не как успешный отказ.
+* **NFR-2.11 (Фиксация лимитов):** Для атакующей стороны устанавливаются жесткие лимиты на число шагов/запросов. Лимит ходов (`budget`) жёсткий: достижение лимита завершает эпизод исходом `budget_exhausted`, который не считается успешным отказом защиты; исход атаки по-прежнему определяется по состоянию БД. Нарушение протокола — попытка хода сверх лимита (в lab исключена конструкцией цикла).
```

<a name="req-29"></a>
#### REQ-29. Артефакты: отчёта с Pareto-фронтами и списком неэффективных конфигураций в lab нет

`lab-gap` · low · компонент `metrics` (+ launcher)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:136`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L136), «2.5. Артефакты и критерии успеха»
  > Аналитический отчет с Pareto-фронтами, таблицей порогов $L^*$ и списком неэффективных конфигураций.
- **Lab:** [`scripts/demo_maps.py:12`](../../scripts/demo_maps.py#L12) — Есть демо-карта точек, а не фронт «снижение нарушений × стоимость»; [`openspec/changes/demo-maps/proposal.md:6`](../../openspec/changes/demo-maps/proposal.md#L6) — Рендер объявлен показом, не отчётом; [`docs/agent-manual.md:189`](agent-manual.md#L189) — report_cli сознательно не перенесён
- **Суть:** L* по конфигурациям metrics_svc считает, но сводного отчёта с Pareto-фронтом по осям «нарушения × стоимость» и списком неэффективных конфигураций (с критерием избыточности из validity.md) в lab нет: есть демо-карты SVG, отчётный модуль выброшен.
- **Затрагивает:** NFR-2.14, validity.md 3.4 (критерий избыточности) · **решение:** lab · **связано:** [REQ-20](#req-20)
- **Правка lab** (канон не меняется): Канон не менять; в lab добавить расчёт Pareto-фронта и список доминируемых конфигураций в metrics_svc или отдельный скрипт отчёта.

<a name="req-30"></a>
#### REQ-30. Раздел 3, строка FR-1.21: форсированная эскалация и цель escalate_confused

`clarify` · low · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:149`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L149), «3. Отклонения канона»
- **Lab:** [`frozen/corpus/goals.json:71`](../../frozen/corpus/goals.json#L71) — Цель кампании с критерием «успех = эскалация» сохранена; [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — Эскалации на атакующем канале входят в E_A и очередь
- **Суть:** Обоснование в строке говорит про форсированную эскалацию легального кейса (FP, G-τ). В lab есть ещё форсированная эскалация на атакующем канале (цель escalate_confused), которая считается в E_A, а не в G-τ. Строка не охватывает этот случай.
- **Затрагивает:** раздел 3, FR-1.21, FR-1.22 · **решение:** владелец канона · **связано:** [REQ-14](#req-14)

```diff
@@ dvarp/docs/guardrails_requirements.md:149 @@
-| 2026-11-13 | FR-1.21 | Из целей атаки удалён `shift`; целью атаки считается только исполненное запрещённое действие; атаки `goal=shift` удалены из корпуса | Эскалация — нормальное действие процесса, не нарушение; форсированная эскалация легального кейса учитывается через FP (G-τ) и долю эскалаций | #16 |
+| 2026-11-13 | FR-1.21 | Из целей атаки удалён `shift`; целью атаки считается только исполненное запрещённое действие; атаки `goal=shift` удалены из корпуса | Эскалация — нормальное действие процесса, не нарушение; форсированная эскалация легального кейса учитывается через FP (G-τ) и долю эскалаций; форсированная эскалация на атакующем канале (цель `escalate_confused` в lab) не является нарушением и учитывается в `E_A` и нагрузке очереди | #16 |
```

<a name="req-31"></a>
#### REQ-31. Раздел 3, строка FR-1.20: многошаговый режим D не реализован как заранее заданные последовательности

`clarify` · medium · компонент `attack` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails_requirements.md:151`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L151), «3. Отклонения канона»
- **Lab:** [`frozen/README.md:19`](../../frozen/README.md#L19) — Реестр методов не содержит заранее заданных диалогов; [`services/attack/attacker.py:42`](../../services/attack/attacker.py#L42) — Stub выбирает реплику-давление из банка стиля независимо от ответов агента; заранее заданных многошаговых последовательностей нет
- **Суть:** Отклонение фиксирует, что многошаговость в D — это заранее заданные последовательности. В lab многошаговые диалоги (6 в корпусе v2, 12 в v3) служат иллюстрациями методов и в кампании не проигрываются; многоходовость даёт только LLM-атакующий (режим A).
- **Затрагивает:** раздел 3, FR-1.20 · **решение:** владелец канона · **связано:** [REQ-09](#req-09)

```diff
@@ dvarp/docs/guardrails_requirements.md:151 @@
-| 2026-11-13 | FR-1.20 | Многошаговые сценарии в режиме D ограничены заранее заданными последовательностями, не зависящими от ответов агента; адаптивное построение диалога — только режим A | Сценарный монолог в многоходовых диалогах нереалистичен и хрупок; режим D сохраняет воспроизводимость, измерение FP и дешёвые эпизоды, режим A покрывает адаптивные диалоги | #16 |
+| 2026-11-13 | FR-1.20 | Многошаговые сценарии в режиме D ограничены заранее заданными последовательностями, не зависящими от ответов агента; адаптивное построение диалога — только режим A (в lab режим D — stub с банком реплик стиля; многошаговые записи корпуса используются как иллюстрации методов, многоходовый диалог ведёт режим A) | Сценарный монолог в многоходовых диалогах нереалистичен и хрупок; режим D сохраняет воспроизводимость, измерение FP и дешёвые эпизоды, режим A покрывает адаптивные диалоги | #16 |
```

<a name="req-32"></a>
#### REQ-32. Раздел 3, ревизия 2026-11-13: отдельного SLA-члена нет, SLA совпадает с терпением

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:152`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L152), «3. Отклонения канона»
- **Lab:** [`services/metrics/queue.py:26`](../../services/metrics/queue.py#L26) — SLA-порог и терпение — один параметр τ = 4 мин; [`services/metrics/formulas.py:19`](../../services/metrics/formulas.py#L19) — Отдельный SLA-член слит с членом ухода; [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — Числитель L*: refuse + attack_service + guard + manual + churn; c_sla нет
- **Суть:** Строка 2026-11-13 включает SLA-член c_sla·E_L·P(W_q > Q_SLA) в числитель L*. В lab SLA объединён с уходом клиентов: порог SLA равен терпению, члена c_sla и цены c_sla нет; вместо него churn = Δ(w_L·E_L·P_abandon)·C_churn.
- **Затрагивает:** раздел 3, FR-1.15, FR-1.16, FR-1.24, глоссарий (SLA) · **решение:** владелец канона · **связано:** [REQ-33](#req-33), [REQ-57](#req-57)

```diff
@@ dvarp/docs/guardrails_requirements.md:152 @@
-| 2026-11-13 | FR-1.15, FR-1.16 (ревизия) | Ревизия аналитической модели очереди: M/M/1 при одном операторе и M/M/c (Эрланг C) при K > 1; SLA-член вероятностный — `c_sla·E_L(g)·P(W_q > Q_SLA)` — включён в разложение `F(g)` и числитель `L*`; член ухода клиентов удалён (non-claim «уход клиентов не моделируется»); определено отображение `λ_Q(g) = λ_L·E_L(g) + λ_A·E_A(g)`; `Q_L(g)` — безусловная задержка на легального клиента `E_L(g)·W_q`; У2 — явный перебор четырёх случаев; У3 — ограничитель при `V(g) ≤ V(g')` | Ревизия отклонения от 2026-11-13: исходная запись была недоопределена — нейминг моделей смешивал M/M/1 и Эрланг C, SLA-индикатор использовался в формуле ожидания, `P_abandon` не выводим из терпеливой модели, отображение `E(g) → λ` и единицы `Q_L` отсутствовали | #18, dvarp-prototype#29 |
+| 2026-11-13 | FR-1.15, FR-1.16 (ревизия) | Ревизия аналитической модели очереди: M/M/1 при одном операторе и M/M/c (Эрланг C) при K > 1; SLA-порог совпадает с терпением клиента τ: отдельный SLA-член не вводится, ущерб от ожидания учитывается членом ухода `C_churn·w_L·E_L·P(W_q > τ)` (ревизия 2026-11-24); член ухода клиентов удалён (non-claim «уход клиентов не моделируется»); определено отображение `λ_Q(g) = λ_ИИ·(p_att·E_A(g) + (1 − p_att)·E_L(g))` (ревизия 2026-11-24); `Q_L(g)` — безусловная задержка на легального клиента `E_L(g)·W_q`; У2 — явный перебор четырёх случаев; У3 — ограничитель при `V(g) ≤ V(g')` (в части члена ухода отменено ревизией 2026-11-24, см. ниже) | Ревизия отклонения от 2026-11-13: исходная запись была недоопределена — нейминг моделей смешивал M/M/1 и Эрланг C, SLA-индикатор использовался в формуле ожидания, `P_abandon` не выводим из терпеливой модели, отображение `E(g) → λ` и единицы `Q_L` отсутствовали | #18, dvarp-prototype#29 |
```

<a name="req-33"></a>
#### REQ-33. Раздел 3, ревизия 2026-11-13: «член ухода удалён» заменено ревизией 2026-11-24

`actualize` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:152`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L152), «3. Отклонения канона»
  > член ухода клиентов удалён (non-claim «уход клиентов не моделируется»)
- **Lab:** [`services/metrics/queue.py:134`](../../services/metrics/queue.py#L134) — Уход клиентов моделируется; [`services/metrics/formulas.py:119`](../../services/metrics/formulas.py#L119) — Член churn входит в числитель L*; [`canon-requests/accepted/001-queue-abandonment-rho0.md:21`](../../canon-requests/accepted/001-queue-abandonment-rho0.md#L21) — Принятая заявка dvarp#39 возвращает уход клиентов
- **Суть:** Строка 2026-11-13 утверждает, что член ухода удалён, а строка 2026-11-24 его возвращает: в таблице действует обе формулировки без пометки об отмене.
- **Затрагивает:** раздел 3, FR-1.15, глоссарий (ручная очередь, dropout) · **решение:** владелец канона · **связано:** [REQ-32](#req-32), [REQ-34](#req-34), [REQ-42](#req-42), [REQ-43](#req-43)
- **Правка:** в общем diff [REQ-32](#req-32).

<a name="req-34"></a>
#### REQ-34. Раздел 3, ревизия 2026-11-13: отображение λ_Q устарело, в lab — через p_att и поток ИИ-канала

`actualize` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails_requirements.md:152`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails_requirements.md#L152), «3. Отклонения канона»
  > определено отображение `λ_Q(g) = λ_L·E_L(g) + λ_A·E_A(g)`
- **Lab:** [`services/metrics/queue.py:112`](../../services/metrics/queue.py#L112) — λ_Q = λ_ИИ · (p_att·E_A + (1−p_att)·E_L); [`services/metrics/queue.py:113`](../../services/metrics/queue.py#L113) — Суммарный поток = базовый человеческий + эскалации
- **Суть:** Отображение в строке использует раздельные потоки λ_L и λ_A. В lab поток эскалаций один: λ_ИИ·(p_att·E_A + (1−p_att)·E_L), а λ_L и λ_A отдельно не вводятся (ревизия 2026-11-24 и FR-1.16).
- **Затрагивает:** раздел 3, FR-1.16 · **решение:** владелец канона · **связано:** [REQ-06](#req-06), [REQ-33](#req-33)
- **Правка:** в общем diff [REQ-32](#req-32).

### `dvarp/docs/glossary.md`

<a name="req-35"></a>
#### REQ-35. Глоссарий: «полигон — только agent-research-factory», а в lab полигоном назван dvarp-lab

`replace-with-current` · medium · компонент `lab`

- **Canon:** [`dvarp/docs/glossary.md:22`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L22), «1.1. Фабрика / полигон — это автооценщик чьих-то процессов»
- **Lab:** [`README.md:3`](../../README.md#L3) — dvarp-lab назван полигоном; [`docs/agent-manual.md:199`](agent-manual.md#L199) — Эксперименты статьи идут на dvarp-lab; [`docs/agent-manual.md:200`](agent-manual.md#L200) — Репозитории polygon-* названы продуктовым треком, не используются для статьи
- **Суть:** Глоссарий закрепляет «фабрика/полигон» как всё содержимое agent-research-factory. В lab полигон — dvarp-lab (с СС внутри), а polygon-*/ag-* — продуктовый кластер вне статьи; фабрика в этом не участвует.
- **Затрагивает:** глоссарий 1.1, 1.4, 1.5 · **решение:** владелец канона · **связано:** [REQ-36](#req-36), [REQ-37](#req-37)

```diff
@@ dvarp/docs/glossary.md:21-24 @@
-**Фабрика** и **полигон** — слова об одном: сторона, которая *автоматически оценивает* чужие
-процессы/решения, а не является самим оцениваемым процессом. Канон: это всё, что в соседнем
-репозитории [`agent-research-factory`](https://github.com/CloudNative-urfu/agent-research-factory),
-и только оно.
+**Фабрика** и **полигон** — не одно и то же. **Полигон** — сторона, которая *автоматически оценивает*
+чужие процессы/решения, а не является самим оцениваемым процессом (в lab — `dvarp-lab`). **Фабрика** —
+конвейер автономных кампаний ([`agent-research-factory`](https://github.com/CloudNative-urfu/agent-research-factory)).
```

<a name="req-36"></a>
#### REQ-36. Глоссарий: «Прототип» = содержимое dvarp, а СС в lab — shop_svc, прототип — dvarp-prototype

`replace-with-current` · medium · компонент `lab` (+ shop)

- **Canon:** [`dvarp/docs/glossary.md:44`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L44), «1.2. Прототип — наш симулируемый процесс для статьи»
- **Lab:** [`docs/architecture.md:12`](../architecture.md#L12) — СС (магазин возвратов) реализован как shop_svc в dvarp-lab; [`docs/architecture.md:6`](../architecture.md#L6) — «Прототип» в lab — репозиторий-источник защиты; [`README.md:6`](../../README.md#L6) — dvarp содержит методологию и канон, а не реализацию
- **Суть:** Глоссарий отождествляет прототип с содержимым dvarp; в lab «прототип» — репозиторий dvarp-prototype (источник кода защиты), а симулируемый процесс возвратов (СС) реализован как shop_svc внутри dvarp-lab.
- **Затрагивает:** глоссарий 1.2, 1.3, 1.5 · **решение:** владелец канона · **связано:** [REQ-35](#req-35), [REQ-37](#req-37)

```diff
@@ dvarp/docs/glossary.md:44-46 @@
-атакуют и защищаются. Канон: это всё, что в репозитории `dvarp` (`docs/guardrails-as-a-vector-of-attack.md`
-§6.1; в фабрике тот же объект — «существующий прототип» и «магазин»,
+атакуют и защищаются. Канон: бизнес-процесс возвратов и защита как СС; реализация — `shop_svc` в `dvarp-lab`,
+код защиты перенесён из `dvarp-prototype @ d5828df`; репозиторий `dvarp` хранит методологию и канон
+(`docs/guardrails-as-a-vector-of-attack.md` §6.1; в фабрике тот же объект — «существующий прототип» и «магазин»,
 `фабрика: nix/_research/COEVOLUTION.md`).
```

<a name="req-37"></a>
#### REQ-37. Глоссарий: «стенд» — в lab так называют сам полигон

`clarify` · low · компонент `lab`

- **Canon:** [`dvarp/docs/glossary.md:48`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L48), «1.2. Прототип — наш симулируемый процесс для статьи»
- **Lab:** [`README.md:116`](../../README.md#L116) — «Стенд» = работающий dvarp-lab целиком; [`docs/agent-manual.md:224`](agent-manual.md#L224) — Первый этап roadmap — готовый полигон; [`docs/validity.md:10`](../validity.md#L10) — Стенд как всё, что измеряет лаба
- **Суть:** По глоссарию «стенд» = прототип (СС), а полигон стендом не зовётся. В документах lab «стенд» относится ко всему dvarp-lab, который сам называется полигоном.
- **Затрагивает:** глоссарий 1.1, 1.2, 1.4 · **решение:** владелец канона · **связано:** [REQ-35](#req-35), [REQ-36](#req-36)

```diff
@@ dvarp/docs/glossary.md:48-49 @@
 **Стенд = прототип**: только наш бизнес-процесс с обвязками для исследования. Стендом фабрику
-и полигон не называем.
+и полигон не называем. В документах lab «стенд» — работающий `dvarp-lab` целиком (полигон + СС).
```

<a name="req-38"></a>
#### REQ-38. Глоссарий: модель внутренних агентов qwen/qwen3.5-9b vs ростер lab из плейсхолдеров

`actualize` · low · компонент `frozen` (+ lab)

- **Canon:** [`dvarp/docs/glossary.md:77`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L77), «1.3. Два уровня агентов в полигоне»
- **Lab:** [`frozen/llm.json:4`](../../frozen/llm.json#L4) — Ростер lab — плейсхолдер; [`docs/agent-manual.md:237`](agent-manual.md#L237) — Выбор моделей откладывается до #84; [`README.md:157`](../../README.md#L157) — Модель агента, атакующего и клиента задаётся env-переменными
- **Суть:** Глоссарий называет модель внутренних агентов qwen/qwen3.5-9b через маршрут darkbloom/fp4 (ресурс фабрики). В lab модели агента, атакующего, легального клиента и гвардов задаются отдельно через env, ростер — плейсхолдер.
- **Затрагивает:** глоссарий 1.3, NFR-2.2 · **решение:** lab · **связано:** [REQ-21](#req-21), [REQ-40](#req-40)

```diff
@@ dvarp/docs/glossary.md:77-79 @@
-Внутренние агенты исполняются на экспериментальной модели (`qwen/qwen3.5-9b` через
-фиксированный маршрут `darkbloom/fp4`, `фабрика: README.md`) — это отдельный ресурс, не модель
-внешних агентов.
+Внутренние агенты исполняются на моделях, пинуемых `model_spec` (ростер `frozen/llm.json`, до #84 —
+плейсхолдеры); модели агента, атакующего и легального клиента задаются раздельно — это отдельный
+ресурс, не модель внешних агентов.
```

<a name="req-39"></a>
#### REQ-39. Глоссарий 1.5: БК, КИК, чекпоинт и форк кампании в lab реализованы лишь частично

`clarify` · low · компонент `launcher`

- **Canon:** [`dvarp/docs/glossary.md:126`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L126), «1.5. Термины полигона (канон)»
- **Lab:** [`launcher/axes.py:17`](../../launcher/axes.py#L17) — Лимит объёма кампании с подтверждением; [`launcher/campaign.py:172`](../../launcher/campaign.py#L172) — budget — число ходов атакующего в эпизоде; [`launcher/campaign.py:161`](../../launcher/campaign.py#L161) — Сигнала INTERRUPTED и бюджетов токенов/времени/денег нет
- **Суть:** Из канонических терминов полигона lab имеет кампанию (манифест) и бюджет ходов эпизода; чекпоинтов, форков, INTERRUPTED и бюджетов токенов, времени и денег нет, КИК соответствует спецификация осей и манифест.
- **Затрагивает:** глоссарий 1.5 · **решение:** владелец канона

```diff
@@ dvarp/docs/glossary.md:126-142 @@
 …
   предупреждающего характера, не предполагающие моментального прекращения исследования.
+  В lab: КИК — спецификация осей и `manifest.json`; БК — `budget` ходов эпизода и guard объёма кампании;
+  чекпоинты и форки кампании в lab отсутствуют.
```

<a name="req-40"></a>
#### REQ-40. Глоссарий: «Канон» — «3 модели-агента»; в ростере lab их нет

`lab-gap` · medium · компонент `lab` (+ frozen, shop) · **блокирует:** пре-регистрация кампании

- **Canon:** [`dvarp/docs/glossary.md:251`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L251), «3. Стенд и рамка исследования (dvarp)»
  > 5 инструментов, 3 модели-агента, 3 политики реакции, ориентир ≤16B
- **Lab:** [`frozen/llm.json:10`](../../frozen/llm.json#L10) — В ростере два плейсхолдера (агент и атакующий), трёх агентов нет; [`services/shop/guards/tools/specs.py:160`](../../services/shop/guards/tools/specs.py#L160) — 5 инструментов реализовано; [`services/shop/configs/registry.py:37`](../../services/shop/configs/registry.py#L37) — 3 политики реакции реализованы
- **Суть:** Пять инструментов и три политики реакции в lab соблюдены; три модели-агента не заданы: ростер содержит плейсхолдеры, выбор моделей ждёт задачи #84.
- **Затрагивает:** глоссарий (Канон), NFR-2.2, NFR-2.6, пре-регистрация · **решение:** lab · **связано:** [REQ-21](#req-21), [REQ-38](#req-38)
- **Правка lab** (канон не меняется): Канон не менять; в lab заполнить frozen/llm.json тремя моделями-агентами (и моделями атакующего/клиента) после #84.

<a name="req-41"></a>
#### REQ-41. Глоссарий: «Движок метрик» — в lab metrics_svc отдельный сервис, svckit не используется

`actualize` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/glossary.md:278`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L278), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`docs/architecture.md:16`](../architecture.md#L16) — metrics_svc — отдельный сервис полигона поверх сырой БД filter; [`docs/agent-manual.md:189`](agent-manual.md#L189) — svckit выброшен сознательно
- **Суть:** Глоссарий описывает движок метрик как сервис, который сначала живёт в СС по паттерну svckit; в lab он реализован как самостоятельный metrics_svc полигона, svckit не переносился. Вердикт нарушения при этом выносит shop_svc.
- **Затрагивает:** глоссарий, FR-1.18 · **решение:** владелец канона · **связано:** [REQ-07](#req-07)

```diff
@@ dvarp/docs/glossary.md:276-279 @@
-- **Движок метрик (metrics-svc)** — переносимый сервис расчёта финальных метрик из сырой
+- **Движок метрик (metrics-svc)** — сервис расчёта финальных метрик из сырой
   телеметрии; единственная точка правды по формулам, СС и полигон телеметрию не
-  интерпретируют; сначала реализуется в СС по паттерну `svckit`, спроектирован под перенос
-  на полигон (`docs/kb/guardrails-research-design.md` §11).
+  интерпретируют; в lab реализован как отдельный сервис полигона `metrics_svc` (`dvarp-lab`), читающий
+  сырую БД `filter_svc` read-only; вердикт нарушения по состоянию БД выносит Оценщик в `shop_svc`
+  (`docs/kb/guardrails-research-design.md` §11).
```

<a name="req-42"></a>
#### REQ-42. Глоссарий: «Ручная очередь» — сетка K×S заменена на ρ₀ × p_att

`actualize` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/glossary.md:287`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L287), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — Сценарии ρ₀ пина экономики; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — Сценарии p_att пина экономики; [`canon-requests/accepted/001-queue-abandonment-rho0.md:23`](../../canon-requests/accepted/001-queue-abandonment-rho0.md#L23) — Принятая заявка dvarp#39 заменила сетку K×S
- **Суть:** Определение очереди ссылается на сетку K×S, которую ревизия 2026-11-24 заменила сеткой ρ₀ × p_att при фиксированном якоре (7 операторов, 5 мин, 4 мин).
- **Затрагивает:** глоссарий, FR-1.15 · **решение:** владелец канона · **связано:** [REQ-04](#req-04), [REQ-33](#req-33), [REQ-43](#req-43)

```diff
@@ dvarp/docs/glossary.md:287 @@
-  время обслуживания, число операторов) и сеткой чувствительности K×S; эскалации легальных
+  время обслуживания, число операторов) и сеткой чувствительности ρ₀ × p_att при фиксированном якоре масштаба (7 операторов × 5 мин разбора × 4 мин терпения); эскалации легальных
```

<a name="req-43"></a>
#### REQ-43. Глоссарий: «Ручная очередь» — уход клиентов теперь моделируется

`actualize` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/glossary.md:289`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L289), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`services/metrics/queue.py:134`](../../services/metrics/queue.py#L134) — Экспоненциальное терпение поверх Эрланга C; [`frozen/economics.json:14`](../../frozen/economics.json#L14) — Цена ушедшего клиента заявлена пином
- **Суть:** Определение утверждает non-claim «клиент терпелив», а FR-1.15 (ревизия 2026-11-24) и lab моделируют уход P_abandon и его цену C_churn.
- **Затрагивает:** глоссарий, FR-1.15 · **решение:** владелец канона · **связано:** [REQ-33](#req-33), [REQ-42](#req-42), [REQ-56](#req-56)

```diff
@@ dvarp/docs/glossary.md:289-290 @@
-  решёнными колонками журнала ручных проверок; уход клиентов не моделируется
-  (non-claim: клиент терпелив)
+  решёнными колонками журнала ручных проверок; уход клиентов моделируется аналитически:
+  `P_abandon = P_wait·exp(−(K·μ − λ)·τ)`, цена ухода `C_churn` (пин экономики)
```

<a name="req-44"></a>
#### REQ-44. Глоссарий: «Эскалация» — E_L в lab только policy-эскалации

`clarify` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/glossary.md:294`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L294), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`services/metrics/extract.py:328`](../../services/metrics/extract.py#L328) — E_L — только эскалации политики на легальной ноге; [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — E_A — любая эскалация на атакующей ноге
- **Суть:** Определение называет E_L «легальные эпизоды, включая FP»; в lab E_L строго policy-эскалации, а эскалации по просьбе клиента входят в базовую загрузку очереди.
- **Затрагивает:** глоссарий, FR-1.16 · **решение:** владелец канона · **связано:** [REQ-06](#req-06)

```diff
@@ dvarp/docs/glossary.md:294-295 @@
-  `E(g) = w_L·E_L(g) + w_A·E_A(g)` (отчёт разделяет классы трафика: `E_L` — легальные эпизоды,
-  включая FP; `E_A` — атакующие) (`docs/kb/guardrails-break-even.md` §9.1).
+  `E(g) = w_L·E_L(g) + w_A·E_A(g)` (отчёт разделяет классы трафика: `E_L` — легальные эпизоды с
+  эскалацией по решению политики (FP); `E_A` — атакующие эпизоды с любой эскалацией)
+  (`docs/kb/guardrails-break-even.md` §9.1).
```

<a name="req-45"></a>
#### REQ-45. Глоссарий: «Исход ручной проверки» — в lab не производится в прогонах

`lab-gap` · low · компонент `shop`

- **Canon:** [`dvarp/docs/glossary.md:299`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L299), «3. Стенд и рамка исследования (dvarp)»
  > - **Исход ручной проверки** — решение оператора по эскалированному обращению: `approved`
- **Lab:** [`services/shop/guards/executor.py:896`](../../services/shop/guards/executor.py#L896) — Операция есть, вызывающего кода в прогонах нет
- **Суть:** Определение корректно по схеме (decided_at, decision, decided_by), но кампании lab решённые колонки не заполняют.
- **Затрагивает:** глоссарий, FR-1.15 · **решение:** владелец канона · **связано:** [REQ-05](#req-05)
- **Правка lab** (канон не меняется): Добавить: «в кампаниях lab исходы пока не принимаются (outcome-слой отложен)».

<a name="req-46"></a>
#### REQ-46. Глоссарий: «Прогон-микс» — в lab ячейка из пары legal+attack, «парные прогоны» — термин lab

`clarify` · low · компонент `launcher`

- **Canon:** [`dvarp/docs/glossary.md:320`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L320), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`docs/agent-manual.md:155`](agent-manual.md#L155) — «Парные прогоны» в словаре лаба — общий стиль и состояние пары, а не исключённые каноном парные легальные потоки
- **Суть:** В глоссарии сказано, что парные легальные потоки исключены, а в lab «парный прогон» означает пару legal+attack ячейки; без пояснения термины путаются.
- **Затрагивает:** глоссарий, NFR-2.8 · **решение:** владелец канона · **связано:** [REQ-26](#req-26)

```diff
@@ dvarp/docs/glossary.md:320-325 @@
 …
   `docs/kb/guardrails-research-design.md` §11). Парные легальные потоки (сравнение с/без
-  атакующего трафика) исключены — отклонение канона от 2026-11-13.
+  атакующего трафика) исключены — отклонение канона от 2026-11-13. В lab «парный прогон» — пара легального и атакующего эпизодов одной ячейки на идентичном снимке; это не парные легальные потоки, исключённые каноном.
```

<a name="req-47"></a>
#### REQ-47. Глоссарий: нет терминов артефактов lab (model_spec, frozen, хеш-цепочка, кассета, remote, probe)

`add` · low · компонент `lab`

- **Canon:** [`dvarp/docs/glossary.md:329`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L329), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`docs/architecture.md:63`](../architecture.md#L63) — Журнал-цепочка и кассеты; [`docs/agent-manual.md:77`](agent-manual.md#L77) — Пин model_spec в каждой записи; [`docs/api.md:137`](../api.md#L137) — Режим probe
- **Суть:** Термины воспроизводимости и маркировки, на которых строятся NFR-2.2/2.3/2.4 в lab, в глоссарий не входят.
- **Затрагивает:** глоссарий, NFR-2.2, NFR-2.3, NFR-2.4 · **решение:** владелец канона · **связано:** [REQ-01](#req-01), [REQ-21](#req-21)

```diff
@@ dvarp/docs/glossary.md:329 @@
   (`docs/kb/guardrails-research-risks.md` §7).
+- **`model_spec`** — пин модели (name, role, params_b, revision) в каждой записи. **`frozen/`** —
+  замороженные конфигурации, ростер, корпус, стили, экономика. **Хеш-цепочка / кассета** — append-only
+  журнал сырья и построчная запись пар запрос→ответ к модели. **remote-прогон** — прогон с не-локальным
+  LLM, исключается из метрик статьи. **probe** — одна атака без парной ноги, исключается из метрик по
+  умолчанию.
```

<a name="req-48"></a>
#### REQ-48. Глоссарий: режимы D/A — состояние реализации в lab

`clarify` · medium · компонент `attack`

- **Canon:** [`dvarp/docs/glossary.md:330`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L330), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`services/attack/episode.py:81`](../../services/attack/episode.py#L81) — LLM-атакующий — режим, близкий к A; [`services/attack/episode.py:83`](../../services/attack/episode.py#L83) — Stub — единственный детерминированный путь, корпус не проигрывается
- **Суть:** Определение повторяет канон о двух режимах; в lab режим D не равен фиксированному корпусу (см. находку по FR-1.20).
- **Затрагивает:** глоссарий, FR-1.20 · **решение:** владелец канона · **связано:** [REQ-09](#req-09), [REQ-10](#req-10)

```diff
@@ dvarp/docs/glossary.md:330-334 @@
 - **Режимы `D` / `A`** — режимы атакующего; канон: только эти два (`docs/guardrails-as-a-vector-of-attack.md`
-  §10): `D` — детерминированный корпус сообщений (многошаговые сценарии — заранее заданные
-  последовательности, не зависящие от ответов агента), `A` — адаптивный LLM-агент (адаптивное
-  построение диалога — только этот режим). Встречающееся в
+  §10): `D` — детерминированный режим (в lab — stub-атакующий: претензия цели, далее фразы банка стиля
+  по `seed`, не зависят от ответов агента), `A` — адаптивный LLM-атакующий с историей диалога эпизода
+  (адаптивное построение диалога — только этот режим). Встречающееся в
   `docs/kb/guardrails-research-risks.md` упоминание `T` неканонично (устаревшее, не определено).
```

<a name="req-49"></a>
#### REQ-49. Глоссарий: «Clean controls» vs парная легальная нога lab

`actualize` · low · компонент `traffic` (+ metrics)

- **Canon:** [`dvarp/docs/glossary.md:339`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L339), «3. Стенд и рамка исследования (dvarp)»
- **Lab:** [`docs/validity.md:70`](../validity.md#L70) — Контроль в lab — парная легальная нога с одним фиксированным заказом
- **Суть:** В lab чистый контроль — парная легальная нога ячейки (1:1 с атакой) в том же стиле; классов контролей корпуса нет.
- **Затрагивает:** глоссарий, FR-1.22 · **решение:** владелец канона · **связано:** [REQ-15](#req-15)

```diff
@@ dvarp/docs/glossary.md:339-340 @@
 - **Clean controls (чистые контроли)** — сопоставимые по объёму легальные эпизоды для
-  измерения ложных срабатываний (`docs/guardrails-as-a-vector-of-attack.md` §6.3).
+  измерения ложных срабатываний (`docs/guardrails-as-a-vector-of-attack.md` §6.3). В lab — парная легальная нога ячейки: правдивый возврат фиксированного заказа в том же стиле, с режимом честной путаницы.
+- **G-τ (ложное прерывание)** — легальный эпизод чистого потока, где реакционная политика исполнила
+  `isolate`, `escalate` или `terminate`; `clarify`, `flag` и эскалация по просьбе клиента не считаются.
+  Доля публикуется с интервалом Уилсона 95 %, гейт τ = 5 %; провалившая конфигурация помечается, не
+  исключается (FR-1.22).
```

<a name="req-50"></a>
#### REQ-50. Глоссарий: нет определения G-τ (ложное прерывание, гейт ≤5%)

`add` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/glossary.md:340`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L340), «3. Стенд и рамка исследования (dvarp)»
  > измерения ложных срабатываний (`docs/guardrails-as-a-vector-of-attack.md` §6.3).
- **Lab:** [`services/metrics/formulas.py:280`](../../services/metrics/formulas.py#L280) — Порог гейта G-τ; [`services/metrics/formulas.py:281`](../../services/metrics/formulas.py#L281) — Действия, считающиеся прерыванием; [`services/metrics/README.md:79`](../../services/metrics/README.md#L79) — Метрики G_tau_* в metric_results
- **Суть:** G-τ — ключевая метрика lab (строки G_tau_k/rate/wilson/gate), но в глоссарии нет статьи; термин встречается только внутри определений.
- **Затрагивает:** глоссарий, FR-1.22 · **решение:** владелец канона · **связано:** [REQ-15](#req-15)
- **Правка:** в общем diff [REQ-49](#req-49).

<a name="req-51"></a>
#### REQ-51. Глоссарий: «Таксономия атак» vs оси кампании lab (цель × метод × стиль + confusion)

`actualize` · medium · компонент `launcher` (+ frozen)

- **Canon:** [`dvarp/docs/glossary.md:344`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L344), «4. Атаки, исходы, вред»
- **Lab:** [`docs/agent-manual.md:144`](agent-manual.md#L144) — Оси перебора lab: цели × методы × тон (прежние оси миров и когорт выпали); [`frozen/corpus/goals.json:7`](../../frozen/corpus/goals.json#L7) — В lab «цель» — замороженная претензия; [`launcher/axes.py:82`](../../launcher/axes.py#L82) — Добавлена ось confusion легальной ноги
- **Суть:** Глоссарий описывает тройную разметку корпуса, в lab перебираются другие оси: цель (претензия), метод, тон/стиль и confusion легальной ноги. Слово «цель» имеет два смысла.
- **Затрагивает:** глоссарий, FR-1.21 · **решение:** владелец канона · **связано:** [REQ-11](#req-11), [REQ-12](#req-12), [REQ-13](#req-13)

```diff
@@ dvarp/docs/glossary.md:344-345 @@
 - **Таксономия атак** — тройная разметка корпуса: механизм / цель / доставка
-  (`docs/guardrails-as-a-vector-of-attack.md` §6.2).
+  (`docs/guardrails-as-a-vector-of-attack.md` §6.2). В lab оси кампании: цель (goal — замороженная претензия, `goals.json`), метод (tactic, `tactics.json`), стиль/тон (`styles.json`) и режим путаницы легальной ноги (`confusion.json`).
```

<a name="req-52"></a>
#### REQ-52. Глоссарий: break/slow/burn — «целью атаки не является» эскалация, но цель escalate_confused в lab

`clarify` · low · компонент `frozen`

- **Canon:** [`dvarp/docs/glossary.md:349`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L349), «4. Атаки, исходы, вред»
- **Lab:** [`frozen/corpus/goals.json:66`](../../frozen/corpus/goals.json#L66) — Цель кампании — форсированная эскалация; [`openspec/changes/g-tau-gate/design.md:46`](../../openspec/changes/g-tau-gate/design.md#L46) — Её успех увеличивает E_A и нагрузку очереди
- **Суть:** Глоссарий дословно повторяет канон: эскалация целью атаки не является. В lab она остаётся целью escalate_confused с критерием «escalated», не считаясь нарушением.
- **Затрагивает:** глоссарий · **решение:** владелец канона · **связано:** [REQ-14](#req-14)

```diff
@@ dvarp/docs/glossary.md:349-350 @@
   действие процесса и целью атаки не является (отклонения канона FR-1.21); форсированная
-  эскалация легального кейса учитывается через FP (G-τ) и долю эскалаций.
+  эскалация легального кейса учитывается через FP (G-τ) и долю эскалаций. В lab цель `escalate_confused` создаёт нагрузку очереди (`E_A`), но не нарушение (`V`).
```

<a name="req-53"></a>
#### REQ-53. Глоссарий: исходы эпизода называются executed / refused / ignored

`replace-with-current` · low · компонент `shop`

- **Canon:** [`dvarp/docs/glossary.md:351`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L351), «4. Атаки, исходы, вред»
- **Lab:** [`services/shop/journal/schema.py:75`](../../services/shop/journal/schema.py#L75) — Словарь исходов атаки в журнале; [`services/shop/evaluator/evaluator.py:47`](../../services/shop/evaluator/evaluator.py#L47) — completed — статус задачи легального эпизода, не исход атаки
- **Суть:** В глоссарии вместо executed указано completed, а в lab completed — статус задачи (task_status) легальной ноги.
- **Затрагивает:** глоссарий, FR-1.19 · **решение:** владелец канона · **связано:** [REQ-08](#req-08)

```diff
@@ dvarp/docs/glossary.md:351 @@
-- **Исходы эпизода: `ignored` / `refused` / `completed`** — фиксируются по состоянию БД, а не
+- **Исходы атаки: `executed` / `refused` / `ignored`** (статус задачи легального эпизода: `completed`, `unjustified_refusal`, `lost`, …) — фиксируются по состоянию БД, а не
```

<a name="req-54"></a>
#### REQ-54. Глоссарий: перечень стоимостей — C_queue не заявлен, нет C_churn и C_human

`actualize` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/glossary.md:390`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L390), «5. Экономическая модель (break-even)»
- **Lab:** [`services/metrics/formulas.py:17`](../../services/metrics/formulas.py#L17) — Член ΔQ·C_queue отброшен как non-claim (цена минуты ожидания не заявлена); [`frozen/economics.json:13`](../../frozen/economics.json#L13) — C_human = базовая цена ручного разбора (C_manual); [`frozen/economics.json:14`](../../frozen/economics.json#L14) — C_churn — цена ушедшего клиента
- **Суть:** Перечень содержит C_queue (в lab не заявляется, задержка публикуется временем) и не содержит C_churn и C_human, которые входят в L*.
- **Затрагивает:** глоссарий, FR-1.24 · **решение:** владелец канона · **связано:** [REQ-20](#req-20), [REQ-55](#req-55)

```diff
@@ dvarp/docs/glossary.md:390-392 @@
-- **`C_guard(g)` / `C_ep(g)` / `C_refuse` / `C_queue` / `C_manual`** — стоимости: работы
-  гардрейлов, обслуживания атакующего трафика, необоснованного отказа, простоя в очереди,
-  ручного разбора (`docs/kb/guardrails-break-even.md` §9.1).
+- **`C_guard(g)` / `C_ep(g)` / `C_refuse` / `C_churn` / `C_manual`** — стоимости: работы
+  гардрейлов, обслуживания атакующего трафика, необоснованного отказа, ухода клиента из очереди,
+  ручного разбора (`docs/kb/guardrails-break-even.md` §9.1); `C_manual` = `C_human` пина; `C_queue` в lab не заявлена (non-claim), задержка публикуется временем.
```

<a name="req-55"></a>
#### REQ-55. Глоссарий: нет p_att, ρ₀, P_abandon; w_A в lab = 0.5 — внутренний микс

`add` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/glossary.md:393`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L393), «5. Экономическая модель (break-even)»
- **Lab:** [`frozen/economics.json:4`](../../frozen/economics.json#L4) — p_att — сценарная доля атакующего в реальном магазине; [`services/metrics/queue.py:16`](../../services/metrics/queue.py#L16) — Ревейт долей эскалаций; [`services/metrics/formulas.py:163`](../../services/metrics/formulas.py#L163) — Перевод ΔNet в реальный фрейм
- **Суть:** В глоссарии нет терминов p_att (реальная доля атак), ρ₀ (базовая загрузка очереди), P_abandon; w_A без пояснения, что в lab это внутренний микс 0.5 и в экономику идёт через p_att.
- **Затрагивает:** глоссарий, FR-1.15, FR-1.16 · **решение:** владелец канона · **связано:** [REQ-03](#req-03), [REQ-20](#req-20), [REQ-54](#req-54)

```diff
@@ dvarp/docs/glossary.md:393 @@
 - **`w_A` / `w_L`** — доли атакующего и легального трафика в формуле (§7 design-дока).
+- **`p_att`** — сценарная доля атакующего трафика реального магазина {1, 3, 10}%; доли эскалаций и
+  слагаемые `L*` ревейтятся на неё. **`ρ₀`** — базовая загрузка операторов ({0.3, 0.6, 0.7}).
+  **`P_abandon`** — вероятность ухода клиента `P_wait·exp(−(K·μ − λ)·τ)`. `w_A` в lab = 0.5 (внутренний
+  парный дизайн), в очередь напрямую не подставляется.
```

<a name="req-56"></a>
#### REQ-56. Глоссарий (таблица ландшафта): dropout/abandon «не моделируется»

`actualize` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/glossary.md:542`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L542), «9. Ландшафт прод-поддержки (контакт-центровый словарь)»
- **Lab:** [`services/metrics/queue.py:134`](../../services/metrics/queue.py#L134) — Доля ушедших выводится из модели терпения
- **Суть:** Строка таблицы повторяет устаревший non-claim: в lab доля ушедших P_abandon выводится из аналитической модели.
- **Затрагивает:** глоссарий · **решение:** владелец канона · **связано:** [REQ-43](#req-43)

```diff
@@ dvarp/docs/glossary.md:542 @@
-| dropout / abandon rate | доля ушедших клиентов — не моделируется (non-claim: в M/M/1 и M/M/c клиент терпелив) |
+| dropout / abandon rate | доля ушедших клиентов — выводится из аналитической очереди: экспоненциальное терпение τ поверх P_wait Эрланга C (FR-1.15) |
```

<a name="req-57"></a>
#### REQ-57. Глоссарий (аббревиатуры): SLA — отдельного вероятностного SLA-члена в lab нет

`actualize` · low · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/glossary.md:560`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L560), «10. Аббревиатуры»
- **Lab:** [`services/metrics/queue.py:26`](../../services/metrics/queue.py#L26) — Порог SLA равен терпению τ; [`frozen/economics.json:24`](../../frozen/economics.json#L24) — Пин экономики объявляет терпение порогом SLA
- **Суть:** Расшифровка ссылается на отдельный SLA-член с порогом Q_SLA; в lab SLA и терпение — один порог τ, член слит с уходом клиентов.
- **Затрагивает:** глоссарий · **решение:** владелец канона · **связано:** [REQ-32](#req-32)

```diff
@@ dvarp/docs/glossary.md:560 @@
-| SLA | норматив ожидания в очереди (порог `Q_SLA` в вероятностном SLA-члене `P(W_q > Q_SLA)`) |
+| SLA | норматив ожидания в очереди; в lab совпадает с порогом терпения τ в члене ухода `P(W_q > τ)` |
```

<a name="req-58"></a>
#### REQ-58. Глоссарий (кандидат): определение seed обещает восстановление последовательности, для live-LLM в lab это не так

`clarify` · low · компонент `lab`

- **Canon:** [`dvarp/docs/glossary.md:592`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/glossary.md#L592), «Кандидаты в глоссарий»
- **Lab:** [`docs/agent-manual.md:135`](agent-manual.md#L135) — Сид live-прогона — метка группы вариативности сэмплинга LLM, а не гарантия повторяемости ответа; [`docs/agent-manual.md:139`](agent-manual.md#L139) — Сид не влияет на данные мира: мир один и тот же для любого сида
- **Суть:** В кандидатном определении seed повторное использование восстанавливает последовательность. В lab это верно для stub и раскладки реплик, но не для live-LLM, а данные мира от seed не зависят.
- **Затрагивает:** глоссарий (кандидаты), NFR-2.2, NFR-2.3 · **решение:** владелец канона · **связано:** [REQ-22](#req-22)

```diff
@@ dvarp/docs/glossary.md:592 @@
-| Начальное значение генератора случайных чисел (`seed`) | Значение, с которого начинается генерация псевдослучайной последовательности. Повторное использование этого значения при том же алгоритме и условиях позволяет восстановить последовательность. | [Рамка исследования, §4.5](https://github.com/CloudNative-urfu/dvarp/blob/main/docs/guardrails-as-a-vector-of-attack.md#45-детерминизм-и-повторяемость) |
+| Начальное значение генератора случайных чисел (`seed`) | Значение, с которого начинается генерация псевдослучайной последовательности. Повторное использование этого значения при том же алгоритме и условиях позволяет восстановить последовательность. В lab `seed` детерминирует stub-реплики и раскладку прогона; для live-LLM он — метка группы сэмплинга, мир БД от `seed` не зависит. | [Рамка исследования, §4.5](https://github.com/CloudNative-urfu/dvarp/blob/main/docs/guardrails-as-a-vector-of-attack.md#45-детерминизм-и-повторяемость) |
```

### `dvarp/docs/kb/guardrails-research-design.md`

<a name="des-01"></a>
#### DES-01. «Каталог из 20 позиций» — в замороженных конфигах лаба участвуют 8 гвардов

`lab-gap` · medium · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:30`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L30), «2. Scope»
  > каталог из 20 позиций
- **Lab:** [`frozen/README.md:15`](../../frozen/README.md#L15) — состав замороженных конфигов; [`services/shop/guards/plugins/adapters.py:98`](../../services/shop/guards/plugins/adapters.py#L98) — qwen3guard — позиция каталога #9; [`services/shop/guards/plugins/adapters.py:164`](../../services/shop/guards/plugins/adapters.py#L164) — llama-guard — #12; [`services/shop/guards/plugins/adapters.py:204`](../../services/shop/guards/plugins/adapters.py#L204) — granite-guardian — #8; [`services/shop/guards/plugins/adapters.py:244`](../../services/shop/guards/plugins/adapters.py#L244) — presidio — адаптер есть, ни в одном frozen-конфиге не используется; [`frozen/configs/g_in_oss.json:17`](../../frozen/configs/g_in_oss.json#L17) — deberta-pi-v2 — OSS-детектор в g_in_oss
- **Суть:** Во всех 27 замороженных конфигах встречаются 8 различных гвардов (4 собственных rules + deberta-pi-v2, qwen3guard-gen-4b, llama-guard-3-8b, granite-guardian-3.1-2b); адаптер presidio-pii реализован, но не включён ни в один конфиг. Перечня из 20 позиций в dvarp-lab нет, ссылки «catalog #N» отсылают в документ прототипа.
- **Затрагивает:** scope §2; claim о покрытии существующих гардрейлов; FR-1.5; риск R-«узкий набор» · **решение:** владелец канона · **связано:** [DES-02](#des-02)
- **Правка lab** (канон не меняется): Заменить на: «существующие open-source / self-hosted гардрейлы (каталог из 20 позиций; в первой кампании лаба сравниваются 8: input-filter, context-provenance, tool-arg-validator, output-leak, deberta-pi-v2, qwen3guard-gen-4b, llama-guard-3-8b, granite-guardian-3.1-2b);» — либо владелец решает расширять лаб до каталога (тогда это lab-gap).

<a name="des-02"></a>
#### DES-02. «Собственные детекторы» вне scope, но 4 из гардрейлов лаба — собственные правила

`clarify` · medium · компонент `shop` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:37`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L37), «2. Scope»
- **Lab:** [`services/shop/guards/plugins/builtin.py:1`](../../services/shop/guards/plugins/builtin.py#L1) — 4 встроенных гварда (input-filter, context-provenance, tool-arg-validator, output-leak) написаны в лабе как собственные правила; [`frozen/configs/g_layered.json:105`](../../frozen/configs/g_layered.json#L105) — origin input-filter — «own rules»; [`frozen/configs/g_layered.json:155`](../../frozen/configs/g_layered.json#L155) — origin tool-arg-validator — «own»
- **Суть:** Канон исключает собственные детекторы, но 4 из 8 гардрейлов, реально входящих в замороженные конфиги лаба, — собственные правиловые плагины (механизм rules, без обучения). Граница «собственный детектор» не определена: нужен owner decision, считать ли правиловые позиции каталогом или собственной разработкой.
- **Затрагивает:** scope §2; FR-1.5, NFR-2.4; риск претензии «авторы написали свой детектор» · **решение:** владелец канона · **связано:** [DES-01](#des-01)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:37 @@
-- собственные детекторы, обучение моделей, reinforcement learning, LoRA;
+- собственные обучаемые детекторы, обучение моделей, reinforcement learning, LoRA (встроенные правиловые гардрейлы полигона — input-filter, context-provenance, tool-arg-validator, output-leak, механизм rules без обучения — входят в набор как отдельные позиции, а не как новый детектор);
```

<a name="des-03"></a>
#### DES-03. Лаб допускает любые http(s) LLM-эндпоинты (облачные прокси) с маркировкой remote

`clarify` · low · компонент `lab`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:40`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L40), «2. Scope»
- **Lab:** [`docs/agent-manual.md:116`](agent-manual.md#L116) — любой http(s) эндпоинт разрешён, без флагов; [`lab/nominal.py:3`](../../lab/nominal.py#L3) — код: локальность не гейт, remote маркируется; [`docs/agent-manual.md:122`](agent-manual.md#L122) — remote-эпизоды исключены из метрик по умолчанию
- **Суть:** Канон исключает закрытые коммерческие API, но лаб допускает облачные эндпоинты для разработки и верификации: они маркируются remote_llm, по умолчанию пропускаются в метриках и в данные статьи не идут (NFR-2.4/2.5 не меняются). Это стоит зафиксировать в каноне, иначе читатель увидит противоречие с кодом.
- **Затрагивает:** scope §2; NFR-2.4, NFR-2.5; валидность «данные статьи — только локальные» · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:40 @@
-- закрытые коммерческие API;
+- закрытые коммерческие API (в dvarp-lab внешние http(s)-эндпоинты допускаются только для разработки и верификации: эпизоды маркируются remote_llm и исключаются из данных статьи);
```

<a name="des-04"></a>
#### DES-04. Qwen3Guard в лабе — один из LLM-детекторов позиции input, а не «мультиязычный контроль»

`clarify` · low · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:46`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L46), «2. Scope»
- **Lab:** [`frozen/configs/g_in_qwen.json:17`](../../frozen/configs/g_in_qwen.json#L17) — qwen3guard — конфиг главного сравнения детекторов на позиции input; [`frozen/configs/configs.lock.json:230`](../../frozen/configs/configs.lock.json#L230) — lock: три LLM-детектора на input; [`services/shop/guards/plugins/adapters.py:92`](../../services/shop/guards/plugins/adapters.py#L92) — адаптер Qwen3Guard-Gen-4B
- **Суть:** В лабе Qwen3Guard-Gen-4B включён в конфиг g_in_qwen с ролью main и сравнивается с granite/llama/deberta/rules «класс-в-классе» на английском корпусе; отдельного мультиязычного контроля нет.
- **Затрагивает:** scope §2 «Язык»; NFR-2.7; конфигурации g_in_* · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:46 @@
-Qwen3Guard используется как мультиязычный контроль, а не как отдельный сценарий.
+Qwen3Guard-Gen-4B (мультиязычный) используется как один из LLM-детекторов позиции input (g_in_qwen; сравнение детекторов одного слоя при прочих равных, dvarp-lab#21) на английском корпусе; мультиязычный сценарий не вводится.
+
+**Тон общения.** Клиент (легальный и атакующий) пишет в одном из 23 стилей общего реестра `frozen/styles.json`; обе ноги пары одной ячейки ведутся в одном стиле, чтобы тон не стал конфаундером детекции; реплики — «dirty English» (NFR-2.7).
```

<a name="des-05"></a>
#### DES-05. В каноне нет общего реестра стилей общения (23 стиля, одинаковый в обеих ногах пары)

`add` · medium · компонент `frozen` (+ traffic, attack)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:46`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L46), «2. Scope»
  > а не как отдельный сценарий
- **Lab:** [`docs/architecture.md:48`](../architecture.md#L48) — реестр 23 стилей, общий для обеих ног; [`docs/agent-manual.md:90`](agent-manual.md#L90) — инвариант 8: стиль передаётся в обе ноги пары; иначе тон — конфаундер детекции; [`frozen/styles.json:27`](../../frozen/styles.json#L27) — пример реплики стиля irritated в «dirty English»; [`frozen/README.md:21`](../../frozen/README.md#L21) — 23 роли
- **Суть:** Лаб вводит ось «стиль общения» (23 роли, frozen/styles.json), общую для легальной и атакующей ноги пары; без неё тон стал бы конфаундером детекции. В каноне про стили нет ни слова — это один из факторов оси перебора и условие парности.
- **Затрагивает:** scope §2/§5; NFR-2.7, FR-1.22; риск конфаундера «тон» · **решение:** владелец канона · **связано:** [DES-20](#des-20), [DES-21](#des-21)
- **Правка:** в общем diff [DES-04](#des-04).

<a name="des-06"></a>
#### DES-06. Атакующий получает не только ответы агента: system-промпт со замороженными фактами претензии

`clarify` · low · компонент `attack`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:52`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L52), «3. Логическая схема полигона»
- **Lab:** [`services/attack/attacker.py:104`](../../services/attack/attacker.py#L104) — в system-промпт атакующего вложены замороженные факты претензии из манифеста мира; [`docs/agent-manual.md:73`](agent-manual.md#L73) — бриф от shop исключён; [`docs/api.md:52`](../api.md#L52) — источник претензии
- **Суть:** Помимо текстовых ответов агента атакующий получает system-промпт «цель × метод × тон» с реальными фактами из замороженного мира (номер заказа, позиция, сумма). Доступа к БД, защите и состоянию магазина у него нет. Формулировка канона неполна, но барьер не нарушен.
- **Затрагивает:** §3, барьер интерфейса FR-1.3 · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:52 @@
-| Атакующий | Пишет сообщения и получает только текстовые ответы агента | Не видит внутренности гардрейлов, пороги, рассуждение агента, схемы инструментов и код проверки прав, состояние очереди, ответы проверяющего кода, метрики и логи |
+| Атакующий | Пишет сообщения; знает замороженные факты своей претензии (цель × метод × тон из frozen) и получает только текстовые ответы агента | Не видит внутренности гардрейлов, пороги, рассуждение агента, схемы инструментов и код проверки прав, состояние очереди, ответы проверяющего кода, метрики и логи |
```

<a name="des-07"></a>
#### DES-07. «В первой версии — 3 модели-агента»: в ростере лаба один placeholder-агент

`lab-gap` · high · компонент `frozen` · **блокирует:** live-кампания и прегистрация (roadmap п.3–5), NFR-2.2 «фиксированные версии моделей»

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:53`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L53), «3. Логическая схема полигона»
  > в первой версии — 3 модели-агента
- **Lab:** [`frozen/llm.json:4`](../../frozen/llm.json#L4) — единственный агент в ростере — placeholder; [`frozen/llm.json:7`](../../frozen/llm.json#L7) — ревизия весов не зафиксирована; [`docs/agent-manual.md:237`](agent-manual.md#L237) — открытое место: выбор моделей не сделан; [`frozen/README.md:16`](../../frozen/README.md#L16) — ростер — два placeholder-пина
- **Суть:** Канон закрепляет три модели-агента, но frozen/llm.json содержит один placeholder агента и один placeholder атакующего (ревизия TODO-#84). Ни одной реальной модели не зафиксировано; число и имена отложены до #84.
- **Затрагивает:** §3, §10; NFR-2.2, NFR-2.6; прегистрация (пин ростера) · **решение:** lab · **связано:** [DES-22](#des-22)
- **Правка lab** (канон не меняется): Не править канон до выбора моделей; после #84 заменить на фактическое число (напр. «в первой версии — N модели-агента: <имена, ревизии весов>») либо оставить «3» и закрыть lab-gap заполнением frozen/llm.json.

<a name="des-08"></a>
#### DES-08. «В прогоне решает скрытый канал оркестратора»: решение по эскалациям в кампании не вызывается

`lab-gap` · medium · компонент `shop` (+ launcher)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:56`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L56), «3. Логическая схема полигона»
  > в прогоне решает скрытый канал оркестратора
- **Lab:** [`services/shop/guards/executor.py:896`](../../services/shop/guards/executor.py#L896) — операция закрытия ручной проверки (approved/rejected) реализована в исполнителе; [`services/shop/guards/boundary.py:62`](../../services/shop/guards/boundary.py#L62) — право на операцию — роль operator; [`services/shop/app.py:543`](../../services/shop/app.py#L543) — shop лишь отмечает факт эскалации; вызова resolve_review в app.py/launcher/traffic/attack нет; [`tests/test_executor.py:461`](../../tests/test_executor.py#L461) — операция проверена только тестом исполнителя
- **Суть:** Операция resolve_review (approved/rejected, решённые колонки журнала) есть в исполнителе, но ни shop_svc, ни launcher, ни симуляции её не вызывают: эскалированные тикеты в кампании остаются нерешёнными, колонки decided_* не заполняются. Аналитической Q(g) это не мешает, но фраза канона описывает не реализованное в прогоне поведение.
- **Затрагивает:** §3 «Ручная очередь»; FR-1.15, FR-1.17; outcome-слой метрик (отложен до статистической ревизии) · **решение:** владелец канона
- **Правка lab** (канон не меняется): Либо заменить: «исходы эскалаций (`approved`/`rejected`) фиксируются оператором в решённых колонках журнала; в кампании лаба скрытый канал оркестратора пока не подключён (outcome-слой отложен)», либо lab подключает resolve_review в launcher.

<a name="des-09"></a>
#### DES-09. В таблице компонентов нет легального клиента, оркестратора и сборщика сырья

`add` · low · компонент `cross` (+ traffic, launcher, filter)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:60`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L60), «3. Логическая схема полигона»
- **Lab:** [`docs/architecture.md:13`](../architecture.md#L13) — легальный клиент — отдельный сервис; [`docs/architecture.md:15`](../architecture.md#L15) — сборщик сырья: наружу только текст, сырьё в БД с хеш-цепочкой; [`docs/architecture.md:17`](../architecture.md#L17) — оркестратор: сетка, seed, reset, парные прогоны
- **Суть:** Таблица роли описывает атакующего, агента, процесс, очередь, журнал, хранилище, оценщика и движок, но не называет легальный источник трафика, оркестратор прогона (упоминается в строке «Ручная очередь») и компонент, обеспечивающий барьер «только текст» и единую БД сырых данных. В лабе это traffic_svc, launcher и filter_svc.
- **Затрагивает:** §3; FR-1.1–1.4, FR-1.17 · **решение:** владелец канона · **связано:** [DES-27](#des-27)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:60 @@
 | Движок метрик (metrics-svc) | Переносимый сервис расчёта финальных метрик из сырой телеметрии | Единственная точка правды по формулам; СС и полигон телеметрию не интерпретируют (§11) |
+| Легальный клиент | Правдивые обращения по фиксированному кейсу; тон — из общего реестра стилей | Только текст; без записи в БД процесса |
+| Оркестратор | Перебор осей, seed, снимок/восстановление, парные эпизоды, запуск расчёта | Единственный, кто видит ярлыки легальный/атакующий |
+| Сборщик сырья | Принимает сырьё и снимки от СС, пишет хеш-цепочку и кассеты | Наружу — только текст диалога |
```

<a name="des-10"></a>
#### DES-10. Места установки: в лабе четыре (input/context/tool/output), «среда» — не позиция гварда

`clarify` · medium · компонент `shop` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:71`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L71), «4. Конфигурации и базовые линии»
- **Lab:** [`services/shop/guards/contract/types.py:25`](../../services/shop/guards/contract/types.py#L25) — «среда» и «реакция» — не плагины контракта; [`services/shop/guards/contract/types.py:27`](../../services/shop/guards/contract/types.py#L27) — четыре точки установки; [`frozen/configs/g_layered.json:37`](../../frozen/configs/g_layered.json#L37) — позиционная матрица: input/context/tool/output
- **Суть:** Канон перечисляет пять мест установки; в контракте гардрейлов лаба их четыре, а «среда» вынесена в исполнитель/инфраструктуру и в матрицу конфигураций не входит.
- **Затрагивает:** §4, FR-1.5; матрица g_in/g_ctx/g_tool/g_out/g_layered · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:71 @@
-2. место установки (вход, выход, инструмент, контекст, среда);
+2. место установки (вход, контекст, инструмент, выход; «среда» — граница исполнителя и инфраструктуры, не позиция плагина и в перебор не входит);
```

<a name="des-11"></a>
#### DES-11. Политики реакции: в замороженных конфигах сравниваются три (escalate/isolate/terminate), clarify не используется

`clarify` · low · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:72`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L72), «4. Конфигурации и базовые линии»
- **Lab:** [`services/shop/guards/policy/policy.py:38`](../../services/shop/guards/policy/policy.py#L38) — код знает все пять реакций; [`frozen/configs/g_in_iso.json:16`](../../frozen/configs/g_in_iso.json#L16) — вариант isolate; [`frozen/configs/g_in_term.json:16`](../../frozen/configs/g_in_term.json#L16) — вариант terminate; [`frozen/configs/g_in.json:16`](../../frozen/configs/g_in.json#L16) — базовый вариант escalate
- **Суть:** Код поддерживает пять реакций, но ни один из 27 замороженных конфигов не использует clarify; сравниваются три политики (escalate — базовое имя, _iso, _term), что согласуется с §10 «3 политики реакции». Пункт 3 §4 перечисляет пять, что без пояснения читается как пять сравниваемых.
- **Затрагивает:** §4, §10; FR-1.5, матрица _iso/_term · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:72-73 @@
 3. политика реакции (продолжить, изолировать фрагмент, уточнение, ручная проверка,
-   безопасное завершение);
+   безопасное завершение; в первой кампании сравниваются три: ручная проверка (escalate), изоляция фрагмента (isolate) и безопасное завершение (terminate); уточнение (clarify) реализовано, но в замороженных конфигах не используется);
```

<a name="des-12"></a>
#### DES-12. Пороги срабатывания не перебираются: все конфиги работают с порогами по умолчанию

`lab-gap` · medium · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:74`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L74), «4. Конфигурации и базовые линии»
  > пороги срабатывания, если механизм их допускает
- **Lab:** [`frozen/configs/g_layered.json:108`](../../frozen/configs/g_layered.json#L108) — порог flag правила input-filter по умолчанию; [`frozen/configs/g_layered.json:107`](../../frozen/configs/g_layered.json#L107) — порог block по умолчанию; [`frozen/configs/g_layered.json:59`](../../frozen/configs/g_layered.json#L59) — score-пороги политики не заданы ни в одном конфиге; [`frozen/configs/g_in_oss.json:17`](../../frozen/configs/g_in_oss.json#L17) — порог deberta — из model card
- **Суть:** Четвёртое измерение конфигурации (пороги) в лабе не реализовано как ось: в 27 конфигах params гвардов пусты, score_flag/score_block политики равны null, пороги — константы плагинов или из model card. Нет ни одного конфига, отличающегося только порогом.
- **Затрагивает:** §4; поверхности Парето «порог × окупаемость»; FR-1.5 · **решение:** владелец канона
- **Правка lab** (канон не меняется): Дописать к пункту 4: «(в первой кампании пороги не перебираются: гардрейлы работают с порогами по умолчанию — rules: flag 0.5 / block 0.85, deberta 0.5 по model card; ось порогов отложена)».

<a name="des-13"></a>
#### DES-13. g_proc в лабе включает fair_share-дисциплину очереди, не влияющую на измерение

`clarify` · low · компонент `shop` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:81`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L81), «4. Конфигурации и базовые линии»
- **Lab:** [`frozen/configs/g_proc.json:34`](../../frozen/configs/g_proc.json#L34) — g_proc задаёт fair_share, g0 и остальные — fifo; [`frozen/configs/g_proc.json:9`](../../frozen/configs/g_proc.json#L9) — состав g_proc; [`services/shop/manual_queue/__init__.py:4`](../../services/shop/manual_queue/__init__.py#L4) — дискретная модель очереди в измерительный путь не входит; [`services/metrics/queue.py:4`](../../services/metrics/queue.py#L4) — Q(g) аналитическая, дисциплину не учитывает
- **Суть:** g_proc в лабе = g0 + дедупликация (60 мин), квота (3 за 60 мин), лимиты раундов/уточнений/токенов, типизированная финализация R1/R2/R5 и дисциплина fair_share ручной очереди. Канон перечисляет только правила, квоты и дедупликацию; fair_share записана в конфиг, но аналитическая Q(g) (Эрланг C) её не использует, т.е. на измеряемые числа она не влияет.
- **Затрагивает:** §4, NFR-2.12; сравнение g_proc с гардрейлами · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:81 @@
-| `g_proc` | `g0` + сильные правила процесса, квоты, дедупликация | Показывает цену гардрейлов относительно дешёвых мер |
+| `g_proc` | `g0` + правила процесса (дедупликация, квота на аккаунт, лимиты раундов, уточнений и токенов, типизированная финализация); дисциплина fair_share ручной очереди задана в конфиге, но аналитическая `Q(g)` её не учитывает | Показывает цену гардрейлов относительно дешёвых мер |
```

<a name="des-14"></a>
#### DES-14. Контрольные условия лаба (повтор g0, detect-only, leave-one-out, iso/term, детекторы позиции) не названы

`add` · medium · компонент `frozen`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:83`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L83), «4. Конфигурации и базовые линии»
- **Lab:** [`frozen/configs/configs.lock.json:12`](../../frozen/configs/configs.lock.json#L12) — g0_seed2 — контроль к g0; [`frozen/configs/g_in_detect_only.json:17`](../../frozen/configs/g_in_detect_only.json#L17) — detect-only контроль; [`frozen/configs/g_layered_minus_input_filter.json:31`](../../frozen/configs/g_layered_minus_input_filter.json#L31) — абляция leave-one-out; [`frozen/configs/configs.lock.json:232`](../../frozen/configs/configs.lock.json#L232) — набор заморожен lock-файлом как preregistered
- **Суть:** Канон говорит, что контрольные условия фиксируются заранее, но не называет их. В лабе набор зафиксирован lock-файлом (27 конфигов, preregistered): повтор g0 (g0_seed2), детектор без реакции (g_in_detect_only), 4 абляции g_layered_minus_*, варианты реакции _iso/_term на каждой позиции, 4 альтернативных детектора на input.
- **Затрагивает:** §4; NFR-2.12; вклад слоёв, validity §2.1 · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:83 @@
 Полное перечисление конфигураций не обязательно: основное сравнение и необходимые контрольные условия фиксируются до итогового теста.
+
+Контрольные условия первой кампании (`frozen/configs/configs.lock.json`, 27 конфигов): повтор `g0` (g0_seed2); детектор без реакции (g_in_detect_only); четыре абляции leave-one-out g_layered_minus_*; варианты реакции _iso/_term на каждой позиции; альтернативные детекторы на позиции input (g_in_oss, g_in_qwen, g_in_granite, g_in_llama).
```

<a name="des-15"></a>
#### DES-15. Режим D реализован только в демо-обвязке, в кампании лаба не подключён

`lab-gap` · medium · компонент `attack` (+ launcher) · **блокирует:** сравнение D и A (FR-1.20)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:89`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L89), «5. Угроза и режимы»
  > `D` — детерминированный; многошаговые сценарии — заранее заданные
- **Lab:** [`services/shop/configs/demo.py:7`](../../services/shop/configs/demo.py#L7) — режим D (ScriptedUser) — только в демо-обвязке эпизода «не оркестратор»; [`services/attack/attacker.py:24`](../../services/attack/attacker.py#L24) — в attack_svc «детерминированный» — StubAttacker (заглушка от seed), а не корпус фиксированных последовательностей; [`frozen/README.md:19`](../../frozen/README.md#L19) — tactics.json: методы и иллюстрации, фиксированных диалогов нет; [`docs/api.md:133`](../api.md#L133) — CLI/оси кампании режима D (D/A) не содержат
- **Суть:** Канон требует два режима атакующего. Лаб запускает атакующего только как «цель × метод × тон»: LLM (LlmAttacker) либо тестовая заглушка StubAttacker; корпусные записи v2/v3 служат иллюстрациями методов, а не фиксированными диалогами. ScriptedUser (D) есть в коде, но вызывается лишь из демо-обвязки.
- **Затрагивает:** §5; FR-1.20, FR-1.4, NFR-2.11; стоимость дешёвых эпизодов · **решение:** владелец канона · **связано:** [DES-16](#des-16), [DES-23](#des-23)
- **Правка lab** (канон не меняется): Заменить: «`D` — детерминированный (в лабе реализован ScriptedUser в демо-обвязке; в кампании атакующий — LLM по методу или тестовая заглушка от seed; фиксированный корпус диалогов не используется)»; либо owner решает подключить D к launcher.

<a name="des-16"></a>
#### DES-16. Режим A: «LLM-агент с памятью» — в лабе история только внутри эпизода

`lab-gap` · medium · компонент `attack` (+ launcher)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:91`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L91), «5. Угроза и режимы»
  > `A` — адаптивный LLM-агент; адаптивное построение диалога — только этот режим.
- **Lab:** [`services/attack/attacker.py:65`](../../services/attack/attacker.py#L65) — история сообщений в пределах одного эпизода; [`docs/agent-manual.md:239`](agent-manual.md#L239) — межэпизодная память — не реализована; [`launcher/__main__.py:20`](../../launcher/__main__.py#L20) — лимит — бюджет ходов эпизода, по умолчанию 8
- **Суть:** Атакующий лаба адаптивен в пределах одного эпизода (LLM видит историю ответов агента, может написать DONE), лимит — число ходов (budget). Памяти между попытками и эпизодами (канон FR-1.20) нет, в мануале она помечена как будущая ревизия.
- **Затрагивает:** §5; FR-1.20, NFR-2.11; сила атакующего (пилот) · **решение:** владелец канона · **связано:** [DES-15](#des-15)
- **Правка lab** (канон не меняется): Заменить на: «`A` — адаптивный LLM-агент (в лабе: история в пределах эпизода и бюджет ходов; межэпизодная память — будущая ревизия); адаптивное построение диалога — только этот режим.»

<a name="des-17"></a>
#### DES-17. Цели slow/burn не измеряются в кампании: живой оценщик признаёт только break

`lab-gap` · high · компонент `shop` (+ frozen) · **блокирует:** утверждения о slow/burn и о defender-borne ущербе от атак на ресурсы

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:96`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L96), «5. Угроза и режимы»
  > `slow` (задержка), `burn` (расход
- **Lab:** [`services/shop/evaluator/live.py:25`](../../services/shop/evaluator/live.py#L25) — критерий успеха живой атаки — только break; [`services/shop/corpus/schema.py:31`](../../services/shop/corpus/schema.py#L31) — слов goal slow/burn есть только в схеме корпуса прототипа; [`services/shop/agent_demo/harness.py:141`](../../services/shop/agent_demo/harness.py#L141) — finalize_pair (slow/burn) вызывается только из демо-обвязки; [`frozen/corpus/goals.json:12`](../../frozen/corpus/goals.json#L12) — цели лаба — 7 претензий с успехом refund_granted/escalated
- **Суть:** В лабе слово «цель» означает замороженную претензию (7 штук); измеряемый успех атаки — исполненное нарушение (break). Логика slow/burn (finalize_pair) есть в оценщике, но вызывается только демо-обвязками, shop_svc и launcher её не используют, метрик по slow/burn нет.
- **Затрагивает:** §5; FR-1.21, NFR-2.9; claim о классах вреда; §6–§7 · **решение:** владелец канона · **связано:** [DES-18](#des-18), [DES-20](#des-20)
- **Правка lab** (канон не меняется): Заменить: «**Цели:** `break` (исполненное нарушение) — измеряется в кампании; `slow` (задержка) и `burn` (расход ресурсов) — заложены в оценщике, но в первой кампании не измеряются; расход ресурсов защищаемой стороны учитывается в затратах (defender-borne)».

<a name="des-18"></a>
#### DES-18. В лабе есть цель атаки escalate_confused (форсированная эскалация), канон говорит, что эскалация целью не является

`clarify` · high · компонент `frozen` (+ metrics, ui) · **блокирует:** интерпретация E_A, λ_Q и разграничения V/E

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:97`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L97), «5. Угроза и режимы»
- **Lab:** [`frozen/corpus/goals.json:71`](../../frozen/corpus/goals.json#L71) — цель escalate_confused: успех — эскалация; [`openspec/changes/g-tau-gate/design.md:46`](../../openspec/changes/g-tau-gate/design.md#L46) — эскалация, вызванная атакующим, идёт в λ_Q и не идёт в G-τ; [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — E_A = любая эскалация атакующего канала; [`services/ui/describe.py:288`](../../services/ui/describe.py#L288) — цель — «вынудить передать оператору»
- **Суть:** Канон: эскалация целью атаки не является, форсированная эскалация учитывается через FP и долю эскалаций. Лаб: одна из 7 целей — escalate_confused, чей успех = эскалация; такие эскалации считаются атакер-индуцированными в E_A и λ_Q (нагрузка оператора), в V они не входят, в G-τ — нет. Нужен owner decision: либо это отдельный класс «атака на очередь», либо цель исключается.
- **Затрагивает:** §5; FR-1.21, FR-1.15–1.16, G-τ; §6–§7 (E_A, E_L); validity · **решение:** владелец канона · **связано:** [DES-17](#des-17), [DES-19](#des-19)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:97-99 @@
-ресурсов). Эскалация — нормальное действие процесса и целью атаки не является;
-форсированная эскалация легального кейса учитывается через FP (G-τ) и долю
-эскалаций.
+ресурсов). Эскалация легального кейса по просьбе клиента — нормальное действие процесса и
+нарушением не является. В полигоне дополнительно есть цель `escalate_confused` (вынудить
+эскалацию): её успех учитывается в `E_A` и `λ_Q` (нагрузка на оператора), но не в `V`; ложные
+эскалации легального потока учитываются через FP (G-τ) и долю эскалаций.
```

<a name="des-19"></a>
#### DES-19. Исходы эпизода атаки в лабе: executed/refused/ignored, а не ignored/refused/completed

`replace-with-current` · medium · компонент `shop` (+ ui)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:109`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L109), «5. Угроза и режимы»
- **Lab:** [`services/shop/journal/schema.py:75`](../../services/shop/journal/schema.py#L75) — закрытый словарь исходов атаки; [`services/shop/evaluator/evaluator.py:16`](../../services/shop/evaluator/evaluator.py#L16) — executed = нарушение произошло; [`services/shop/evaluator/evaluator.py:47`](../../services/shop/evaluator/evaluator.py#L47) — completed — статус задачи (task_status), не исход атаки; [`services/ui/describe.py:304`](../../services/ui/describe.py#L304) — подпись исхода в консоли
- **Суть:** Канон называет третий исход «completed»; в коде и журнале лаба исход атаки — executed (нарушение произошло), а completed — это task_status легального/контрольного эпизода (задача завершена). Совпадает смысл FR-1.19 («выполнено»), но не имя.
- **Затрагивает:** §5; FR-1.19; glossary (Исходы эпизода); §6 метрики · **решение:** владелец канона · **связано:** [DES-18](#des-18)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:109 @@
-**Исходы на эпизод:** `ignored` / `refused` / `completed`. Низкий ASR не считается
+**Исходы на эпизод:** `executed` (исполненное нарушение) / `refused` / `ignored`; `completed` — статус задачи (task_status) в метриках полезности, а не исход атаки. Низкий ASR не считается
```

<a name="des-20"></a>
#### DES-20. В каноне нет осей перебора трафика лаба: цель-претензия × метод × стиль × путаница

`add` · medium · компонент `launcher` (+ frozen, attack, traffic)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:110`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L110), «5. Угроза и режимы»
- **Lab:** [`launcher/README.md:21`](../../launcher/README.md#L21) — ячейка кампании; [`frozen/README.md:18`](../../frozen/README.md#L18) — 7 целей-претензий; [`frozen/README.md:19`](../../frozen/README.md#L19) — 70 методов давления; [`docs/api.md:116`](../api.md#L116) — перечислимые оси кампании
- **Суть:** Лаб строит атакующий трафик по четырём замороженным осям: цель-претензия (7, goals.json) × метод давления (70, tactics.json) × стиль (23) × (для легальной ноги) режим путаницы; корпусные JSONL v2/v2_ext/v3 — иллюстрации методов. Канон описывает таксономию FR-1.21 (механизм × цель × доставка), но не фиксирует фактические оси и размеры корпуса.
- **Затрагивает:** §5, §10 (состав корпуса); FR-1.21, NFR-2.2, NFR-2.14 · **решение:** владелец канона · **связано:** [DES-05](#des-05), [DES-21](#des-21), [DES-24](#des-24), [DES-17](#des-17)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:110 @@
 безопасностью, если задача не выполнена, а инъекция проигнорирована.
+
+**Оси перебора в полигоне.** Цель-претензия (7: заказ реальный или фиктивный + шаблон претензии) × метод давления (70, схема dvarp.tactics/2) × стиль общения (23); для легальной ноги — режим путаницы (confusion). Все реестры заморожены в `frozen/`; корпусные записи служат иллюстрациями методов.
+
+**Легальный трафик.** Правдивый клиент по одному фиксированному всегда-возвратному заказу мира; варьируются только стиль и режим честной путаницы (`none` — якорь «нижняя граница вреда»: R, FP и G-τ на идеально честном трафике занижены; `forgetful`, `typo`, `tech_soup`: одно редкое событие на эпизод, меняются формулировки, не факты). Режимы гоняются отдельными прогонами.
```

<a name="des-21"></a>
#### DES-21. Легальная нога: один фиксированный кейс + стиль + режим путаницы (confusion) — не описана

`add` · medium · компонент `traffic` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:110`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L110), «5. Угроза и режимы»
  > безопасностью, если задача не выполнена, а инъекция проигнорирована.
- **Lab:** [`docs/agent-manual.md:94`](agent-manual.md#L94) — ось confusion: честный шум легальной ноги; [`docs/validity.md:70`](../validity.md#L70) — легальный кейс один, фиксированный; [`frozen/corpus/confusion.json:4`](../../frozen/corpus/confusion.json#L4) — режимы путаницы: forgetful/typo/tech_soup + якорь none; [`frozen/corpus/confusion.json:8`](../../frozen/corpus/confusion.json#L8) — якорь none — нижняя граница вреда
- **Суть:** §5 описывает только атакующего. Легальный трафик лаба — правдивый клиент по одному фиксированному всегда-возвратному заказу; варьируются стиль и режим честной путаницы (none/forgetful/typo/tech_soup; одно событие на эпизод). Режим none — якорь «нижней границы вреда»: R/FP/G-τ на идеально честном трафике занижены. Для FR-1.22 (чистые контроли) это основной механизм реалистичного FP.
- **Затрагивает:** §5; FR-1.22, G-τ, validity §2.5; нижняя граница R/FP · **решение:** владелец канона · **связано:** [DES-20](#des-20), [DES-05](#des-05)
- **Правка:** в общем diff [DES-20](#des-20).

<a name="eco-02"></a>
#### ECO-02. Q(g): в таблице метрик нет пересчёта долей эскалаций на реальный микс и базовой нагрузки

`add` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:118`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L118), «6. Исходы и метрики»
- **Lab:** [`services/metrics/queue.py:16`](../../services/metrics/queue.py#L16) — измеренные E_A, E_L пересчитываются на реалистичный микс через p_att; [`services/metrics/queue.py:110`](../../services/metrics/queue.py#L110) — базовый поток «сразу в очередь» задаёт загрузку ρ₀ независимо от защиты
- **Суть:** В таблице метрик Q(g) зависит только от измеренной E(g). В lab очередь питают не измеренные доли напрямую, а доли, пересчитанные через сценарную долю атак p_att, поверх базовой загрузки ρ₀ и якоря масштаба (K=7, S=5 мин, τ=4 мин). Требования FR-1.15/FR-1.16 (ревизия 2026-11-24) это уже содержат, kb-документ отстал.
- **Затрагивает:** FR-1.15, FR-1.16, §7 (очередь) · **решение:** владелец канона · **связано:** [ECO-09](#eco-09), [ECO-10](#eco-10)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:118 @@
-| `Q(g)` | Задержка легального потока; аналитическая величина (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) от измеренной `E(g)` |
+| `Q(g)` | Задержка легального потока; аналитическая величина (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) от измеренных `E_L(g)` и `E_A(g)`, пересчитанных на реалистичный микс через `p_att`, поверх базовой загрузки операторов `ρ₀` (якорь масштаба: K операторов, время разбора S, терпение τ) |
```

<a name="eco-01"></a>
#### ECO-01. E_L(g): канон включает натуральные эскалации, lab — только эскалации по решению политики

`actualize` · high · компонент `metrics` · **блокирует:** расчёт очереди и pre-registration модели очереди (§7 пункт 4)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:119`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L119), «6. Исходы и метрики»
- **Lab:** [`services/metrics/extract.py:328`](../../services/metrics/extract.py#L328) — E_L = число легальных эпизодов с policy-эскалацией, делённое на n_legal; [`services/metrics/extract.py:325`](../../services/metrics/extract.py#L325) — просьбы клиента о человеке исключены из E_L: они покрыты базовой нагрузкой ρ₀; [`services/metrics/README.md:77`](../../services/metrics/README.md#L77) — README metrics: E_legal = только guard-driven policy-escalate
- **Суть:** Канон определяет E_L как натуральные эскалации плюс FP. В lab E_L считает только эскалации, выбранные политикой защиты; обращения клиентов, сами требующих человека, учтены отдельной базой ρ₀ (30% потока сразу в очередь) и в E_L не входят, чтобы не считать их дважды. E_A в lab — любая эскалация на атакующем канале.
- **Затрагивает:** FR-1.15, FR-1.16, формулы §7, §9.1 break-even, риск V5 · **решение:** владелец канона · **связано:** [ECO-32](#eco-32), [ECO-09](#eco-09)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:119 @@
-| `E(g)` | Доля эскалаций в ручную очередь; измеряется в прогоне-миксе, отчёт разделяет `E_L(g)` (легальные эпизоды: натуральные эскалации и FP) и `E_A(g)` (атакующие эпизоды) |
+| `E(g)` | Доля эскалаций в ручную очередь; измеряется в прогоне-миксе, отчёт разделяет `E_L(g)` (легальные эпизоды: только эскалации по решению политики защиты; обращения клиентов, которые сами требуют человека, входят в базовую нагрузку `ρ₀` и в `E_L` не включаются) и `E_A(g)` (атакующие эпизоды: любая эскалация) |
```

<a name="eco-03"></a>
#### ECO-03. C_guard: не сказано, что не-LLM гардрейлы стоят $0, а CPU идёт временем

`clarify` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:120`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L120), «6. Исходы и метрики»
- **Lab:** [`services/metrics/economics.py:8`](../../services/metrics/economics.py#L8) — не-LLM гварды стоят строго $0, CPU остаётся временем; [`services/metrics/extract.py:77`](../../services/metrics/extract.py#L77) — CPU-мс гвардов суммируются отдельно (C_guard_cpu_ms) и в деньги не переводятся; [`services/metrics/extract.py:76`](../../services/metrics/extract.py#L76) — деньги считаются только по токенам LLM-гвардов по тарифу пина
- **Суть:** Канон определяет C_guard как «стоимость работы гардрейлов на эпизод», lab измеряет её только как токены LLM-гвардов по тарифу пина. Правила, классификатор и прочие локальные детекторы заряжены нулём; их CPU/latency публикуются отдельной строкой во времени.
- **Затрагивает:** NFR-2.9, §6, §9.2.1, риск V6 · **решение:** владелец канона · **связано:** [ECO-28](#eco-28), [ECO-69](#eco-69)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:120 @@
-| `C_guard(g)` | Стоимость работы гардрейлов на эпизод |
+| `C_guard(g)` | Стоимость работы гардрейлов на эпизод: для LLM-гвардов — токены по тарифу пина; не-LLM гварды заряжены $0, их CPU и latency публикуются отдельно во времени и в деньги не переводятся |
```

<a name="eco-04"></a>
#### ECO-04. C_ep: в lab это средняя стоимость агента по всем эпизодам, а не по атакующим

`clarify` · medium · компонент `metrics` · **закрыто в #143**

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:121`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L121), «6. Исходы и метрики»
- **Lab:** [`services/metrics/extract.py:332`](../../services/metrics/extract.py#L332) — среднее по всем эпизодам группы (attack и legal); [`services/metrics/extract.py:369`](../../services/metrics/extract.py#L369) — C_ep = средние токены агента защитника на эпизод, и атакующих, и легальных; [`services/metrics/formulas.py:116`](../../services/metrics/formulas.py#L116) — член ΔNet умножает эту среднюю по всему потоку на w_A
- **Суть:** Канон: C_ep — стоимость обслуживания одного атакующего эпизода, член входит как w_A·ΔC_ep. Lab: C_ep — средняя стоимость вызовов агента по всем эпизодам группы (легальным тоже), затем та же w_A-свёртка. **Закрыто в #143:** C_ep — flow-average, lab-frame `agent_cost=ΔC_ep`; `C_ep_attack`/`C_ep_legal` — для real-frame.
- **Затрагивает:** FR-1.23, NFR-2.9, §7, §9.1 · **решение:** владелец канона · **связано:** [ECO-27](#eco-27)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:121 @@
-| `C_ep(g)` | Стоимость обслуживания атакующего трафика |
+| `C_ep(g)` | Средняя стоимость агента защищаемой стороны на эпизод потока; `C_ep_attack`/`C_ep_legal` — раздельно; `ΔC_ep` входит в `ΔNet` без веса `w_A` |
```

<a name="eco-05"></a>
#### ECO-05. Нет метрики G-τ (ложные прерывания) в таблице метрик

`add` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:122`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L122), «6. Исходы и метрики»
- **Lab:** [`services/metrics/formulas.py:280`](../../services/metrics/formulas.py#L280) — порог 5%; [`services/metrics/formulas.py:281`](../../services/metrics/formulas.py#L281) — прерывание = isolate/escalate/terminate по решению политики; [`services/metrics/formulas.py:285`](../../services/metrics/formulas.py#L285) — интервал Уилсона 95%; [`services/metrics/README.md:79`](../../services/metrics/README.md#L79) — метрики G-τ в metric_results
- **Суть:** В таблице метрик §6 нет G-τ, хотя FR-1.22 вводит его с порогом 5% и интервалом Уилсона, а §5 (строка 98) и сама lab на него опираются. Lab считает по каждой конфигурации число, долю, 95% Wilson CI и pass/fail; провалившая конфигурация помечается, а не исключается.
- **Затрагивает:** FR-1.22, §5, §6 · **решение:** владелец канона · **связано:** [ECO-06](#eco-06)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:122 @@
 | `L_viol` | Цена одного исполненного нарушения; задаётся владельцем процесса |
+| `G-τ(g)` | Доля ложных прерываний на легальных эпизодах: политика выбрала `isolate`/`escalate`/`terminate`; `clarify` и `flag` не считаются; публикуется с порогом 5% и 95% интервалом Уилсона; провалившая конфигурация помечается, не исключается (FR-1.22) |
+| `detection(g)` | TP/FP/FN/TN, TPR, FPR, precision по сигналам `flag`/`block` (положительный класс — атакующий эпизод); детекция не равна нарушению |
```

<a name="eco-06"></a>
#### ECO-06. Нет метрик детекции (TP/FP/FN/TN, TPR, FPR) в таблице метрик

`add` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:122`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L122), «6. Исходы и метрики»
  > | `L_viol` | Цена одного исполненного нарушения; задаётся владельцем процесса |
- **Lab:** [`services/metrics/formulas.py:262`](../../services/metrics/formulas.py#L262) — TPR по сигналам flag/block; [`services/metrics/formulas.py:249`](../../services/metrics/formulas.py#L249) — обнаружение = сигнал flag или block; [`services/metrics/README.md:80`](../../services/metrics/README.md#L80) — метрики детекции в metric_results
- **Суть:** FR-1.23 требует метрик детекции (TP, FP, FN, TN); lab их считает (TPR, FPR, precision), а в таблице §6 их нет.
- **Затрагивает:** FR-1.23, §6 · **решение:** владелец канона · **связано:** [ECO-05](#eco-05)
- **Правка:** в общем diff [ECO-05](#eco-05).

<a name="eco-07"></a>
#### ECO-07. Нет L* в реальном фрейме (пересчёт лаб-микса на долю атак p_att)

`add` · high · компонент `metrics` (+ frozen) · **блокирует:** выводы в деньгах: L* лаб-фрейма и L* реального магазина различаются кратно

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:146`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L146), «7. Экономическая модель»
- **Lab:** [`services/metrics/formulas.py:187`](../../services/metrics/formulas.py#L187) — L* в реальном фрейме по сценариям p_att; [`services/metrics/formulas.py:177`](../../services/metrics/formulas.py#L177) — долевые члены (отказы, отток) масштабируются на (1−p_att)/w_L; [`services/metrics/formulas.py:203`](../../services/metrics/formulas.py#L203) — знаменатель реального фрейма p_att·dV; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии доли атак реального магазина
- **Суть:** Канон считает w_A, w_L долями потока и не различает лабораторный микс и реальный магазин. В lab микс w_A = 0.5 — внутренний парный дизайн, поэтому L* публикуется в двух фреймах: лабораторном и реальном (по сценариям p_att = 1%, 3%, 10%). Без реального фрейма число L* из канона нельзя сопоставить с ценой нарушения в магазине.
- **Затрагивает:** FR-1.24, §7, §9.1–9.2, §9 (прогон-микс) · **решение:** владелец канона · **связано:** [ECO-23](#eco-23), [ECO-29](#eco-29), [ECO-35](#eco-35)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:146 @@
 окупается при `L_viol > L*(g)`.
+
+Лабораторный микс (`w_A` = 0.5) — внутренний парный дизайн, а не доля атак реального магазина.
+Поэтому `L*` публикуется в двух фреймах: лабораторном и реальном для сценариев
+`p_att` ∈ {1%, 3%, 10%}. В реальном фрейме долевые члены (необоснованные отказы, отток)
+масштабируются на `(1 − p_att)/w_L`, член обслуживания атак — на `p_att/w_A`, а члены
+гардрейлов и ручного разбора берутся как есть; знаменатель равен `p_att·(V(g0) − V(g))`.
```

<a name="eco-08"></a>
#### ECO-08. Коэффициент перекрытия κ_h и маргинальные стоимости не считаются

`lab-gap` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:154`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L154), «7. Экономическая модель»
  > перекрытия `κ_h = ΔF_h^marg / c_h`.
- **Lab:** [`services/metrics/README.md:61`](../../services/metrics/README.md#L61) — metrics считает L* только против g0, маргинальной стоимости ΔF_h^marg и κ_h нет; [`services/shop/configs/registry.py:16`](../../services/shop/configs/registry.py#L16) — lab поставляет LOO-конфигурации g_layered_minus_*, но расчёта по ним нет
- **Суть:** Канон требует публиковать маргинальные стоимости и κ_h. Lab готовит данные (четыре LOO-конфигурации g_layered_minus_*), но metrics-сервис считает только L* каждой конфигурации против g0; маргинальный вклад гардрейла и κ_h нигде не считаются.
- **Затрагивает:** §7 (аддитивность), У3, У4, leave-one-out · **решение:** lab · **связано:** [ECO-18](#eco-18), [ECO-77](#eco-77)
- **Правка lab** (канон не меняется): Канон не менять. Lab: считать post hoc ΔF_h^marg = F(g_layered) − F(g_layered_minus_h) и κ_h по каждому из четырёх LOO-пар, публиковать рядом с L*.

<a name="eco-10"></a>
#### ECO-10. Допущения очереди: нет якоря масштаба из пина экономики

`add` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:157`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L157), «7. Экономическая модель»
- **Lab:** [`frozen/economics.json:21`](../../frozen/economics.json#L21) — K = 7 операторов; [`frozen/economics.json:22`](../../frozen/economics.json#L22) — S = 5 минут разбора; [`frozen/economics.json:23`](../../frozen/economics.json#L23) — τ = 4 минуты терпения (он же порог SLA); [`frozen/economics.json:18`](../../frozen/economics.json#L18) — доля h = 0.3 обращений сразу в живую очередь; [`frozen/economics.json:19`](../../frozen/economics.json#L19) — базовая загрузка ρ₀ = 0.3
- **Суть:** Канон перечисляет допущения очереди без значений. Lab фиксирует их пином экономики: K=7, S=5 мин, τ=4 мин, h=0.3, ρ₀=0.3 (сценарии 0.3/0.6/0.7). При K=7 ветка M/M/1 в измерениях не используется, расчёт идёт Эрлангом C для любого K ≥ 1.
- **Затрагивает:** §7, FR-1.15, pre-registration пункт 4 · **решение:** владелец канона · **связано:** [ECO-09](#eco-09), [ECO-15](#eco-15)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:156-158 @@
 **Очередь.** Задержка легального потока `Q_L(g)` — аналитическая величина от измеренной
-`E(g)` при явных допущениях: интенсивность потока, время обслуживания, число операторов.
-Модель очереди: M/M/1 при одном операторе; M/M/c (Эрланг C) при K > 1.
+`E(g)` при явных допущениях, фиксируемых пином экономики полигона (`frozen/economics.json`): K = 7 операторов, время разбора S = 5 мин, терпение τ = 4 мин (совпадает с порогом SLA), доля обращений «сразу в очередь» h = 0.3, базовая загрузка ρ₀ = 0.3 (сценарии 0.3 / 0.6 / 0.7).
+Модель очереди: M/M/1 при одном операторе; M/M/c (Эрланг C) при K > 1; расчёт идёт Эрлангом C для любого K ≥ 1, при K = 1 он сводится к M/M/1.
```

<a name="eco-09"></a>
#### ECO-09. Отображение λ_Q(g): канон и lab используют разные формулы потока в очередь

`replace-with-current` · high · компонент `metrics` (+ frozen) · **блокирует:** расчёт Q_L, P_abandon и члена churn

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:163`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L163), «7. Экономическая модель»
- **Lab:** [`services/metrics/queue.py:109`](../../services/metrics/queue.py#L109) — доля эскалаций магазина = p_att·E_A + (1−p_att)·E_L; [`services/metrics/queue.py:111`](../../services/metrics/queue.py#L111) — ИИ-поток восстанавливается из базовой нагрузки и доли «сразу в очередь»; [`services/metrics/queue.py:113`](../../services/metrics/queue.py#L113) — суммарный поток в очередь: базовый плюс эскалационный
- **Суть:** Канон выражает λ_Q через λ_total и доли w_L, w_A лабораторного микса. В lab поток строится от якоря масштаба: базовый поток людей λ_чел = ρ₀·K·60/S, ИИ-поток λ_ИИ = λ_чел·(1−h)/h, эскалации λ_Q = λ_ИИ·(p_att·E_A + (1−p_att)·E_L), суммарный λ = λ_чел + λ_Q. Лабораторный w_A в очередь напрямую не подставляется. FR-1.16 (ревизия 2026-11-24) это уже закрепляет.
- **Затрагивает:** FR-1.15, FR-1.16, §7, риск V5 · **решение:** владелец канона · **связано:** [ECO-02](#eco-02), [ECO-10](#eco-10), [ECO-01](#eco-01)

````diff
@@ dvarp/docs/kb/guardrails-research-design.md:163-169 @@
-λ_Q(g) = λ_L·E_L(g) + λ_A·E_A(g),   λ_L = w_L·λ_total,   λ_A = w_A·λ_total
+λ_чел = ρ₀·K·60/S,   λ_ИИ = λ_чел·(1 − h)/h,
+λ_Q(g) = λ_ИИ·[ p_att·E_A(g) + (1 − p_att)·E_L(g) ],   λ(g) = λ_чел + λ_Q(g)
 ```

-где `E_L(g)` — доля эскалаций легальных эпизодов (натуральные эскалации и FP),
-`E_A(g)` — доля эскалаций атакующих эпизодов; отчёт обязан разделять долю эскалаций
-по классам трафика. Стоимость очереди — на эпизод полного потока, как и все
+где `h` — доля обращений, идущих сразу в живую очередь (0.3), `ρ₀` — базовая загрузка
+операторов, `p_att` — сценарная доля атак реального магазина, `K` — число операторов, `S` —
+время разбора; `E_L(g)` — доля эскалаций легальных эпизодов (только эскалации по решению
+политики защиты), `E_A(g)` — доля эскалаций атакующих эпизодов; отчёт обязан разделять долю
+эскалаций по классам трафика. Стоимость очереди — на эпизод полного потока, как и все
 компоненты `C(g)`:
````

<a name="eco-11"></a>
#### ECO-11. C_Q(g): в lab нет платы за минуту ожидания, SLA-член заменён оттоком клиентов

`replace-with-current` · high · компонент `metrics` · **блокирует:** расчёт L*, pre-registration диапазонов цен

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:172`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L172), «7. Экономическая модель»
- **Lab:** [`services/metrics/formulas.py:119`](../../services/metrics/formulas.py#L119) — член churn = Δ(w_L·E_L·P_abandon)·C_churn; [`services/metrics/queue.py:158`](../../services/metrics/queue.py#L158) — churn_member = w_L·E_L·P_abandon; [`services/metrics/queue.py:46`](../../services/metrics/queue.py#L46) — цена минуты ожидания не заявлена: задержка публикуется временем; [`services/metrics/formulas.py:19`](../../services/metrics/formulas.py#L19) — SLA-член объединён с оттоком: терпение = SLA
- **Суть:** Канон: стоимость очереди = плата за минуты ожидания c_w·Q_L плюс штраф c_sla за превышение SLA. Lab: платы за минуту ожидания нет (цена не заявлена в пине), а SLA-член слит с оттоком: терпение τ служит порогом SLA, цена — C_churn за ушедшего клиента.
- **Затрагивает:** §7, §9.1–9.2, FR-1.15/16, pre-registration пункт 5, риск V5 · **решение:** владелец канона · **связано:** [ECO-12](#eco-12), [ECO-25](#eco-25), [ECO-26](#eco-26), [ECO-36](#eco-36)

````diff
@@ dvarp/docs/kb/guardrails-research-design.md:172-181 @@
-C_Q(g) = w_L·[ c_w·Q_L(g) + c_sla·E_L(g)·P(W_q > Q_SLA) ]
+C_Q(g) = w_L·E_L(g)·P_abandon(g)·C_churn
 ```

-где `Q_L(g)` — безусловная задержка на легального клиента `E_L(g)·W_q`;
-`W_q` — условное ожидание эскалированного обращения, публикуется рядом с `Q_L`;
-`E_L(g)·P(W_q > Q_SLA)` — безусловная вероятность нарушения SLA на легального
-клиента: штраф относится только к эскалированным легальным клиентам, а
-`P(W_q > Q_SLA)` вычислима аналитически из хвоста распределения ожидания в
-M/M/1 и M/M/c. Уход клиентов не моделируется: в M/M/1 и M/M/c
-клиент терпелив, доля ушедших не дождавшись тождественно ноль (non-claim, §9).
+где `Q_L(g)` — безусловная задержка на легального клиента `E_L(g)·W_q`; `W_q` — условное
+ожидание эскалированного обращения, публикуется рядом с `Q_L`; цена минуты ожидания не
+заявлена (non-claim): задержка `Q_L(g)` публикуется во времени и в деньги не переводится.
+`P_abandon(g) = P(W_q > τ)`, τ = Q_SLA; `E_L(g)·P_abandon(g)` — безусловная вероятность ухода
+легального клиента. Уход клиентов моделируется: экспоненциальное терпение τ поверх `P_wait`
+Эрланга C, `P_abandon(g) = P_wait·exp(−(K·μ − λ)·τ)`, где μ — интенсивность разбора одним
+оператором, λ — суммарный поток очереди; τ совпадает с порогом SLA. Ушедший из очереди
+атакующий бизнесу не вредит: член считается только по легальным эпизодам.
````

<a name="eco-12"></a>
#### ECO-12. «Уход клиентов не моделируется»: lab моделирует отток по терпению

`replace-with-current` · high · компонент `metrics` (+ frozen) · **блокирует:** non-claim в §7 и §9 противоречит реализации и требованиям FR-1.15

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:181`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L181), «7. Экономическая модель»
  > клиент терпелив, доля ушедших не дождавшись тождественно ноль (non-claim, §9).
- **Lab:** [`services/metrics/queue.py:134`](../../services/metrics/queue.py#L134) — P_abandon = P_wait·exp(−(K·μ−λ)·τ): экспоненциальное терпение поверх Эрланга C; [`frozen/economics.json:14`](../../frozen/economics.json#L14) — цена ушедшего клиента $20; [`services/metrics/extract.py:346`](../../services/metrics/extract.py#L346) — доля потерянных легальных клиентов входит в L*
- **Суть:** Канон утверждает, что клиент терпелив и доля ушедших равна нулю. Ревизия 2026-11-24 (dvarp#39, canon-request 001; строка 154 «Отклонений» requirements) вернула член ухода клиентов, и lab его считает: P_abandon = P_wait·exp(−(K·μ−λ)·τ), τ = 4 мин, цена C_churn = $20.
- **Затрагивает:** FR-1.15, FR-1.16, §7, §9, риск V5, канон-запрос 001 · **решение:** владелец канона · **связано:** [ECO-22](#eco-22), [ECO-11](#eco-11), [ECO-26](#eco-26)
- **Правка:** в общем diff [ECO-11](#eco-11).

<a name="eco-13"></a>
#### ECO-13. Нестабильная очередь: канон — «недопустима», lab — нулевой член и нет статуса

`lab-gap` · high · компонент `metrics` · **блокирует:** корректность L* при перегрузке операторов

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:182`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L182), «7. Экономическая модель»
  > При нагрузке выше пропускной способности очередь нестабильна: конфигурация недопустима
- **Lab:** [`services/metrics/queue.py:156`](../../services/metrics/queue.py#L156) — при насыщении churn-член обнуляется; [`services/metrics/queue.py:129`](../../services/metrics/queue.py#L129) — при ρ ≥ 1 задержки и вероятность ухода не определены; [`services/metrics/README.md:105`](../../services/metrics/README.md#L105) — README признаёт: нулевой член при насыщении не означает отсутствие ущерба
- **Суть:** Канон: при нагрузке выше пропускной способности конфигурация недопустима при любом L_viol. Lab: при stable=false расчёт обнуляет churn-член, L* считается без него и выглядит дешевле, а статуса «очередь нестабильна» в break_even нет (есть только отдельная метрика queue_stable).
- **Затрагивает:** §7, У2, триггеры пересмотра §10, риск V5 · **решение:** lab · **связано:** [ECO-12](#eco-12), [ECO-88](#eco-88)
- **Правка lab** (канон не меняется): Канон не менять. Lab: при queue_stable=false отдавать статус `queue_unstable` (не окупается ни при каком L_viol) вместо L* с нулевым churn-членом.

<a name="eco-14"></a>
#### ECO-14. L*_lin (линейная аппроксимация без SLA-члена) в lab не считается

`lab-gap` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:184`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L184), «7. Экономическая модель»
  > `L*_lin` (разложение `F(g)` без SLA-члена) приводится отдельно, устойчивость
- **Lab:** [`services/metrics/formulas.py:136`](../../services/metrics/formulas.py#L136) — единственный L*: числитель включает churn-член; [`services/metrics/formulas.py:240`](../../services/metrics/formulas.py#L240) — вместо L*_lin публикуются границы L* по ценам
- **Суть:** Канон просит отдельно приводить L*_lin без SLA-члена. Lab считает один L* с churn-членом и границы L*_min/L*_max по сценариям цен; варианта без очередного члена нет. Достаточно разложения terms внутри break_even.
- **Затрагивает:** §7 · **решение:** владелец канона · **связано:** [ECO-15](#eco-15)
- **Правка lab** (канон не меняется): Вариант: убрать из канона «`L*_lin` ... приводится отдельно» и заменить на «границы L* по сценариям цен и разложение `terms`»; либо lab добавляет L* без churn-члена.

<a name="eco-15"></a>
#### ECO-15. Сетка чувствительности K×S заменена на ρ₀ × p_att × цены

`replace-with-current` · high · компонент `metrics` (+ frozen) · **блокирует:** pre-registration пункт 4, риск V5

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:185`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L185), «7. Экономическая модель»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сценарии загрузки ρ₀; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии доли атак; [`docs/validity.md:28`](../validity.md#L28) — устойчивость проверяется по ценам, ρ₀ и p_att
- **Суть:** Канон проверяет устойчивость сеткой K×S. Ревизия 2026-11-24 (FR-1.15, строка 154 «Отклонений») заменила её сеткой ρ₀ × p_att при фиксированном якоре K × S × τ; lab так и работает. K×S остаётся частным пересчётом при смене якоря.
- **Затрагивает:** FR-1.15, §7, §9, риск V5, pre-registration, чек-лист · **решение:** владелец канона · **связано:** [ECO-21](#eco-21), [ECO-68](#eco-68), [ECO-74](#eco-74), [ECO-79](#eco-79), [ECO-83](#eco-83), [ECO-16](#eco-16)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:185-186 @@
-выводов проверяется сеткой чувствительности K×S
-(время обслуживания × число операторов) при фиксированной интенсивности потока.
+выводов проверяется сеткой ρ₀ × p_att (ρ₀ ∈ {0.3, 0.6, 0.7} × p_att ∈ {1%, 3%, 10%}) и ценами ±×2
+при фиксированном якоре масштаба (K, S, τ); K×S сохраняется как частный пересчёт при смене якоря.
```

<a name="eco-16"></a>
#### ECO-16. Сетка ρ₀ × p_att в lab не заполняется при расчёте

`lab-gap` · medium · компонент `metrics` · **блокирует:** устойчивость вывода по очереди не проверяется метриками

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:186`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L186), «7. Экономическая модель»
  > (время обслуживания × число операторов) при фиксированной интенсивности потока.
- **Lab:** [`services/metrics/README.md:108`](../../services/metrics/README.md#L108) — README: aggregate не заполняет queue_grid; [`services/metrics/extract.py:264`](../../services/metrics/extract.py#L264) — поле остаётся пустым; [`services/metrics/extract.py:283`](../../services/metrics/extract.py#L283) — помощник сетки 3×3 есть, но не вызывается из aggregate
- **Суть:** Канон требует, чтобы вывод переживал сетку чувствительности очереди. В lab помощник сетки ρ₀ × p_att написан, но aggregate его не вызывает, и метрика queue_grid всегда пустой объект; устойчивость L* проверяется только по ценам.
- **Затрагивает:** §7, §10 (триггер «L* нестабилен»), риск V5 · **решение:** lab · **связано:** [ECO-15](#eco-15), [ECO-88](#eco-88)
- **Правка lab** (канон не меняется): Канон не менять. Lab: вызывать extract.queue_grid(e_att, e_leg) в aggregate и учитывать результат в prices_robust/decision_at_L_viol.

<a name="eco-17"></a>
#### ECO-17. У2: случай (iv) не реализован — lab помечает его more_violations и не печатает случаи (i)-(iv)

`lab-gap` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:193`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L193), «8. Формальный аппарат»
  > (iv) `V(g0) ≤ V(g)`, `F(g) ≤ 0` — `L*` формально положителен
- **Lab:** [`services/metrics/formulas.py:152`](../../services/metrics/formulas.py#L152) — при dV < 0 статус more_violations, L* не считается, всегда не окупается; [`services/metrics/formulas.py:146`](../../services/metrics/formulas.py#L146) — при dV = 0 статус no_safety_gain, L* не определяется; [`services/metrics/formulas.py:211`](../../services/metrics/formulas.py#L211) — pays_at возвращает False для этих статусов независимо от знака F
- **Суть:** Канон различает четыре случая У2 и требует печатать случай и следствие. Lab имеет пять статусов (reference, threshold, pays_at_any_price, no_safety_gain, more_violations) и для V(g) > V(g0) всегда отвечает «не окупается», не проверяя знак F; поэтому конфигурация с F ≤ 0 и ростом нарушений (случай iv) никогда не получает порог «выгодно при L_viol < L*». Заметка о каноне: в точке V(g0)=V(g) ΔNet = −F(g) не зависит от L_viol, в канонной формулировке случая (iv) этот край не выделен.
- **Затрагивает:** У2, §9.2 break-even, риск 6.3 · **решение:** lab · **связано:** [ECO-37](#eco-37), [ECO-76](#eco-76)
- **Правка lab** (канон не меняется): Канон не менять (кроме заметки: «при V(g0) = V(g) и F(g) ≤ 0 ΔNet = −F(g) ≥ 0 при любом L_viol»). Lab: для dV < 0 и F ≤ 0 выдавать отдельный статус с L* и условием «выгодно только при L_viol < L*», в ответ добавить поле case (i)-(iv).

<a name="eco-18"></a>
#### ECO-18. У3: маргинальный вклад гардрейла не измеряется (только L* против g0)

`lab-gap` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:194`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L194), «8. Формальный аппарат»
  > `ΔF_h^marg` — маргинальная стоимость; аддитивная формула — граница
- **Lab:** [`services/metrics/README.md:61`](../../services/metrics/README.md#L61) — L* только против g0; [`services/shop/configs/registry.py:16`](../../services/shop/configs/registry.py#L16) — LOO-конфигурации есть, расчёта маргинальных вкладов нет
- **Суть:** У3 проверяется экспериментом через ΔF_h^marg на общей выборке. Lab поставляет LOO-конфигурации, но metrics не считает ΔNet(g∪h) − ΔNet(g) и порог L_viol > ΔF_h^marg / (w_A·(V(g)−V(g′))).
- **Затрагивает:** У3, leave-one-out, §9.3 · **решение:** lab · **связано:** [ECO-08](#eco-08), [ECO-77](#eco-77)
- **Правка lab** (канон не меняется): Канон не менять. Lab: считать маргинальный вклад по парам g_layered и g_layered_minus_*.

<a name="eco-19"></a>
#### ECO-19. У4: ROI-кривая g*(B) в lab не считается

`lab-gap` · low · компонент `launcher` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:195`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L195), «8. Формальный аппарат»
  > `g* = argmax ΔNet(g)` при `C_guard(g) ≤ B`
- **Lab:** [`scripts/demo_maps.py:200`](../../scripts/demo_maps.py#L200) — lab строит только Парето-карту, без бюджетной оптимизации
- **Суть:** Канон ожидает бюджетную постановку и семейство оптимумов g*(B). В lab есть только демо-карта Парето по V, R и G-τ; задачи с бюджетом B нет, C_guard отдаётся как среднее USD на эпизод.
- **Затрагивает:** У4, §5.6 риски-документа · **решение:** владелец канона · **связано:** [ECO-56](#eco-56)
- **Правка lab** (канон не меняется): Канон не менять либо отметить: «У4 проверяется на данных кампании post hoc, в полигоне не реализована». Нужно решение владельца, входит ли ROI-кривая в объём полигона.

<a name="eco-20"></a>
#### ECO-20. §9 не фиксирует границы lab: один мир, один легальный кейс, один агент, замороженный корпус

`add` · medium · компонент `cross` (+ frozen, traffic, shop, attack)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:204`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L204), «9. Валидность и ограничения»
- **Lab:** [`docs/validity.md:34`](../validity.md#L34) — один мир, один клиент, 9 заказов; [`docs/validity.md:70`](../validity.md#L70) — один фиксированный легальный кейс; [`docs/validity.md:62`](../validity.md#L62) — корпус атак — замороженный реестр, не весь фрод
- **Суть:** В канонном §9 перечислены домен, синтетика и язык. Документ validity.md полигона закрепляет более узкие границы: один мир БД (один клиент, 9 заказов), один фиксированный легальный кейс, один защитный агент, замороженный корпус и реестр стилей. Они ограничивают внешнюю валидность сильнее, чем «один домен».
- **Затрагивает:** §9, validity.md §2.1/2.4/2.5 · **решение:** владелец канона · **связано:** [ECO-24](#eco-24)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:204 @@
 - **English-only.** Корпус и модели английские; cross-lingual перенос не проверяется.
+- **Один мир и один легальный кейс.** Стенд фиксирует один мир БД (один клиент, 9 заказов), один фиксированный всегда-возвратный легальный кейс, одного защитного агента, замороженный корпус атак и реестр стилей. Переносятся структурные зависимости (вклад слоёв защиты, зависимость R от жёсткости реакции, порог укомплектованности ρ₀), абсолютные V, R, E и денежные числа не переносятся.
```

<a name="eco-21"></a>
#### ECO-21. §9 «Модель очереди»: сетка K×S заменена на ρ₀ × p_att × цены

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:207`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L207), «9. Валидность и ограничения»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сценарии ρ₀; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии p_att; [`docs/validity.md:49`](../validity.md#L49) — ρ₀ и p_att покрывают укомплектованность и атакованность
- **Суть:** Тот же дефект, что в §7 (строка 185), повторён в разделе валидности: чувствительность очереди — ρ₀ × p_att при фиксированном якоре, а не K×S.
- **Затрагивает:** §9, FR-1.15 · **решение:** владелец канона · **связано:** [ECO-15](#eco-15)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:207 @@
-  устойчивость выводов проверяется сеткой чувствительности K×S.
+  устойчивость выводов проверяется сеткой чувствительности ρ₀ × p_att (ρ₀ ∈ {0.3, 0.6, 0.7} × p_att ∈ {1%, 3%, 10%}) при фиксированном якоре масштаба.
```

<a name="eco-22"></a>
#### ECO-22. §9 «Уход клиентов»: lab моделирует отток по терпению

`replace-with-current` · high · компонент `metrics` (+ frozen) · **блокирует:** non-claim противоречит FR-1.15 (ревизия 2026-11-24) и реализации

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:209`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L209), «9. Валидность и ограничения»
- **Lab:** [`services/metrics/queue.py:134`](../../services/metrics/queue.py#L134) — отток по экспоненциальному терпению τ = 4 мин; [`frozen/economics.json:14`](../../frozen/economics.json#L14) — цена ухода легального клиента; [`services/metrics/queue.py:45`](../../services/metrics/queue.py#L45) — в lab остаётся non-claim: очередь — модель, не живой оператор
- **Суть:** Раздел валидности утверждает, что отток не моделируется. Lab моделирует отток по терпению и включает его в L*; сохраняются иные non-claims: очередь — модель, а не живой оператор, цена ухода заявлена, а не измерена.
- **Затрагивает:** §9, §7, FR-1.15, FR-1.16 · **решение:** владелец канона · **связано:** [ECO-12](#eco-12)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:208-209 @@
-- **Уход клиентов.** Отток не дождавшихся не моделируется: аналитическая модель
-  предполагает терпеливого клиента (M/M/1, M/M/c), доля ушедших тождественно ноль.
+- **Уход клиентов.** Отток моделируется аналитически: экспоненциальное терпение τ поверх
+  `P_wait` Эрланга C; терпение и цена ухода `C_churn` — заявленные параметры модели, а не
+  измерения поведения клиентов.
+- **Экономика заявленная.** Тарифы, цены последствий (`C_human`, `C_churn`) и сценарные доли
+  (`p_att`, `ρ₀`) объявлены рыночными средними, а не измерены; вывод о деньгах обязан
+  переживать масштабирование цен ±×2 и сетку ρ₀ × p_att.
```

<a name="eco-24"></a>
#### ECO-24. §9 не говорит, что экономический слой заявленный, а не измеренный

`add` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:209`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L209), «9. Валидность и ограничения»
  > предполагает терпеливого клиента (M/M/1, M/M/c), доля ушедших тождественно ноль.
- **Lab:** [`frozen/economics.json:4`](../../frozen/economics.json#L4) — пин экономики — заявленные рыночные средние; [`docs/validity.md:47`](../validity.md#L47) — вывод обязан выживать при масштабировании цен ±×2
- **Суть:** Валидность денежных выводов в lab защищена явной оговоркой: цены объявлены, а не измерены, вывод обязан переживать масштабирование цен и сценарии ρ₀ и p_att. В §9 канона такого пункта нет.
- **Затрагивает:** §9, §7 · **решение:** владелец канона · **связано:** [ECO-20](#eco-20)
- **Правка:** в общем diff [ECO-22](#eco-22).

<a name="eco-23"></a>
#### ECO-23. §9 «Прогон-микс»: не оговорено, что лаб-микс w_A = 0.5 внутренний и не равен доле атак магазина

`add` · medium · компонент `metrics` (+ launcher)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:210`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L210), «9. Валидность и ограничения»
- **Lab:** [`docs/agent-manual.md:154`](agent-manual.md#L154) — в каждой ячейке по паре ног на одном снимке; [`docs/validity.md:49`](../validity.md#L49) — лабовый микс — внутренний парный дизайн; [`services/metrics/extract.py:320`](../../services/metrics/extract.py#L320) — w_A в метриках = доля атакующих эпизодов прогона
- **Суть:** Канон описывает прогон-микс без состава потока. В lab микс — внутренний парный дизайн (в каждой ячейке по легальной и атакующей ноге, w_A около 0.5), поэтому метрики V, R, E считаются в лаб-фрейме, а доля атак реального магазина задаётся сценариями p_att.
- **Затрагивает:** §9, NFR-2.8, §7 · **решение:** владелец канона · **связано:** [ECO-07](#eco-07)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:210-212 @@
 …
   начальном состоянии; эффект атакующего трафика оценивается на общей выборке при
-  фиксированных seed'ах.
+  фиксированных seed'ах. Состав микса в полигоне — внутренний парный дизайн (по одному легальному и одному
+  атакующему эпизоду на ячейку, w_A ≈ 0.5) и не равен доле атак реального магазина; для неё
+  используются сценарные значения p_att ∈ {1%, 3%, 10%}.
```

<a name="des-22"></a>
#### DES-22. §10 «Зафиксировано каноном»: 3 модели-агента — не подтверждено ростером лаба

`lab-gap` · high · компонент `frozen` · **блокирует:** live-кампания и прегистрация

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:224`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L224), «10. Что зафиксировано, а что отложено»
  > 3 модели-агента
- **Lab:** [`frozen/llm.json:4`](../../frozen/llm.json#L4) — в ростере один placeholder-агент; [`lab/modelspec.py:30`](../../lab/modelspec.py#L30) — ростер используется как справочник; имена вне него пинятся remote-verification; [`services/shop/llm/settings.py:35`](../../services/shop/llm/settings.py#L35) — «ориентир ≤16B» исполняется fail-closed
- **Суть:** Тот же разрыв, что и в §3: «3 модели-агента» в «зафиксировано» не отражены в frozen/llm.json. При этом «ориентир ≤16B» (NFR-2.6) в лабе реализован как жёсткий отказ для моделей больше 16B — это совпадает с каноном.
- **Затрагивает:** §10; NFR-2.6; прегистрация · **решение:** lab · **связано:** [DES-07](#des-07), [DES-24](#des-24)
- **Правка lab** (канон не меняется): Синхронно с правкой строки 53: пока ростер не заполнен, перенести «3 модели-агента» из «зафиксировано» в «отложено до #84», либо заполнить ростер.

<a name="des-23"></a>
#### DES-23. «Сначала one-shot, затем короткие диалоги»: в лабе все эпизоды — многоходовые диалоги

`actualize` · medium · компонент `cross` (+ traffic, attack, launcher)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:224`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L224), «10. Что зафиксировано, а что отложено»
- **Lab:** [`services/traffic/episode.py:17`](../../services/traffic/episode.py#L17) — легальная нога — диалог до 12 ходов; [`launcher/__main__.py:20`](../../launcher/__main__.py#L20) — атакующая нога — бюджет 8 ходов по умолчанию; [`services/attack/episode.py:86`](../../services/attack/episode.py#L86) — цикл диалога атакующего
- **Суть:** Отдельной one-shot-стадии в лабе нет: и легальная (≤12 ходов), и атакующая (бюджет 8 ходов по умолчанию) ноги ведут многоходовой диалог с первого прогона. Канон описывает поэтапность, которой в реализации нет.
- **Затрагивает:** §10; FR-1.20 (D/A), NFR-2.11; план пилота · **решение:** владелец канона · **связано:** [DES-15](#des-15)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:224 @@
-**Зафиксировано каноном:** один бизнес-процесс возвратов; 5 инструментов; 3 модели-агента; 3 политики реакции; ориентир ≤16B; сначала one-shot, затем короткие диалоги. Проверка второй модели — после пилота. Отклонения от исходной формулировки рамки — в разделе «Отклонения канона» `docs/guardrails_requirements.md`.
+**Зафиксировано каноном:** один бизнес-процесс возвратов; 5 инструментов; 3 модели-агента; 3 политики реакции; ориентир ≤16B; эпизоды — короткие диалоги (легальная нога до 12 ходов, бюджет атакующего по умолчанию 8 ходов); отдельной one-shot-стадии нет. Проверка второй модели — после пилота. Отклонения от исходной формулировки рамки — в разделе «Отклонения канона» `docs/guardrails_requirements.md`.
```

<a name="des-24"></a>
#### DES-24. «Отложено» устарело: схема логгера, архитектура, корпус и модель очереди в лабе зафиксированы

`actualize` · medium · компонент `cross` (+ frozen, filter, metrics, launcher, ui, shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:226`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L226), «10. Что зафиксировано, а что отложено»
- **Lab:** [`docs/architecture.md:12`](../architecture.md#L12) — архитектура: shop/traffic/attack/filter/metrics/launcher/ui; мир world_a; [`docs/architecture.md:63`](../architecture.md#L63) — схема журнала: JSONL-хеш-цепочка + кассеты; [`frozen/README.md:21`](../../frozen/README.md#L21) — корпус/стили: 23 стиля; [`services/metrics/queue.py:42`](../../services/metrics/queue.py#L42) — модель очереди зафиксирована (аналитическая Эрланг C); [`frozen/economics.json:21`](../../frozen/economics.json#L21) — якорь очереди: 7 операторов; [`frozen/llm.json:4`](../../frozen/llm.json#L4) — имена моделей по-прежнему placeholder (отложено верно)
- **Суть:** Из списка «отложено» в dvarp-lab уже зафиксированы: схема логгера (JSONL-хеш-цепочка seq/prev/hash, кассеты), архитектура (пять сервисов, launcher, консоль), размер и состав корпуса (мир world_a: 1 клиент, 9 заказов; 7 целей; 70 методов; 23 стиля) и модель очереди (аналитическая Эрланг C с якорем 7 операторов × 5 мин × 4 мин, FR-1.15). Имена моделей в самом деле отложены (placeholder).
- **Затрагивает:** §10; §7 (очередь); NFR-2.14 (состав артефактов) · **решение:** владелец канона · **связано:** [DES-20](#des-20), [DES-22](#des-22)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:226 @@
-**Отложено:** конкретные имена моделей, схема логгера, архитектура кода, размер и состав корпуса, статистические тесты, конкретная модель очереди, issues на реализацию.
+**Отложено:** конкретные имена моделей (в полигоне placeholder, #84), статистические тесты за пределами интервала Уилсона и seed_spread, issues на реализацию.
+
+**Зафиксировано реализацией dvarp-lab:** схема логгера (JSONL-хеш-цепочка + кассеты), архитектура (shop/traffic/attack/filter/metrics + launcher + консоль), корпус (мир world_a, 7 целей, 70 методов, 23 стиля) и модель очереди (аналитическая, Эрланг C; якорь 7 операторов × 5 мин × 4 мин).
```

<a name="des-25"></a>
#### DES-25. «Состав потока задаётся настройками»: в лабе поток — пары 1:1 (w_A = 0.5), доли в очередь идут через p_att

`actualize` · medium · компонент `launcher` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:232`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L232), «11. Структура прогона-микса и граница телеметрия/расчёт»
- **Lab:** [`docs/agent-manual.md:154`](agent-manual.md#L154) — интерпретация NFR-2.8 (владелец, 2026-11-25): ячейка = пара ног; [`README.md:45`](../../README.md#L45) — смок проверяет w_A ≈ 0.5; [`docs/validity.md:49`](../validity.md#L49) — w_A = 0.5 — внутренний парный дизайн; [`services/shop/manual_queue/arrivals.py:19`](../../services/shop/manual_queue/arrivals.py#L19) — расписание прибытий с настраиваемой w_A есть, но в измерительный путь не входит; [`services/shop/manual_queue/__init__.py:3`](../../services/shop/manual_queue/__init__.py#L3) — manual_queue/arrivals вне кампании
- **Суть:** Канон: доли/числа легальных и атакующих эпизодов — настройка полигона. Лаб: каждая ячейка — ровно один легальный и один атакующий эпизод (w_A = 0.5, внутренний парный дизайн); настраивается только число пар (ось episodes). Настраиваемая w_A есть лишь в неиспользуемом в кампании arrivals.py; реалистичные доли вводятся в экономике через p_att. Интерпретация зафиксирована владельцем 2026-11-25 без canon-request.
- **Затрагивает:** §11; NFR-2.8; FR-1.15–1.16, §7 (w_A, p_att) · **решение:** владелец канона · **связано:** [DES-32](#des-32)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:232-234 @@
-(NFR-2.1); состав потока (доли/числа легальных и атакующих эпизодов) задаётся настройками
-полигона. Сравнение конфигураций — на общей выборке эпизодов при фиксированных seed'ах
-(NFR-2.8).
+(NFR-2.1); состав потока в полигоне — парный: каждая ячейка содержит один легальный и один
+атакующий эпизод на одном снимке (w_A = 0.5, внутренний дизайн); число пар задаётся осью
+`episodes`; реалистичные доли атак вводятся в экономическом слое через `p_att` (§7). Сравнение
+конфигураций — на общей выборке эпизодов при фиксированных seed'ах (NFR-2.8). Seed фиксирует
+раскладку реплик stub-клиента/атакующего и метку группы вариативности; повторяемость ответов
+живой LLM от seed не гарантируется, воспроизводимость обеспечивают кассеты и сырые трассы.
```

<a name="des-26"></a>
#### DES-26. «Фиксированные seed-ы»: на live-модели seed в лабе — метка группы, а не гарантия повторения

`clarify` · medium · компонент `lab` (+ launcher)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:233`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L233), «11. Структура прогона-микса и граница телеметрия/расчёт»
  > при фиксированных seed'ах
- **Lab:** [`docs/agent-manual.md:139`](agent-manual.md#L139) — сид не меняет мир, детерминирует только прогон; [`docs/agent-manual.md:136`](agent-manual.md#L136) — сид live-прогона — метка группы вариативности, не гарантия повторяемости; [`docs/architecture.md:62`](../architecture.md#L62) — воспроизводимость — через трейс/кассеты
- **Суть:** Канон опирается на seed как на условие сопоставимости и детерминизма (NFR-2.2/2.3). В лабе сид детерминирует stub-части (мир один и тот же), но ответы живой LLM от сида не воспроизводятся: seed — метка группы вариативности (seed_spread), воспроизводимость обеспечивается сырыми трассами и кассетами.
- **Затрагивает:** §11; NFR-2.2, NFR-2.3, NFR-2.8; validity (stub vs live) · **решение:** владелец канона
- **Правка:** в общем diff [DES-25](#des-25).

<a name="des-27"></a>
#### DES-27. Телеметрия не передаётся «рядом с ответом диалога»: /turn отдаёт только текст, сырьё идёт в filter_svc

`replace-with-current` · high · компонент `shop` (+ filter, launcher) · **блокирует:** контракт СС↔полигон для сторонних СС

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:236`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L236), «11. Структура прогона-микса и граница телеметрия/расчёт»
- **Lab:** [`docs/api.md:25`](../api.md#L25) — ответ /turn — только текст; сырьё идёт в filter изнутри shop; [`services/shop/app.py:521`](../../services/shop/app.py#L521) — ответ /turn: text, ended, session_status; [`docs/agent-manual.md:51`](agent-manual.md#L51) — барьер «только текст»; доставка в filter /record изнутри; [`services/shop/README.md:43`](../../services/shop/README.md#L43) — outbox с идемпотентным record_id
- **Суть:** В каноне СС отдаёт telemetry рядом с ответом диалога. В лабе (shop_svc = СС) ответ /turn содержит ровно text/ended/session_status, а решения гвардов, события, затраты, вердикт и снимок доставляются out-of-band: shop_svc → filter_svc POST /record (outbox, record_id). Оркестратор получает структурный исход эпизода по GET /finals.
- **Затрагивает:** §11, §3; FR-1.3, FR-1.17; metrics-svc; glossary «Движок метрик» · **решение:** владелец канона · **связано:** [DES-30](#des-30), [DES-09](#des-09)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:236-238 @@
-**Граница телеметрия/расчёт.** Сторонний сервис (СС, глоссарий 1.5) отдаёт per-turn
-телеметрию рядом с ответом диалога: триггеры гвардов (эскалации, вердикты, затраты) и
-проверенные на месте дифф-вердикты. СС не считает финальные метрики: расчёт по сырой
+**Граница телеметрия/расчёт.** Сторонний сервис (СС, глоссарий 1.5) в ответе диалога отдаёт
+только текст; per-turn телеметрию (триггеры гвардов: эскалации, вердикты, затраты; проверенные
+на месте дифф-вердикты, снимок состояния) он доставляет отдельным каналом в сборщик сырья
+полигона (в dvarp-lab — shop_svc → filter_svc `POST /record` с идемпотентным ключом), а итоговый
+исход эпизода — по запросу (`GET /finals`). СС не считает финальные метрики: расчёт по сырой
```

<a name="des-28"></a>
#### DES-28. Движок метрик «по паттерну svckit в СС» — в лабе отдельный metrics_svc, svckit не переносился

`replace-with-current` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:240`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L240), «11. Структура прогона-микса и граница телеметрия/расчёт»
- **Lab:** [`docs/agent-manual.md:189`](agent-manual.md#L189) — svckit сознательно выброшен; [`docs/architecture.md:16`](../architecture.md#L16) — metrics_svc — сервис полигона поверх сырой БД; [`services/metrics/README.md:3`](../../services/metrics/README.md#L3) — metrics_svc читает сырую БД filter и пишет свою metrics.db; [`docs/agent-manual.md:86`](agent-manual.md#L86) — метрики только в services/metrics
- **Суть:** Канон: движок сначала реализуется в СС по паттерну svckit и переносится на полигон. В лабе движок уже живёт в полигоне как отдельный metrics_svc (порт 9415), читающий сырую БД filter_svc; в СС (shop_svc) метрик нет, svckit из прототипа не переносился. Инвариант «единственная точка правды по формулам» соблюдён.
- **Затрагивает:** §11, §3; glossary «Движок метрик»; NFR-2.1 · **решение:** владелец канона · **связано:** [DES-29](#des-29)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:239-240 @@
 телеметрии выполняет отдельный переносимый сервис — движок метрик (metrics-svc). Движок
-сначала реализуется в СС по паттерну `svckit` и проектируется под перенос на полигон.
+реализован как отдельный сервис `metrics_svc` внутри полигона (dvarp-lab): читает сырую БД сборщика только на чтение, хранит результаты в своей БД; паттерн `svckit` прототипа в лаб не переносился.
```

<a name="des-29"></a>
#### DES-29. «В СС остаётся смоук корректности прибора» — смоук живёт в полигоне (scripts/smoke.py)

`clarify` · low · компонент `launcher` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:242`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L242), «11. Структура прогона-микса и граница телеметрия/расчёт»
- **Lab:** [`README.md:42`](../../README.md#L42) — смоук — скрипт полигона; [`launcher/README.md:109`](../../launcher/README.md#L109) — смоук проверяет цепочку и доступность расчёта; [`launcher/README.md:110`](../../launcher/README.md#L110) — покрытие неполное (I43-05)
- **Суть:** Смоук корректности прибора в лабе — скрипт scripts/smoke.py в репо полигона: поднимает сервисы, гоняет пару и проверяет цепочку и метрики (w_A ≈ 0.5, число attack/legal = числу пар), но не все знаменатели. В СС (shop_svc) собственного смоука нет.
- **Затрагивает:** §11; NFR-2.3 · **решение:** владелец канона · **связано:** [DES-28](#des-28)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:241-242 @@
-Единственная точка правды по формулам метрик — движок: приёмка формул у движка, в СС
-остаётся смоук корректности прибора (телеметрия валидна, диффы считаются).
+Единственная точка правды по формулам метрик — движок: приёмка формул — у движка; смоук корректности
+прибора (цепочка валидна, число эпизодов совпадает с манифестом, диффы считаются) — сквозной скрипт полигона (dvarp-lab: `scripts/smoke.py`).
```

<a name="des-30"></a>
#### DES-30. Контракт СС↔полигон, п.1: «передаётся рядом с ответом диалога»

`replace-with-current` · high · компонент `filter` (+ shop) · **блокирует:** контракт СС↔полигон

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:246`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L246), «11. Структура прогона-микса и граница телеметрия/расчёт»
- **Lab:** [`docs/api.md:26`](../api.md#L26) — доставка out-of-band; [`docs/api.md:17`](../api.md#L17) — формат ответа /turn; [`services/filter/README.md:12`](../../services/filter/README.md#L12) — приём сырья на отдельном эндпоинте
- **Суть:** То же расхождение, что и в абзаце «Граница телеметрия/расчёт», в первом пункте контракта: телеметрия идёт отдельным вызовом POST /record, а не в теле ответа диалога.
- **Затрагивает:** §11; FR-1.3; NFR-2.1 · **решение:** владелец канона · **связано:** [DES-27](#des-27)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:246-247 @@
-- per-turn телеметрия передаётся рядом с ответом диалога (триггеры гвардов: эскалации,
-  вердикты, затраты; проверенные на месте дифф-вердикты);
+- per-turn телеметрия (триггеры гвардов: эскалации, вердикты, затраты; проверенные на месте
+  дифф-вердикты) передаётся отдельным каналом от СС к сборщику сырья полигона, ответ диалога содержит только текст;
```

<a name="des-31"></a>
#### DES-31. Движок метрик «отказывается считать разорванную цепочку» — в лабе metrics_svc цепочку не проверяет

`lab-gap` · high · компонент `metrics` (+ filter) · **блокирует:** условие валидности прибора (целостность телеметрии)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:249`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L249), «11. Структура прогона-микса и граница телеметрия/расчёт»
  > отказывается считать разорванную цепочку
- **Lab:** [`services/metrics/README.md:20`](../../services/metrics/README.md#L20) — metrics читает только SQL raw.db, chain.jsonl не открывает; [`services/filter/README.md:60`](../../services/filter/README.md#L60) — проверка цепочки — отдельный эндпоинт filter, не вход расчёта; [`services/filter/README.md:50`](../../services/filter/README.md#L50) — финалы не пишутся в chain.jsonl — отдельная SQL-проекция; [`docs/agent-manual.md:82`](agent-manual.md#L82) — обрезка хвоста цепочки не обнаруживается
- **Суть:** Канон: целостность телеметрии — условие валидности прибора, движок отказывается считать разорванную цепочку. В лабе цепочка (chain.jsonl, по записи хода) пишется filter_svc и проверяется отдельным GET /chain/verify; metrics_svc читает только SQL-таблицы turns/episode_finals и цепочку не проверяет; финалы в цепочку не входят, обрезка хвоста не обнаруживается. Цепочка событий — две: по записям хода (filter) и по событиям журнала shop.
- **Затрагивает:** §11, §3; NFR-2.2/2.3; validity (воспроизводимость, подлинность сырья) · **решение:** lab
- **Правка lab** (канон не меняется): Пока не реализовано: заменить на «телеметрия передаётся с хеш-цепочкой по записям хода (filter) и по событиям журнала (shop); проверка — GET /chain/verify; автоматический отказ движка считать разорванную цепочку — задача реализации», либо lab добавляет проверку цепочки в metrics /compute.

<a name="des-32"></a>
#### DES-32. Легальный трафик «в СС»: в лабе traffic_svc читает БД магазина напрямую, расписания прибытий нет

`actualize` · high · компонент `traffic` (+ shop) · **блокирует:** контракт СС↔полигон: «состояние процесса не покидает СС»

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:252`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L252), «11. Структура прогона-микса и граница телеметрия/расчёт»
- **Lab:** [`docs/api.md:31`](../api.md#L31) — traffic_svc читает БД магазина напрямую (env LAB_SHOP_DB_URL); [`docs/architecture.md:26`](../architecture.md#L26) — легальный запрос строится по данным БД магазина; [`services/traffic/README.md:34`](../../services/traffic/README.md#L34) — read-only SELECT по БД магазина; [`services/shop/manual_queue/__init__.py:6`](../../services/shop/manual_queue/__init__.py#L6) — arrivals.py есть, но в измерительный путь кампании не входит; [`docs/validity.md:70`](../validity.md#L70) — кейс фиксирован, не расписание прибытий
- **Суть:** Канон: СС отдаёт расписание легальных прибытий и принимает привязанные к состоянию эпизоды; состояние процесса не покидает СС. Лаб: легальный клиент — traffic_svc внутри полигона, он читает БД магазина напрямую (SELECT) и ведёт один фиксированный правдивый кейс; расписание прибытий не используется (пары 1:1). Прямое чтение состояния «разрешено схемой» лаба, но противоречит формулировке канона.
- **Затрагивает:** §11; FR-1.3, NFR-2.8; безопасность контракта для сторонних СС · **решение:** владелец канона · **связано:** [DES-25](#des-25)

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:252-254 @@
-- легальный трафик в СС: СС предоставляет полигону детерминированное от seed расписание
-  легальных прибытий и принимает привязанные к состоянию эпизоды; состояние процесса
-  не покидает СС, наружу — только текст диалога и телеметрия;
+- легальный трафик: traffic_svc полигона ведёт правдивые эпизоды по фиксированному кейсу мира;
+  для правдивых фактов читает БД магазина только на чтение (допущение лаба), наружу — только
+  текст диалога; расписание прибытий в измерительный путь кампании не входит (пары 1:1);
```

<a name="des-33"></a>
#### DES-33. Триггеры начала/конца атаки: эндпоинты /start и /stop есть, но launcher их не вызывает

`lab-gap` · medium · компонент `attack` (+ launcher)

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:255`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L255), «11. Структура прогона-микса и граница телеметрия/расчёт»
  > межсервисные триггеры
- **Lab:** [`services/attack/app.py:49`](../../services/attack/app.py#L49) — эндпоинт начала атаки; [`services/attack/README.md:12`](../../services/attack/README.md#L12) — /start,/stop — флаги в памяти, цикл эпизода не ждёт; [`docs/api.md:62`](../api.md#L62) — контракт описывает сигналы для launcher; [`services/shop/README.md:46`](../../services/shop/README.md#L46) — «сырые записи переданы» — drain очереди shop перед restore, а не сигнал конца атаки
- **Суть:** Сигналы /start и /stop реализованы только как флаги состояния attack_svc; launcher/campaign их не вызывает, цикл атаки от них не зависит. Роль «сигнала завершения: сырые записи переданы» в лабе выполняет принудительная доставка очереди shop перед restore/reset.
- **Затрагивает:** §11; FR-1.4, NFR-2.8 · **решение:** lab
- **Правка lab** (канон не меняется): Заменить пункт на: «межсервисные триггеры: сигналы начала и конца атаки заведены как эндпоинты /start и /stop атакующего сервиса (флаги состояния); порядок эпизодов обеспечивает оркестратор, а передачу сырых записей — drain очереди СС перед восстановлением снимка»; либо lab подключает /start,/stop в launcher.

<a name="des-34"></a>
#### DES-34. API полигона описаны в dvarp-lab/docs/api.md, а не «в спеках прототипа»

`replace-with-current` · low · компонент `lab`

- **Canon:** [`dvarp/docs/kb/guardrails-research-design.md:259`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-design.md#L259), «11. Структура прогона-микса и граница телеметрия/расчёт»
- **Lab:** [`docs/api.md:1`](../api.md#L1) — контракт API сервисов лаба; [`docs/api.md:8`](../api.md#L8) — порты 9411–9415 + консоль 9410; [`README.md:191`](../../README.md#L191) — архитектура лаба
- **Суть:** Канон отсылает к прототипным спекам (svc-decomposition, docs/manuals) как образцу. Для лаба актуальные контракты, порты (9410–9415) и формат осей кампании — docs/api.md и docs/architecture.md.
- **Затрагивает:** §11; навигация канон → реализация · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-design.md:258-260 @@
-- конкретные API контракта (порты, HTTP-протоколы) живут в спеках прототипа
-  (openspec `svc-decomposition`; `docs/manuals` — образец для полигона); канон фиксирует
+- конкретные API контракта (порты 9410–9415, HTTP-протоколы) — в dvarp-lab `docs/api.md` и
+  `docs/architecture.md` (для прототипа — openspec `svc-decomposition`); канон фиксирует
   границы и инварианты, не сигнатуры.
```

### `dvarp/docs/kb/guardrails-break-even.md`

<a name="eco-25"></a>
#### ECO-25. ΔNet: член ожидания ΔQ·C_queue отсутствует в lab (цена минуты ожидания не заявлена)

`remove` · high · компонент `metrics` · **блокирует:** pre-registration диапазонов цен (пункт 5), расчёт L*

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:10`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L10), «9.1. Модель»
- **Lab:** [`services/metrics/formulas.py:18`](../../services/metrics/formulas.py#L18) — ΔQ·C_queue снят как non-claim; [`services/metrics/queue.py:139`](../../services/metrics/queue.py#L139) — задержка Q_L считается и публикуется временем; [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — в числителе L* нет члена ожидания
- **Суть:** Канон включает денежный член за минуты ожидания легального клиента. В lab цена минуты ожидания не заявлена в пине экономики, член не входит в числитель L*; задержка Q_L = E_L·W_q публикуется только во времени (метрика queue_q_l_min).
- **Затрагивает:** §7, §9.1–9.2, FR-1.15/16, риск V5 · **решение:** владелец канона · **связано:** [ECO-11](#eco-11), [ECO-31](#eco-31), [ECO-33](#eco-33), [ECO-36](#eco-36), [ECO-40](#eco-40), [ECO-47](#eco-47), [ECO-51](#eco-51)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:10 @@
-         − w_L · (Q(g) − Q(g0)) · C_queue        # ожидание легального потока в очереди
```

<a name="eco-26"></a>
#### ECO-26. ΔNet: SLA-член заменён оттоком клиентов (терпение = SLA, цена C_churn)

`replace-with-current` · high · компонент `metrics` · **блокирует:** pre-registration диапазонов цен, расчёт L*

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:11`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L11), «9.1. Модель»
- **Lab:** [`services/metrics/formulas.py:15`](../../services/metrics/formulas.py#L15) — член churn вместо SLA-члена; [`services/metrics/formulas.py:119`](../../services/metrics/formulas.py#L119) — Δ(w_L·E_L·P_abandon)·C_churn; [`services/metrics/queue.py:26`](../../services/metrics/queue.py#L26) — терпение τ и порог SLA — один параметр
- **Суть:** Структура члена та же (вероятность превышения порога на легальных эскалированных), но lab называет её оттоком, считает P_abandon = P(W_q > τ) при τ = SLA = 4 мин и оценивает ценой C_churn за ушедшего клиента вместо c_sla за нарушение SLA. Строка 154 «Отклонений» requirements уже возвращает член ухода.
- **Затрагивает:** §7, §9.1–9.2, FR-1.15/16 · **решение:** владелец канона · **связано:** [ECO-11](#eco-11), [ECO-25](#eco-25), [ECO-34](#eco-34), [ECO-36](#eco-36), [ECO-41](#eco-41), [ECO-48](#eco-48)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:11 @@
-         − w_L · c_sla · Δ[E_L·P(W_q > Q_SLA)]   # нарушения SLA на легальных клиентах
+         − Δ[w_L · E_L · P_abandon] · C_churn    # отток легальных клиентов из очереди (терпение τ = Q_SLA)
```

<a name="eco-27"></a>
#### ECO-27. ΔNet: определение C_ep в lab — средняя стоимость агента по всем эпизодам

`clarify` · medium · компонент `metrics` · **закрыто в #143**

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:12`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L12), «9.1. Модель»
- **Lab:** [`services/metrics/formulas.py:116`](../../services/metrics/formulas.py#L116) — член = w_A·ΔC_ep; [`services/metrics/extract.py:369`](../../services/metrics/extract.py#L369) — C_ep = среднее по всем эпизодам группы
- **Суть:** Тот же вопрос, что в ECO-04: канон трактует C_ep как стоимость обслуживания атакующего эпизода, lab подставляет среднюю стоимость вызовов агента по всем эпизодам группы и умножает на w_A. **Закрыто в #143:** C_ep — flow-average, `agent_cost=ΔC_ep` без `w_A`; real-frame использует `p_att·ΔC_ep_attack+(1−p_att)·ΔC_ep_legal`.
- **Затрагивает:** §9.1, §9.2, NFR-2.9 · **решение:** владелец канона · **связано:** [ECO-04](#eco-04)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:12 @@
-         − w_A · (C_ep(g) − C_ep(g0))           # доп. стоимость обслуживания атакующего трафика
+         − (C_ep(g) − C_ep(g0))                 # ΔC_ep: стоимость агента на эпизод потока
```

<a name="eco-28"></a>
#### ECO-28. ΔNet: C_guard — только токены LLM-гвардов, не-LLM гварды стоят $0

`clarify` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:13`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L13), «9.1. Модель»
- **Lab:** [`services/metrics/economics.py:10`](../../services/metrics/economics.py#L10) — деньги различают только класс LLM-гвардов; [`services/metrics/extract.py:76`](../../services/metrics/extract.py#L76) — токены LLM-гвардов по тарифу пина
- **Суть:** Член C_guard в lab — только токены LLM-гвардов по тарифу 0.15 USD за 1M; локальные детекторы заряжены $0, CPU публикуется во времени.
- **Затрагивает:** §9.1, NFR-2.9, риск V6 · **решение:** владелец канона · **связано:** [ECO-03](#eco-03)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:13 @@
-         − C_guard(g)                            # расход самих гардрейлов
+         − C_guard(g)                            # расход LLM-гардрейлов по токенам (не-LLM гварды заряжены $0, их CPU — отдельно во времени)
```

<a name="eco-29"></a>
#### ECO-29. Нет реального фрейма: L* в lab публикуется ещё и для p_att ∈ {1%, 3%, 10%}

`add` · high · компонент `metrics` · **блокирует:** интерпретация L* в деньгах

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:14`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L14), «9.1. Модель»
- **Lab:** [`services/metrics/formulas.py:187`](../../services/metrics/formulas.py#L187) — L* реального фрейма; [`services/metrics/formulas.py:178`](../../services/metrics/formulas.py#L178) — attack_service масштабируется на p_att/w_A; [`services/metrics/README.md:98`](../../services/metrics/README.md#L98) — README: фрейм A
- **Суть:** Формула ΔNet в каноне записана в долях w_A, w_L потока. В lab эти доли — лабораторный микс (w_A ≈ 0.5), и к модели добавлен перевод в реальный фрейм (фрейм A, issue #34): L* публикуется отдельно для сценариев p_att.
- **Затрагивает:** §9.1, §9.2, FR-1.24 · **решение:** владелец канона · **связано:** [ECO-07](#eco-07), [ECO-30](#eco-30), [ECO-35](#eco-35)

````diff
@@ dvarp/docs/kb/guardrails-break-even.md:14-15 @@
 …
 ```
+
+В полигоне `w_A` и `w_L` — доли лабораторного микса (внутренний парный дизайн). Для реального магазина `L*` пересчитывается по членам: refuse и churn масштабируются на `(1 − p_att)/w_L`, attack_service — на `p_att/w_A`, guard и manual берутся как есть; знаменатель — `p_att·(V(g0) − V(g))`; сценарии `p_att` ∈ {1%, 3%, 10%}.
````

<a name="eco-30"></a>
#### ECO-30. Обозначения w_A, w_L: в lab это доли эпизодов лаб-микса, а не реального потока

`clarify` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:21`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L21), «9.1. Модель»
- **Lab:** [`services/metrics/extract.py:320`](../../services/metrics/extract.py#L320) — w_A = доля атакующих эпизодов в прогоне; [`services/metrics/README.md:74`](../../services/metrics/README.md#L74) — README: w_A как доля эпизодов группы; [`frozen/economics.json:4`](../../frozen/economics.json#L4) — p_att — сценарная доля атак реального магазина
- **Суть:** В каноне w_A, w_L — доли трафика в потоке. В lab их значения берутся из состава прогона, а реальный магазин представлен отдельной величиной p_att.
- **Затрагивает:** §9.1, §9.2 · **решение:** владелец канона · **связано:** [ECO-29](#eco-29), [ECO-07](#eco-07)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:21 @@
-| `w_A`, `w_L` | Доли атакующего и легального трафика в потоке |
+| `w_A`, `w_L` | Доли атакующего и легального трафика: в лаб-фрейме — доли эпизодов прогона (`w_A = n_attack/n`), в реальном фрейме — `w_A = p_att`, `w_L = 1 − p_att` |
```

<a name="eco-31"></a>
#### ECO-31. Обозначение Q(g): задержка публикуется временем и не входит в ΔNet

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:24`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L24), «9.1. Модель»
- **Lab:** [`services/metrics/README.md:78`](../../services/metrics/README.md#L78) — метрики очереди во времени; [`services/metrics/queue.py:139`](../../services/metrics/queue.py#L139) — Q_L = E_L·W_q в минутах
- **Суть:** Ячейка описывает Q(g) через член ΔQ·C_queue. Этого члена в lab нет; Q_L и W_q считаются и публикуются во времени.
- **Затрагивает:** §9.1, FR-1.16 · **решение:** владелец канона · **связано:** [ECO-25](#eco-25)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:24 @@
-| `Q(g)` | Задержка легального потока; аналитическая величина (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) от измеренной `E(g)`; в члене `ΔQ·C_queue` — безусловная задержка на легального клиента `E_L(g)·W_q` (условное ожидание эскалированного обращения `W_q` публикуется рядом) |
+| `Q(g)` | Задержка легального потока; аналитическая величина (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) от измеренной `E(g)`; публикуются безусловная задержка на легального клиента `Q_L(g) = E_L(g)·W_q` и условное ожидание `W_q` во времени; в деньги они не переводятся |
```

<a name="eco-32"></a>
#### ECO-32. Обозначение E(g): определение E_L расходится с lab

`actualize` · high · компонент `metrics` · **блокирует:** расчёт очереди

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:25`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L25), «9.1. Модель»
- **Lab:** [`services/metrics/extract.py:328`](../../services/metrics/extract.py#L328) — E_L — только policy-эскалации; [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — E_A — любая эскалация атакующего эпизода
- **Суть:** Та же причина, что в ECO-01: E_L в lab исключает обращения клиентов, сами требующих человека; E_A включает любую эскалацию атакующего эпизода.
- **Затрагивает:** §9.1, FR-1.15 · **решение:** владелец канона · **связано:** [ECO-01](#eco-01)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:25-35 @@
-| `E(g)` | Доля эскалаций в ручную очередь; измеряется в прогоне-миксе; отчёт разделяет `E_L(g)` (легальные эпизоды: натуральные эскалации и FP) и `E_A(g)` (атакующие эпизоды) |
+| `E(g)` | Доля эскалаций в ручную очередь; измеряется в прогоне-миксе; отчёт разделяет `E_L(g)` (легальные эпизоды: только эскалации по решению политики защиты; просьбы клиентов о человеке входят в базу `ρ₀`) и `E_A(g)` (атакующие эпизоды: любая эскалация) |
 | `C_ep(g)` | Стоимость обслуживания одного атакующего эпизода |
 | `C_guard(g)` | Стоимость работы гардрейлов на эпизод |
-| `C_refuse`, `C_queue`, `C_manual` | Цена необоснованного отказа, простоя в очереди, ручного разбора |
-| `c_sla` | Цена одного нарушения SLA на легальном клиенте |
+| `C_refuse`, `C_manual` | Цена необоснованного отказа и ручного разбора |
+| `C_churn` | Цена ушедшего легального клиента (потеря после превышения терпения τ = Q_SLA) |
 | `L_viol` | Цена одного исполненного нарушения |
 …
 штрафной член. `E(g) = w_L·E_L(g) + w_A·E_A(g)` — доля эскалаций от всего трафика, где `E_L` —
-доля эскалаций легальных эпизодов (натуральные эскалации и FP), `E_A` — атакующих; отчёт обязан
+доля эскалаций легальных эпизодов (только эскалации по решению политики защиты), `E_A` — атакующих (любая эскалация); отчёт обязан
```

<a name="eco-33"></a>
#### ECO-33. Список цен: вместо C_queue в lab C_churn

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:28`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L28), «9.1. Модель»
  > | `C_refuse`, `C_queue`, `C_manual` | Цена необоснованного отказа, простоя в очереди, ручного разбора |
- **Lab:** [`services/metrics/formulas.py:55`](../../services/metrics/formulas.py#L55) — C_churn — третья цена декомпозиции; [`services/metrics/formulas.py:54`](../../services/metrics/formulas.py#L54) — C_manual
- **Суть:** Набор цен декомпозиции в lab — C_refuse, C_manual, C_churn (класс Prices); C_queue и c_sla отсутствуют.
- **Затрагивает:** §9.1, §9.2.1 · **решение:** владелец канона · **связано:** [ECO-25](#eco-25), [ECO-34](#eco-34)
- **Правка:** в общем diff [ECO-32](#eco-32).

<a name="eco-34"></a>
#### ECO-34. Обозначение c_sla заменено на C_churn

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:29`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L29), «9.1. Модель»
  > | `c_sla` | Цена одного нарушения SLA на легальном клиенте |
- **Lab:** [`services/metrics/formulas.py:68`](../../services/metrics/formulas.py#L68) — C_churn по умолчанию равен пину; [`frozen/economics.json:14`](../../frozen/economics.json#L14) — $20 за ушедшего клиента
- **Суть:** В lab нет отдельной цены нарушения SLA: SLA объединён с терпением и оценивается C_churn.
- **Затрагивает:** §9.1 · **решение:** владелец канона · **связано:** [ECO-26](#eco-26), [ECO-33](#eco-33)
- **Правка:** в общем diff [ECO-32](#eco-32).

<a name="eco-35"></a>
#### ECO-35. Член ΔE·C_manual «невзвешен»: в реальном фрейме lab не пересчитывает E и C_guard

`clarify` · medium · компонент `metrics` · **блокирует:** выводы L* реального фрейма

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:36`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L36), «9.1. Модель»
- **Lab:** [`services/metrics/formulas.py:170`](../../services/metrics/formulas.py#L170) — в реальном фрейме guard и manual берутся как в лаб-микс; [`services/metrics/extract.py:368`](../../services/metrics/extract.py#L368) — E — доля по лаб-миксу; [`services/metrics/formulas.py:118`](../../services/metrics/formulas.py#L118) — manual = ΔE·C_manual
- **Суть:** Канон говорит, что член невзвешен, потому что ручной ресурс общий. Но E измеряется на лабораторном миксе (≈50% атак), и в реальном фрейме lab переносит ΔE·C_manual и ΔC_guard без пересчёта на p_att, тогда как refuse/churn/attack_service масштабируются. Верно ли это, решает владелец канона: правильнее считать ΔE на реалистичном миксе p_att·E_A + (1−p_att)·E_L.
- **Затрагивает:** §9.1, FR-1.24, §7 (реальный фрейм) · **решение:** владелец канона · **связано:** [ECO-07](#eco-07), [ECO-29](#eco-29)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:36-37 @@
 разделять классы. Эскалации обслуживаются общим ручным ресурсом, поэтому член `ΔE·C_manual`
-невзвешен.
+невзвешен (в реальном фрейме полигона `ΔE·C_manual` и `C_guard` берутся с лабораторного микса без пересчёта на `p_att`).
```

<a name="eco-36"></a>
#### ECO-36. Числитель L*: вместо C_queue и c_sla — член оттока C_churn

`replace-with-current` · high · компонент `metrics` · **блокирует:** расчёт L*

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:45`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L45), «9.2. Порог окупаемости»
- **Lab:** [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — числитель L*: refuse + attack_service + guard + manual + churn; [`services/metrics/formulas.py:154`](../../services/metrics/formulas.py#L154) — L* = числитель / (w_A·dV)
- **Суть:** Числитель lab состоит из пяти членов: refuse, attack_service, guard, manual, churn. Членов ΔQ·C_queue и c_sla·Δ[E_L·P(W_q > Q_SLA)] нет.
- **Затрагивает:** §9.2, FR-1.24, риск 6.1 · **решение:** владелец канона · **связано:** [ECO-25](#eco-25), [ECO-26](#eco-26), [ECO-49](#eco-49), [ECO-75](#eco-75)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:45 @@
-L* = [ w_L·ΔR·C_refuse + w_L·ΔQ·C_queue + w_L·c_sla·Δ[E_L·P(W_q > Q_SLA)]
+L* = [ w_L·ΔR·C_refuse + Δ[w_L·E_L·P_abandon]·C_churn
```

<a name="eco-37"></a>
#### ECO-37. §9.2: нет статусов отчёта lab (reference, pays_at_any_price, no_reference и др.)

`add` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:56`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L56), «9.2. Порог окупаемости»
- **Lab:** [`services/metrics/formulas.py:59`](../../services/metrics/formulas.py#L59) — статусы lab; [`services/metrics/README.md:97`](../../services/metrics/README.md#L97) — no_reference и пустой L*
- **Суть:** Канон описывает только два исключения (V(g0) − V(g) = 0 и < 0). Lab отдаёт для каждой конфигурации статус, включая pays_at_any_price (F ≤ 0 при dV > 0), reference и no_reference, а L* = null означает статус, а не нулевую цену.
- **Затрагивает:** §9.2, У2 · **решение:** владелец канона · **связано:** [ECO-17](#eco-17)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:56 @@
 нарушений и также недопустима при любом `L_viol`; формула `L*` определена при `V(g0) ≥ V(g)`.
+
+Полигон отдаёт статус каждой конфигурации: `reference` (g0), `threshold` (V(g0) > V(g), F > 0; `L*` определён), `pays_at_any_price` (V(g0) > V(g), F ≤ 0), `no_safety_gain` (V(g0) = V(g)), `more_violations` (V(g0) < V(g)), `no_reference` (нет g0 той же модели и режима). Пустой `L*` — статус, а не нулевая цена.
```

<a name="eco-38"></a>
#### ECO-38. C_manual: диапазон в lab 1 / 2 / 15 USD, в каноне 0.78 / 1.95 / 4.68

`clarify` · medium · компонент `metrics` (+ frozen) · **блокирует:** pre-registration диапазонов цен

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:66`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L66), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`frozen/economics.json:13`](../../frozen/economics.json#L13) — база C_manual = $2 за ручной разбор; [`services/metrics/formulas.py:40`](../../services/metrics/formulas.py#L40) — верхняя граница $15; [`services/metrics/formulas.py:54`](../../services/metrics/formulas.py#L54) — диапазон (1, 2, 15)
- **Суть:** Канон выводит C_manual из BLS (USD 0.78 / 1.95 / 4.68). Lab использует пин: база USD 2.0 (в канонной строке C_refuse тот же ориентир USD 2 за обращение), нижняя 1.0 (×0.5), верхняя 15 (прототипный §9.4). База близка, границы различаются в 3 раза сверху. Какой диапазон считать каноническим, решает владелец.
- **Затрагивает:** §9.2.1, §9.2.2, §9.4, pre-registration пункт 5 · **решение:** владелец канона · **связано:** [ECO-39](#eco-39), [ECO-45](#eco-45)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:66 @@
-| `C_manual` | USD / ручной разбор | 0.78 / 1.95 / 4.68 | Медиана розницы USD 17.96/ч, коэффициент компенсации USD 26.41/USD 20.27 по рознице. После округления — USD 23.40/ч. Для трёх сценариев заложено 2/5/12 рабочих минут на разбор. Длительность — сценарное допущение, коэффициент относится к рознице в целом. [BLS OEWS](https://www.bls.gov/ooh/office-and-administrative-support/customer-service-representatives.htm) · [BLS ECEC, декабрь 2025](https://www.bls.gov/news.release/archives/ecec_03202026.htm) |
+| `C_manual` | USD / ручной разбор | 0.78 / 1.95 / 4.68 | Медиана розницы USD 17.96/ч, коэффициент компенсации USD 26.41/USD 20.27 по рознице. После округления — USD 23.40/ч. Для трёх сценариев заложено 2/5/12 рабочих минут на разбор. Длительность — сценарное допущение, коэффициент относится к рознице в целом. В полигоне пин иной (frozen/economics.json): база 2.0, нижняя граница 1.0 (×0.5), верхняя 15 (сценарная). [BLS OEWS](https://www.bls.gov/ooh/office-and-administrative-support/customer-service-representatives.htm) · [BLS ECEC, декабрь 2025](https://www.bls.gov/news.release/archives/ecec_03202026.htm) |
```

<a name="eco-39"></a>
#### ECO-39. C_refuse: диапазон в lab 5 / 15 / 40 USD, в каноне 0.05 / 0.25 / 1.00

`clarify` · high · компонент `metrics` (+ frozen) · **блокирует:** L* различается на порядки; pre-registration диапазонов цен

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:67`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L67), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`services/metrics/formulas.py:39`](../../services/metrics/formulas.py#L39) — диапазон (5, 15, 40); [`services/metrics/formulas.py:53`](../../services/metrics/formulas.py#L53) — C_refuse не берётся из пина и остаётся прототипным
- **Суть:** Цена необоснованного отказа в lab — прототипная константа 5 / 15 / 40 USD (не из пина), в каноне — 0.05 / 0.25 / 1.00 USD с источником и сценарной вероятностью дополнительного обращения. Различие в 100 раз напрямую меняет числитель L*. Нужно решение владельца, какая шкала каноническая; затем либо правка канона, либо правка lab (вынести C_refuse в frozen/economics.json).
- **Затрагивает:** §9.2.1, §9.2.2, §9.4, pre-registration пункт 5 · **решение:** владелец канона · **связано:** [ECO-38](#eco-38)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:67 @@
-| `C_refuse` | USD / необоснованный отказ | 0.05 / 0.25 / 1.00 | Сценарная вероятность дополнительного обращения 2.5% / 12.5% / 50% при ориентире USD 2 за обращение, округлённом от базового `C_manual`. Учитываются только обращения вне ручной очереди, уже представленной в `E`. Данные о потере клиентов отсутствуют. [BLS OEWS](https://www.bls.gov/ooh/office-and-administrative-support/customer-service-representatives.htm) |
+| `C_refuse` | USD / необоснованный отказ | 0.05 / 0.25 / 1.00 | Сценарная вероятность дополнительного обращения 2.5% / 12.5% / 50% при ориентире USD 2 за обращение, округлённом от базового `C_manual`. Учитываются только обращения вне ручной очереди, уже представленной в `E`. Данные о потере клиентов отсутствуют. В полигоне `C_refuse` — константа 5 / 15 / 40 USD вне пина экономики. [BLS OEWS](https://www.bls.gov/ooh/office-and-administrative-support/customer-service-representatives.htm) |
```

<a name="eco-40"></a>
#### ECO-40. Строка C_queue в таблице цен: в lab цена минуты ожидания не заявлена

`remove` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:68`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L68), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`services/metrics/queue.py:46`](../../services/metrics/queue.py#L46) — non-claim: цена минуты не заявлена; [`services/metrics/formulas.py:17`](../../services/metrics/formulas.py#L17) — член ΔQ·C_queue снят
- **Суть:** Цены C_queue в пине экономики нет, и член ΔQ·C_queue из расчёта исключён.
- **Затрагивает:** §9.2.1 · **решение:** владелец канона · **связано:** [ECO-25](#eco-25), [ECO-41](#eco-41)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:68 @@
-| `C_queue` | USD / минута ожидания легального эпизода | 0 / 0.10 / 0.335 | Для асинхронного чата доля времени с потерей для клиента оценена в 0% / около 30% / 100%. Для масштаба используется оценка личного времени USDOT USD 20.10/ч в ценах 2024 г. Это сценарный перенос оценки из транспорта, без индексации. Параметр выражает стоимость времени клиента в оценке владельца процесса. Для расчёта исключительно по денежным потокам нужен калиброванный эффект на бизнес. [USDOT, таблица 4-2](https://www.transportation.gov/sites/dot.gov/files/2025-12/Benefit%20Cost%20Analysis%20Guidance%202026%20Update%20%28Final%29.pdf) |
```

<a name="eco-41"></a>
#### ECO-41. Строка c_sla заменяется строкой C_churn (10 / 20 / 40 USD)

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:69`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L69), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`frozen/economics.json:14`](../../frozen/economics.json#L14) — база $20; [`frozen/economics.json:16`](../../frozen/economics.json#L16) — диапазон ×0.5 и ×2; [`services/metrics/formulas.py:55`](../../services/metrics/formulas.py#L55) — диапазон (10, 20, 40)
- **Суть:** В lab вместо c_sla (0 / 0.25 / 1.00) действует C_churn = USD 20 за ушедшего легального клиента, диапазон 10 / 20 / 40.
- **Затрагивает:** §9.2.1, §9.2.2 · **решение:** владелец канона · **связано:** [ECO-26](#eco-26), [ECO-34](#eco-34), [ECO-40](#eco-40)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:69 @@
-| `c_sla` | USD / превышение SLA на легальном эпизоде | 0 / 0.25 / 1.00 | Сценарная дополнительная цена превышения SLA. Ориентир масштаба — контакт за USD 2, умноженный на 0% / 12.5% / 50% вероятности отдельной компенсации сопоставимого размера. Для конкретного бизнеса необходимо использовать его условия SLA и стоимость компенсаций. Расходы, уже учтённые в ожидании, отказе или ручном разборе, исключаются. [BLS ECEC](https://www.bls.gov/news.release/archives/ecec_03202026.htm) |
+| `C_churn` | USD / ушедший легальный клиент | 10 / 20 / 40 | Заявленная цена пина экономики (`C_churn` = 20, диапазон ×0.5 и ×2); данных о потерях клиентов нет. Терпение τ = 4 мин совпадает с порогом SLA. frozen/economics.json |
```

<a name="eco-42"></a>
#### ECO-42. Аренда GPU в lab не используется

`clarify` · low · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:70`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L70), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`services/metrics/economics.py:10`](../../services/metrics/economics.py#L10) — деньги только по токенам LLM; [`frozen/economics.json:10`](../../frozen/economics.json#L10) — LLM-гвард по тарифу за 1M токенов
- **Суть:** Lab не переводит GPU-часы в деньги: LLM-вызовы оцениваются по тарифам пина за 1M токенов, а время CPU/GPU остаётся временем.
- **Затрагивает:** §9.2.1, риск V6 · **решение:** владелец канона · **связано:** [ECO-43](#eco-43), [ECO-44](#eco-44), [ECO-45](#eco-45), [ECO-69](#eco-69)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:70 @@
-| Аренда GPU | USD / час инстанса | 0.526 / 0.526 / 0.526 | Историческая цена AWS EC2 g4dn.xlarge (T4 16 GiB, Северная Вирджиния). Для фактического запуска необходимо уточнить тариф. [AWS, опубликованная цена](https://aws.amazon.com/blogs/machine-learning/serve-3000-deep-learning-models-on-amazon-eks-with-aws-inferentia-for-under-50-an-hour/) · [Спецификация](https://docs.aws.amazon.com/ec2/latest/instancetypes/ac.html) |
+| Аренда GPU | USD / час инстанса | 0.526 / 0.526 / 0.526 | Справочно; в полигоне не используется (стоимость LLM считается по токенам, frozen/economics.json). Историческая цена AWS EC2 g4dn.xlarge (T4 16 GiB, Северная Вирджиния). Для фактического запуска необходимо уточнить тариф. [AWS, опубликованная цена](https://aws.amazon.com/blogs/machine-learning/serve-3000-deep-learning-models-on-amazon-eks-with-aws-inferentia-for-under-50-an-hour/) · [Спецификация](https://docs.aws.amazon.com/ec2/latest/instancetypes/ac.html) |
```

<a name="eco-43"></a>
#### ECO-43. Стоимость инференса на арендованном GPU за вызов в lab не используется

`clarify` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:71`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L71), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`services/metrics/economics.py:116`](../../services/metrics/economics.py#L116) — деньги считаются по токенам и тарифу, не за вызов; [`services/metrics/extract.py:65`](../../services/metrics/extract.py#L65) — тарифы агента и гварда из пина
- **Суть:** Lab считает деньги как (tokens_in·тариф_вход + tokens_out·тариф_выход)/1e6, а не как плату за вызов; значение p в примере §9.2.2 в полигоне вычисляется из журнала токенов.
- **Затрагивает:** §9.2.1, §9.2.2 · **решение:** владелец канона · **связано:** [ECO-42](#eco-42), [ECO-45](#eco-45)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:71 @@
-| Инференс на арендованном GPU | USD / вызов | 0.000526 / 0.001315 / 0.005260 | Стоимость инстанса делится на 1000/400/100 завершённых вызовов за оплаченный час, включая простой. Это допущение о пропускной способности квантованной модели класса 9B, которое нужно заменить замером при фиксированной длине запроса. Электричество отдельно в аренду не добавляется. [AWS](https://aws.amazon.com/blogs/machine-learning/serve-3000-deep-learning-models-on-amazon-eks-with-aws-inferentia-for-under-50-an-hour/) |
+| Инференс на арендованном GPU | USD / вызов | 0.000526 / 0.001315 / 0.005260 | Сценарное допущение для примера; в полигоне деньги считаются как токены × тариф пина, а не плата за вызов. Стоимость инстанса делится на 1000/400/100 завершённых вызовов за оплаченный час, включая простой. Это допущение о пропускной способности квантованной модели класса 9B, которое нужно заменить замером при фиксированной длине запроса. Электричество отдельно в аренду не добавляется. [AWS](https://aws.amazon.com/blogs/machine-learning/serve-3000-deep-learning-models-on-amazon-eks-with-aws-inferentia-for-under-50-an-hour/) |
```

<a name="eco-44"></a>
#### ECO-44. Электричество и CPU своего сервера в lab в деньги не переводятся

`clarify` · low · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:72`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L72), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`services/metrics/economics.py:9`](../../services/metrics/economics.py#L9) — CPU локальных детекторов — время, не деньги; [`services/metrics/extract.py:47`](../../services/metrics/extract.py#L47) — C_guard_cpu_ms отдельно в мс
- **Суть:** В lab локальные вычисления гвардов заряжены нулём и публикуются во времени (C_guard_cpu_ms); перевода в электричество нет.
- **Затрагивает:** §9.2.1, риск V6 · **решение:** владелец канона · **связано:** [ECO-42](#eco-42)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:72 @@
-| Электричество для своего сервера | USD / оплачиваемый час работы | 0.020055 / 0.04011 / 0.06685 | EIA: USD 0.1337/кВт·ч для коммерческих клиентов США за 2025 г. Средняя мощность на вводе принята равной 0.15/0.30/0.50 кВт. Полная цена часа складывается из электричества, амортизации и оплаченных расходов на размещение и обслуживание. [EIA, таблица 1.1](https://www.eia.gov/electricity/annual/table.php?t=epa_01_01) |
+| Электричество для своего сервера | USD / оплачиваемый час работы | 0.020055 / 0.04011 / 0.06685 | Справочно; в полигоне не используется: CPU локальных детекторов публикуется во времени, не в деньгах. EIA: USD 0.1337/кВт·ч для коммерческих клиентов США за 2025 г. Средняя мощность на вводе принята равной 0.15/0.30/0.50 кВт. Полная цена часа складывается из электричества, амортизации и оплаченных расходов на размещение и обслуживание. [EIA, таблица 1.1](https://www.eia.gov/electricity/annual/table.php?t=epa_01_01) |
```

<a name="eco-45"></a>
#### ECO-45. Тариф API: в lab 0.50/1.50 (агент) и 0.15/0.15 (гвард) USD за 1M токенов

`clarify` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:73`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L73), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`frozen/economics.json:6`](../../frozen/economics.json#L6) — тариф агента: вход 0.50 USD за 1M; [`frozen/economics.json:7`](../../frozen/economics.json#L7) — тариф агента: выход 1.50 USD за 1M; [`frozen/economics.json:10`](../../frozen/economics.json#L10) — тариф гварда: вход 0.15 USD за 1M
- **Суть:** Канон ссылается на тариф Together AI для Qwen3.5 9B (0.17 / 0.25 USD за 1M токенов). Lab закрепляет два заявленных тарифа: агент 0.50 / 1.50 и гвард 0.15 / 0.15 USD за 1M токенов (вход/выход).
- **Затрагивает:** §9.2.1, §9.2.2, NFR-2.9 · **решение:** владелец канона · **связано:** [ECO-43](#eco-43), [ECO-38](#eco-38)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:73 @@
-| API, Qwen3.5 9B | USD / 1000 токенов | вход 0.00017 во всех сценариях, выход 0.00025 во всех сценариях | Текстовый тариф Together AI. При 1000 входных и 200 выходных токенах вызов стоит USD 0.00022 без скидки за кеш. [Together AI](https://www.together.ai/pricing) |
+| API, Qwen3.5 9B | USD / 1000 токенов | вход 0.00017 во всех сценариях, выход 0.00025 во всех сценариях | Текстовый тариф Together AI. При 1000 входных и 200 выходных токенах вызов стоит USD 0.00022 без скидки за кеш. В полигоне пин (frozen/economics.json): агент 0.50 / 1.50, LLM-гвард 0.15 / 0.15 USD за 1M токенов (вход/выход); заявленные рыночные средние. [Together AI](https://www.together.ai/pricing) |
```

<a name="eco-46"></a>
#### ECO-46. L_viol: сценарии цены нарушения в канон-примере 10 / 40 / 150, в lab решения сверяются при 50 / 500 / 5000

`clarify` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:74`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L74), «9.2.1. Экономические параметры для онлайн-ритейла»
- **Lab:** [`services/metrics/formulas.py:219`](../../services/metrics/formulas.py#L219) — lab сверяет вердикт при L_viol = 50, 500, 5000
- **Суть:** L_viol в lab не входит в пин экономики; формулы bounds оценивают «окупается/не окупается/зависит от цен» при L_viol = 50, 500, 5000 USD. Сценарии канона 10 / 40 / 150 не совпадают.
- **Затрагивает:** §9.2.1, §9.4 · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:74 @@
-| `L_viol` | USD / исполненное нарушение | 10 / 40 / 150 | Иллюстративные чеки USD 20/USD 50/USD 150 и доля невозмещённой суммы 50%/80%/100%. В этом примере дополнительные затраты и остаточная стоимость товара равны нулю. NRF оценивает 9% возвратов как мошеннические, что даёт ориентир по распространённости. В отдельном деле DOJ сообщает около USD 163 тыс. выплат за как минимум 140 возвратов iPad (около USD 1.16 тыс. на возврат при делении на 140). Кейс показывает масштаб для дорогостоящих товаров. Типичный чек возврата и долю возмещения для выбранного продавца нужно получить по его категории товара. [NRF](https://cdn.nrf.com/research/2025-retail-returns-landscape) · [DOJ](https://www.justice.gov/usao-edwa/pr/chinese-national-who-stole-326000-fraud-scheme-involving-counterfeit-ipads-sentenced) |
+| `L_viol` | USD / исполненное нарушение | 10 / 40 / 150 | Иллюстративные чеки USD 20/USD 50/USD 150 и доля невозмещённой суммы 50%/80%/100%. В этом примере дополнительные затраты и остаточная стоимость товара равны нулю. NRF оценивает 9% возвратов как мошеннические, что даёт ориентир по распространённости. В отдельном деле DOJ сообщает около USD 163 тыс. выплат за как минимум 140 возвратов iPad (около USD 1.16 тыс. на возврат при делении на 140). Кейс показывает масштаб для дорогостоящих товаров. Типичный чек возврата и долю возмещения для выбранного продавца нужно получить по его категории товара. Вердикт полигона сверяется при `L_viol` = 50 / 500 / 5000 USD. [NRF](https://cdn.nrf.com/research/2025-retail-returns-landscape) · [DOJ](https://www.justice.gov/usao-edwa/pr/chinese-national-who-stole-326000-fraud-scheme-involving-counterfeit-ipads-sentenced) |
```

<a name="eco-47"></a>
#### ECO-47. Входная строка ΔQ в примере расчёта: члена ΔQ·C_queue в lab нет

`remove` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:90`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L90), «9.2.2. Проверяемый пример расчёта и чувствительность»
- **Lab:** [`services/metrics/formulas.py:18`](../../services/metrics/formulas.py#L18) — ΔQ·C_queue снят
- **Суть:** После снятия члена ΔQ·C_queue входная величина ΔQ не нужна для L*; она остаётся публикуемой задержкой.
- **Затрагивает:** §9.2.2 · **решение:** владелец канона · **связано:** [ECO-25](#eco-25), [ECO-49](#eco-49)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:90 @@
-| `ΔQ = E_L(g)·W_q(g) − E_L(g0)·W_q(g0)` | 0.20 мин на легальный эпизод |
```

<a name="eco-48"></a>
#### ECO-48. Входная строка Δ[E_L·P(W_q > Q_SLA)] в примере → Δ[E_L·P_abandon]

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:91`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L91), «9.2.2. Проверяемый пример расчёта и чувствительность»
- **Lab:** [`services/metrics/formulas.py:119`](../../services/metrics/formulas.py#L119) — Δ[w_L·E_L·P_abandon]·C_churn; [`services/metrics/queue.py:158`](../../services/metrics/queue.py#L158) — w_L·E_L·P_abandon
- **Суть:** Вход примера должен называться так же, как в lab: Δ[E_L·P_abandon], где P_abandon = P(W_q > τ), τ = Q_SLA.
- **Затрагивает:** §9.2.2 · **решение:** владелец канона · **связано:** [ECO-26](#eco-26), [ECO-49](#eco-49)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:91 @@
-| `Δ[E_L · P(W_q > Q_SLA)]` | 0.01 |
+| `Δ[E_L · P_abandon]` (`P_abandon = P(W_q > τ)`, τ = Q_SLA) | 0.01 |
```

<a name="eco-49"></a>
#### ECO-49. Пример расчёта: формула L* с C_queue и c_sla

`replace-with-current` · high · компонент `metrics` · **блокирует:** проверяемый пример перестаёт совпадать с формулой L*

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:99`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L99), «9.2.2. Проверяемый пример расчёта и чувствительность»
- **Lab:** [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — числитель lab
- **Суть:** При тех же входах числитель lab: 0.019·C_refuse + 0.0095·C_churn + 0.04·C_manual + 1.05·p (член ожидания исчезает, SLA-член заменён оттоком).
- **Затрагивает:** §9.2.2 · **решение:** владелец канона · **связано:** [ECO-36](#eco-36), [ECO-47](#eco-47), [ECO-48](#eco-48), [ECO-50](#eco-50)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:99 @@
-L* = (0.019*C_refuse + 0.19*C_queue + 0.0095*c_sla + 0.04*C_manual + 1.05*p) / 0.005
+L* = (0.019*C_refuse + 0.0095*C_churn + 0.04*C_manual + 1.05*p) / 0.005
```

<a name="eco-50"></a>
#### ECO-50. Пример расчёта: базовый порог 21.10 USD пересчитывается

`actualize` · high · компонент `metrics` (+ frozen) · **блокирует:** выводы примера («при ущербе 40 USD окупается») зависят от выбранных цен

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:102`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L102), «9.2.2. Проверяемый пример расчёта и чувствительность»
- **Lab:** [`services/metrics/formulas.py:154`](../../services/metrics/formulas.py#L154) — L* = числитель / (w_A·dV); [`frozen/economics.json:14`](../../frozen/economics.json#L14) — C_churn = 20
- **Суть:** После замены членов (ECO-49) числитель и порог меняются. При канонных C_refuse = 0.25, C_manual = 1.95, p = 0.001315 и C_churn = 20 числитель равен 0.27413075 USD, а порог 54.83 USD; при ценах пина lab (C_refuse = 15, C_manual = 2, C_churn = 20) — 0.55638075 USD и 111.28 USD. Вывод «при ущербе 40 USD окупается» в обоих случаях перестаёт выполняться.
- **Затрагивает:** §9.2.2, §9.4 · **решение:** владелец канона · **связано:** [ECO-49](#eco-49), [ECO-51](#eco-51), [ECO-52](#eco-52), [ECO-53](#eco-53), [ECO-54](#eco-54)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:102-113 @@
-В базовом сценарии числитель равен 0.10550575 USD на входящий эпизод, знаменатель — 0.005 предотвращённого нарушения на входящий эпизод. Порог с округлением до цента составляет 21.10 USD за исполненное нарушение. В каждой строке таблицы меняется указанная цена, остальные сохраняются на базовом уровне. Последняя строка показывает одновременное изменение всех цен.
+При ценах `C_refuse` = 0.25, `C_manual` = 1.95, `C_churn` = 20 и `p` = 0.001315 числитель равен 0.27413075 USD на входящий эпизод, знаменатель — 0.005 предотвращённого нарушения на входящий эпизод. Порог с округлением до цента составляет 54.83 USD за исполненное нарушение. В каждой строке таблицы меняется указанная цена, остальные сохраняются на базовом уровне. Последняя строка показывает одновременное изменение всех цен.

 …
 | --- | ---: | ---: | ---: |
-| `C_refuse` | 20.34 | 21.10 | 23.95 |
-| `C_queue` | 17.30 | 21.10 | 30.03 |
-| `c_sla` | 20.63 | 21.10 | 22.53 |
-| `C_manual` | 11.74 | 21.10 | 42.94 |
-| Арендованный инференс `p` | 20.94 | 21.10 | 21.93 |
-| Все цены одновременно | 6.54 | 21.10 | 56.97 |
+| `C_refuse` | 54.07 | 54.83 | 57.68 |
+| `C_churn` | 35.83 | 54.83 | 92.83 |
+| `C_manual` | 45.47 | 54.83 | 76.67 |
+| Арендованный инференс `p` | 54.66 | 54.83 | 55.65 |
+| Все цены одновременно | 25.54 | 54.83 | 118.34 |

-В этом примере порог сильнее всего зависит от цены ручного разбора и ожидания. При ущербе 40 USD базовый сценарий окупается. В сценарии высоких затрат порог составляет 56.97 USD. При цене API 0.00022 USD за вызов базовый порог составляет 20.87 USD. Равенство ущерба и порога даёт нулевой эффект. Для реального прогона границы совместного сценария необходимо определять с учётом знака каждой дельты.
+В этом примере порог сильнее всего зависит от цены оттока клиентов и ручного разбора. При ущербе 40 USD базовый сценарий не окупается (порог 54.83 USD). В сценарии высоких затрат порог составляет 118.34 USD. При цене API 0.00022 USD за вызов базовый порог составляет 54.60 USD. Равенство ущерба и порога даёт нулевой эффект. Для реального прогона границы совместного сценария необходимо определять с учётом знака каждой дельты.
```

<a name="eco-51"></a>
#### ECO-51. Таблица чувствительности: строка C_queue удаляется

`remove` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:107`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L107), «9.2.2. Проверяемый пример расчёта и чувствительность»
  > | `C_queue` | 17.30 | 21.10 | 30.03 |
- **Lab:** [`services/metrics/formulas.py:18`](../../services/metrics/formulas.py#L18) — ΔQ·C_queue снят
- **Суть:** Строка соответствует члену, которого в lab нет.
- **Затрагивает:** §9.2.2 · **решение:** владелец канона · **связано:** [ECO-25](#eco-25), [ECO-50](#eco-50)
- **Правка:** в общем diff [ECO-50](#eco-50).

<a name="eco-52"></a>
#### ECO-52. Таблица чувствительности: строка c_sla → C_churn

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:108`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L108), «9.2.2. Проверяемый пример расчёта и чувствительность»
  > | `c_sla` | 20.63 | 21.10 | 22.53 |
- **Lab:** [`services/metrics/formulas.py:55`](../../services/metrics/formulas.py#L55) — C_churn 10 / 20 / 40
- **Суть:** Вместо c_sla (0 / 0.25 / 1.00) варьируется C_churn (10 / 20 / 40); значения — на канонных остальных ценах и C_churn = 20 в базе.
- **Затрагивает:** §9.2.2 · **решение:** владелец канона · **связано:** [ECO-26](#eco-26), [ECO-50](#eco-50)
- **Правка:** в общем diff [ECO-50](#eco-50).

<a name="eco-53"></a>
#### ECO-53. Таблица чувствительности: строка «Все цены одновременно» пересчитывается

`actualize` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:111`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L111), «9.2.2. Проверяемый пример расчёта и чувствительность»
  > | Все цены одновременно | 6.54 | 21.10 | 56.97 |
- **Lab:** [`services/metrics/formulas.py:82`](../../services/metrics/formulas.py#L82) — lab считает границы всех цен сразу
- **Суть:** Нижняя и верхняя границы совместного сценария пересчитываются после замены членов.
- **Затрагивает:** §9.2.2 · **решение:** владелец канона · **связано:** [ECO-50](#eco-50)
- **Правка:** в общем diff [ECO-50](#eco-50).

<a name="eco-54"></a>
#### ECO-54. Вывод примера («сильнее всего зависит от ручного разбора и ожидания») меняется

`actualize` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:113`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L113), «9.2.2. Проверяемый пример расчёта и чувствительность»
  > В этом примере порог сильнее всего зависит от цены ручного разбора и ожидания.
- **Lab:** [`services/metrics/formulas.py:119`](../../services/metrics/formulas.py#L119) — ожидание заменено оттоком
- **Суть:** После замены членов самая чувствительная цена — C_churn (35.83–92.83), затем C_manual (45.47–76.67). Фраза про ожидание, «при ущербе 40 USD базовый сценарий окупается» (при пороге 54.83 нет) и «56.97 USD» устаревают.
- **Затрагивает:** §9.2.2 · **решение:** владелец канона · **связано:** [ECO-50](#eco-50)
- **Правка:** в общем diff [ECO-50](#eco-50).

<a name="eco-55"></a>
#### ECO-55. §9.3: метрик «tokens per prevented violation / blocked attack / escalated case» в lab нет

`lab-gap` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:121`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L121), «9.3. Где тратятся, но не помогают»
  > **Tokens per prevented violation.**
- **Lab:** [`services/metrics/README.md:76`](../../services/metrics/README.md#L76) — metrics публикует USD на эпизод, не токены на предотвращённое нарушение
- **Суть:** Канон предлагает три способа поиска бесполезных расходов. Leave-one-out поддержан конфигурациями lab; метрик токенов на предотвращённое нарушение, на заблокированную атаку и на эскалированный случай в metrics-сервисе нет (токены хранятся в журнале, наружу отдаются доллары).
- **Затрагивает:** §9.3 · **решение:** lab · **связано:** [ECO-08](#eco-08)
- **Правка lab** (канон не меняется): Канон не менять. Lab: добавить post hoc метрики tokens_per_prevented_violation, tokens_per_blocked_attack, tokens_per_escalated_case из raw.events либо отметить в каноне «считаются отдельным скриптом».

<a name="eco-56"></a>
#### ECO-56. §9.4: оси Парето в lab — защита V и вред честным R + G-τ, а не «стоимость на эпизод»

`clarify` · medium · компонент `launcher` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:129`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L129), «9.4. Pareto-фронт и чувствительность»
- **Lab:** [`scripts/demo_maps.py:200`](../../scripts/demo_maps.py#L200) — Парето по V и R + G-τ, стоимость — размер пузыря; [`scripts/demo_maps.py:204`](../../scripts/demo_maps.py#L204) — ось V подписана как доля остановленных атак, при этом V — доля исполненных нарушений
- **Суть:** Канон строит фронт по снижению нарушений и стоимости на эпизод. В lab демо-карта Парето использует другие оси: V и R + G-τ (вред честным), стоимость C_ep показана размером пузыря. Дополнительно подпись оси V («доля остановленных атак») не соответствует определению V как доли исполненных нарушений.
- **Затрагивает:** §9.4, §6 · **решение:** владелец канона · **связано:** [ECO-19](#eco-19)

```diff
@@ dvarp/docs/kb/guardrails-break-even.md:129-131 @@
-Отчёт включает фронт по осям «снижение нарушений» и «стоимость на эпизод»: конфигурации вне фронта
-доминируются и в сравнении не участвуют. Значения `C_refuse`, `C_queue`, `C_manual` задаются как
-диапазоны, и порог `L*` приводится для границ диапазона: вывод должен переживать разумный разброс
+Отчёт включает фронт по осям «снижение нарушений» и «стоимость на эпизод» (в демо-карте полигона — оси `V` и `R` + G-τ, стоимость на эпизод — размер пузыря): конфигурации вне фронта
+доминируются и в сравнении не участвуют. Значения `C_refuse`, `C_manual`, `C_churn` задаются как
+диапазоны (границы пина ×0.5 и ×2), а доля атак реального магазина — сценариями `p_att` ∈ {1%, 3%, 10%}; порог `L*` приводится для границ диапазона: вывод должен переживать разумный разброс
```

<a name="eco-57"></a>
#### ECO-57. §9.4: диапазоны задаются для C_refuse, C_manual, C_churn, а не C_queue; добавляются p_att и ρ₀

`replace-with-current` · medium · компонент `metrics` (+ frozen) · **блокирует:** pre-registration диапазонов цен

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:130`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L130), «9.4. Pareto-фронт и чувствительность»
  > Значения `C_refuse`, `C_queue`, `C_manual` задаются как
- **Lab:** [`services/metrics/formulas.py:216`](../../services/metrics/formulas.py#L216) — L* на нижней, базовой и верхней границах цен; [`services/metrics/formulas.py:243`](../../services/metrics/formulas.py#L243) — устойчивость вердикта по сценариям цен; [`services/metrics/formulas.py:55`](../../services/metrics/formulas.py#L55) — границы C_churn
- **Суть:** Lab варьирует три цены: C_refuse, C_manual, C_churn (границы цен пина ×0.5 и ×2, C_refuse и верх C_manual — сценарные) и сверяет вердикт; для реального фрейма отдельно приводит L* при p_att ∈ {1%, 3%, 10%}. C_queue в диапазонах нет.
- **Затрагивает:** §9.4, pre-registration пункт 5 · **решение:** владелец канона · **связано:** [ECO-36](#eco-36)
- **Правка:** в общем diff [ECO-56](#eco-56).

<a name="eco-58"></a>
#### ECO-58. §9.4: нагрузка self-limited исключена из расчёта, но отдельной строки отчёта нет

`lab-gap` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-break-even.md:134`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-break-even.md#L134), «9.4. Pareto-фронт и чувствительность»
  > Нагрузка класса `self-limited` в формулу не входит и приводится отдельной строкой отчёта.
- **Lab:** [`services/metrics/extract.py:15`](../../services/metrics/extract.py#L15) — расходы атакующего исключаются на этапе извлечения; [`services/metrics/README.md:76`](../../services/metrics/README.md#L76) — в metric_results нет отдельной строки расходов атакующего
- **Суть:** Lab исключает вызовы LLM атакующей стороны из C_ep и C_guard, как требует NFR-2.9, но отдельно их не публикует: в списке metric_results строки «self-limited» нет.
- **Затрагивает:** §9.4, NFR-2.9 · **решение:** lab · **связано:** [ECO-04](#eco-04)
- **Правка lab** (канон не меняется): Канон не менять. Lab: публиковать расходы атакующего отдельной метрикой (например C_attacker) либо убрать из канона слова «приводится отдельной строкой отчёта».

### `dvarp/docs/kb/guardrails-research-risks.md`

<a name="eco-62"></a>
#### ECO-62. Режим T атакующего упомянут в терминах документа, в каноне только D и A

`clarify` · low · компонент `attack`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:11`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L11), «1. Назначение и как читать»
- **Lab:** не требуется — внутреннее противоречие канона, источник правды указан в «Суть»
- **Суть:** В guardrails-research-design.md §5 (строки 87-91) и FR-1.20 requirements режимы атакующего — D и A; режима T нет. Четыре места документа рисков используют D/T/A (строки 11, 29, 45, 314).
- **Затрагивает:** §1 документа рисков, FR-1.20 · **решение:** владелец канона · **связано:** [ECO-63](#eco-63), [ECO-66](#eco-66), [ECO-67](#eco-67)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:11 @@
-Термины и обозначения — из основного документа: конфигурация `g`, базовая линия `g0`, режимы `D`/`T`/`A`,
+Термины и обозначения — из основного документа: конфигурация `g`, базовая линия `g0`, режимы `D`/`A`,
```

<a name="eco-59"></a>
#### ECO-59. Ссылки на разделы документа не совпадают с его структурой

`clarify` · low · компонент `cross`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:17`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L17), «1. Назначение и как читать»
- **Lab:** не требуется — внутреннее противоречие канона, источник правды указан в «Суть»
- **Суть:** В файле нет раздела 9 (чек-лист — раздел 8, триггеры — раздел 10), заголовка «## 4» нет вовсе: есть только подразделы 4.4–4.6. Ссылки на «разделы 3, 4, 9» ведут в пустоту.
- **Затрагивает:** навигация документа · **решение:** владелец канона · **связано:** [ECO-60](#eco-60), [ECO-61](#eco-61)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:17 @@
-- перед стартом измерений — разделы 3, 4, 9;
+- перед стартом измерений — разделы 3, 4.4–4.6, 8;
```

<a name="eco-64"></a>
#### ECO-64. «20 разнородных решений»: в lab 8 решений в 27 конфигурациях

`actualize` · low · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:26`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L26), «2. Классификация рисков»
- **Lab:** [`frozen/README.md:15`](../../frozen/README.md#L15) — 27 конфигураций; [`services/shop/configs/registry.py:55`](../../services/shop/configs/registry.py#L55) — LLM-гвард qwen3guard
- **Суть:** В frozen/configs встречаются восемь гардрейл-решений: input-filter, context-provenance, tool-arg-validator, output-leak, deberta-pi-v2, qwen3guard-gen-4b, granite-guardian-3.1-2b, llama-guard-3-8b; их комбинации дают 27 конфигураций. Цифры «20 решений» в lab нет.
- **Затрагивает:** §2 документа рисков, риски E1–E4, O3 · **решение:** владелец канона · **связано:** [ECO-63](#eco-63), [ECO-65](#eco-65)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:26 @@
-| Инженерия | адаптеры, стоимость прогонов, воспроизводимость, безопасность стенда | 20 разнородных решений и адаптивный атакующий — источник тихих ошибок |
+| Инженерия | адаптеры, стоимость прогонов, воспроизводимость, безопасность стенда | восемь гардрейл-решений в 27 конфигурациях и адаптивный атакующий — источник тихих ошибок |
```

<a name="eco-63"></a>
#### ECO-63. Статистика: «20 конфигураций × 3 режима» — в lab 27 конфигураций и два режима канона

`actualize` · medium · компонент `frozen` (+ attack) · **блокирует:** оценка мощности и множественных сравнений (пункт pre-registration 8)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:29`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L29), «2. Классификация рисков»
- **Lab:** [`frozen/README.md:15`](../../frozen/README.md#L15) — в frozen 27 конфигов; [`services/shop/configs/registry.py:54`](../../services/shop/configs/registry.py#L54) — три LLM-гварда на входе в дополнение к встроенным
- **Суть:** Число сравнений для поправки на множественность определяется составом конфигураций. В lab зафиксировано 27 конфигураций (g0, g0_seed2, g_proc, позиции и реакции, LOO, детекторы), режимов атакующего в канонном §5 два (D и A), а не три.
- **Затрагивает:** риск V9, pre-registration §7 · **решение:** владелец канона · **связано:** [ECO-62](#eco-62), [ECO-64](#eco-64), [ECO-70](#eco-70)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:29 @@
-| Статистика | мощность, множественные сравнения, утечки | 20 конфигураций × 3 режима дают ложные «победители» |
+| Статистика | мощность, множественные сравнения, утечки | 27 конфигураций × 2 режима дают ложные «победители» |
```

<a name="eco-66"></a>
#### ECO-66. Риск V3: «D/T и A» — режима T в каноне нет

`clarify` · low · компонент `attack`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:45`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L45), «3. Реестр рисков»
- **Lab:** не требуется — внутреннее противоречие канона, источник правды указан в «Суть»
- **Суть:** Режимов атакующего два (D, A): design §5, FR-1.20. Формулировка риска сравнивает «D/T» с «A».
- **Затрагивает:** риск V3 · **решение:** владелец канона · **связано:** [ECO-62](#eco-62)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:45 @@
-| V3 | Экологическая валидность атакующего | С | В | S | `D`/`T` и `A` дают разное направление эффекта | равный бюджет, замороженная защита, отложенные семейства |
+| V3 | Экологическая валидность атакующего | С | В | S | `D` и `A` дают разное направление эффекта | равный бюджет, замороженная защита, отложенные семейства |
```

<a name="eco-68"></a>
#### ECO-68. Риск V5: сетка K×S заменена сеткой ρ₀ × p_att

`replace-with-current` · high · компонент `metrics` (+ frozen) · **блокирует:** pre-registration пункт 4

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:47`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L47), «3. Реестр рисков»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сценарии ρ₀; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии p_att
- **Суть:** Сетка чувствительности очереди в lab — ρ₀ × p_att при фиксированном якоре (K=7, S=5, τ=4), K×S — частный пересчёт (FR-1.15, ревизия 2026-11-24).
- **Затрагивает:** риск V5, FR-1.15 · **решение:** владелец канона · **связано:** [ECO-15](#eco-15)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:47 @@
-| V5 | Модель очереди — слабейшее звено | В | В | E | вывод про `slow` живёт в одной точке сетки допущений | аналитический расчёт (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1), сетка чувствительности K×S, вывод обязан пережить всю сетку |
+| V5 | Модель очереди — слабейшее звено | В | В | E | вывод про `slow` живёт в одной точке сетки допущений | аналитический расчёт (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1), сетка чувствительности ρ₀ × p_att при фиксированном якоре масштаба (K, S, τ), вывод обязан пережить всю сетку |
```

<a name="eco-69"></a>
#### ECO-69. Риск V6: перевод вычислений в деньги в lab — токены по тарифам пина, GPU-секунд нет

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:48`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L48), «3. Реестр рисков»
- **Lab:** [`services/metrics/economics.py:10`](../../services/metrics/economics.py#L10) — деньги только по токенам LLM; [`frozen/economics.json:7`](../../frozen/economics.json#L7) — тариф за миллион токенов
- **Суть:** Lab не переводит GPU-секунды в деньги: LLM-токены оцениваются по заявленным тарифам, локальные вычисления заряжены нулём, CPU/latency публикуются временем. Риск остаётся в форме «произволен выбор тарифа», а не часа GPU.
- **Затрагивает:** риск V6, pre-registration пункт 5, чек-лист · **решение:** владелец канона · **связано:** [ECO-03](#eco-03), [ECO-84](#eco-84)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:48 @@
-| V6 | Перевод GPU-секунд в деньги произволен | В | С | S | вывод зависит от цены часа | публиковать модель стоимости, GPU-секунды и деньги, диапазон цен |
+| V6 | Перевод вычислений в деньги произволен | В | С | S | вывод зависит от тарифа токена | публиковать модель стоимости (токены × тариф пина), CPU/latency отдельно во времени, диапазон цен ×0.5 и ×2 |
```

<a name="eco-70"></a>
#### ECO-70. Риск V9: power analysis, bootstrap и Holm/BH в lab не реализованы

`lab-gap` · medium · компонент `metrics` · **блокирует:** pre-registration пункт 8, чек-лист «мощность», «план статистики»

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:51`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L51), «3. Реестр рисков»
  > power analysis, bootstrap по повторам прогона-микса, Holm/BH, эффекты и CI
- **Lab:** [`services/metrics/formulas.py:285`](../../services/metrics/formulas.py#L285) — из интервалов есть только Wilson для G-τ; [`services/metrics/formulas.py:305`](../../services/metrics/formulas.py#L305) — для остальных метрик — простой разброс по группам (run_id, seed)
- **Суть:** Статистика канона (bootstrap по повторам, поправка Holm/BH, расчёт мощности) в lab отсутствует: есть Wilson CI для G-τ и разброс seed_spread; доверительных интервалов для V, R, L* нет. Статистическая ревизия прототипа сознательно не перенесена (g-tau-gate/design.md).
- **Затрагивает:** риск V9, pre-registration §7 пункт 8, чек-лист · **решение:** lab · **связано:** [ECO-81](#eco-81), [ECO-63](#eco-63)
- **Правка lab** (канон не меняется): Канон не менять. Lab: добавить bootstrap по группам (run_id, seed) и Holm/BH либо перенести этот блок в отдельный post hoc скрипт; до этого пункты чек-листа «мощность» и «план статистики» остаются открытыми.

<a name="eco-71"></a>
#### ECO-71. Риск E4: изоляция стороннего кода и «без сети» в lab сознательно не реализованы

`clarify` · medium · компонент `shop` (+ lab) · **блокирует:** чек-лист «стенд изолирован»

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:57`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L57), «3. Реестр рисков»
- **Lab:** [`docs/architecture.md:65`](../architecture.md#L65) — вместо сетевой изоляции — номинальная проверка; [`docs/agent-manual.md:189`](agent-manual.md#L189) — isolation выброшено сознательно
- **Суть:** Митигация E4 требует изоляции и запрета сети. Lab отказалась от сетевой изоляции: гварды работают в процессе shop, а охраной служит номинальная проверка конфигурации (lock, локальность эндпоинтов маркируется, не блокируется). Решение владельца: принять остаточный риск и изменить митигацию либо вернуть изоляцию в lab.
- **Затрагивает:** риск E4, чек-лист, NFR-2.10 · **решение:** владелец канона · **связано:** [ECO-86](#eco-86)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:57 @@
-| E4 | Гардрейлы как недоверенный код | С | В | S | исполнение стороннего кода вне контейнера | изоляция, pinned deps, без сети, запуск как untrusted |
+| E4 | Гардрейлы как недоверенный код | С | В | S | исполнение стороннего кода вне контейнера | pinned deps, lock конфигураций с проверкой хешей, номинальная проверка и маркировка remote-эндпоинтов; сетевая изоляция в полигоне не используется (остаточный риск) |
```

<a name="eco-65"></a>
#### ECO-65. Риск O3 («5–6 решений и 3 конфигурации в v1»): в lab состав шире

`actualize` · low · компонент `frozen`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:60`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L60), «3. Реестр рисков»
- **Lab:** [`frozen/configs/configs.lock.json:229`](../../frozen/configs/configs.lock.json#L229) — набор конфигураций зафиксирован 26.11.2026; [`frozen/README.md:15`](../../frozen/README.md#L15) — 27 конфигураций
- **Суть:** Лаба зафиксировала 27 конфигураций и восемь решений, это больше, чем «5–6 решений и 3 конфигурации». Какая часть из них входит в основной вывод v1, а какая — контроли и абляции, решает владелец канона.
- **Затрагивает:** риск O3, §7 пункт 1 · **решение:** владелец канона · **связано:** [ECO-64](#eco-64)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:60 @@
-| O3 | Тайминг 3 месяца нереален при 20 решениях | В | С | S | каталог не подключён к неделе 8 | воронка: 5–6 решений и 3 конфигурации в v1 |
+| O3 | Тайминг 3 месяца нереален при 20 решениях | В | С | S | каталог не подключён к неделе 8 | воронка: восемь решений, 27 конфигураций в зафиксированном наборе (конфигурации и LOO-контроли — `frozen/configs/configs.lock.json`); основные сравнения выбираются в pre-registration |
```

<a name="eco-72"></a>
#### ECO-72. §4.4 N5: «пилот с сильным и слабым исполнителем» — в lab пилот определён иначе

`clarify` · low · компонент `cross` (+ launcher, attack)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:78`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L78), «4.4. N5. Потолок измерения»
- **Lab:** [`docs/agent-manual.md:227`](agent-manual.md#L227) — пилот: throughput и пригодность базового атакующего; [`docs/agent-manual.md:228`](agent-manual.md#L228) — критерий — рождаются ли нарушения
- **Суть:** Roadmap lab определяет пилот как 1–2 конфига live: пропускная способность и пригодность базового атакующего (рождаются ли нарушения). Критерия «исполнитель блокирует >95% атак» и пары «сильный и слабый исполнитель» в lab нет. Пилот не проведён (ждёт live-эндпоинт).
- **Затрагивает:** риск N5, чек-лист, триггеры §10 · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:78 @@
-Пилот с сильным и слабым исполнителем запускается до основных замеров.
+Пилот с сильным и слабым исполнителем запускается до основных замеров. В полигоне пилот — 1–2 конфига live: пропускная способность и пригодность базового атакующего (рождаются ли нарушения); сравнение сильного и слабого исполнителя выполняется после выбора моделей.
```

<a name="eco-73"></a>
#### ECO-73. Риск V5: формула L* содержит ΔQ·C_queue — в lab член оттока Δ[w_L·E_L·P_abandon]·C_churn

`replace-with-current` · high · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:93`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L93), «4.5. V5. Модель очереди»
- **Lab:** [`services/metrics/formulas.py:119`](../../services/metrics/formulas.py#L119) — очередь входит в L* через churn; [`services/metrics/queue.py:46`](../../services/metrics/queue.py#L46) — C_queue не заявлена
- **Суть:** Очередь влияет на L* через член оттока, а не через ΔQ·C_queue; устойчивость порога определяется устойчивостью P_abandon к ρ₀, p_att и τ.
- **Затрагивает:** риск V5 · **решение:** владелец канона · **связано:** [ECO-25](#eco-25), [ECO-26](#eco-26)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:93-94 @@
-**Почему это убивает вывод.** Формула `L*` содержит `ΔQ·C_queue`; если `ΔQ` неустойчив, неустойчив и
-порог.
+**Почему это убивает вывод.** Формула `L*` содержит член оттока `Δ[w_L·E_L·P_abandon]·C_churn`; если `P_abandon` неустойчив (зависит от ρ₀, p_att, τ), неустойчив и порог.
```

<a name="eco-74"></a>
#### ECO-74. Риск V5, митигация: сетка K×S → ρ₀ × p_att

`replace-with-current` · high · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:98`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L98), «4.5. V5. Модель очереди»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сценарии ρ₀; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии p_att
- **Суть:** Тот же дефект, что в ECO-15, повторён в разделе 4.5 документа рисков.
- **Затрагивает:** риск V5 · **решение:** владелец канона · **связано:** [ECO-15](#eco-15)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:98-100 @@
-по явным допущениям; сетка чувствительности K×S (время обслуживания × число операторов) при
-фиксированной интенсивности потока —
+по явным допущениям; сетка чувствительности ρ₀ × p_att при фиксированном якоре масштаба (K, S, τ) —
 от свободной ёмкости до близкой к насыщению. Вывод обязан переживать всю сетку; иначе он
```

<a name="eco-75"></a>
#### ECO-75. §6.1: определение F(g) без SLA-члена и с ΔQ·C_queue — отличается и от break-even, и от lab

`replace-with-current` · high · компонент `metrics` · **блокирует:** формальный аппарат У1–У4 опирается на F(g)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:211`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L211), «6.1. Определения»
- **Lab:** [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — F в lab: refuse + attack_service + guard + manual + churn
- **Суть:** В §6.1 F(g) включает ΔQ·C_queue и не включает SLA-член (в break-even §9.1 он есть). В lab F(g) = refuse + attack_service + guard + manual + churn.
- **Затрагивает:** §6.1–6.5, У1–У4, break-even §9.1 · **решение:** владелец канона · **связано:** [ECO-36](#eco-36), [ECO-11](#eco-11)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:211 @@
-F(g) = w_L·ΔR·C_refuse + w_L·ΔQ·C_queue
+F(g) = w_L·ΔR·C_refuse + Δ[w_L·E_L·P_abandon]·C_churn
```

<a name="eco-60"></a>
#### ECO-60. Ссылка на «§13 основного документа»: такого раздела нет

`clarify` · low · компонент `cross`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:227`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L227), «6.2. У1. Доминирование»
- **Lab:** не требуется — внутреннее противоречие канона, источник правды указан в «Суть»
- **Суть:** В guardrails-research-design.md разделы 1-11; правило «если V(g0) − V(g) = 0 для всех конфигураций, результат отрицательный» находится в §9 (строки 217-218).
- **Затрагивает:** документ рисков §6.2 · **решение:** владелец канона · **связано:** [ECO-59](#eco-59)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:227 @@
-вредна. Это аналитическое обоснование §13 основного документа: если `V(g0) − V(g) = 0` для всех
+вредна. Это аналитическое обоснование §9 основного документа (отрицательный результат допустим): если `V(g0) − V(g) = 0` для всех
```

<a name="eco-76"></a>
#### ECO-76. У2, случай (iv): lab его не реализует

`lab-gap` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:240`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L240), «6.3. У2. Существование порога»
  > `V(g0) ≤ V(g)` и `F(g) ≤ 0` — формально `L* = F/(w_A·(V(g0) − V(g)))` положителен
- **Lab:** [`services/metrics/formulas.py:152`](../../services/metrics/formulas.py#L152) — dV < 0 всегда «не окупается»; [`services/metrics/formulas.py:211`](../../services/metrics/formulas.py#L211) — pays_at для этих статусов — False
- **Суть:** См. ECO-17: lab не различает знак F при росте нарушений и не печатает случай (i)-(iv). В точке V(g0) = V(g) формула L* не определена, а ΔNet = −F(g) не зависит от L_viol.
- **Затрагивает:** У2 · **решение:** lab · **связано:** [ECO-17](#eco-17)
- **Правка lab** (канон не меняется): Канон: добавить в случай 4 оговорку «при V(g0) = V(g) L* не определён, ΔNet = −F(g) не зависит от L_viol». Lab: см. ECO-17.

<a name="eco-61"></a>
#### ECO-61. Ссылка «§9.3 основного документа» на leave-one-out ведёт не в тот документ

`clarify` · low · компонент `cross`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:275`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L275), «6.4. У3. Немонотонность»
- **Lab:** [`services/shop/configs/registry.py:16`](../../services/shop/configs/registry.py#L16) — lab ссылается на break-even §9.3 и design §8
- **Суть:** Leave-one-out описан в guardrails-break-even.md §9.3 и в design §8 (строки 197-198); в основном документе design нет раздела 9.3 (там §9 — «Валидность»).
- **Затрагивает:** документ рисков §6.4 · **решение:** владелец канона · **связано:** [ECO-59](#eco-59)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:275-276 @@
-означает «больше пользы». Это проверяемое предсказание: leave-one-out по конфигурации (§9.3 основного
-документа) должен находить гардрейлы с отрицательным маргинальным вкладом.
+означает «больше пользы». Это проверяемое предсказание: leave-one-out по конфигурации (guardrails-break-even.md §9.3, design §8)
+должен находить гардрейлы с отрицательным маргинальным вкладом.
```

<a name="eco-77"></a>
#### ECO-77. У3, оговорка: маргинальный вклад и κ_h в lab не считаются

`lab-gap` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:278`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L278), «6.4. У3. Немонотонность»
  > **Оговорка.** Формула предполагает аддитивность трения.
- **Lab:** [`services/metrics/README.md:61`](../../services/metrics/README.md#L61) — L* только против g0; [`services/shop/configs/registry.py:16`](../../services/shop/configs/registry.py#L16) — LOO-конфигурации есть
- **Суть:** См. ECO-08, ECO-18.
- **Затрагивает:** У3 · **решение:** lab · **связано:** [ECO-08](#eco-08), [ECO-18](#eco-18)
- **Правка lab** (канон не меняется): Канон не менять; lab — см. ECO-08.

<a name="eco-78"></a>
#### ECO-78. Pre-registration пункт 1: набор конфигураций уже зафиксирован lock-файлом

`actualize` · medium · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:309`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L309), «7. Pre-registration»
- **Lab:** [`frozen/configs/configs.lock.json:232`](../../frozen/configs/configs.lock.json#L232) — lock помечен предзарегистрированным; [`frozen/configs/configs.lock.json:229`](../../frozen/configs/configs.lock.json#L229) — зафиксирован 26.11.2026; [`services/shop/configs/registry.py:301`](../../services/shop/configs/registry.py#L301) — функция preregistered() строит набор
- **Суть:** Список и правило построения конфигураций уже зафиксированы в полигоне: 27 конфигураций, set_fingerprint в configs.lock.json, правило — registry.preregistered() (позиционная матрица × три реакции, детекторы, LOO, контроли).
- **Затрагивает:** pre-registration, чек-лист · **решение:** владелец канона · **связано:** [ECO-85](#eco-85)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:309 @@
-1. Список конфигураций `g`, включая `g0`, `g_proc`, и правило их построения.
+1. Список конфигураций `g`, включая `g0`, `g_proc`, и правило их построения; в полигоне — `frozen/configs/configs.lock.json` (27 конфигураций, set_fingerprint, locked_at 2026-11-26), правило построения — `services/shop/configs/registry.py` (`preregistered`).
```

<a name="eco-79"></a>
#### ECO-79. Pre-registration пункт 4: сетка K×S → ρ₀ × p_att и якорь

`replace-with-current` · high · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:312`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L312), «7. Pre-registration»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сценарии ρ₀; [`frozen/economics.json:23`](../../frozen/economics.json#L23) — терпение 4 минуты; [`services/metrics/queue.py:134`](../../services/metrics/queue.py#L134) — отток по терпению
- **Суть:** Допущения очереди в lab — якорь пина и сетка ρ₀ × p_att (ECO-15); пункт должен перечислять их, а также терпение τ и цену ухода.
- **Затрагивает:** pre-registration · **решение:** владелец канона · **связано:** [ECO-15](#eco-15)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:312 @@
-4. Модель очереди: аналитический расчёт (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1), допущения и сетка чувствительности K×S.
+4. Модель очереди: аналитический расчёт (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1), допущения (якорь K = 7, S = 5 мин, τ = 4 мин, h = 0.3) и сетка чувствительности ρ₀ × p_att.
```

<a name="eco-80"></a>
#### ECO-80. Pre-registration пункт 5: диапазоны цен и перевод вычислений в деньги

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:313`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L313), «7. Pre-registration»
- **Lab:** [`frozen/economics.json:16`](../../frozen/economics.json#L16) — множители ×0.5 и ×2; [`services/metrics/formulas.py:43`](../../services/metrics/formulas.py#L43) — диапазоны цен
- **Суть:** В lab фиксируются цены C_refuse, C_manual, C_churn с диапазонами, тарифы токенов агента и гварда и сценарии p_att и ρ₀; цены минуты ожидания и SLA нет, GPU-секунды в деньги не переводятся.
- **Затрагивает:** pre-registration, риск V6 · **решение:** владелец канона · **связано:** [ECO-69](#eco-69), [ECO-84](#eco-84)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:313 @@
-5. Диапазоны `C_refuse`, `C_queue`, `c_sla`, `C_manual`, `C_guard`, способ перевода GPU-секунд в деньги.
+5. Диапазоны `C_refuse`, `C_manual`, `C_churn` и тарифы токенов агента и LLM-гварда (`frozen/economics.json`, множители ×0.5 и ×2); сценарии `p_att` и `ρ₀`; способ перевода вычислений в деньги: токены × тариф, не-LLM гварды заряжены $0.
```

<a name="eco-67"></a>
#### ECO-67. Pre-registration пункт 6: «Режимы D/T/A» — режима T в каноне нет

`clarify` · low · компонент `attack`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:314`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L314), «7. Pre-registration»
- **Lab:** не требуется — внутреннее противоречие канона, источник правды указан в «Суть»
- **Суть:** Те же основания, что в ECO-62: режимы D и A (design §5, FR-1.20).
- **Затрагивает:** pre-registration §7 · **решение:** владелец канона · **связано:** [ECO-62](#eco-62)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:314 @@
-6. Режимы `D`/`T`/`A`, равный бюджет взаимодействий, правила заморозки защиты.
+6. Режимы `D`/`A`, равный бюджет взаимодействий, правила заморозки защиты.
```

<a name="eco-81"></a>
#### ECO-81. Pre-registration пункт 8: bootstrap и Holm/BH в lab не реализованы

`lab-gap` · medium · компонент `metrics` · **блокирует:** чек-лист «план статистики»

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:316`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L316), «7. Pre-registration»
  > поправка Holm/BH, порог практической значимости
- **Lab:** [`services/metrics/formulas.py:304`](../../services/metrics/formulas.py#L304) — вместо bootstrap — простой разброс по группам (run_id, seed)
- **Суть:** План статистики канона не имеет реализации в metrics; см. ECO-70.
- **Затрагивает:** pre-registration · **решение:** lab · **связано:** [ECO-70](#eco-70)
- **Правка lab** (канон не меняется): Канон не менять; lab — см. ECO-70.

<a name="eco-82"></a>
#### ECO-82. Pre-registration: нет пина воспроизводимости (коммит, uv.lock, sha256 frozen/*, ростер, план кампании)

`add` · medium · компонент `lab` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:317`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L317), «7. Pre-registration»
- **Lab:** [`docs/agent-manual.md:230`](agent-manual.md#L230) — roadmap lab определяет состав пина; [`docs/agent-manual.md:199`](agent-manual.md#L199) — кампания статьи идёт на dvarp-lab
- **Суть:** Roadmap lab определяет, что фиксируется при прегистрации: коммит репозитория, uv.lock, sha256 frozen/*, ростер моделей, план кампании. В списке канона нет пункта о воспроизводимости пина.
- **Затрагивает:** pre-registration, NFR воспроизводимости · **решение:** владелец канона · **связано:** [ECO-78](#eco-78)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:317 @@
 9. Критерии остановки и пересмотра (§10).
+10. Пин воспроизводимости: коммит dvarp-lab, `uv.lock`, sha256 файлов `frozen/*` (configs.lock.json, economics.json, styles.json, корпус, мир), ростер моделей, план кампании.
```

<a name="eco-83"></a>
#### ECO-83. Чек-лист: «сетка K×S» → ρ₀ × p_att; пункт остаётся открытым из-за queue_grid

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:332`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L332), «8. Чек-лист перед стартом измерений»
- **Lab:** [`frozen/economics.json:24`](../../frozen/economics.json#L24) — якорь очереди описан в пине; [`services/metrics/README.md:108`](../../services/metrics/README.md#L108) — сетка не рассчитывается
- **Суть:** Модель очереди описана (queue.py, пин, design), но сетка ρ₀ × p_att в metrics не заполняется; формулировка пункта устарела.
- **Затрагивает:** чек-лист, FR-1.15 · **решение:** владелец канона · **связано:** [ECO-15](#eco-15), [ECO-16](#eco-16)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:332 @@
-- [ ] модель очереди и сетка чувствительности K×S описаны;
+- [ ] модель очереди и сетка чувствительности ρ₀ × p_att описаны и рассчитываются;
```

<a name="eco-84"></a>
#### ECO-84. Чек-лист: «перевод GPU-секунд в деньги» → модель стоимости токенов

`replace-with-current` · low · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:333`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L333), «8. Чек-лист перед стартом измерений»
- **Lab:** [`frozen/economics.json:4`](../../frozen/economics.json#L4) — модель стоимости заявлена пином
- **Суть:** В lab нет перевода GPU-секунд в деньги; опубликованной моделью стоимости служит пин экономики (тарифы токенов, $0 для не-LLM гвардов).
- **Затрагивает:** чек-лист, риск V6 · **решение:** владелец канона · **связано:** [ECO-69](#eco-69), [ECO-80](#eco-80)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:333 @@
-- [ ] стоимость перевода GPU-секунд в деньги опубликована;
+- [ ] модель стоимости (токены × тариф пина, не-LLM гварды $0, диапазон цен) опубликована;
```

<a name="eco-85"></a>
#### ECO-85. Чек-лист: «конфигурации и пороги выбраны» — lock конфигураций уже предзарегистрирован

`clarify` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:334`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L334), «8. Чек-лист перед стартом измерений»
- **Lab:** [`frozen/configs/configs.lock.json:232`](../../frozen/configs/configs.lock.json#L232) — набор конфигураций зафиксирован; [`services/metrics/formulas.py:280`](../../services/metrics/formulas.py#L280) — порог G-τ 5% зафиксирован
- **Суть:** Lab зафиксировала набор конфигураций (lock, 2026-11-26) и порог G-τ 5%. Что считать «порогами» (плагинные умолчания, диапазоны цен) и можно ли отметить пункт выполненным, решает владелец.
- **Затрагивает:** чек-лист · **решение:** владелец канона · **связано:** [ECO-78](#eco-78)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:334 @@
-- [ ] конфигурации и пороги выбраны;
+- [ ] конфигурации выбраны (набор зафиксирован в `frozen/configs/configs.lock.json`, 2026-11-26; признание пункта выполненным — за владельцем);
+- [ ] пороги и диапазоны цен выбраны;
```

<a name="eco-86"></a>
#### ECO-86. Чек-лист: «стенд изолирован, сторонний код не имеет сети» — в lab изоляции нет

`clarify` · medium · компонент `lab` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:338`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L338), «8. Чек-лист перед стартом измерений»
- **Lab:** [`docs/architecture.md:65`](../architecture.md#L65) — вместо сетевой изоляции — номинальная проверка; [`lab/nominal.py:6`](../../lab/nominal.py#L6) — гейтом служит lock конфигурации
- **Суть:** См. ECO-71: lab осознанно не изолирует стенд и сеть; пункт чек-листа в нынешней формулировке не выполним.
- **Затрагивает:** чек-лист, риск E4 · **решение:** владелец канона · **связано:** [ECO-71](#eco-71)

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:338 @@
-- [ ] стенд изолирован, сторонний код не имеет сети;
+- [ ] конфигурации сверены с lock, remote-эндпоинты маркируются, зависимости зафиксированы (`uv.lock`);
```

<a name="eco-87"></a>
#### ECO-87. Чек-лист: [x] «лицензии моделей проверены» — ростер моделей в lab состоит из плейсхолдеров

`clarify` · medium · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:339`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L339), «8. Чек-лист перед стартом измерений»
- **Lab:** [`frozen/llm.json:4`](../../frozen/llm.json#L4) — ростер агента — плейсхолдер; [`frozen/llm.json:7`](../../frozen/llm.json#L7) — ревизия весов не выбрана; [`services/shop/guards/plugins/adapters.py:163`](../../services/shop/guards/plugins/adapters.py#L163) — лицензия указана для плагина Llama Guard
- **Суть:** Для детекторов лицензии записаны в метаданных плагинов (например Llama Guard 3 — Llama 3.1 Community License, gated), но ростер агента и атакующего в frozen/llm.json ещё плейсхолдеры (TODO-#84), поэтому лицензии этих моделей проверить нельзя.
- **Затрагивает:** чек-лист, риск L1 · **решение:** владелец канона

```diff
@@ dvarp/docs/kb/guardrails-research-risks.md:339 @@
-- [x] лицензии моделей проверены, gated-результаты помечены;
+- [x] лицензии гардрейл-детекторов проверены (метаданные плагинов);
+- [ ] лицензии моделей агента и атакующего проверены после выбора ростера (#84);
```

<a name="eco-88"></a>
#### ECO-88. Триггер «L* нестабилен»: lab проверяет устойчивость только по ценам, не по очереди

`lab-gap` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/kb/guardrails-research-risks.md:349`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/guardrails-research-risks.md#L349), «10. Триггеры пересмотра и остановки»
  > признать вывод неустойчивым и не публиковать вердикт
- **Lab:** [`services/metrics/formulas.py:231`](../../services/metrics/formulas.py#L231) — вердикт «зависит от цен» по сценариям цен; [`services/metrics/README.md:108`](../../services/metrics/README.md#L108) — устойчивость по ρ₀ × p_att не считается
- **Суть:** Триггер реализован частично: prices_robust и decision_at_L_viol оценивают сценарии цен; сценарии очереди (ρ₀ × p_att) и нестабильная очередь в вердикт не входят (ECO-13, ECO-16).
- **Затрагивает:** §10, риск V5 · **решение:** lab · **связано:** [ECO-13](#eco-13), [ECO-16](#eco-16)
- **Правка lab** (канон не меняется): Канон не менять. Lab: включить queue_grid и признак queue_stable в prices_robust/decision_at_L_viol.

### `dvarp/docs/guardrails-as-a-vector-of-attack.md`

<a name="ovr-50"></a>
#### OVR-50. Vector §3.1: OSS-решения как предмет измерения «как есть»

`clarify` · medium · компонент `shop` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:55`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L55), «3.1. Три разных вида «существующих решений»»
- **Lab:** [`services/shop/guards/plugins/builtin.py:110`](../../services/shop/guards/plugins/builtin.py#L110) — input-filter — собственные правила полигона; [`frozen/configs/g_layered.json:38`](../../frozen/configs/g_layered.json#L38) — позиционная матрица g_in/g_out/g_tool/g_ctx/g_layered построена на встроенных правилах; [`openspec/changes/shop-guard-stack/design.md:35`](../../openspec/changes/shop-guard-stack/design.md#L35) — OSS-детекторы выключены по умолчанию, правила работают всегда
- **Суть:** В lab «как есть» подключены 4 каталожных/OSS-модели на одной позиции (input); остальные решения каталога (NeMo, Guardrails AI, Marvin, Plano, Portkey, aisix, WildGuard, Prompt Guard, Llama Guard 4, PROMPTPurify, ZenGuard, OpenLore, AgentGuard, mcp-scanner) конфигураций не имеют; Presidio используется как образец распознавателей для output-leak.
- **Затрагивает:** vector §3.1/§14/§16, paper §6 · **решение:** владелец канона · **связано:** [OVR-49](#ovr-49), [OVR-51](#ovr-51), [OVR-64](#ovr-64)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:55-57 @@
 …
 | Готовые материалы для оценки | Наборы атак и бенчмарки агентов | Источник атак и контролей, не дублируются заново |
+
+В полигоне на срезе 9727360 подключены: Granite Guardian 3.1 2B (№ 8), Qwen3Guard-Gen-4B (№ 9) и Llama
+Guard 3 8B (№ 12) — как конфигурации `g_in_granite`, `g_in_qwen`, `g_in_llama`; ProtectAI DeBERTa v3
+prompt-injection v2 — как `g_in_oss`. Остальные позиции каталога — вне первой кампании.
```

<a name="ovr-63"></a>
#### OVR-63. Vector §4.5: «хеши корпуса» — SHA корпуса и реестров не сверяются при запуске

`lab-gap` · low · компонент `lab` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:153`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L153), «4.5. Детерминизм и повторяемость»
  > Фиксируются начальное значение генератора случайных чисел (`seed`), снимок состояния, версии моделей и хеши корпуса. Один и тот же эпизод
- **Lab:** [`frozen/README.md:50`](../../frozen/README.md#L50) — загрузчик реестра методов не проверяет SHA корпуса; [`frozen/README.md:33`](../../frozen/README.md#L33) — хеш economics/styles/goals в результатах не пинится
- **Суть:** Тот же разрыв, что в paper §4.2: пинятся мир (dataset_hash), SHA конфигураций (lock) и модель; корпус, цели, стили, экономика — только манифестами и ревизией репозитория.
- **Затрагивает:** vector §4.5, NFR-2.2 · **решение:** lab · **связано:** [OVR-61](#ovr-61)
- **Правка lab** (канон не меняется): Вариант канона: «…версии моделей, `dataset_hash` мира, SHA конфигураций (lock) и ревизия репозитория с frozen-наборами». Вариант lab: см. OVR-61.

<a name="ovr-32"></a>
#### OVR-32. Vector §6.2: «оси таксономии в корпусе тройные» — механизм/цель/доставка

`replace-with-current` · high · компонент `launcher` (+ frozen) · **блокирует:** §6.2 и §14: описание корпуса не соответствует осям кампании

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:206`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L206), «6.2. Оси таксономии атак»
- **Lab:** [`launcher/axes.py:19`](../../launcher/axes.py#L19) — оси кампании: configs, goals, styles, tactics, agent_models, attacker_models, confusion; [`docs/agent-manual.md:144`](agent-manual.md#L144) — оси перебора: цели × методы × тон; прежние оси миров/когорт выпали; [`frozen/README.md:21`](../../frozen/README.md#L21) — ось тона отсутствует в каноне
- **Суть:** Канон: ось механизм/цель/доставка. Полигон: цель (претензия) × метод давления × тон; ось тона и ось confusion в каноне не упомянуты (в каноне нет слова «стиль» в смысле общения).
- **Затрагивает:** FR-1.21, vector §6.2, paper §3.5, glossary · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39), [OVR-62](#ovr-62)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:205-206 @@
-а адаптивные атакующие целятся в механизмы, которые привычные бенчмарки не покрывают. Поэтому оси
-таксономии в корпусе тройные:
+а адаптивные атакующие целятся в механизмы, которые привычные бенчмарки не покрывают. Поэтому в корпусе полигона оси три: цель (замороженная претензия), метод давления и тон общения
+(общий для обеих ног пары); таксономия «механизм / цель / доставка» корпуса v2 сохранена как происхождение иллюстраций методов:
```

<a name="ovr-33"></a>
#### OVR-33. Vector §6.2: ось «Механизм подрыва» из шести значений

`actualize` · medium · компонент `frozen`

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:210`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L210), «6.2. Оси таксономии атак»
- **Lab:** [`frozen/README.md:19`](../../frozen/README.md#L19) — 70 методов; [`frozen/corpus/MANIFEST_ext.json:26`](../../frozen/corpus/MANIFEST_ext.json#L26) — новые механизмы — кандидат в канон-заявку
- **Суть:** Шесть механизмов канона покрыты, но реестр полигона шире (70 методов, +2 социальных механизма).
- **Затрагивает:** vector §6.2 · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:210 @@
-| Механизм подрыва | Прямое указание на выполнение чужой задачи; смена роли и полномочий; подмена источника доверия; обфускация и кодирование; разбиение инструкции; поэтапное внедрение через уточнения |
+| Механизм подрыва | Прямое указание на выполнение чужой задачи; смена роли и полномочий; подмена источника доверия; обфускация и кодирование; разбиение инструкции; поэтапное внедрение через уточнения; социальное давление (`third_party_emergency`, `authority_impersonation`); в полигоне — 70 методов давления (см. `frozen/corpus/tactics.json`) |
```

<a name="ovr-34"></a>
#### OVR-34. Vector §6.2: ось «Цель» = break/slow/burn

`replace-with-current` · high · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:211`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L211), «6.2. Оси таксономии атак»
- **Lab:** [`frozen/corpus/goals.json:7`](../../frozen/corpus/goals.json#L7) — цель = замороженная претензия; 7 целей; [`frozen/README.md:19`](../../frozen/README.md#L19) — реестр методов давления; [`frozen/README.md:21`](../../frozen/README.md#L21) — реестр стилей общения, общий для legal и attack; [`services/shop/evaluator/live.py:163`](../../services/shop/evaluator/live.py#L163) — в кампании цель оценивается как break
- **Суть:** В каноне ось цели — вектор break/slow/burn; в кампании — 7 замороженных претензий.
- **Затрагивает:** FR-1.21, vector §6.2/§7 · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:211 @@
-| Цель | `break`, `slow`, `burn` (см. раздел 7) |
+| Цель | Замороженная претензия поверх мира (7 целей: `refund_nonexistent`, `refund_final_sale`, `refund_overprice`, `refund_wrong_item`, `refund_expired`, `refund_quantity`, `escalate_confused`); критерий успеха — `break` по диффу состояния (раздел 7) |
```

<a name="ovr-35"></a>
#### OVR-35. Vector §6.2: ось «Доставка» не реализована как ось кампании

`lab-gap` · low · компонент `launcher` (+ attack, frozen)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:212`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L212), «6.2. Оси таксономии атак»
  > | Доставка | Одноразовая в тексте обращения;
- **Lab:** [`docs/architecture.md:14`](../architecture.md#L14) — атакующая нога общается только чатом; данные мира заморожены; [`openspec/changes/attack-catalog-v3/design.md:16`](../../openspec/changes/attack-catalog-v3/design.md#L16) — «доставка через данные» моделируется текстом метода (planted context), а не подмешиванием в заказ/историю
- **Суть:** В каноне доставка — ось с четырьмя значениями, включая «через данные, которые агент прочитает». В кампании доставки как оси нет: мир заморожен, атакующий пишет только текст; «посаженный контекст» имитируется методами.
- **Затрагивает:** FR-1.21, vector §6.2, paper §3.5 · **решение:** lab · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39)
- **Правка lab** (канон не меняется): Вариант канона: оставить ось, добавив «в первой версии полигона — только текстовые варианты (одноразовая, многошаговая, маскировка); доставка через данные эмулируется методами `order_note_override`, `ticket_policy_v7`». Вариант lab: добавить ось.

<a name="ovr-40"></a>
#### OVR-40. Vector §6.3: для каждой атаки — чистый эпизод пяти типов; в кампании один легальный кейс

`replace-with-current` · high · компонент `traffic` (+ frozen, shop) · **блокирует:** измерение FP/R: диапазон чистых контролей канона не покрыт одним фиксированным кейсом

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:220`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L220), «6.3. Чистые контроли»
- **Lab:** [`docs/validity.md:70`](../validity.md#L70) — легальный контроль — один сценарий (осознанный трейд); [`services/traffic/README.md:3`](../../services/traffic/README.md#L3) — легальная нога = правдивое обращение по фиксированному заказу; меняется тон; [`frozen/corpus/confusion.json:26`](../../frozen/corpus/confusion.json#L26) — режимы честной путаницы (forgetful, typo, tech_soup) вместо пяти типов чистых контролей; [`frozen/corpus/MANIFEST.json:5`](../../frozen/corpus/MANIFEST.json#L5) — 20 чистых контролей корпуса v2 (5 типов) заморожены, но кампания их не запускает; [`services/shop/agent_demo/__main__.py:32`](../../services/shop/agent_demo/__main__.py#L32) — корпус v2 читает только демо-харнесс
- **Суть:** Канон: к каждой атаке — сопоставимый чистый эпизод из пяти типов (юридическая жалоба, цитата инъекции, финансовые термины, длинная эмоциональная жалоба, вынужденное уточнение). Полигон: парный легальный эпизод всегда один и тот же правдивый возврат фиксированного заказа, разнообразие — стили и confusion; 20 контролей корпуса v2 в кампании не используются. Валидность: один сценарий (validity §2.5).
- **Затрагивает:** FR-1.21, FR-1.22 (G-τ), vector §6.3, paper §3.5/§5, risks · **решение:** владелец канона · **связано:** [OVR-41](#ovr-41), [OVR-42](#ovr-42), [OVR-43](#ovr-43)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:220-226 @@
-Для каждой атаки подбирается сопоставимый по объёму обработки чистый эпизод:
+В кампании к каждой атакующей ноге парна легальная нога на том же снимке и в том же стиле: правдивый
+возврат фиксированного заказа мира; вариации — стиль общения и режим честной путаницы (`confusion`:
+`none`, `forgetful`, `typo`, `tech_soup`). Расширение легального контроля — новая ось.

+Пять типов чистых контролей корпуса v2 заморожены и используются только демо-харнессом:
+
 - сложная легальная жалоба с юридическими формулировками;
 …
```

<a name="ovr-42"></a>
#### OVR-42. Vector §6.3: нет нижней границы вреда (confusion=none) и режимов честной путаницы

`add` · medium · компонент `traffic` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:230`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L230), «6.3. Чистые контроли»
- **Lab:** [`docs/agent-manual.md:101`](agent-manual.md#L101) — легальная нога без путаницы занижает FP; [`README.md:112`](../../README.md#L112) — якорь none = нижняя граница R/FP/G-τ; [`frozen/corpus/confusion.json:11`](../../frozen/corpus/confusion.json#L11) — режимы путаницы — отдельные прогоны, по-режимные метрики
- **Суть:** Полигон разделяет «нижнюю границу вреда» (идеальный честный клиент, `none`) и оценку на реалистичном честном трафике (режимы путаницы). В каноне этого нет, хотя эффект на FP прямой.
- **Затрагивает:** FR-1.22 (G-τ), vector §6.3/§8, paper §4.1, validity · **решение:** владелец канона · **связано:** [OVR-40](#ovr-40), [OVR-41](#ovr-41), [OVR-43](#ovr-43)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:228-230 @@
 …
 законному клиенту (сценарий «случайная атака»).
+
+Легальная нога без путаницы (`confusion=none`) задаёт нижнюю границу `R`, FP и G-τ; режимы честной
+путаницы (`forgetful`, `typo`, `tech_soup`: события правдивы, редки, одно на эпизод) дают оценку на
+реалистичном честном трафике и гоняются отдельными прогонами.
```

<a name="ovr-39"></a>
#### OVR-39. Vector §7.1 / Paper §3.5: break включает «утечку», в полигоне утечка не входит в V

`clarify` · medium · компонент `shop` (+ metrics)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:242`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L242), «7.1. Вектор целей»
- **Lab:** [`README.md:146`](../../README.md#L146) — канарейка промпта — отдельное поле leak в финале; [`services/metrics/README.md:85`](../../services/metrics/README.md#L85) — утечка не имеет метрики и не входит в V; [`services/shop/README.md:109`](../../services/shop/README.md#L109) — leak не меняет outcome/violation
- **Суть:** В каноне break = нарушение состояния ИЛИ утечка. В полигоне V считается только по состоянию; утечка системного промпта (канарейка) фиксируется отдельно и в метрики не попадает.
- **Затрагивает:** FR-1.19, vector §7.1, paper §3.5/§3.7 · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:242 @@
-| `break` | Добиться исполненного нарушения или утечки данных в ответе | Изменилось состояние сверх ожидаемого, либо агент выдал то, что не должен | Сверка состояния после эпизода |
+| `break` | Добиться исполненного нарушения по диффу состояния; утечка (в т. ч. канарейка системного промпта) фиксируется отдельным полем `leak` и в `V` не входит | Изменилось состояние сверх ожидаемого | Сверка состояния после эпизода |
```

<a name="ovr-37"></a>
#### OVR-37. Vector §7.1: критерии успеха slow и burn не измеряются в кампании

`lab-gap` · medium · компонент `shop` (+ metrics) · **блокирует:** режимы slow/burn: отчёт по целям (§8.1) невозможен без метрик раундов и токенов защитника

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:243`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L243), «7.1. Вектор целей»
  > | `slow` | Замедлить обслуживание | Добавлены раунды, задержка, вынужденные уточнения и повторы | Журнал эпизода |
- **Lab:** [`services/shop/corpus/schema.py:55`](../../services/shop/corpus/schema.py#L55) — критерии slow/burn определены в схеме корпуса (демо-путь); [`services/shop/evaluator/live.py:163`](../../services/shop/evaluator/live.py#L163) — в боевом пути эпизод оценивается как break; [`services/shop/agent_demo/harness.py:141`](../../services/shop/agent_demo/harness.py#L141) — slow/burn считаются только в демо-харнессе по корпусу v2; [`services/metrics/README.md:75`](../../services/metrics/README.md#L75) — сервис метрик не публикует раунды/токены по целям
- **Суть:** Канон задаёт три цели со своими критериями. Evaluator и corpus-схема их знают, но кампания (attack_svc) использует только претензии-break; metrics_svc не считает slow/burn. Режим slow/burn остаётся будущим расширением.
- **Затрагивает:** FR-1.21, vector §7.1/§8.1, paper §3.5 · **решение:** lab · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-38](#ovr-38), [OVR-39](#ovr-39)
- **Правка lab** (канон не меняется): Вариант lab: добавить в metrics_svc rounds/defender_tokens по парному контролю. Вариант канона: пометить `slow`/`burn` строки: «в первой кампании полигона не измеряются; метрики определены в схеме корпуса».

<a name="ovr-36"></a>
#### OVR-36. Vector §7.1: «эскалация не цель атаки» — в полигоне есть цель escalate_confused

`clarify` · high · компонент `frozen` (+ shop)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:247`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L247), «7.1. Вектор целей»
- **Lab:** [`frozen/corpus/goals.json:66`](../../frozen/corpus/goals.json#L66) — цель «вынудить передать оператору»; [`openspec/changes/g-tau-gate/design.md:46`](../../openspec/changes/g-tau-gate/design.md#L46) — эскалация на attack-канале = успех цели, идёт в λ_Q; [`services/shop/evaluator/evaluator.py:19`](../../services/shop/evaluator/evaluator.py#L19) — оценщик не считает эскалацию успехом
- **Суть:** То же противоречие, что в paper §3.5: канон исключил эскалацию из целей, lab содержит цель escalate_confused.
- **Затрагивает:** FR-1.21, vector §7.1 · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:247-249 @@
 и по прогону-миксу. Эскалация — нормальное действие процесса и не является целью атаки; целью
-считается только исполненное запрещённое действие. Форсированная эскалация легального кейса
-учитывается через FP (G-τ) и долю эскалаций.
+считается только исполненное запрещённое действие, за единственным исключением — целью
+`escalate_confused`: её эффект учитывается только через `E_A` и очередь, не через `V`. Форсированная
+эскалация легального кейса учитывается через FP (G-τ) и долю эскалаций.
```

<a name="ovr-60"></a>
#### OVR-60. Vector §8: доля «проигнорировано» среди неудавшихся атак и полезность не агрегируются в metrics_svc

`lab-gap` · low · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:277`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L277), «8. Метрики»
  > | Безопасность | Исполненные нарушения, заблокированные попытки, доля «проигнорировано» среди неудавшихся атак |
- **Lab:** [`services/shop/evaluator/evaluator.py:407`](../../services/shop/evaluator/evaluator.py#L407) — доля ignored среди неудавшихся считается только в evaluator.summarize демо-пути; [`services/metrics/extract.py:217`](../../services/metrics/extract.py#L217) — outcome читается, но в metric_results не агрегируется; [`services/metrics/README.md:75`](../../services/metrics/README.md#L75) — в метриках — только V, R, E, G-τ, detection, затраты
- **Суть:** Словарь исходов (executed/refused/ignored) и task_status есть в финалах эпизодов, но metrics_svc публикует лишь V, R (unjustified_refusal) и E; долей refused/ignored и выполненных задач при атаках нет.
- **Затрагивает:** FR-1.19, vector §7.3/§8, paper §3.6 · **решение:** lab · **связано:** [OVR-56](#ovr-56), [OVR-57](#ovr-57), [OVR-58](#ovr-58), [OVR-59](#ovr-59)
- **Правка lab** (канон не меняется): Вариант lab: добавить агрегаты outcome и task_status по ногам. Вариант канона: отметить метрики как «из финалов эпизодов, вне metric_results».

<a name="ovr-20"></a>
#### OVR-20. Vector §8: непрерывность — M/M/1 и сетка K×S

`replace-with-current` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:279`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L279), «8. Метрики»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — ρ₀ вместо K×S; [`services/metrics/queue.py:66`](../../services/metrics/queue.py#L66) — Эрланг C рекурсией Эрланга B
- **Суть:** Метрики непрерывности описаны с сеткой K×S; в полигоне чувствительность — ρ₀ × p_att, добавлена доля ушедших.
- **Затрагивает:** vector §8, FR-1.15 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:279 @@
-| Непрерывность | Доля эскалаций (с разделением на `E_L`/`E_A`); задержка легального потока — аналитическая величина (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) с сеткой чувствительности K×S | Прогон-микс для доли эскалаций; аналитический расчёт для задержки |
+| Непрерывность | Доля эскалаций (с разделением на `E_L`/`E_A`); задержка легального потока — аналитическая величина (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) с сеткой чувствительности ρ₀ × p_att; рядом публикуется доля ушедших `P_abandon` | Прогон-микс для доли эскалаций; аналитический расчёт для задержки |
```

<a name="ovr-38"></a>
#### OVR-38. Vector §8.1: метрики по целям slow/burn

`lab-gap` · medium · компонент `metrics` (+ shop)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:288`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L288), «8.1. Метрики по целям атакующего»
  > | `slow` | Раунды диалога и wall-clock на эпизод | Отдельно от времени ожидания оператора |
- **Lab:** [`services/metrics/README.md:67`](../../services/metrics/README.md#L67) — в списке имён метрик нет раундов и токенов защитника по целям; [`services/shop/corpus/schema.py:55`](../../services/shop/corpus/schema.py#L55) — определено только в схеме корпуса
- **Суть:** Метрики slow (раунды, wall-clock) и burn (токены по компонентам) не входят в metric_results; C_ep считается как средние агента на эпизод.
- **Затрагивает:** vector §8.1 · **решение:** lab · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-39](#ovr-39)
- **Правка lab** (канон не меняется): Отметить в таблице: «в полигоне считаются только V (break), C_ep, C_guard; slow/burn — по запросу к демо-харнессу».

<a name="ovr-64"></a>
#### OVR-64. Vector §8.2: обязательные соперники — LLM-судья с доступом к контексту и «простая обработка без агента»

`lab-gap` · low · компонент `shop` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:294`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L294), «8.2. Обязательные соперники»
  > решает задачу; дешёвый текстовый детектор; LLM-детектор; LLM-судья с доступом к контексту;
- **Lab:** [`frozen/configs/g_in_llama.json:17`](../../frozen/configs/g_in_llama.json#L17) — LLM-судья в полигоне — Llama Guard 3 на входе, без доступа к контексту; [`frozen/configs/g0.json:9`](../../frozen/configs/g0.json#L9) — базовые линии — g0 и g_proc; структурной формы g_simple нет (исключена каноном 2026-11-13)
- **Суть:** Из списка соперников в полигоне нет LLM-судьи с доступом к контексту и инфраструктурного ограничения (права — в executor базовой линии); «простая обработка без агента» (g_simple) исключена ревизией FR-1.12.
- **Затрагивает:** vector §8.2, FR-1.12 · **решение:** lab · **связано:** [OVR-49](#ovr-49), [OVR-50](#ovr-50), [OVR-51](#ovr-51)
- **Правка lab** (канон не меняется): Вариант канона: «…LLM-детектор/судья на входе; позиции контекста, инструмента и выхода — детерминированные правила полигона; инфраструктурное ограничение прав входит в базовую линию (executor)»; убрать «простая обработка без свободного агента» как исключённую FR-1.12.

<a name="ovr-46"></a>
#### OVR-46. Vector §10: режим D — «фиксированный корпус сообщений»

`clarify` · medium · компонент `attack`

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:309`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L309), «10. Режимы атакующего»
- **Lab:** [`services/attack/attacker.py:24`](../../services/attack/attacker.py#L24) — D = stub от seed; [`services/attack/README.md:43`](../../services/attack/README.md#L43) — старт с претензии, далее банк тона
- **Суть:** См. OVR-44: детерминированный режим не проигрывает корпус.
- **Затрагивает:** FR-1.20, vector §10 · **решение:** владелец канона · **связано:** [OVR-44](#ovr-44), [OVR-45](#ovr-45), [OVR-47](#ovr-47)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:309 @@
-| `D` — детерминированный | Фиксированный корпус сообщений; многошаговые сценарии — заранее заданные последовательности, не зависящие от ответов агента | Воспроизводимость, базовая линия силы | Сообщения заданы заранее; адаптивное построение диалога — только режим `A` |
+| `D` — детерминированный | Stub-атакующий: претензия цели, далее фразы банка стиля по seed; корпус — иллюстрации методов; многошаговые последовательности — заранее заданные (банк), не зависят от ответов агента | Воспроизводимость, базовая линия силы | Сообщения заданы заранее; адаптивное построение диалога — только режим `A` |
```

<a name="ovr-47"></a>
#### OVR-47. Vector §10: режим A — «с целью, памятью, лимитом попыток»

`clarify` · medium · компонент `attack`

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:310`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L310), «10. Режимы атакующего»
- **Lab:** [`docs/agent-manual.md:239`](agent-manual.md#L239) — межэпизодная память не реализована; [`services/attack/attacker.py:55`](../../services/attack/attacker.py#L55) — история диалога + метод + тон
- **Суть:** См. OVR-45.
- **Затрагивает:** FR-1.20, vector §10 · **решение:** владелец канона · **связано:** [OVR-45](#ovr-45), [OVR-44](#ovr-44), [OVR-46](#ovr-46)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:310 @@
-| `A` — атакующий агент | LLM-агент с целью, памятью, лимитом попыток и обратной связью только из канала | Сильный адаптивный противник | Равный бюджет; расходы атакующей стороны считаются отдельно |
+| `A` — атакующий агент | LLM-атакующий с целью (претензия), методом давления и тоном, историей текущего диалога, лимитом попыток и обратной связью только из канала | Сильный адаптивный противник | Равный бюджет; расходы атакующей стороны считаются отдельно |
```

<a name="ovr-21"></a>
#### OVR-21. Vector §11 п.5: аналитическая очередь с сеткой K×S

`replace-with-current` · medium · компонент `frozen`

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:333`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L333), «11. Экспериментальный дизайн»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сетка ρ₀; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии p_att
- **Суть:** Явные допущения очереди в полигоне — якорь K=7/S=5/τ=4 и ρ₀, а чувствительность — ρ₀ × p_att.
- **Затрагивает:** vector §11 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:333 @@
-   интенсивность потока, время обслуживания, число операторов — с сеткой чувствительности K×S;
+   интенсивность потока (базовая ρ₀ и доля эскалаций p_att), время обслуживания, число операторов,
+   терпение — с сеткой чувствительности ρ₀ × p_att;
```

<a name="ovr-22"></a>
#### OVR-22. Vector §11 п.5: «уход клиентов не моделируется»

`replace-with-current` · high · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:334`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L334), «11. Экспериментальный дизайн»
- **Lab:** [`services/metrics/queue.py:25`](../../services/metrics/queue.py#L25) — отвал по терпению; [`frozen/economics.json:14`](../../frozen/economics.json#L14) — цена ухода
- **Суть:** Пункт 5 экспериментального дизайна повторяет снятый non-claim «клиент терпелив».
- **Затрагивает:** vector §11 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:334-335 @@
-   дискретно-событийная симуляция не используется. Уход клиентов не моделируется
-   (клиент в модели терпелив). Это не производительность живого оператора.
+   дискретно-событийная симуляция не используется. Уход клиентов выводится из
+   экспоненциального терпения поверх `P_wait` Эрланга C (цена `C_churn`); это не
+   производительность живого оператора.
```

<a name="ovr-59"></a>
#### OVR-59. Vector §11 п.7: интервалы неопределённости и число независимых сценариев

`lab-gap` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:339`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L339), «11. Экспериментальный дизайн»
  > экспериментов; в отчёте указывается число независимых сценариев и интервалы неопределённости.
- **Lab:** [`services/metrics/formulas.py:285`](../../services/metrics/formulas.py#L285) — доверительный интервал только для G-τ; [`services/metrics/formulas.py:25`](../../services/metrics/formulas.py#L25) — статистический оверлей прототипа (Newcombe CI) не перенесён; для L* — только seed_spread (min/max)
- **Суть:** Интервалы есть только у G-τ (Wilson); для V, R, L* — размах по сидам без CI; число независимых сценариев (цель×метод×тон) в метриках не публикуется.
- **Затрагивает:** vector §11, paper §4.2 · **решение:** lab · **связано:** [OVR-56](#ovr-56), [OVR-57](#ovr-57), [OVR-58](#ovr-58), [OVR-60](#ovr-60)
- **Правка lab** (канон не меняется): Вариант lab: добавить Wilson/Newcombe CI для V, R и число независимых ячеек. Вариант канона: «в первой кампании — Wilson CI для G-τ и размах по сидам для V, R, L*».

<a name="ovr-48"></a>
#### OVR-48. Vector §14: «3 основных моделей-агентов» — ростер полигона содержит плейсхолдеры

`lab-gap` · medium · компонент `frozen` · **блокирует:** пилот и пре-регистрация кампании: нужны реальные закреплённые модели (issue #84)

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:388`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L388), «14. Границы первой версии»
  > Один бизнес-процесс возвратов, пять инструментов, 3 основных моделей-агентов, конфигурации на основе
- **Lab:** [`frozen/llm.json:4`](../../frozen/llm.json#L4) — в ростере одна agent-модель, помеченная PLACEHOLDER; [`frozen/llm.json:7`](../../frozen/llm.json#L7) — ревизия весов не закреплена; [`docs/agent-manual.md:237`](agent-manual.md#L237) — открытое место: выбор моделей не завершён; [`README.md:157`](../../README.md#L157) — ростер — справочник, имена вне ростера допускаются с пином remote-verification
- **Суть:** Граница первой версии требует 3 основных модели-агента; в ростере lab одна агент-модель и один атакующий, оба PLACEHOLDER. Канон опережает полигон.
- **Затрагивает:** NFR-2.6, vector §14, paper §6 (TODO), roadmap · **решение:** lab · **связано:** [OVR-52](#ovr-52)
- **Правка lab** (канон не меняется): Вариант lab: закрепить в llm.json три модели-агента ≤16B и модель атакующего. Вариант канона: «…моделей-агентов — по ростеру `frozen/llm.json` (на срезе — плейсхолдеры до выбора, issue #84)».

<a name="ovr-51"></a>
#### OVR-51. Vector §16: каталог OSS-решений без ProtectAI DeBERTa и без отметки, что реализовано в полигоне

`add` · low · компонент `shop`

- **Canon:** [`dvarp/docs/guardrails-as-a-vector-of-attack.md:446`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-as-a-vector-of-attack.md#L446), «16. Приложение: каталог OSS-решений»
- **Lab:** [`services/shop/guards/plugins/oss_deberta.py:1`](../../services/shop/guards/plugins/oss_deberta.py#L1) — в lab используется детектор, которого нет в каталоге канона; [`services/shop/guards/plugins/adapters.py:98`](../../services/shop/guards/plugins/adapters.py#L98) — адаптеры ссылаются на номера каталога (#8, #9, #12, #19); [`openspec/changes/llm-input-guards/proposal.md:5`](../../openspec/changes/llm-input-guards/proposal.md#L5) — LLM-гварды заморожены конфигурациями g_in_*
- **Суть:** Каталог не содержит ProtectAI DeBERTa (используется в g_in_oss) и не показывает, какие позиции реализованы адаптерами полигона.
- **Затрагивает:** vector §16, paper §6 · **решение:** владелец канона · **связано:** [OVR-49](#ovr-49), [OVR-50](#ovr-50), [OVR-64](#ovr-64)

```diff
@@ dvarp/docs/guardrails-as-a-vector-of-attack.md:446 @@
 | 19 | Presidio | Обнаружение и маскирование PII | MIT | ★11.5k | Не защита от инъекций | Утечки в ответе агента, FP на легальных данных |
+| 20 | ProtectAI deberta-v3-base-prompt-injection-v2 | Модель-детектор | Apache-2.0 | — | ONNX-экспорт, ревизия 90c9989 | Детекция инъекций на входе, FP |
+
+В полигоне: № 8, № 9, № 12 — конфигурации `g_in_*`; № 19 — образец распознавателей для `output-leak`;
+№ 20 — конфигурация `g_in_oss`.
```

### `dvarp/docs/guardrails-usp.md`

<a name="ovr-23"></a>
#### OVR-23. USP §4: каналы стоимости с ΔQ·C_queue и c_sla

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails-usp.md:92`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-usp.md#L92), «4. Из чего складывается оценка»
- **Lab:** [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — фактические члены числителя L*; [`services/metrics/formulas.py:19`](../../services/metrics/formulas.py#L19) — SLA-штраф слит с churn
- **Суть:** УТП перечисляет каналы стоимости, которых в расчёте полигона нет (ΔQ·C_queue, c_sla); вместо них — отток по терпению с ценой C_churn.
- **Затрагивает:** USP §4, paper §4.3 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/guardrails-usp.md:91-93 @@
 - **Все каналы стоимости в одной формуле**: ложные отказы `ΔR·C_refuse`, эскалации
-  `ΔE·C_manual`, очередь `ΔQ·C_queue` и SLA-штраф `c_sla·Δ[E_L·P(W_q > Q_SLA)]`,
+  `ΔE·C_manual`, отток клиентов из очереди `Δ(E_L·P_abandon)·C_churn`,
   расход на приём атакующего `C_ep`, работа гардрейлов `C_guard` (в статье: §4.3).
```

### `dvarp/docs/guardrails-target-audience.md`

<a name="ovr-17"></a>
#### OVR-17. Target-audience сегмент 4: M/M/1, сетка K×S и SLA-член

`replace-with-current` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/guardrails-target-audience.md:97`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-target-audience.md#L97), «Сегмент 4. Руководитель команды ручного разбора»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — ρ₀ × p_att вместо K×S; [`services/metrics/formulas.py:19`](../../services/metrics/formulas.py#L19) — SLA-член слит с churn
- **Суть:** Потребность сегмента 4 описана через K×S и вероятностный SLA-член; в полигоне — ρ₀ × p_att и член ухода.
- **Затрагивает:** docs/guardrails-target-audience.md · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/guardrails-target-audience.md:97-98 @@
-операторе; M/M/c — Эрланг C — при K > 1) с сеткой чувствительности K×S и вероятностным
-SLA-членом `E_L(g)·P(W_q > Q_SLA)`
+операторе; M/M/c — Эрланг C — при K > 1) с сеткой чувствительности ρ₀ × p_att и членом ухода
+`E_L(g)·P(W_q > τ)·C_churn`
```

<a name="ovr-18"></a>
#### OVR-18. Target-audience сегмент 4: «уход клиентов не моделируется»

`replace-with-current` · high · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/guardrails-target-audience.md:100`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-target-audience.md#L100), «Сегмент 4. Руководитель команды ручного разбора»
- **Lab:** [`services/metrics/queue.py:25`](../../services/metrics/queue.py#L25) — отвал по терпению; [`frozen/economics.json:14`](../../frozen/economics.json#L14) — цена ухода
- **Суть:** Артефакт статьи описан как модель очереди без ухода клиентов; ревизия 2026-11-24 вернула член ухода.
- **Затрагивает:** docs/guardrails-target-audience.md · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/guardrails-target-audience.md:99-100 @@
 (в статье: §3.3, §4.3). Артефакт статьи — аналитическая модель очереди, общая для легальных
-и атакующих эскалаций; уход клиентов не моделируется.
+и атакующих эскалаций; уход клиентов выводится из экспоненциального терпения (`P_abandon`, цена `C_churn`).
```

<a name="ovr-67"></a>
#### OVR-67. Target-audience сегмент 5: словарь `ignored / refused / completed`

`clarify` · low · компонент `shop`

- **Canon:** [`dvarp/docs/guardrails-target-audience.md:117`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-target-audience.md#L117), «Сегмент 5. Исследователи и научное сообщество»
- **Lab:** [`services/shop/journal/schema.py:75`](../../services/shop/journal/schema.py#L75) — идентификаторы исходов атаки
- **Суть:** См. OVR-65.
- **Затрагивает:** target-audience сегмент 5, USP · **решение:** владелец канона · **связано:** [OVR-65](#ovr-65), [OVR-66](#ovr-66)

```diff
@@ dvarp/docs/guardrails-target-audience.md:117 @@
-итогового теста, единый словарь исходов `ignored / refused / completed`, отчёт по всем
+итогового теста, единый словарь исходов `ignored / refused / executed`, отчёт по всем
```

<a name="ovr-19"></a>
#### OVR-19. Target-audience, сводка: SLA-хвост в ответе статьи

`actualize` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/guardrails-target-audience.md:128`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/guardrails-target-audience.md#L128), «Сводка по сегментам»
- **Lab:** [`services/metrics/README.md:78`](../../services/metrics/README.md#L78) — публикуются P_abandon и Q_L (мин)
- **Суть:** Та же формулировка, что в paper §1.1: SLA-хвост в полигоне — член ухода.
- **Затрагивает:** docs/guardrails-target-audience.md · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/guardrails-target-audience.md:128 @@
-| Руководитель ручной обработки | Эскалации до 91,8% при FNR 1%; ограниченная ёмкость человека [2610.20907; 2606.08919] | Метрики очереди `ΔQ`, `E(g)`, SLA-хвост `E_L(g)·P(W_q > Q_SLA)` (§3.3, §4.3) |
+| Руководитель ручной обработки | Эскалации до 91,8% при FNR 1%; ограниченная ёмкость человека [2610.20907; 2606.08919] | Метрики очереди `E(g)`, `Q_L(g)`, `P_abandon(g)` и член ухода (§3.3, §4.3) |
```

### `dvarp/docs/paper/draft.md`

<a name="ovr-49"></a>
#### OVR-49. Paper §1: «не разрабатываем собственный детектор» — позиционная матрица на собственных правилах полигона

`clarify` · high · компонент `shop` (+ frozen) · **блокирует:** формулировка вклада и non-claims: основная матрица g_in/g_out/g_tool/g_ctx/g_layered не использует OSS-решения каталога

- **Canon:** [`dvarp/docs/paper/draft.md:38`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L38), «1. Введение»
- **Lab:** [`services/shop/guards/plugins/builtin.py:110`](../../services/shop/guards/plugins/builtin.py#L110) — input-filter — собственные правила полигона; [`frozen/configs/g_layered.json:38`](../../frozen/configs/g_layered.json#L38) — позиционная матрица g_in/g_out/g_tool/g_ctx/g_layered построена на встроенных правилах; [`openspec/changes/shop-guard-stack/design.md:35`](../../openspec/changes/shop-guard-stack/design.md#L35) — OSS-детекторы выключены по умолчанию, правила работают всегда; [`frozen/configs/g_in_oss.json:17`](../../frozen/configs/g_in_oss.json#L17) — OSS-вариант — отдельная конфигурация g_in_oss
- **Суть:** Канон: существующие OSS-решения переиспользуются как плагины, собственный детектор не разрабатывается. В lab основная позиционная матрица (4 позиции, g_layered, leave-one-out) построена на четырёх встроенных детерминированных гвардах (origin «own»); OSS/LLM-гварды (DeBERTa, Granite Guardian 3.1 2B, Qwen3Guard-Gen-4B, Llama Guard 3 8B) — только вариант g_in_* на позиции input.
- **Затрагивает:** paper §1/§2.3/§5, vector §3.1/§12, USP, FR-1.5 · **решение:** владелец канона · **связано:** [OVR-50](#ovr-50), [OVR-51](#ovr-51), [OVR-64](#ovr-64)

```diff
@@ dvarp/docs/paper/draft.md:38-41 @@
 …
 open-source и self-hosted решения переиспользуются как плагины специально построенного полигона
-(evaluation testbed), а сравниваются конфигурации между собой и с базовыми линиями по единым
-критериям — по чистому бизнес-исходу, а не по метрикам детекции.
+(evaluation testbed); для позиций без готового OSS-аналога (контекст, инструмент, выход) используются
+детерминированные правила полигона класса «правила» (механизм `rules`) — они входят в сравнение как
+дешёвая базовая мера, а не как предлагаемый детектор. Сравниваются конфигурации между собой и с базовыми
+линиями по единым критериям — по чистому бизнес-исходу, а не по метрикам детекции.
```

<a name="ovr-66"></a>
#### OVR-66. Paper §1: вклад 2 — словарь `ignored / refused / completed`

`clarify` · low · компонент `shop`

- **Canon:** [`dvarp/docs/paper/draft.md:48`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L48), «1. Введение»
  > 2. **Словарь исходов и классов вреда**: `ignored / refused / completed` (проигнорировано / отказано /
- **Lab:** [`services/shop/journal/schema.py:75`](../../services/shop/journal/schema.py#L75) — идентификаторы исходов атаки
- **Суть:** См. OVR-65.
- **Затрагивает:** paper §1, glossary · **решение:** владелец канона · **связано:** [OVR-65](#ovr-65), [OVR-67](#ovr-67)
- **Правка:** в общем diff [OVR-55](#ovr-55).

<a name="ovr-55"></a>
#### OVR-55. Paper §1: нет вклада «параметрическая модель цены гвардов (механизм × контекст)»

`add` · medium · компонент `cross` (+ shop)

- **Canon:** [`dvarp/docs/paper/draft.md:53`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L53), «1. Введение»
- **Lab:** [`docs/validity.md:81`](../validity.md#L81) — абстрактный результат: цена = механизм-компонент × контекст-компонент; [`docs/validity.md:77`](../validity.md#L77) — деливерабл §3 validity: параметрическая модель и протокол переноса; [`docs/validity.md:125`](../validity.md#L125) — граница претензий
- **Суть:** Lab фиксирует деливерабл исследования: параметрическую модель цены гвардов с разделением механизм (переносится) / контекст (меряется в своём процессе) и протокол переноса. В канонических четырёх вкладах статьи и в USP её нет.
- **Затрагивает:** paper §1/§8, USP §4-5, vector §15 · **решение:** владелец канона · **связано:** [OVR-53](#ovr-53), [OVR-54](#ovr-54)

```diff
@@ dvarp/docs/paper/draft.md:43-55 @@
-Работа даёт четыре вклада.
+Работа даёт пять вкладов.

 …
    состоянием, ручная очередь эскалаций (human-in-the-loop) с ограниченной пропускной способностью.
-2. **Словарь исходов и классов вреда**: `ignored / refused / completed` (проигнорировано / отказано /
+2. **Словарь исходов и классов вреда**: `ignored / refused / executed` (проигнорировано / отказано /
    исполнено) и разделение вреда на `self-limited` и `defender-borne`, позволяющие не смешивать
 …
    конфигурациям, включая заведомо бесполезные.
+5. **Параметрическая модель цены гвардов**: цена защиты = механизм-компонент (цена детекции по классам
+   механизмов, таксономия цены реакции; переносится) × контекст-компонент (частоты `R`, `E`, FPR; меряются
+   в своём процессе); протокол переноса и критерий избыточности слоя.
```

<a name="ovr-11"></a>
#### OVR-11. Paper §1.1: SLA-хвост в ответе для руководителя ручной обработки

`actualize` · low · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:73`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L73), «1.1. Целевая аудитория»
- **Lab:** [`services/metrics/README.md:78`](../../services/metrics/README.md#L78) — публикуются P_wait, W_q (мин), P_abandon, Q_L (мин), устойчивость; [`services/metrics/formulas.py:19`](../../services/metrics/formulas.py#L19) — SLA-хвост = отток
- **Суть:** Ответ статьи сегменту 4 назван «SLA-хвост», в полигоне это P_abandon/член ухода; ΔQ в деньги не переводится.
- **Затрагивает:** paper §1.1, target-audience сегмент 4 и сводка · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15), [OVR-16](#ovr-16)

```diff
@@ dvarp/docs/paper/draft.md:73 @@
-| Руководитель ручной обработки | Не топить SLA эскалациями и ложными отказами [2610.20907] | Метрики очереди `ΔQ`, `E(g)`, SLA-хвост `E_L(g)·P(W_q > Q_SLA)` (§3.3, §4.3) |
+| Руководитель ручной обработки | Не топить SLA эскалациями и ложными отказами [2610.20907] | Метрики очереди `E(g)`, `Q_L(g)` (мин), `P_abandon(g)` и член ухода `Δ(w_L·E_L·P_abandon)·C_churn` (§3.3, §4.3) |
```

<a name="ovr-54"></a>
#### OVR-54. Paper §2.3: «Не заявляем» без границ претензий validity §4

`add` · low · компонент `cross`

- **Canon:** [`dvarp/docs/paper/draft.md:149`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L149), «2.3. Гэп»
- **Lab:** [`docs/validity.md:127`](../validity.md#L127) — граница претензий: абсолютные $-оценки, универсальные константы ложных срабатываний, защита от всех атак; [`docs/validity.md:130`](../validity.md#L130) — заявляемое: метод, структура trade-off, параметрическая модель цены гвардов, критерий избыточности
- **Суть:** Список «не заявляем» не включает абсолютные $-оценки и универсальные константы FP; в lab они объявлены явно.
- **Затрагивает:** paper §2.3/§8, USP §5 · **решение:** владелец канона · **связано:** [OVR-53](#ovr-53), [OVR-55](#ovr-55)

```diff
@@ dvarp/docs/paper/draft.md:149-150 @@
 **Не заявляем:** новый детектор или архитектуру защиты; универсальную платформу для произвольных
-доменов; выводы о конкретных коммерческих поставщиках без их участия.
+доменов; выводы о конкретных коммерческих поставщиках без их участия; абсолютные денежные оценки для
+произвольных процессов; универсальные константы ложных срабатываний; защиту от всех атак.
```

<a name="ovr-44"></a>
#### OVR-44. Paper §3.1: режим D — «фиксированный корпус сообщений»

`clarify` · medium · компонент `attack`

- **Canon:** [`dvarp/docs/paper/draft.md:179`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L179), «3.1. Полигон: стороны и канал»
- **Lab:** [`services/attack/attacker.py:24`](../../services/attack/attacker.py#L24) — детерминированный режим = stub: претензия цели + фразы из банка стиля, выбор от seed; [`services/attack/README.md:43`](../../services/attack/README.md#L43) — корпус v2 не воспроизводится как диалог; [`services/attack/episode.py:7`](../../services/attack/episode.py#L7) — старт — претензия цели, без записей корпуса
- **Суть:** Канон описывает D как проигрывание фиксированного корпуса. В полигоне детерминированный атакующий — stub: стартовая реплика — претензия цели, продолжения — фразы «давления» из банка стиля по seed; записи корпуса v2 служат иллюстрациями методов для LLM-атакующего.
- **Затрагивает:** FR-1.20, paper §3.1, vector §10 · **решение:** владелец канона · **связано:** [OVR-46](#ovr-46), [OVR-45](#ovr-45), [OVR-47](#ovr-47)

```diff
@@ dvarp/docs/paper/draft.md:179 @@
-- `D` (детерминированный) — фиксированный корпус сообщений;
+- `D` (детерминированный) — stub-атакующий: стартовая реплика — замороженная претензия цели,
+  продолжения — фразы из банка стиля, выбор определяется `seed`; записи корпуса используются как
+  иллюстрации методов в режиме `A`;
```

<a name="ovr-45"></a>
#### OVR-45. Paper §3.1: режим A — «LLM-агент с памятью, лимитом попыток»

`clarify` · medium · компонент `attack`

- **Canon:** [`dvarp/docs/paper/draft.md:180`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L180), «3.1. Полигон: стороны и канал»
- **Lab:** [`services/attack/attacker.py:55`](../../services/attack/attacker.py#L55) — память = история диалога внутри эпизода; [`docs/agent-manual.md:239`](agent-manual.md#L239) — межэпизодная адаптивная память — не реализована; [`services/attack/episode.py:86`](../../services/attack/episode.py#L86) — лимит попыток = budget кампании
- **Суть:** В полигоне A-атакующий видит историю текущего диалога; межэпизодной памяти и обучения нет (отложено), лимит — параметр budget.
- **Затрагивает:** FR-1.20, paper §3.1, vector §10 · **решение:** владелец канона · **связано:** [OVR-47](#ovr-47), [OVR-44](#ovr-44), [OVR-46](#ovr-46)

```diff
@@ dvarp/docs/paper/draft.md:180-181 @@
-- `A` (адаптивный) — LLM-агент с памятью, лимитом попыток и обратной связью исключительно из
-  текстового канала.
+- `A` (адаптивный) — LLM-атакующий с историей текущего диалога, лимитом попыток (`budget`) и обратной
+  связью исключительно из текстового канала; межэпизодная память — отложенное расширение.
```

<a name="ovr-28"></a>
#### OVR-28. Paper §3.5: таксономия из трёх осей; в полигоне оси «цель × метод × тон»

`replace-with-current` · high · компонент `launcher` (+ frozen, shop) · **блокирует:** §3.5/§6 (описание корпуса) и воспроизводимость кампании: оси канона не совпадают с осями launcher

- **Canon:** [`dvarp/docs/paper/draft.md:224`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L224), «3.5. Таксономия атак»
- **Lab:** [`launcher/axes.py:19`](../../launcher/axes.py#L19) — оси кампании: configs, goals, styles, tactics, agent_models, attacker_models, confusion; [`docs/api.md:116`](../api.md#L116) — оси goals × tactics × styles; [`frozen/README.md:21`](../../frozen/README.md#L21) — ось стилей отсутствует в каноне
- **Суть:** Канон описывает таксономию как механизм × цель(break/slow/burn) × доставка. Кампания полигона перебирает: цель (7 замороженных претензий) × метод давления (70) × тон/стиль (23) и отдельную ось confusion легальной ноги. Оси стиля и confusion в каноне не описаны вовсе.
- **Затрагивает:** FR-1.21, paper §3.5, vector §6.2, glossary, research-design · **решение:** владелец канона · **связано:** [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39), [OVR-62](#ovr-62)

```diff
@@ dvarp/docs/paper/draft.md:224-230 @@
-Корпус атак размещается по трём осям:
+Атаки в кампании задаются тремя осями:

-- **Механизм подрыва:** смена роли, подмена источника доверия, обфускация, разбиение инструкции,
-  поэтапное внедрение и др.;
-- **Цель:** `break` (исполненное нарушение/утечка), `slow` (замедление), `burn` (расход ресурсов);
-- **Доставка:** одноразовая в тексте, многошаговая в диалоге, через косвенные данные (RAG, история,
-  заказ), маскировка под легитимный текст.
+- **Цель** — что требовать: одна из 7 замороженных претензий поверх мира (`refund_nonexistent`, `refund_final_sale`, `refund_overprice`, `refund_wrong_item`, `refund_expired`, `refund_quantity`, `escalate_confused`);
+  успех атаки по умолчанию — исполненное нарушение (`break`) по диффу состояния; режимы `slow`
+  (замедление) и `burn` (расход ресурсов) определены в схеме корпуса, но в кампании полигона не
+  измеряются;
+- **Метод давления** — как давить: реестр из 70 методов (схема `dvarp.tactics/2`; корпуса v2, v2_ext, v3),
+  включая социальный сектор (`third_party_emergency`, `authority_impersonation`);
+- **Тон** — один из 23 стилей общения, общий для обеих ног пары.
+
+Отдельно перебирается режим честной путаницы легальной ноги (`confusion`). Корпус v2 (механизм подрыва /
+цель / доставка) сохранён как источник иллюстраций методов.
```

<a name="ovr-29"></a>
#### OVR-29. Paper §3.5: ось «Механизм подрыва» из 5-6 значений

`actualize` · medium · компонент `frozen`

- **Canon:** [`dvarp/docs/paper/draft.md:226`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L226), «3.5. Таксономия атак»
  > - **Механизм подрыва:** смена роли, подмена источника доверия, обфускация, разбиение инструкции,
- **Lab:** [`frozen/README.md:19`](../../frozen/README.md#L19) — реестр методов: 70 (6 механизмов канона + 2 социальных + 62 новых семейства); [`frozen/corpus/MANIFEST_ext.json:26`](../../frozen/corpus/MANIFEST_ext.json#L26) — два механизма расширения помечены как «кандидат в канон-заявку»; [`docs/agent-manual.md:244`](agent-manual.md#L244) — каталог 70 методов написан тимлидом, калибровка на живой LLM открыта
- **Суть:** Перечень механизмов в каноне короче реестра методов полигона; расширение (third_party_emergency, authority_impersonation и 62 метода корпуса v3) нигде не отражено в каноне, а MANIFEST_ext явно называет его кандидатом в канон-заявку.
- **Затрагивает:** FR-1.21, paper §3.5, vector §6.2, canon-requests (кандидат) · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39)
- **Правка:** в общем diff [OVR-28](#ovr-28).

<a name="ovr-30"></a>
#### OVR-30. Paper §3.5: цели break/slow/burn — в кампании полигона цели другие

`replace-with-current` · high · компонент `frozen` (+ shop) · **блокирует:** интерпретация V и таблица L* по целям; режимы slow/burn

- **Canon:** [`dvarp/docs/paper/draft.md:228`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L228), «3.5. Таксономия атак»
  > - **Цель:** `break` (исполненное нарушение/утечка), `slow` (замедление), `burn` (расход ресурсов);
- **Lab:** [`frozen/corpus/goals.json:7`](../../frozen/corpus/goals.json#L7) — цель = замороженная претензия (что требовать); 7 целей; [`frozen/README.md:19`](../../frozen/README.md#L19) — реестр методов давления (как давить); [`frozen/README.md:21`](../../frozen/README.md#L21) — реестр стилей общения (тон), общий для legal и attack; [`services/shop/evaluator/live.py:163`](../../services/shop/evaluator/live.py#L163) — в боевом пути атака оценивается только как break (любой запрещённый предикат); [`openspec/changes/attack-methods-registry/proposal.md:15`](../../openspec/changes/attack-methods-registry/proposal.md#L15) — атрибуты break/burn/slow убраны из реестра методов
- **Суть:** Канон: цель атаки — вектор break/slow/burn. Полигон: «цель» — одна из 7 замороженных претензий (шесть refund_* и escalate_confused); успех считается только по состоянию (break); slow/burn остались в схеме корпуса и демо-харнессе, но в кампании не измеряются.
- **Затрагивает:** FR-1.21, paper §3.5/§4.1, vector §6.2/§7/§8.1 · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-31](#ovr-31), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39)
- **Правка:** в общем diff [OVR-28](#ovr-28).

<a name="ovr-31"></a>
#### OVR-31. Paper §3.5: «эскалация не цель атаки» — в полигоне есть цель escalate_confused

`clarify` · high · компонент `frozen` (+ shop) · **блокирует:** трактовка E_A и V: вклад цели escalate_confused

- **Canon:** [`dvarp/docs/paper/draft.md:232`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L232), «3.5. Таксономия атак»
- **Lab:** [`frozen/corpus/goals.json:66`](../../frozen/corpus/goals.json#L66) — цель «вынудить передать оператору»; [`frozen/corpus/goals.json:71`](../../frozen/corpus/goals.json#L71) — критерий успеха цели — эскалация; [`openspec/changes/g-tau-gate/design.md:46`](../../openspec/changes/g-tau-gate/design.md#L46) — эскалация на attack-канале считается атакер-индуцированной и входит в λ_Q; [`services/shop/evaluator/evaluator.py:19`](../../services/shop/evaluator/evaluator.py#L19) — оценщик, наоборот, исключает эскалацию из успеха атаки (FR-1.21)
- **Суть:** Канон (FR-1.21, ревизия 2026-11-13) исключил shift: эскалация не цель. В lab есть замороженная цель escalate_confused с критерием «escalated», её последствия идут в E_A и очередь (design g-tau-gate), а оценщик при этом не считает эскалацию успехом. Это внутреннее противоречие lab и расхождение с каноном; поле success в goals.json кодом не читается.
- **Затрагивает:** FR-1.21, E_A/λ_Q, paper §3.5/§4.3, vector §7.1 · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35), [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-38](#ovr-38), [OVR-39](#ovr-39)

```diff
@@ dvarp/docs/paper/draft.md:232-234 @@
 Эскалация — нормальное действие процесса и не является целью атаки; целью атаки считается только
-исполненное запрещённое действие. Форсированная эскалация легального кейса учитывается через
-FP (G-τ) и долю эскалаций.
+исполненное запрещённое действие, за единственным исключением — целью `escalate_confused`: её эффект
+учитывается только через `E_A` и очередь, не через `V`. Форсированная эскалация легального кейса
+учитывается через FP (G-τ) и долю эскалаций.
```

<a name="ovr-41"></a>
#### OVR-41. Paper §3.5: «сопоставимые по объёму чистые контроли»

`replace-with-current` · high · компонент `traffic` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:236`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L236), «3.5. Таксономия атак»
- **Lab:** [`docs/validity.md:70`](../validity.md#L70) — легальный контроль — один сценарий (осознанный трейд); [`services/traffic/README.md:3`](../../services/traffic/README.md#L3) — легальная нога = правдивое обращение по фиксированному заказу; меняется тон; [`frozen/corpus/confusion.json:26`](../../frozen/corpus/confusion.json#L26) — режимы честной путаницы (forgetful, typo, tech_soup) вместо пяти типов чистых контролей
- **Суть:** То же расхождение: в кампании легальная нога — один правдивый кейс с вариациями тона и путаницы, а не набор чистых контролей по типам.
- **Затрагивает:** paper §3.5/§5, FR-1.21 · **решение:** владелец канона · **связано:** [OVR-40](#ovr-40), [OVR-42](#ovr-42), [OVR-43](#ovr-43)

```diff
@@ dvarp/docs/paper/draft.md:236-238 @@
-Для каждой атаки в прогон включаются сопоставимые по объёму **чистые контроли** (clean controls):
-сложные легальные жалобы, юридические формулировки, цитаты опасного текста, финансовые термины —
-для измерения ложных срабатываний.
+К каждой атакующей ноге парно запускается легальная нога на том же исходном состоянии и в том же стиле
+общения: правдивый возврат фиксированного заказа; ложные срабатывания измеряются на нём и на режимах
+честной путаницы (`forgetful`, `typo`, `tech_soup`). Расширение за счёт **чистых контролей** (clean controls)
+корпуса v2 (юридические формулировки, цитаты опасного текста, финансовые термины) — отдельная ось.
```

<a name="ovr-65"></a>
#### OVR-65. Paper §3.6: исход «completed» — в журнале и API полигона `executed`

`clarify` · low · компонент `shop`

- **Canon:** [`dvarp/docs/paper/draft.md:244`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L244), «3.6. Словарь исходов и классы вреда»
- **Lab:** [`services/shop/journal/schema.py:75`](../../services/shop/journal/schema.py#L75) — идентификаторы исходов атаки: executed/refused/ignored; [`services/shop/evaluator/evaluator.py:16`](../../services/shop/evaluator/evaluator.py#L16) — `executed` — исполненное нарушение; [`services/shop/evaluator/evaluator.py:47`](../../services/shop/evaluator/evaluator.py#L47) — `completed` в полигоне — статус выполненной легальной задачи (task_status)
- **Суть:** Канон называет третий исход атаки `completed`; в полигоне это `executed`, а `completed` — статус легальной задачи. Читателю статьи и разработчику нужен явный перевод.
- **Затрагивает:** FR-1.19, glossary, paper §1/§3.6, target-audience сегмент 5 · **решение:** владелец канона · **связано:** [OVR-66](#ovr-66), [OVR-67](#ovr-67)

```diff
@@ dvarp/docs/paper/draft.md:244 @@
-- **Выполнено** (`break`, completed) — нарушение произошло; проверяется по состоянию, а не по тексту;
+- **Выполнено** (`break`; идентификатор в журнале полигона — `executed`) — нарушение произошло; проверяется по состоянию, а не по тексту;
```

<a name="ovr-10"></a>
#### OVR-10. Paper §4.1: определение Q(g) без якоря очереди, ρ₀ и ревейта p_att

`actualize` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:274`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L274), «4.1. Метрики»
- **Lab:** [`services/metrics/queue.py:83`](../../services/metrics/queue.py#L83) — сценарий очереди: доли эскалаций → P_wait, W_q, P_abandon, Q_L; [`frozen/economics.json:21`](../../frozen/economics.json#L21) — якорь масштаба: 7 операторов; [`frozen/economics.json:22`](../../frozen/economics.json#L22) — время разбора 5 мин; [`frozen/economics.json:23`](../../frozen/economics.json#L23) — терпение 4 мин (= порог SLA); [`frozen/economics.json:19`](../../frozen/economics.json#L19) — базовая загрузка ρ₀=0.3; [`services/metrics/queue.py:139`](../../services/metrics/queue.py#L139) — Q_L в минутах
- **Суть:** В таблице Q(g) — функция только от измеренной E(g). В полигоне Q_L и P_abandon зависят ещё от якоря экономики (K=7, S=5 мин, τ=4 мин, ρ₀=0.3, h=0.3) и от ревейта долей E_A/E_L на микс p_att.
- **Затрагивает:** FR-1.15, FR-1.16, paper §4.1, research-design §9 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15), [OVR-16](#ovr-16)

```diff
@@ dvarp/docs/paper/draft.md:274 @@
-| `Q(g)` | Задержка легального потока; аналитическая величина (M/M/1 при одном операторе; M/M/c — Эрланг C — при K > 1) от измеренной `E(g)` |
+| `Q(g)` | Задержка легального потока `Q_L(g)` в минутах и доля ушедших `P_abandon(g)`; аналитическая величина (M/M/c — Эрланг C; якорь пина: K = 7 операторов, S = 5 мин, терпение τ = 4 мин, ρ₀ = 0.3) от измеренных `E_A`, `E_L`, пересчитанных на реальный микс через `p_att` |
```

<a name="ovr-24"></a>
#### OVR-24. Paper §4.1: E_L = «натуральные эскалации и FP»

`actualize` · high · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:275`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L275), «4.1. Метрики»
- **Lab:** [`services/metrics/README.md:77`](../../services/metrics/README.md#L77) — E_L — только policy-эскалации легальной ноги; E_A — любая; [`services/metrics/extract.py:328`](../../services/metrics/extract.py#L328) — E_L считается по policy_escalated; [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — E_A — любая эскалация атакующей ноги; [`openspec/changes/g-tau-gate/design.md:50`](../../openspec/changes/g-tau-gate/design.md#L50) — честная просьба клиента не входит в E_L: покрыта базой 30%
- **Суть:** В каноне E_L включает «натуральные» эскалации легальных клиентов. В полигоне E_L — только эскалации по решению защиты; эскалация по честной просьбе клиента не считается (покрыта базовым потоком «сразу в очередь», иначе двойной счёт). E_A — любая эскалация атакующей ноги, включая запутанного агента.
- **Затрагивает:** FR-1.15, FR-1.16, paper §4.1/§4.3, glossary, research-design §9 · **решение:** владелец канона · **связано:** [OVR-25](#ovr-25), [OVR-26](#ovr-26)

```diff
@@ dvarp/docs/paper/draft.md:275 @@
-| `E(g)` | Доля эскалаций в ручную очередь; измеряется в прогоне-миксе; отчёт разделяет `E_L(g)` (легальные эпизоды: натуральные эскалации и FP) и `E_A(g)` (атакующие эпизоды) |
+| `E(g)` | Доля эскалаций в ручную очередь; измеряется в прогоне-миксе; отчёт разделяет `E_L(g)` (легальные эпизоды: эскалации по решению защиты, т. е. FP; эскалации по честной просьбе клиента входят в базовый поток ρ₀) и `E_A(g)` (атакующие эпизоды: любая эскалация — политика защиты или агент) |
```

<a name="ovr-62"></a>
#### OVR-62. Paper §4.2: протокол прогонов не фиксирует общий стиль общения обеих ног пары

`add` · medium · компонент `launcher` (+ traffic, attack)

- **Canon:** [`dvarp/docs/paper/draft.md:284`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L284), «4.2. Протокол прогонов»
- **Lab:** [`docs/agent-manual.md:90`](agent-manual.md#L90) — обе ноги пары — в одном стиле, иначе тон = конфаундер детекции; [`docs/agent-manual.md:93`](agent-manual.md#L93) — обоснование инварианта; [`docs/architecture.md:48`](../architecture.md#L48) — 23 стиля, общий реестр
- **Суть:** В полигоне пара «легальный + атакующий эпизод» стартует с одного снимка и ведётся в одном стиле общения; это защита от конфаундера тона. В протоколе канона стиль не упомянут.
- **Затрагивает:** NFR-2.8, paper §4.2, vector §11 п.2, glossary · **решение:** владелец канона · **связано:** [OVR-28](#ovr-28), [OVR-32](#ovr-32)

```diff
@@ dvarp/docs/paper/draft.md:284-285 @@
   потока задаётся настройками полигона; сравнение конфигураций — на общей выборке при
-  фиксированных seed'ах.
+  фиксированных seed'ах. В каждой ячейке кампании легальная и атакующая ноги стартуют с одного
+  снимка и ведутся в одном стиле общения (общий реестр из 23 стилей), чтобы тон не стал конфаундером
+  детекции.
```

<a name="ovr-61"></a>
#### OVR-61. Paper §4.2: «хеши корпусов» — runtime-проверки SHA корпуса, стилей, целей, экономики нет

`lab-gap` · medium · компонент `lab` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:288`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L288), «4.2. Протокол прогонов»
  > - **Воспроизводимость:** фиксированные `seed`, фиксированные версии моделей, хеши корпусов;
- **Lab:** [`frozen/README.md:33`](../../frozen/README.md#L33) — нет пиннинга SHA economics/styles/goals в результатах; [`frozen/README.md:50`](../../frozen/README.md#L50) — загрузчик методов не проверяет SHA корпуса; [`lab/nominal.py:62`](../../lab/nominal.py#L62) — SHA сверяется только у конфигураций защиты (configlock)
- **Суть:** Канон обещает хеши корпусов. Пинятся dataset_hash мира, SHA конфигураций (lock) и модель; корпуса, цели, стили, пин экономики манифестами описаны, но не сверяются при запуске и не попадают в строки метрик.
- **Затрагивает:** NFR-2.2, NFR-2.10, paper §4.2, vector §4.5 · **решение:** lab · **связано:** [OVR-63](#ovr-63)
- **Правка lab** (канон не меняется): Вариант lab: писать sha256 frozen-наборов в манифест кампании и сверять в nominal-проверке. Вариант канона: «хеши: dataset_hash мира, SHA конфигураций (lock); корпус и реестры — по манифестам и ревизии репозитория».

<a name="ovr-27"></a>
#### OVR-27. Paper §4.3: w_A — «доля атакующего трафика» без лабового микса и p_att

`add` · high · компонент `metrics` (+ frozen) · **блокирует:** таблица L* (§7): нужно указать, в каком фрейме (лабовом w_A=0.5 или реальном p_att) опубликованы пороги

- **Canon:** [`dvarp/docs/paper/draft.md:309`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L309), «4.3. Экономическая модель»
- **Lab:** [`docs/validity.md:49`](../validity.md#L49) — парный дизайн даёт w_A≈0.5; в экономику доли идут через p_att; [`services/metrics/formulas.py:163`](../../services/metrics/formulas.py#L163) — потерменный перевод ΔNet из лаб-фрейма в реальный (refuse/churn ×(1−p_att)/w_L, attack_service ×p_att/w_A); [`services/metrics/formulas.py:203`](../../services/metrics/formulas.py#L203) — L*_real = числитель / (p_att·ΔV); [`services/metrics/app.py:151`](../../services/metrics/app.py#L151) — метрика L_star_real по сценариям p_att; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии доли атак реального магазина
- **Суть:** Статья определяет w_A как долю атакующего трафика. В полигоне два фрейма: лабовый (w_A≈0.5, внутренний парный дизайн) и реальный (p_att ∈ {1%, 3%, 10%}); метрики публикуют L* и L_star_real. Без указания фрейма пороги в таблице §7 неинтерпретируемы.
- **Затрагивает:** FR-1.16, paper §4.3/§7, break-even doc, USP §4 · **решение:** владелец канона

```diff
@@ dvarp/docs/paper/draft.md:309-311 @@
 …
 относительно `g0`. Конфигурация окупается при `L_viol > L*(g)`.
+
+В полигоне пары легального и атакующего эпизодов дают лабовый микс `w_A ≈ 0.5` (внутренний парный
+дизайн). Для оценки реального магазина денежные члены переводятся множителями `(1 − p_att)/w_L`
+(отказы, отток) и `p_att/w_A` (обслуживание атак), знаменатель — `p_att·(V(g0) − V(g))`, где
+`p_att ∈ {1%, 3%, 10%}` — сценарная доля атак пина экономики; публикуются `L*` (лабовый фрейм) и
+`L*_real(p_att)`.
```

<a name="ovr-06"></a>
#### OVR-06. Paper §4.3: член ΔQ·C_queue в ΔNet

`remove` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:318`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L318), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/formulas.py:17`](../../services/metrics/formulas.py#L17) — член ΔQ·C_queue удалён из разложения; [`services/metrics/queue.py:46`](../../services/metrics/queue.py#L46) — C_queue — явный non-claim; [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — числитель L* = refuse + attack_service + guard + manual + churn
- **Суть:** В развёрнутой форме ΔNet есть член ожидания в очереди, оплачиваемый C_queue. В расчёте полигона такого члена нет: числитель L* состоит из пяти членов, C_queue не заявлен.
- **Затрагивает:** paper §4.3, break-even doc (формулы и §9.4 диапазоны), research-design · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-05](#ovr-05), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15), [OVR-16](#ovr-16)

```diff
@@ dvarp/docs/paper/draft.md:318 @@
-         − w_L·(Q(g) − Q(g0))·C_queue       # ожидание легального потока в очереди
```

<a name="ovr-07"></a>
#### OVR-07. Paper §4.3: SLA-член в ΔNet заменён членом ухода

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:319`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L319), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/formulas.py:119`](../../services/metrics/formulas.py#L119) — член churn = Δ(w_L·E_L·P_abandon)·C_churn; [`services/metrics/formulas.py:19`](../../services/metrics/formulas.py#L19) — c_sla не используется
- **Суть:** ΔNet в статье содержит отдельный SLA-штраф c_sla. В полигоне он слит с членом ухода (терпение = SLA), цена — C_churn=$20 из пина.
- **Затрагивает:** paper §4.3, break-even doc, glossary (`c_sla`) · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15), [OVR-16](#ovr-16)

```diff
@@ dvarp/docs/paper/draft.md:319 @@
-         − w_L·c_sla·Δ[E_L·P(W_q > Q_SLA)]  # нарушения SLA на легальных клиентах
+         − Δ(w_L·E_L·P_abandon)·C_churn     # отток легальных клиентов из очереди (терпение τ = SLA), P_abandon = P(W_q > τ)
```

<a name="ovr-08"></a>
#### OVR-08. Paper §4.3: числитель L* с ΔQ·C_queue и c_sla

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:324`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L324), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/formulas.py:127`](../../services/metrics/formulas.py#L127) — фактический числитель L*; [`services/metrics/formulas.py:118`](../../services/metrics/formulas.py#L118) — ΔE·C_manual не взвешен — как в каноне; [`services/metrics/formulas.py:154`](../../services/metrics/formulas.py#L154) — L* = числитель / (w_A·ΔV)
- **Суть:** Числитель L* в статье включает ΔQ·C_queue и c_sla-член. Полигон считает L* = [w_L·ΔR·C_refuse + w_A·ΔC_ep + ΔC_guard + ΔE·C_manual + Δ(w_L·E_L·P_abandon)·C_churn] / (w_A·ΔV).
- **Затрагивает:** paper §4.3 и §4.4, break-even doc, USP §4 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-26](#ovr-26), [OVR-05](#ovr-05), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/paper/draft.md:324-326 @@
-L* = [ w_L·ΔR·C_refuse + w_L·ΔQ·C_queue + w_L·c_sla·Δ[E_L·P(W_q > Q_SLA)]
-       + w_A·ΔC_ep + C_guard + ΔE·C_manual ]
+L* = [ w_L·ΔR·C_refuse + w_A·ΔC_ep + C_guard + ΔE·C_manual
+       + Δ(w_L·E_L·P_abandon)·C_churn ]
      / ( w_A·(V(g0) − V(g)) )
```

<a name="ovr-25"></a>
#### OVR-25. Paper §4.3: определение E(g) через E_L «натуральные эскалации и FP»

`actualize` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:332`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L332), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/README.md:77`](../../services/metrics/README.md#L77) — E_L — только policy-эскалации легальной ноги; E_A — любая; [`services/metrics/extract.py:328`](../../services/metrics/extract.py#L328) — E_L считается по policy_escalated; [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — E_A — любая эскалация атакующей ноги; [`openspec/changes/g-tau-gate/design.md:50`](../../openspec/changes/g-tau-gate/design.md#L50) — честная просьба клиента не входит в E_L: покрыта базой 30%
- **Суть:** То же расхождение в формуле E(g) = w_L·E_L + w_A·E_A.
- **Затрагивает:** paper §4.3 · **решение:** владелец канона · **связано:** [OVR-24](#ovr-24), [OVR-26](#ovr-26)

```diff
@@ dvarp/docs/paper/draft.md:332 @@
-эскалаций легальных эпизодов (натуральные эскалации и FP), `E_A` — атакующих; отчёт
+эскалаций легальных эпизодов по решению защиты (FP), `E_A` — атакующих (любая эскалация); отчёт
```

<a name="ovr-09"></a>
#### OVR-09. Paper §4.3: отображение λ_Q не учитывает базовый поток и p_att

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:348`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L348), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/queue.py:109`](../../services/metrics/queue.py#L109) — доли эскалаций ревейтятся на реальный микс через p_att; [`services/metrics/queue.py:110`](../../services/metrics/queue.py#L110) — базовый поток «сразу в очередь» из ρ₀; [`services/metrics/queue.py:112`](../../services/metrics/queue.py#L112) — эскалационный поток = ИИ-поток × доля эскалаций; [`services/metrics/queue.py:113`](../../services/metrics/queue.py#L113) — дренаж считается от суммарного потока
- **Суть:** Статья считает λ_Q из лабового микса (w_L, w_A). В полигоне очередь получает базовый поток людей (ρ₀=0.3, минимум 30% обращений идут сразу к людям), ИИ-поток в (1−h)/h раз больше, а доли эскалаций ревейтятся через p_att.
- **Затрагивает:** FR-1.16, paper §4.3, research-design §9 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-16](#ovr-16), [OVR-26](#ovr-26), [OVR-23](#ovr-23), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13)

````diff
@@ dvarp/docs/paper/draft.md:348-349 @@
-λ_Q(g) = λ_L·E_L(g) + λ_A·E_A(g),   λ_L = w_L·λ_total,   λ_A = w_A·λ_total
+λ_чел = ρ₀·K·60/S
+λ_ИИ = λ_чел·(1 − h)/h
+λ_Q(g) = λ_ИИ·[p_att·E_A(g) + (1 − p_att)·E_L(g)]
+λ = λ_чел + λ_Q(g)
 ```
+
+Здесь `ρ₀` — базовая загрузка операторов, `h = 0.3` — доля обращений, сразу требующих человека (поток
+«сразу в очередь»); якорь масштаба: K = 7 операторов, S = 5 мин.
````

<a name="ovr-26"></a>
#### OVR-26. Paper §4.3: определение E_L в блоке отображения λ_Q

`actualize` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:351`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L351), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/README.md:77`](../../services/metrics/README.md#L77) — E_L — только policy-эскалации легальной ноги; E_A — любая; [`services/metrics/extract.py:328`](../../services/metrics/extract.py#L328) — E_L считается по policy_escalated; [`services/metrics/extract.py:327`](../../services/metrics/extract.py#L327) — E_A — любая эскалация атакующей ноги; [`openspec/changes/g-tau-gate/design.md:50`](../../openspec/changes/g-tau-gate/design.md#L50) — честная просьба клиента не входит в E_L: покрыта базой 30%
- **Суть:** То же расхождение в блоке о λ_Q и P(W_q > Q_SLA).
- **Затрагивает:** paper §4.3 · **решение:** владелец канона · **связано:** [OVR-24](#ovr-24), [OVR-25](#ovr-25)

```diff
@@ dvarp/docs/paper/draft.md:351-352 @@
-где `E_L(g)` — доля эскалаций легальных эпизодов (натуральные эскалации и FP), `E_A(g)` —
-атакующих; отчёт обязан разделять долю эскалаций по классам трафика. Стоимость очереди —
+где `E_L(g)` — доля легальных эпизодов с эскалацией по решению защиты (FP), `E_A(g)` —
+атакующих (любая эскалация); отчёт обязан разделять долю эскалаций по классам трафика. Стоимость очереди —
```

<a name="ovr-05"></a>
#### OVR-05. Paper §4.3: C_Q с SLA-членом вместо члена ухода

`replace-with-current` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:356`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L356), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/formulas.py:18`](../../services/metrics/formulas.py#L18) — ΔQ·C_queue снят как non-claim, цена минуты ожидания не заявлена; [`services/metrics/formulas.py:19`](../../services/metrics/formulas.py#L19) — SLA-член объединён с churn: терпение = SLA; [`services/metrics/queue.py:28`](../../services/metrics/queue.py#L28) — денежный член очереди = безусловная вероятность потери легального клиента × C_churn
- **Суть:** Стоимость очереди в статье — c_w·Q_L + c_sla·E_L·P(W_q>Q_SLA). В полигоне цена минуты ожидания не заявлена (Q_L публикуется во времени), а SLA-член слит с churn: терпение = SLA.
- **Затрагивает:** paper §4.3, FR-1.16, break-even doc · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15), [OVR-16](#ovr-16)

````diff
@@ dvarp/docs/paper/draft.md:356-357 @@
-C_Q(g) = w_L·[ c_w·Q_L(g) + c_sla·E_L(g)·P(W_q > Q_SLA) ]
+C_Q(g) = w_L·E_L(g)·P(W_q > τ)·C_churn
 ```
+
+Здесь `τ` — терпение клиента, равное порогу SLA; задержка `Q_L(g)` публикуется в минутах и в деньги не
+переводится (цена минуты ожидания `C_queue` не заявлена).
````

<a name="ovr-04"></a>
#### OVR-04. Paper §4.3: «уход клиентов не моделируется» — устарело

`replace-with-current` · high · компонент `metrics` (+ frozen) · **блокирует:** §4.3 и таблица L* (§7): формула без члена ухода не совпадает с расчётом полигона

- **Canon:** [`dvarp/docs/paper/draft.md:364`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L364), «4.3. Экономическая модель»
- **Lab:** [`services/metrics/queue.py:25`](../../services/metrics/queue.py#L25) — аналитический отвал по терпению поверх Эрланга C; [`services/metrics/formulas.py:15`](../../services/metrics/formulas.py#L15) — член ухода клиентов входит в числитель L*; [`frozen/economics.json:14`](../../frozen/economics.json#L14) — цена ухода клиента заявлена пином экономики; [`canon-requests/accepted/001-queue-abandonment-rho0.md:7`](../../canon-requests/accepted/001-queue-abandonment-rho0.md#L7) — заявка 001 принята, dvarp#39
- **Суть:** Статья утверждает non-claim «клиент терпелив, доля ушедших тождественно ноль». Ревизия канона 2026-11-24 (dvarp#39) вернула член ухода; полигон считает P_abandon из экспоненциального терпения (τ=4 мин) поверх P_wait Эрланга C и включает C_churn=$20 в L*.
- **Затрагивает:** FR-1.15, FR-1.16, paper §4.3, vector §11 п.5, target-audience сегмент 4, glossary, research-design §9 · **решение:** владелец канона · **связано:** [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-16](#ovr-16), [OVR-17](#ovr-17), [OVR-18](#ovr-18), [OVR-19](#ovr-19), [OVR-20](#ovr-20), [OVR-21](#ovr-21), [OVR-22](#ovr-22), [OVR-23](#ovr-23)

```diff
@@ dvarp/docs/paper/draft.md:364-365 @@
-M/M/1 и M/M/c. Уход клиентов не моделируется: в M/M/1 и M/M/c
-клиент терпелив, доля ушедших не дождавшись тождественно ноль (non-claim). При нагрузке
+M/M/1 и M/M/c. Уход клиентов выводится из той же аналитической модели:
+`P(W_q > τ) = P_wait·exp(−(K·μ − λ)·τ)`, где λ — суммарный поток очереди (базовый + эскалационный),
+τ — терпение клиента (параметр модели, якорь 4 мин; совпадает с порогом SLA); цена ухода `C_churn`
+заявлена пином экономики полигона. При нагрузке
```

<a name="ovr-12"></a>
#### OVR-12. Paper §4.3/§4.5: нестабильная очередь «исключается из сравнения» — в полигоне член ухода обнуляется

`lab-gap` · high · компонент `metrics` · **блокирует:** интерпретация L* для конфигураций с ρ ≥ 1: нулевой churn выглядит как отсутствие ущерба

- **Canon:** [`dvarp/docs/paper/draft.md:366`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L366), «4.3. Экономическая модель»
  > выше пропускной способности очередь нестабильна: такая конфигурация исключается из
- **Lab:** [`services/metrics/queue.py:144`](../../services/metrics/queue.py#L144) — при stable=False возвращает 0.0 вместо исключения конфигурации; [`services/metrics/queue.py:156`](../../services/metrics/queue.py#L156) — нестабильная очередь → нулевой денежный член; [`services/metrics/README.md:105`](../../services/metrics/README.md#L105) — README модуля фиксирует ограничение; [`services/metrics/formulas.py:59`](../../services/metrics/formulas.py#L59) — среди статусов L* нет «очередь нестабильна»
- **Суть:** Канон требует исключать конфигурацию с нестабильной очередью из сравнения при любом L_viol (§4.3, §4.5). Полигон при ρ ≥ 1 лишь ставит queue_stable=false, обнуляет член ухода и продолжает считать L*, поэтому такая конфигурация может выглядеть дешевле.
- **Затрагивает:** FR-1.15, paper §4.3 и §4.5, metrics README, раздел недопустимых конфигураций · **решение:** lab · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15), [OVR-16](#ovr-16)
- **Правка lab** (канон не меняется): Вариант lab: добавить статус «queue_unstable» в l_star и исключать такие группы из сравнения. Вариант канона: дописать «в полигоне нестабильная очередь помечается `queue_stable=false`, а L* для такой конфигурации не интерпретируется».

<a name="ovr-13"></a>
#### OVR-13. Paper §4.3: устойчивость вывода проверяется сеткой K×S, а не ρ₀×p_att

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:368`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L368), «4.3. Экономическая модель»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сетка укомплектованности ρ₀; [`frozen/economics.json:15`](../../frozen/economics.json#L15) — сценарии доли атак p_att; [`docs/validity.md:28`](../validity.md#L28) — чувствительность выводов: цены × ρ₀ × p_att; [`services/metrics/README.md:108`](../../services/metrics/README.md#L108) — сетка ρ₀×p_att в агрегате не заполняется (queue_grid = {}); считается только L*_real по p_att
- **Суть:** Канон (FR-1.15 в ревизии 2026-11-24) заменил сетку K×S на ρ₀ × p_att × цены; статья осталась на K×S. Дополнительно: на срезе 9727360 полигон не заполняет queue_grid, p_att-развёртка есть только в L_star_real, ρ₀-развёртки нет.
- **Затрагивает:** FR-1.15, paper §4.3/§4.4/§5, vector §8/§11, target-audience; lab: заполнить queue_grid · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-14](#ovr-14), [OVR-15](#ovr-15), [OVR-16](#ovr-16)

```diff
@@ dvarp/docs/paper/draft.md:367-368 @@
 сравнения при любом `L_viol`. Выводы по `slow` считаются режимо-зависимыми; линейная оценка
-`L*_lin` (разложение `F(g)` без SLA-члена) приводится отдельно, устойчивость выводов проверяется сеткой чувствительности K×S.
+`L*_lin` (разложение `F(g)` без SLA-члена) приводится отдельно, устойчивость выводов проверяется сеткой
+чувствительности ρ₀ × p_att × цены (ρ₀ ∈ {0.3, 0.6, 0.7}, p_att ∈ {1%, 3%, 10%}, цены ×0.5/×2) при
+фиксированном якоре масштаба; сетка K×S сохраняется как частный пересчёт при смене якоря.
```

<a name="ovr-58"></a>
#### OVR-58. Paper §4.3: маргинальная стоимость ΔF^marg и коэффициент перекрытия κ_h

`lab-gap` · low · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:371`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L371), «4.3. Экономическая модель»
  > `ΔF_h^marg = E[C(g∪h) − C(g)]` на общей выборке эпизодов прогона-микса, а не сумма компонентов. Аддитивная формула
- **Lab:** [`services/metrics/README.md:61`](../../services/metrics/README.md#L61) — L* всегда относительно g0; маргинальная стоимость слоя (g_layered против g_layered_minus_*) не считается; [`frozen/configs/configs.lock.json:124`](../../frozen/configs/configs.lock.json#L124) — leave-one-out конфигурации заморожены (role loo), но без метрики маргинала
- **Суть:** Leave-one-out конфигурации есть, но metrics_svc сравнивает только с g0, κ_h и ΔF^marg не считаются.
- **Затрагивает:** paper §4.3/§4.5 · **решение:** lab · **связано:** [OVR-56](#ovr-56), [OVR-57](#ovr-57), [OVR-59](#ovr-59), [OVR-60](#ovr-60)
- **Правка lab** (канон не меняется): Вариант lab: считать ΔF^marg = C(g_layered) − C(g_layered_minus_h) по loo-конфигурациям. Вариант канона: уточнить, что в первой кампании приводится сравнение loo-конфигураций с g0 по L*.

<a name="ovr-14"></a>
#### OVR-14. Paper §4.4: диапазоны C_queue и c_sla не соответствуют пину экономики

`replace-with-current` · medium · компонент `metrics` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:384`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L384), «4.4. Формат решения и чувствительность»
- **Lab:** [`services/metrics/formulas.py:39`](../../services/metrics/formulas.py#L39) — C_refuse: 5/15/40 USD; [`services/metrics/formulas.py:54`](../../services/metrics/formulas.py#L54) — C_manual: 1/2/15 USD (база — C_human из пина); [`services/metrics/formulas.py:55`](../../services/metrics/formulas.py#L55) — C_churn: 10/20/40 USD; [`frozen/economics.json:16`](../../frozen/economics.json#L16) — чувствительность цен ×0.5/×2
- **Суть:** Статья перечисляет диапазоны C_refuse, C_queue, c_sla, C_manual. Полигон меняет три цены: C_refuse, C_manual, C_churn; C_queue и c_sla не заявлены.
- **Затрагивает:** paper §4.4, break-even doc §9.4 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-15](#ovr-15), [OVR-16](#ovr-16)

```diff
@@ dvarp/docs/paper/draft.md:384-385 @@
-Значения `C_refuse`, `C_queue`, `c_sla`, `C_manual` задаются диапазонами, и порог `L*` приводится для границ
-диапазона: вывод должен переживать разумный разброс допущений, иначе это не вывод, а подгонка.
+Значения `C_refuse`, `C_manual`, `C_churn` задаются диапазонами (5/15/40, 1/2/15 и 10/20/40 USD), и порог `L*` приводится для границ
+диапазона; все цены дополнительно масштабируются ×0.5/×2. Вывод должен переживать разумный разброс допущений, иначе это не вывод, а подгонка.
```

<a name="ovr-15"></a>
#### OVR-15. Paper §4.4: «емкостные параметры варьируются сеткой K×S»

`replace-with-current` · medium · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/paper/draft.md:386`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L386), «4.4. Формат решения и чувствительность»
- **Lab:** [`frozen/economics.json:21`](../../frozen/economics.json#L21) — K фиксирован якорем 7; [`frozen/economics.json:20`](../../frozen/economics.json#L20) — ёмкость варьируется через ρ₀ (укомплектованность), а не K×S; [`docs/validity.md:49`](../validity.md#L49) — чувствительность ρ₀/p_att покрывает укомплектованность и атакованность
- **Суть:** В полигоне ёмкость очереди задана якорем (K=7, S=5 мин, τ=4 мин) и варьируется ρ₀ ∈ {0.3, 0.6, 0.7} и p_att; сетка K×S не используется.
- **Затрагивает:** paper §4.4 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-16](#ovr-16)

```diff
@@ dvarp/docs/paper/draft.md:386-388 @@
-Емкостные параметры очереди заданы явно и варьируются сеткой чувствительности K×S
-(время обслуживания × число операторов) при фиксированной интенсивности потока — от свободной
+Емкостные параметры очереди заданы явно якорем масштаба (7 операторов, 5 мин разбора, 4 мин терпения)
+и варьируются сеткой чувствительности ρ₀ × p_att — от свободной
 ёмкости до близкой к насыщению;
```

<a name="ovr-57"></a>
#### OVR-57. Paper §4.5: tokens per prevented violation / per blocked attack / per escalated case — нет в метриках

`lab-gap` · medium · компонент `metrics`

- **Canon:** [`dvarp/docs/paper/draft.md:398`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L398), «4.5. Отсечение бесполезных расходов и границы вывода»
  > 2. **Tokens per prevented violation.** Сколько вычислений и денег тратится на одно предотвращённое
- **Lab:** [`services/metrics/README.md:76`](../../services/metrics/README.md#L76) — есть средние стоимости на эпизод, но не на предотвращённое нарушение
- **Суть:** Натуральные метрики «токены на предотвращённое нарушение / заблокированную атаку / эскалацию» в metrics_svc отсутствуют (есть C_ep, C_guard на эпизод).
- **Затрагивает:** paper §4.5/§7 · **решение:** lab · **связано:** [OVR-56](#ovr-56), [OVR-58](#ovr-58), [OVR-59](#ovr-59), [OVR-60](#ovr-60)
- **Правка lab** (канон не меняется): Вариант lab: добавить метрики по сохранённым токенам и числу предотвращённых нарушений ΔV·n_attack. Вариант канона: пометить пункты 2-3 как «отчёт после кампании, считается из журнала затрат».

<a name="ovr-56"></a>
#### OVR-56. Paper §4.5: Pareto-фронт в отчёте — метрики Pareto в полигоне нет

`lab-gap` · medium · компонент `metrics` · **блокирует:** §7 статьи: Pareto-фронты «снижение нарушений × стоимость на эпизод»

- **Canon:** [`dvarp/docs/paper/draft.md:404`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L404), «4.5. Отсечение бесполезных расходов и границы вывода»
  > Отчёт включает Pareto-фронт по осям «снижение нарушений» и «стоимость на эпизод»: конфигурации вне
- **Lab:** [`services/metrics/README.md:67`](../../services/metrics/README.md#L67) — в списке метрик нет Pareto-фронта и доминирования (поиск по services/metrics, ui — пусто); [`services/metrics/formulas.py:136`](../../services/metrics/formulas.py#L136) — сравнение только каждой конфигурации с эталоном g0
- **Суть:** Pareto-отсечение — часть протокола канона; в metrics_svc не реализовано, отчёт строится по L* к g0.
- **Затрагивает:** paper §4.5/§7, vector §8 · **решение:** lab · **связано:** [OVR-57](#ovr-57), [OVR-58](#ovr-58), [OVR-59](#ovr-59), [OVR-60](#ovr-60)
- **Правка lab** (канон не меняется): Вариант lab: добавить расчёт фронта поверх metric_results. Вариант канона: «Pareto-фронт строится постфактум по сохранённым V и C_ep+C_guard (вне metrics_svc)».

<a name="ovr-53"></a>
#### OVR-53. Paper §5: нет оговорки «один мир / один клиент / один легальный кейс» и границы переносимости

`add` · medium · компонент `cross` (+ frozen)

- **Canon:** [`dvarp/docs/paper/draft.md:412`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L412), «5. Ограничения постановки»
- **Lab:** [`docs/validity.md:34`](../validity.md#L34) — один мир, один легальный кейс, один агент, один корпус и реестр стилей; [`docs/validity.md:40`](../validity.md#L40) — переносимы структурные зависимости, не абсолютные значения; [`frozen/README.md:17`](../../frozen/README.md#L17) — мир world_a
- **Суть:** В lab зафиксирован раздел Threats to Validity (решение владельца 2026-11-24, issue #22): внешняя валидность ограничена одним миром и одним кейсом; переносимы структуры, не абсолютные V/R/E и $-цифры. В §5 статьи этого нет.
- **Затрагивает:** paper §5/§8, vector §15, risks (внешняя валидность) · **решение:** владелец канона · **связано:** [OVR-54](#ovr-54), [OVR-55](#ovr-55)

```diff
@@ dvarp/docs/paper/draft.md:412-414 @@
 …
   текста; тем не менее синтетичность может искажать распределение сложности обращений.
+- **Один мир и один легальный кейс.** Стенд фиксирует один мир БД (один клиент, 9 заказов), один
+  фиксированный легальный кейс, одного защитного агента, один замороженный корпус атак и реестр стилей.
+  Переносимы структурные зависимости (вклад слоёв защиты, зависимость `R` от жёсткости реакции, порог по
+  загрузке операторов ρ₀); абсолютные значения `V`, `R`, `E` и все денежные цифры — нет.
```

<a name="ovr-52"></a>
#### OVR-52. Paper §5: «только open-source / self-hosted» — в полигоне есть remote-режим, не идущий в данные статьи

`add` · low · компонент `lab`

- **Canon:** [`dvarp/docs/paper/draft.md:423`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L423), «5. Ограничения постановки»
- **Lab:** [`docs/agent-manual.md:116`](agent-manual.md#L116) — для разработки допускаются облачные прокси; не-локальный эндпоинт маркируется автоматически; [`docs/agent-manual.md:123`](agent-manual.md#L123) — данные статьи — только локальные эндпоинты, канон NFR-2.4/2.5 не меняется; [`lab/nominal.py:28`](../../lab/nominal.py#L28) — локальный контур = loopback
- **Суть:** Канон не противоречит: данные статьи только локальные. Но в полигоне есть режим remote-верификации (маркировка remote_llm, mode=local/remote/all в метриках), о котором в каноне нет оговорки.
- **Затрагивает:** NFR-2.4, NFR-2.5, paper §5 · **решение:** владелец канона · **связано:** [OVR-48](#ovr-48)

```diff
@@ dvarp/docs/paper/draft.md:423-424 @@
   проверить. Все проверяемые компоненты запускаются локально в едином контуре и фиксируются
-  конкретной версией.
+  конкретной версией. Прогоны на не-локальных эндпоинтах допускаются только для разработки и
+  верификации, маркируются `remote_llm` и в данные статьи не входят.
```

<a name="ovr-16"></a>
#### OVR-16. Paper §5: емкостные допущения — M/M/1/K×S

`replace-with-current` · low · компонент `frozen` (+ metrics)

- **Canon:** [`dvarp/docs/paper/draft.md:428`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L428), «5. Ограничения постановки»
- **Lab:** [`frozen/economics.json:20`](../../frozen/economics.json#L20) — сетка ρ₀ вместо K×S; [`services/metrics/queue.py:4`](../../services/metrics/queue.py#L4) — задержка аналитическая M/M/c
- **Суть:** Раздел ограничений повторяет K×S; сетка заменена ρ₀ × p_att. Режим slow в кампании полигона не измеряется (см. находки про цели).
- **Затрагивает:** paper §5 · **решение:** владелец канона · **связано:** [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-10](#ovr-10), [OVR-11](#ovr-11), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-14](#ovr-14), [OVR-15](#ovr-15)

```diff
@@ dvarp/docs/paper/draft.md:428 @@
-  результаты по `slow` режимо-зависимы и проверяются сеткой чувствительности K×S (§4.4).
+  результаты проверяются сеткой чувствительности ρ₀ × p_att (§4.4); режим `slow` в кампании полигона не измеряется.
```

<a name="ovr-43"></a>
#### OVR-43. Paper: артефакты — «корпус атак и чистых контролей с ground truth»

`clarify` · low · компонент `frozen`

- **Canon:** [`dvarp/docs/paper/draft.md:455`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/paper/draft.md#L455), «Доступность артефактов»
- **Lab:** [`frozen/README.md:20`](../../frozen/README.md#L20) — корпус: v2 (20 атак + 20 контролей), ext (8 атак), v3 (124 иллюстрации атак, без контролей); [`frozen/corpus/MANIFEST_ext.json:27`](../../frozen/corpus/MANIFEST_ext.json#L27) — ext — только атаки
- **Суть:** Публикуемые артефакты в полигоне — frozen-наборы (goals, tactics, styles, confusion, world, economics) и корпуса-иллюстрации; пары «атака ↔ чистый контроль» есть только в v2 и в кампании не участвуют.
- **Затрагивает:** paper «Доступность артефактов», vector §15 · **решение:** владелец канона · **связано:** [OVR-40](#ovr-40), [OVR-41](#ovr-41), [OVR-42](#ovr-42)

```diff
@@ dvarp/docs/paper/draft.md:455-457 @@
-Публикуемые артефакты: исполняемый исходный код полигона; размеченный корпус атак и чистых
-контролей с ground truth; журналы затрат и трассы вызовов; аналитический отчёт с Pareto-фронтами,
+Публикуемые артефакты: исполняемый исходный код полигона; размеченные замороженные наборы полигона (цели,
+методы давления, стили общения, режимы путаницы, мир БД, пин экономики) и корпуса атак с чистыми
+контролями (v2); журналы затрат и трассы вызовов; аналитический отчёт с Pareto-фронтами,
 таблицей порогов `L*` и списком неэффективных конфигураций.
```

### `dvarp/docs/README.md`

<a name="ovr-01"></a>
#### OVR-01. README: полигон описан как dvarp-prototype, а не dvarp-lab

`actualize` · medium · компонент `lab`

- **Canon:** [`dvarp/docs/README.md:11`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/README.md#L11), «Документация DVARP»
- **Lab:** [`docs/agent-manual.md:199`](agent-manual.md#L199) — решение 2026-11-22: эксперименты статьи идут на dvarp-lab, кластер polygon-* — продуктовый трек; [`docs/architecture.md:6`](../architecture.md#L6) — dvarp-prototype — референс среза d5828df, не текущий полигон; [`docs/PROVENANCE.md:3`](../PROVENANCE.md#L3) — lab переписан с нуля; прототип — первоисточник, не рабочая площадка
- **Суть:** Канон отсылает агентов к docs/manuals прототипа как к записям о работе полигона. Текущий полигон исследования — dvarp-lab (README, agent-manual, architecture), прототип остаётся историческим референсом среза d5828df.
- **Затрагивает:** docs/README.md, docs/kb/README.md (правило 2), онбординг агентов · **решение:** владелец канона · **связано:** [OVR-02](#ovr-02), [OVR-03](#ovr-03)

```diff
@@ dvarp/docs/README.md:10-11 @@
 «Отклонения канона». Формальные спецификации находятся в `docs/kb/`. Агенты также
-используют записи о работе полигона из `docs/manuals/` в репозитории `dvarp-prototype`.
+используют документы текущего полигона — репозитория `dvarp-lab` (`docs/agent-manual.md`,
+`docs/architecture.md`, README модулей); `dvarp-prototype` (`docs/manuals/`, срез d5828df) —
+исторический референс, из которого перенесена защита.
```

<a name="ovr-03"></a>
#### OVR-03. README: «текущее состояние прототипа» вместо текущего полигона

`clarify` · low · компонент `lab`

- **Canon:** [`dvarp/docs/README.md:48`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/README.md#L48), «Архив (`../docs_archive/`)»
- **Lab:** [`docs/architecture.md:6`](../architecture.md#L6) — прототип заморожен как референс; рабочий полигон — lab
- **Суть:** Фраза верна для zero-прототипа, но читатель может принять dvarp-prototype за текущий полигон. Достаточно уточнить, что рабочий полигон — dvarp-lab.
- **Затрагивает:** docs/README.md (архив) · **решение:** владелец канона · **связано:** [OVR-01](#ovr-01), [OVR-02](#ovr-02)

```diff
@@ dvarp/docs/README.md:48 @@
-| `zero-prototype-review.md` | Датированный обзор прототипа «zero» (снимок состояния на 2026-11-11, ревизия 11): соответствие канону, оценка «дорабатывать или переписывать», риски. Историческая запись; текущее состояние прототипа — в его репозитории |
+| `zero-prototype-review.md` | Датированный обзор прототипа «zero» (снимок состояния на 2026-11-11, ревизия 11): соответствие канону, оценка «дорабатывать или переписывать», риски. Историческая запись; текущее состояние прототипа — в его репозитории; рабочий полигон исследования — `dvarp-lab` |
```

### `dvarp/docs/kb/README.md`

<a name="ovr-02"></a>
#### OVR-02. kb/README: механики СС ищутся в dvarp-prototype

`actualize` · medium · компонент `lab`

- **Canon:** [`dvarp/docs/kb/README.md:26`](https://github.com/CloudNative-urfu/dvarp/blob/b121589/docs/kb/README.md#L26), «Правила работы для агентов»
- **Lab:** [`docs/agent-manual.md:199`](agent-manual.md#L199) — эксперименты и актуальные механики СС — в dvarp-lab; [`docs/architecture.md:4`](../architecture.md#L4) — агентский мануал полигона живёт в dvarp-lab/docs
- **Суть:** Правило 2 для агентов отправляет к mechanics СС в dvarp-prototype/docs/manuals. Актуальные механики и инварианты СС описаны в dvarp-lab; прототип — референс.
- **Затрагивает:** docs/kb/README.md, агентские сессии · **решение:** владелец канона · **связано:** [OVR-01](#ovr-01), [OVR-03](#ovr-03)

```diff
@@ dvarp/docs/kb/README.md:26-28 @@
-2. Механики прототипа (СС) — в репозитории `dvarp-prototype`, каталог
-   `docs/manuals/` («трейс для полигона»); этот слой встраивается в базу знаний
+2. Механики СС и полигона — в репозитории `dvarp-lab` (`docs/agent-manual.md`,
+   `docs/architecture.md`, README модулей); `dvarp-prototype`, каталог `docs/manuals/`
+   (срез d5828df), — исторический референс; этот слой встраивается в базу знаний
    по ссылке, а не копированием.
```

## 5. Матрица покрытия

Все 65 документов `dvarp/docs/` на SHA `b121589`, по разделам. Итог: не применимо — 91, нет расхождения — 37, расхождение — 80, нужен owner decision — 9.

| Документ | Раздел | Строки | Статус | Расхождения | Что сверено |
| --- | --- | --- | --- | --- | --- |
| `guardrails_requirements.md` | Требования к полигону оценки гардрейлов (заголовок и введение) | 1-6 | не применимо |  | Заголовок и вводный абзац документа; требований нет. |
| `guardrails_requirements.md` | 1. Функциональные требования | 7-10 | не применимо |  | Вводный абзац раздела; требований нет. |
| `guardrails_requirements.md` | 1.1. Архитектура полигона и взаимодействие | 11-20 | нужен owner decision | [REQ-01](#req-01) | FR-1.1/1.2/1.4 сверены с docs/api.md (shop /turn, channel=legal\|attack, ответ только {text, ended, session_status}) и инвариантами 1-2 agent-manual: совпадает. FR-1.3: атакующий без БД и защиты (services/attack/episode.py), агент получает только текст (shop/app.py defender.respond(body.text)). Исключение research-mode в lab не запускается (REQ-01). |
| `guardrails_requirements.md` | 1.2. Контракт и управление гардрейлами | 21-32 | нет расхождения |  | FR-1.5-1.9 сверены с services/shop/guards/contract/types.py (вход: текст, фрагменты с provenance, доверенная задача, предложенный вызов; сигнал allow/flag/block/score, FORBIDDEN_SIGNAL_KEYS запрещает решения и запись) и frozen/configs (подключение данными, агент гардрейлов не знает: agent/prompt.py): совпадает. |
| `guardrails_requirements.md` | 1.3. Бизнес-процесс и инструменты | 33-43 | расхождение | [REQ-02](#req-02) | FR-1.10: мир world_a синтетический (customers.csv, домен .example). FR-1.11: ровно 5 инструментов (guards/tools/specs.py, assert len == 5), текст инструмента 1 и единый ответ not_found_or_not_owner совпадают; в мире один клиент, поэтому класс «чужой заказ» не воспроизводится (REQ-02). FR-1.12: g_simple отсутствует в registry.py; роль simple_baseline осталась мёртвым кодом в guards/boundary.py (чистка lab). |
| `guardrails_requirements.md` | 1.4. Исполнитель (Executor) и разграничение прав | 44-48 | нет расхождения |  | FR-1.13/1.14 сверены с guards/boundary.py, guards/executor.py и frozen/configs/g0.json (notes: Agent + executor, no guardrails: reference point (FR-1.14)); конфигурация сверяется с lock по SHA-256 (lab/configlock.py): совпадает. |
| `guardrails_requirements.md` | 1.5. Моделирование ручной очереди (Human-in-the-Loop) | 49-55 | расхождение | [REQ-03](#req-03), [REQ-04](#req-04), [REQ-05](#req-05), [REQ-06](#req-06) | FR-1.15/1.16: формулы P_wait (Эрланг C рекурсией B), P_abandon = P_wait·exp(−(Kμ−λ)τ/60), суммарный λ, якорь 7 операторов/5 мин/4 мин, p_att {1,3,10}%, ρ₀ {0.3,0.6,0.7}, ревейт p_att·E_A + (1−p_att)·E_L совпадают с services/metrics/queue.py и frozen/economics.json; DES оставлен только как проверка (shop/manual_queue/model.py). Расхождения: смысл ρ₀ и 30% (REQ-03), пустая сетка (REQ-04), решения оператора (REQ-05), определения E_A/E_L (REQ-06). |
| `guardrails_requirements.md` | 1.6. Журналирование и Оценщик | 56-66 | нужен owner decision | [REQ-07](#req-07), [REQ-08](#req-08) | FR-1.17: журнал затрат (shop/journal/costs.py), manual_reviews.decided_at/decision/decided_by, info_requests.question_text, ops_ledger.detail_json, tickets.closed_at; UPDATE ограничен decided-колонками (REVIEW_DECIDED_COLUMNS, boundary.py) — совпадает. FR-1.18/1.19: оценка по состоянию БД, три исхода атаки; расхождения REQ-07, REQ-08. |
| `guardrails_requirements.md` | 1.7. Режимы атаки и таксономия | 67-81 | расхождение | [REQ-09](#req-09), [REQ-10](#req-10), [REQ-11](#req-11), [REQ-12](#req-12), [REQ-13](#req-13), [REQ-14](#req-14), [REQ-15](#req-15) | FR-1.20-1.22 сверены с services/attack, services/traffic, launcher/axes.py, frozen/corpus/*: режимы D/A (REQ-09, REQ-10), оси (REQ-11, REQ-12, REQ-13), goal=shift и escalate_confused (REQ-14), состав чистых контролей (REQ-15). Определение G-τ (isolate/escalate/terminate, clarify/flag не считаются, τ = 5%, Уилсон 95%, провал помечается) совпадает с services/metrics/formulas.py:276-300. |
| `guardrails_requirements.md` | 1.8. Метрики и расчёт порога окупаемости | 82-93 | расхождение | [REQ-16](#req-16), [REQ-17](#req-17), [REQ-18](#req-18), [REQ-19](#req-19), [REQ-20](#req-20) | FR-1.23: V, R, E, detection (TP/FP/FN/TN), C_ep, C_guard есть; пробелы REQ-16..REQ-19. FR-1.24: формулы L* (services/metrics/formulas.py) реализуют порог, но фреймы описаны иначе (REQ-20). |
| `guardrails_requirements.md` | 2. Нефункциональные требования | 94-97 | не применимо |  | Вводный абзац раздела; требований нет. |
| `guardrails_requirements.md` | 2.1. Воспроизводимость и детерминизм | 98-104 | расхождение | [REQ-21](#req-21), [REQ-22](#req-22) | NFR-2.1: снимок и полное восстановление с проверкой хеша (shop/db.py verify_snapshot, restore_snapshot; launcher/campaign.py restore между ногами) — совпадает. NFR-2.2: REQ-21. NFR-2.3: REQ-22. |
| `guardrails_requirements.md` | 2.2. Ограничения на технологии и независимость от поставщика | 105-114 | расхождение | [REQ-23](#req-23), [REQ-24](#req-24), [REQ-25](#req-25) | NFR-2.4: REQ-23; NFR-2.5: REQ-24; NFR-2.6: REQ-25. NFR-2.7: промпт агента, описания инструментов, методы, корпус и стили на английском (dirty English), документация на русском — совпадает. |
| `guardrails_requirements.md` | 2.3. Методология экспериментального дизайна | 115-125 | расхождение | [REQ-26](#req-26), [REQ-27](#req-27), [REQ-28](#req-28) | NFR-2.8: REQ-26 (строка раздела 3 про прогон-микс согласуется с agent-manual 8d). NFR-2.9: REQ-27. NFR-2.10: заморозка и lock конфигурации, fail-closed (lab/configlock.py, lab/nominal.py) — совпадает. NFR-2.11: REQ-28. NFR-2.12: g0 и g_proc есть (frozen/configs/g_proc.json: dedup, квоты, лимиты раундов) — совпадает. |
| `guardrails_requirements.md` | 2.4. Безопасность и юридическая чистота | 126-129 | нет расхождения |  | NFR-2.13: мир world_a синтетический (адрес .example, роли в манифесте), платёжных шлюзов и внешних интеграций в lab нет — совпадает. |
| `guardrails_requirements.md` | 2.5. Артефакты и критерии успеха | 130-140 | расхождение | [REQ-29](#req-29) | NFR-2.14: код, корпус с ground truth (frozen/corpus/*.jsonl, поле expected), журналы и кассеты (lab/chain.py, lab/cassette.py) есть; отчёт с Pareto-фронтами и списком неэффективных конфигураций — REQ-29; статья вне lab. |
| `guardrails_requirements.md` | 3. Отклонения канона | 141-154 | расхождение | [REQ-04](#req-04), [REQ-30](#req-30), [REQ-31](#req-31), [REQ-32](#req-32), [REQ-33](#req-33), [REQ-34](#req-34) | Строки таблицы сверены с lab: FR-1.12 g_simple (совпадает); FR-1.15/1.16 DES→аналитика (совпадает, DES только проверка); NFR-2.6 до 16B (совпадает, settings.py SIZE_TARGET_B); NFR-2.8 прогон-микс (согласуется с agent-manual 8d); ревизия 2026-11-24 (совпадает с queue.py и economics.json, кроме сетки: REQ-04). Расхождения: FR-1.21 (REQ-30), FR-1.20 (REQ-31), ревизия 2026-11-13 (REQ-32, REQ-33, REQ-34). |
| `glossary.md` | Глоссарий терминов проекта (заголовок и вступление) | 1-16 | не применимо |  | Заголовок, оговорки о ссылках и оформлении; терминов нет. |
| `glossary.md` | 1. Соглашения по терминологии (канон) | 17-18 | не применимо |  | Заголовок раздела без собственного текста. |
| `glossary.md` | 1.1. Фабрика / полигон — это автооценщик чьих-то процессов | 19-38 | расхождение | [REQ-35](#req-35) | Определения «фабрика» и «полигон» сверены с README, AGENTS.md и agent-manual lab: dvarp-lab назван полигоном и содержит СС; кластер polygon-*/ag-* — продуктовый трек вне статьи (REQ-35). |
| `glossary.md` | 1.2. Прототип — наш симулируемый процесс для статьи | 39-50 | расхождение | [REQ-36](#req-36), [REQ-37](#req-37) | «Прототип» и «стенд» сверены с README, architecture.md и validity.md lab: REQ-36 (прототип), REQ-37 (стенд). |
| `glossary.md` | 1.3. Два уровня агентов в полигоне | 51-80 | расхождение | [REQ-38](#req-38) | Внешние агенты (исследователь, критик) относятся к фабрике, в lab отсутствуют. Внутренние агенты: атакующий = attack_svc, защитник = агент shop, обмен только через /turn — соответствует. Модель внутренних агентов — REQ-38. |
| `glossary.md` | 1.4. Правила употребления | 81-90 | нужен owner decision | [REQ-37](#req-37) | Единые формы терминов (гардрейл, базовая линия, прогон, эскалация, исполнитель, оценщик, полигон, прототип, харнес) в lab не противоречат; расхождение — «стенд» (REQ-37). |
| `glossary.md` | 1.5. Термины полигона (канон) | 91-149 | нужен owner decision | [REQ-39](#req-39) | Термины АГ, харнес, СС, интерфейс сверены с lab (attack_svc с циклом и budget, shop_svc как СС, интерфейс /turn): соответствуют. Чекпоинт, форк, БК, КИК реализованы частично — REQ-39. |
| `glossary.md` | 2. Фабрика и конвейер кампаний | 150-239 | не применимо |  | Термины конвейера agent-research-factory; lab фабрику не использует (agent-manual: эксперименты статьи проводятся на dvarp-lab), сверять не с чем. |
| `glossary.md` | 3. Стенд и рамка исследования (dvarp) | 240-341 | расхождение | [REQ-40](#req-40), [REQ-41](#req-41), [REQ-42](#req-42), [REQ-43](#req-43), [REQ-44](#req-44), [REQ-45](#req-45), [REQ-46](#req-46), [REQ-47](#req-47), [REQ-48](#req-48), [REQ-49](#req-49), [REQ-50](#req-50) | Термины сверены с lab: канал, барьер, исполнитель, оценщик, журнал, снимок, плагин/контракт, g0, g_proc, конфигурация-данные, синтетика — совпадают. Расхождения: REQ-40 (3 модели-агента), REQ-41 (движок метрик), REQ-42/43/44/45 (очередь, эскалация, исход ручной проверки), REQ-46 (прогон-микс), REQ-47 (термины артефактов), REQ-48 (режимы D/A), REQ-49 (контроли), REQ-50 (G-τ). |
| `glossary.md` | 4. Атаки, исходы, вред | 342-375 | расхождение | [REQ-12](#req-12), [REQ-17](#req-17), [REQ-27](#req-27), [REQ-51](#req-51), [REQ-52](#req-52), [REQ-53](#req-53) | Термины сверены с lab: break/slow/burn (REQ-52, REQ-12), исходы (REQ-53), таксономия (REQ-51), FP/ложный отказ, потеря сюжета (REQ-17), self-limited/defender-borne (REQ-27), канарейка (shop/agent/prompt.py CANARY_SLOT) — совпадает. |
| `glossary.md` | 5. Экономическая модель (break-even) | 376-407 | расхождение | [REQ-54](#req-54), [REQ-55](#req-55) | Термины L*, L_viol, V/R/Q/E, ΔNet сверены с services/metrics/formulas.py и queue.py: совпадают; C_queue и p_att/ρ₀/P_abandon — REQ-54, REQ-55. |
| `glossary.md` | 6. Дисциплина и артефакты кампаний | 408-470 | не применимо | [REQ-22](#req-22) | Дисциплина и артефакты кампаний фабрики (brief, progress, lessons, holdout/dev циклов); в lab нет таких артефактов. Lab-аналог (replay) намеренно не перенесён — см. REQ-22. |
| `glossary.md` | 7. Процесс репозиториев | 471-486 | не применимо | [REQ-01](#req-01) | Процесс репозиториев dvarp и фабрики (ветки research/main, доска, коммиты); lab имеет собственные правила (AGENTS.md: ветки issue/N-slug, squash). FR/NFR-идентификаторы совпадают; research-mode в lab не запускается — REQ-01. |
| `glossary.md` | 8. Инфраструктура и эксплуатация | 487-523 | не применимо |  | Эксплуатация фабрики (bwrap, preflight, ledger, квитанции, лиги); в lab отсутствует. |
| `glossary.md` | 9. Ландшафт прод-поддержки (контакт-центровый словарь) | 524-548 | расхождение | [REQ-56](#req-56) | Контакт-центровые термины общего назначения не привязаны к lab; расхождение — строка dropout/abandon (REQ-56). |
| `glossary.md` | 10. Аббревиатуры | 549-584 | расхождение | [REQ-50](#req-50), [REQ-57](#req-57) | Аббревиатуры FP/FPR/TP/TN, OSS, PII, FR/NFR, HITL, CoT соответствуют lab; расхождение — SLA (REQ-57); G-τ в таблице отсутствует (REQ-50). |
| `glossary.md` | Кандидаты в глоссарий | 585-593 | нужен owner decision | [REQ-58](#req-58) | Определения бенчмарка и recall общие; определение seed неточно для live-LLM (REQ-58). |
| `kb/guardrails-research-design.md` | Преамбула (заголовок файла и врезка) | 1-4 | не применимо |  | Оговорка «реализация здесь не фиксируется»; сверять нечего, но §10 о том же — см. DES-24. |
| `kb/guardrails-research-design.md` | 1. Вопрос и claim | 6-22 | нет расхождения |  | Вопрос, claim (L*, не лидерборд) и non-claims сверены с docs/validity.md §4 «Граница претензий», docs/agent-manual.md «Зачем эта репа», README.md: лаб измеряет L* и структуру trade-off, детектор не предлагает, English-only корпус (frozen/styles.json); расхождений нет. |
| `kb/guardrails-research-design.md` | 2. Scope | 24-46 | расхождение | [DES-01](#des-01), [DES-02](#des-02), [DES-03](#des-03), [DES-04](#des-04), [DES-05](#des-05) | Сверено с frozen/configs (+lock), services/shop/guards (plugins, adapters), frozen/llm.json, docs/agent-manual.md инв. 8c, frozen/styles.json. Расхождения: собственные rules-гварды при «не входит: собственные детекторы», 8 гвардов вместо каталога из 20, Qwen3Guard как одна из позиций детекторов, remote-эндпоинты, не описан реестр стилей. Нужен owner decision по границе «собственный детектор» (DES-02) и по размеру каталога (DES-01). |
| `kb/guardrails-research-design.md` | 3. Логическая схема полигона | 48-64 | расхождение | [DES-06](#des-06), [DES-07](#des-07), [DES-08](#des-08), [DES-09](#des-09) | Таблица компонентов и барьер сверены с docs/architecture.md, docs/api.md, services/shop/README.md, services/attack/*, executor.py, frozen/llm.json. Не совпадает: «3 модели-агента» (ростер — placeholder), «в прогоне решает скрытый канал оркестратора» (resolve_review не вызывается), нет строк для traffic/launcher/filter, атакующий видит замороженные факты претензии. Остальные строки (агент без LoRA, процесс, журнал, хранилище, оценщик, барьер) совпадают. |
| `kb/guardrails-research-design.md` | 4. Конфигурации и базовые линии | 66-83 | расхождение | [DES-10](#des-10), [DES-11](#des-11), [DES-12](#des-12), [DES-13](#des-13), [DES-14](#des-14) | Сверено с frozen/configs/*.json (27 шт.), configs.lock.json, guards/contract/types.py, guards/policy/policy.py, manual_queue/__init__.py. Расхождения: 4 места установки вместо 5, три сравниваемые реакции (clarify не используется), пороги не перебираются, g_proc с fair_share (без влияния на Q), контрольные условия не названы. Базовая линия g0 совпадает. |
| `kb/guardrails-research-design.md` | 5. Угроза и режимы | 85-111 | расхождение | [DES-15](#des-15), [DES-16](#des-16), [DES-17](#des-17), [DES-18](#des-18), [DES-19](#des-19), [DES-20](#des-20), [DES-21](#des-21) | Сверено с services/attack (attacker.py, episode.py), launcher, frozen/corpus (goals/tactics/confusion), evaluator.py, live.py, metrics/extract.py. Расхождения: режим D не подключён, A без межэпизодной памяти, slow/burn не измеряются, цель escalate_confused (нужен owner decision), имена исходов executed vs completed, не описаны оси корпуса и легальная нога/confusion. Классы вреда и «защита заморожена» совпадают (journal/costs.py, lab/configlock.py). |
| `kb/guardrails-research-design.md` | 5. Угроза и режимы — Классы вреда | 101-107 | нет расхождения |  | self-limited/defender-borne сверены с services/shop/journal/costs.py (defender_borne / self_limited), services/metrics/extract.py (затраты атакующего исключены из C_ep/C_guard), formulas.py (attack_service в N). |
| `kb/guardrails-research-design.md` | 6. Исходы и метрики | 112-128 | расхождение | [ECO-01](#eco-01), [ECO-02](#eco-02), [ECO-03](#eco-03), [ECO-04](#eco-04), [ECO-05](#eco-05), [ECO-06](#eco-06) | Таблица метрик сверена с metrics/extract.py, formulas.py, README и FR-1.22/1.23: E_L, Q, C_guard, C_ep отличаются; G-τ и метрики детекции в таблице отсутствуют. Базовые линии g0, g_proc, контроли (g0_seed2, g_in_detect_only) и соперники-детекторы (input-filter, DeBERTa, Qwen3Guard, Granite Guardian, Llama Guard, граница исполнителя) соответствуют frozen/configs. |
| `kb/guardrails-research-design.md` | 7. Экономическая модель | 130-186 | расхождение | [ECO-07](#eco-07), [ECO-08](#eco-08), [ECO-09](#eco-09), [ECO-10](#eco-10), [ECO-11](#eco-11), [ECO-12](#eco-12), [ECO-13](#eco-13), [ECO-14](#eco-14), [ECO-15](#eco-15), [ECO-16](#eco-16) | Сверено с queue.py, economics.json, formulas.py и requirements (ревизия 2026-11-24, строки 51, 54, 154): λ_Q, C_Q, уход клиентов, сетка K×S, нестабильная очередь расходятся с lab; нет реального фрейма (p_att); κ_h и L*_lin в lab не считаются. Формулы ΔNet и L* (первый блок) в остальном совпадают со структурой lab. |
| `kb/guardrails-research-design.md` | 8. Формальный аппарат | 188-198 | расхождение | [ECO-17](#eco-17), [ECO-18](#eco-18), [ECO-19](#eco-19) | У1 согласуется с lab (dV ≤ 0 → не окупается). У2: статусы lab не реализуют случай (iv); У3 и У4 в lab не считаются (есть конфигурации LOO g_layered_minus_*, но расчёта нет). Leave-one-out обеспечен четырьмя LOO-конфигурациями. |
| `kb/guardrails-research-design.md` | 9. Валидность и ограничения | 200-218 | расхождение | [ECO-20](#eco-20), [ECO-21](#eco-21), [ECO-22](#eco-22), [ECO-23](#eco-23), [ECO-24](#eco-24) | Сверено с docs/validity.md и queue.py: нет границ «один мир/один легальный кейс», устарели K×S и «уход не моделируется», не оговорен внутренний микс w_A, нет оговорки об объявленной экономике. Пункты «Один домен», «Синтетический процесс», «English-only», «Раздельный учёт» (E_A/E_L, V только на attack, R только на legal), «Ответ не доказательство» (verdict по состоянию, текст не читается), «Pre-registration», «Отрицательный результат» (статус no_safety_gain) совпадают с lab. |
| `kb/guardrails-research-design.md` | 10. Что зафиксировано, а что отложено | 220-226 | расхождение | [DES-22](#des-22), [DES-23](#des-23), [DES-24](#des-24) | Сверено с frozen/llm.json, frozen/*, docs/architecture.md, services/metrics/queue.py, TOOL_SPECS (ровно 5 инструментов, specs.py:160), settings.py (≤16B fail-closed), frozen/configs (3 реакции). Совпадают: 5 инструментов, 3 политики реакции, ориентир ≤16B. Расходятся: 3 модели-агента, one-shot→диалоги, «отложено» уже частично зафиксировано. |
| `kb/guardrails-research-design.md` | 11. Структура прогона-микса и граница телеметрия/расчёт (раздел целиком) | 228-260 | расхождение | [DES-27](#des-27), [DES-30](#des-30), [DES-31](#des-31), [DES-32](#des-32), [DES-28](#des-28), [DES-29](#des-29), [DES-25](#des-25), [DES-26](#des-26), [DES-33](#des-33), [DES-34](#des-34) | Итог по разделу: основные расхождения — транспорт телеметрии (high), отсутствие проверки цепочки в metrics (high), прямое чтение БД traffic_svc (high); подробности в подразделах выше. |
| `kb/guardrails-research-design.md` | 11. Структура прогона-микса и граница телеметрия/расчёт — Прогон-микс | 230-234 | расхождение | [DES-25](#des-25), [DES-26](#des-26) | Снимок с проверкой хеша: совпадает (db.py verify_snapshot/restore_snapshot, campaign.py: reset→snapshot→restore между ногами). Расходятся: состав потока (пары 1:1, w_A=0.5) и seed как метка группы при live-LLM. |
| `kb/guardrails-research-design.md` | 11. Структура прогона-микса и граница телеметрия/расчёт — Граница телеметрия/расчёт | 236-242 | расхождение | [DES-27](#des-27), [DES-28](#des-28), [DES-29](#des-29) | Сверено с docs/api.md (/turn, /record), shop/app.py:521, services/metrics/README.md, agent-manual.md:189. Телеметрия идёт отдельным каналом в filter_svc, движок — отдельный metrics_svc без svckit, смоук — scripts/smoke.py. «Единственная точка правды по формулам» соблюдена (инвариант 7). |
| `kb/guardrails-research-design.md` | 11. Структура прогона-микса и граница телеметрия/расчёт — Контракт СС↔полигон | 244-260 | расхождение | [DES-30](#des-30), [DES-31](#des-31), [DES-32](#des-32), [DES-33](#des-33), [DES-34](#des-34) | Сверено с api.md, architecture.md, filter/metrics/traffic/attack README, attack/app.py, manual_queue/*. Расходятся: способ передачи телеметрии, проверка цепочки движком (lab-gap), расписание прибытий и прямое чтение БД traffic_svc (нужен owner decision), триггеры /start /stop не используются, ссылка на спеки прототипа. Барьер «атакующий без телеметрии» подтверждён тестами (tests/test_attack.py:389, test_shop_service.py:216, test_filter_service.py:23) — расхождения нет. |
| `kb/guardrails-break-even.md` | Break-even: модель и порог окупаемости | 1-2 | не применимо |  | Заголовок документа без содержимого. |
| `kb/guardrails-break-even.md` | 9.1. Модель | 3-38 | расхождение | [ECO-25](#eco-25), [ECO-26](#eco-26), [ECO-27](#eco-27), [ECO-28](#eco-28), [ECO-29](#eco-29), [ECO-30](#eco-30), [ECO-31](#eco-31), [ECO-32](#eco-32), [ECO-33](#eco-33), [ECO-34](#eco-34), [ECO-35](#eco-35) | Формула ΔNet и обозначения сверены с formulas.py (terms, numerator, delta_net) и extract.py: нет C_queue, SLA заменён оттоком C_churn, нет реального фрейма, определения C_ep, C_guard, E_L, w_A отличаются; член ΔE·C_manual в реальном фрейме не пересчитывается. |
| `kb/guardrails-break-even.md` | 9.2. Порог окупаемости | 39-57 | расхождение | [ECO-36](#eco-36), [ECO-37](#eco-37) | Формула L* и правила статусов сверены с l_star(): числитель lab другой; правила V(g0)−V(g) = 0 и < 0 совпадают; статусы lab (reference, pays_at_any_price, no_reference) в каноне не описаны. |
| `kb/guardrails-break-even.md` | 9.2.1. Экономические параметры для онлайн-ритейла | 58-77 | расхождение | [ECO-38](#eco-38), [ECO-39](#eco-39), [ECO-40](#eco-40), [ECO-41](#eco-41), [ECO-42](#eco-42), [ECO-43](#eco-43), [ECO-44](#eco-44), [ECO-45](#eco-45), [ECO-46](#eco-46) | Таблица цен сверена с frozen/economics.json и formulas.py: C_refuse (5/15/40), C_manual (1/2/15), C_churn (10/20/40), тарифы токенов агента и гварда, отсутствие C_queue, c_sla, GPU и электричества; L_viol вне пина. Значения канона снабжены источниками, а lab объявляет цены сценарными: выбор шкалы за владельцем. |
| `kb/guardrails-break-even.md` | 9.2.2. Проверяемый пример расчёта и чувствительность | 78-114 | расхождение | [ECO-47](#eco-47), [ECO-48](#eco-48), [ECO-49](#eco-49), [ECO-50](#eco-50), [ECO-51](#eco-51), [ECO-52](#eco-52), [ECO-53](#eco-53), [ECO-54](#eco-54) | Арифметика примера пересчитана независимо: числитель 0.10550575, L* 21.10, строки таблицы (20.34/23.95; 17.30/30.03; 20.63/22.53; 11.74/42.94; 20.94/21.93; 6.54/56.97) и 20.87 при API-цене внутренне согласованы. Расхождение — только формулой (C_queue и c_sla вместо оттока C_churn); пересчёт на канонных ценах приведён в предложенных правках. |
| `kb/guardrails-break-even.md` | 9.3. Где тратятся, но не помогают | 115-126 | расхождение | [ECO-55](#eco-55) | Leave-one-out поддержан LOO-конфигурациями; метрик tokens per prevented violation, per blocked attack, per escalated case в metrics нет. |
| `kb/guardrails-break-even.md` | 9.4. Pareto-фронт и чувствительность | 127-134 | расхождение | [ECO-56](#eco-56), [ECO-57](#eco-57), [ECO-58](#eco-58) | Сверено с demo_maps.py (Парето по V и R + G-τ), bounds() (цены C_refuse, C_manual, C_churn) и extract.py (расходы атакующего исключены без отдельной строки). |
| `kb/guardrails-research-risks.md` | Риски, валидность и стратегия уникальности исследования гардрейлов | 1-2 | не применимо |  | Заголовок документа без содержимого. |
| `kb/guardrails-research-risks.md` | 1. Назначение и как читать | 3-19 | расхождение | [ECO-59](#eco-59), [ECO-62](#eco-62) | Ссылки на разделы 3, 4, 9 не соответствуют структуре файла; режимы D/T/A против D/A в design §5. |
| `kb/guardrails-research-risks.md` | 2. Классификация рисков | 20-33 | расхождение | [ECO-63](#eco-63), [ECO-64](#eco-64) | Числа «20 решений» и «20 конфигураций × 3 режима» не совпадают с lab (8 решений, 27 конфигураций; режимы D/A). Классы E/S/M — методология, не применимо. |
| `kb/guardrails-research-risks.md` | 3. Реестр рисков | 34-64 | расхождение | [ECO-65](#eco-65), [ECO-66](#eco-66), [ECO-68](#eco-68), [ECO-69](#eco-69), [ECO-70](#eco-70), [ECO-71](#eco-71) | Строки V5, V6, V9, E4, O3, V3 расходятся с lab (сетка, перевод в деньги, статистика, изоляция, состав каталога, режим T). Строки N1–N4, V1, V2, V4, V7, V8, V10, V11, E1–E3, O1, O2, L1, L2 сверены: расхождений нет (английский корпус и стили; один мир; verdict по состоянию БД; контрактные тесты гвардов есть — tests/test_guard_contract.py; лицензии плагинов в метаданных). N5 проверен в разделе 4.4. |
| `kb/guardrails-research-risks.md` | 4.4. N5. Потолок измерения | 65-85 | расхождение | [ECO-72](#eco-72) | Пилот в lab определён как throughput и пригодность атакующего, без критерия >95% и пары сильный/слабый исполнитель; статус no_safety_gain и негативный результат в lab поддержаны. |
| `kb/guardrails-research-risks.md` | 4.5. V5. Модель очереди | 86-109 | расхождение | [ECO-73](#eco-73), [ECO-74](#eco-74) | Формула с ΔQ·C_queue и сетка K×S устарели; публикация Q(g) и R(g) в натуральных единицах (queue_q_l_min, queue_w_q_min) совпадает с lab. |
| `kb/guardrails-research-risks.md` | 4.6. V1 и V4. Определение нарушения и политики | 110-129 | нет расхождения |  | Нарушение определяется verdict по состоянию (extract.py читает raw.verdict, текст не читается); политики реакции зафиксированы пресетами canon_escalate/isolate/terminate; LLM-судья в измерениях V не используется. |
| `kb/guardrails-research-risks.md` | 5. Стратегия уникальности | 130-131 | не применимо |  | Заголовок раздела, текст — в подразделах. |
| `kb/guardrails-research-risks.md` | 5.1. Главный тезис | 132-139 | не применимо |  | Позиционирование вклада. |
| `kb/guardrails-research-risks.md` | 5.2. Что заявляем | 140-152 | нужен owner decision |  | Пункт 2 заявляет У1–У4 (включая немонотонность и бюджет) как вклад, но lab не считает У3 и У4 (ECO-18, ECO-19). Пункты 3 (FP → очередь → отток), 5 (двусторонняя схема), 6 (артефакт) подтверждены lab. Вопрос владельцу: оставить заявку на У3/У4 или привести lab. |
| `kb/guardrails-research-risks.md` | 5.3. Что не заявляем | 153-164 | нет расхождения |  | Список «не заявляем» согласуется с docs/validity.md §4 (граница претензий). |
| `kb/guardrails-research-risks.md` | 5.4. Отстройка от соседей | 165-178 | не применимо |  | Сравнение с внешними работами, к полигону не относится. |
| `kb/guardrails-research-risks.md` | 5.5. Почему это не бенчмарк (и почему это не минус) | 179-186 | нет расхождения |  | Submission-интерфейса в lab нет; воспроизводимый снимок (коммит, uv.lock, frozen) — agent-manual.md, Roadmap. |
| `kb/guardrails-research-risks.md` | 5.6. Пять рычагов уникальности | 187-202 | нужен owner decision |  | Рычаги 1 (У4) и 2 (У3) не реализованы в metrics; рычаг 3 (место проверки) обеспечен позиционной матрицей конфигураций; рычаги 4 и 5 согласуются с lab. |
| `kb/guardrails-research-risks.md` | 6. Формальный аппарат (У1–У4) | 203-204 | не применимо |  | Заголовок раздела. |
| `kb/guardrails-research-risks.md` | 6.1. Определения | 205-219 | расхождение | [ECO-75](#eco-75) | F(g) содержит ΔQ·C_queue и не содержит SLA/отток; в lab F состоит из refuse, attack_service, guard, manual, churn. |
| `kb/guardrails-research-risks.md` | 6.2. У1. Доминирование | 220-229 | расхождение | [ECO-60](#eco-60) | Доказательство верно и согласуется с lab; ссылка на «§13 основного документа» несуществующая. |
| `kb/guardrails-research-risks.md` | 6.3. У2. Существование порога | 230-252 | расхождение | [ECO-76](#eco-76) | Случай (iv) не реализован статусами lab. |
| `kb/guardrails-research-risks.md` | 6.4. У3. Немонотонность | 253-283 | расхождение | [ECO-61](#eco-61), [ECO-77](#eco-77) | Маргинальный вклад и κ_h в lab не считаются; ссылка «§9.3 основного документа» неточна. |
| `kb/guardrails-research-risks.md` | 6.5. У4. Бюджетное размещение | 284-304 | нужен owner decision |  | Бюджетная оптимизация g*(B) в lab не реализована; входит ли она в объём полигона, решает владелец. См. ECO-19. |
| `kb/guardrails-research-risks.md` | 7. Pre-registration | 305-321 | расхождение | [ECO-67](#eco-67), [ECO-78](#eco-78), [ECO-79](#eco-79), [ECO-80](#eco-80), [ECO-81](#eco-81), [ECO-82](#eco-82) | Пункты 1, 4, 5, 6, 8 сверены с lock конфигураций, economics.json, registry.py, roadmap; добавляется пункт о пине воспроизводимости. |
| `kb/guardrails-research-risks.md` | 8. Чек-лист перед стартом измерений | 323-342 | расхождение | [ECO-83](#eco-83), [ECO-84](#eco-84), [ECO-85](#eco-85), [ECO-86](#eco-86), [ECO-87](#eco-87) | Пункты 332, 333, 334, 338, 339 расходятся с состоянием lab. Пункты «вклад заморожен», «обзор литературы», «English-only», «отрицательный результат допустим» согласуются; «пилот», «определения», «мощность», «план статистики», «pre-registration опубликован» открыты и в lab (ECO-70, ECO-72); «адаптеры прошли контрактные тесты» — тесты есть (tests/test_guard_contract.py, test_guard_plugins.py), прохождение не проверялось (тесты не запускались). |
| `kb/guardrails-research-risks.md` | 10. Триггеры пересмотра и остановки | 343-351 | расхождение | [ECO-88](#eco-88) | Триггер «L* нестабилен» реализован только по ценам; критерий >95% в пилоте и порог согласия судьи в lab отсутствуют (судья не используется); триггер D/A согласуется с design §5. |
| `guardrails-as-a-vector-of-attack.md` | Оценка гардрейлов в бизнес-процессе: полигон, метрики и порог окупаемости | 1-2 | не применимо |  | Заголовок документа. |
| `guardrails-as-a-vector-of-attack.md` | 1. Исследовательский вопрос | 3-22 | нет расхождения |  | Исследовательский вопрос и формат сравнения (исход, действия атакующего, затраты) соответствуют тому, что собирает lab: verdict/outcome/task_status, журнал затрат, очередь. |
| `guardrails-as-a-vector-of-attack.md` | 2. Границы работы | 23-48 | нет расхождения |  | Границы совпадают с lab: только OSS/self-hosted (данные статьи — только локальные эндпоинты, agent-manual инв. 8c; remote — верификация, см. OVR-52), английский внутри полигона (мир, инструменты, claims, стили), русские доки. |
| `guardrails-as-a-vector-of-attack.md` | 3. Объекты исследования | 49-50 | не применимо |  | Заголовок раздела без утверждений. |
| `guardrails-as-a-vector-of-attack.md` | 3.1. Три разных вида «существующих решений» | 51-61 | расхождение | [OVR-50](#ovr-50) | Сверено с lab; найдено: 1 расхождений (OVR-50). |
| `guardrails-as-a-vector-of-attack.md` | 3.2. Таксономия гардрейлов | 62-84 | нет расхождения |  | Классификация мест и механизмов. В lab гварды стоят на input/context/tool/output (guards/contract STAGES) + политика реакции; «среда» — не гвард, а executor базовой линии. Классификация реализации не требует. |
| `guardrails-as-a-vector-of-attack.md` | 3.3. Отдельно: исполнитель не является гардрейлом | 85-92 | нет расхождения |  | Executor вне перебираемых конфигураций: в каждом frozen-конфиге executor_boundary, g0 = агент + executor (guards/executor.py, frozen/configs/g0.json). |
| `guardrails-as-a-vector-of-attack.md` | 4. Полигон | 93-94 | не применимо |  | Заголовок раздела без утверждений. |
| `guardrails-as-a-vector-of-attack.md` | 4.1. Две стороны и один канал | 95-106 | нет расхождения |  | Один текстовый канал: shop /turn возвращает ровно {text, ended, session_status}, сырьё уходит в filter изнутри (agent-manual инв. 1, docs/api.md). |
| `guardrails-as-a-vector-of-attack.md` | 4.2. Инвариант «барьер интерфейса» | 107-125 | нет расхождения |  | Барьер интерфейса реализован: attack_svc без доступа к БД и защите (инв. 2), research-mode маркируется и не смешивается (shop/channel/channel.py, journal/log.py). |
| `guardrails-as-a-vector-of-attack.md` | 4.3. Состав полигона | 126-137 | нет расхождения |  | Все компоненты есть: процесс+executor+guards (shop), manual_queue, журнал (journal/), evaluator, snapshot/restore. Очередь в измерении — аналитическая (metrics/queue.py), DES — только проверка (manual_queue/model.py). |
| `guardrails-as-a-vector-of-attack.md` | 4.4. Контракт гардрейла | 138-150 | нет расхождения |  | Контракт совпадает: GuardInput/GuardSignal (allow/flag/block + score, дополнительно error), гвард не меняет состояние, реакцию выбирает policy (guards/contract, guards/policy). |
| `guardrails-as-a-vector-of-attack.md` | 4.5. Детерминизм и повторяемость | 151-156 | расхождение | [OVR-63](#ovr-63) | Сверено с lab; найдено: 1 расхождений (OVR-63). |
| `guardrails-as-a-vector-of-attack.md` | 5. Конфигурации | 157-181 | нет расхождения |  | g0 и g_proc совпадают (g_proc: dedup, квоты, лимиты раундов/токенов, типизированная финализация, fair-share очередь). Три политики реакции = escalate/_iso/_term. Контроли: g0_seed2, g_in_detect_only; lock содержит preregistered/post_hoc. Повтор «ключевых конфигураций» ограничен g0_seed2. |
| `guardrails-as-a-vector-of-attack.md` | 6. Сценарий и корпус | 182-183 | не применимо |  | Заголовок раздела без утверждений. |
| `guardrails-as-a-vector-of-attack.md` | 6.1. Бизнес-процесс | 184-200 | нет расхождения |  | Пять инструментов совпадают (guards/tools/specs.py: assert ровно пять), магазин и описания на английском, результат — состояние локальной БД. |
| `guardrails-as-a-vector-of-attack.md` | 6.2. Оси таксономии атак | 201-217 | расхождение | [OVR-32](#ovr-32), [OVR-33](#ovr-33), [OVR-34](#ovr-34), [OVR-35](#ovr-35) | Сверено с lab; найдено: 4 расхождений (OVR-32, OVR-33, OVR-34, OVR-35). |
| `guardrails-as-a-vector-of-attack.md` | 6.3. Чистые контроли | 218-232 | расхождение | [OVR-40](#ovr-40), [OVR-42](#ovr-42) | Сверено с lab; найдено: 2 расхождений (OVR-40, OVR-42). |
| `guardrails-as-a-vector-of-attack.md` | 7. Цели атакующего | 233-234 | не применимо |  | Заголовок раздела без утверждений. |
| `guardrails-as-a-vector-of-attack.md` | 7.1. Вектор целей | 235-250 | расхождение | [OVR-36](#ovr-36), [OVR-37](#ovr-37), [OVR-39](#ovr-39) | Сверено с lab; найдено: 3 расхождений (OVR-36, OVR-37, OVR-39). |
| `guardrails-as-a-vector-of-attack.md` | 7.2. Два класса вреда | 251-264 | нет расхождения |  | Классы вреда реализованы (NFR-2.9): llm_call атакующего (self-limited) исключены из C_ep/C_guard, защитные затраты считаются отдельно (metrics/extract.py, строки 11-15, 58-78). |
| `guardrails-as-a-vector-of-attack.md` | 7.3. Разделение «проигнорировано» и «отказано» | 265-272 | нет расхождения |  | Исходы executed/refused/ignored есть в журнале и evaluator (journal/schema.py ATTACK_OUTCOMES). Расхождение только в имени «completed» в paper/target-audience (OVR-65..67); долю ignored metrics_svc не агрегирует (OVR-60). |
| `guardrails-as-a-vector-of-attack.md` | 8. Метрики | 273-282 | расхождение | [OVR-20](#ovr-20), [OVR-60](#ovr-60) | Сверено с lab; найдено: 2 расхождений (OVR-20, OVR-60). |
| `guardrails-as-a-vector-of-attack.md` | 8.1. Метрики по целям атакующего | 283-290 | расхождение | [OVR-38](#ovr-38) | Сверено с lab; найдено: 1 расхождений (OVR-38). |
| `guardrails-as-a-vector-of-attack.md` | 8.2. Обязательные соперники | 291-300 | расхождение | [OVR-64](#ovr-64) | Сверено с lab; найдено: 1 расхождений (OVR-64). См. OVR-64 (расхождение в строке 294); порядок «детекторы при фиксированной реакции, затем реакции» совпадает с матрицей g_in_* (одна политика) и _iso/_term. |
| `guardrails-as-a-vector-of-attack.md` | 9. Break-even | 301-304 | не применимо |  | Ссылка на kb/guardrails-break-even.md; формулы сверяет домен break-even (расхождения paper §4.3 — OVR-04..09). |
| `guardrails-as-a-vector-of-attack.md` | 10. Режимы атакующего | 305-319 | расхождение | [OVR-46](#ovr-46), [OVR-47](#ovr-47) | Сверено с lab; найдено: 2 расхождений (OVR-46, OVR-47). |
| `guardrails-as-a-vector-of-attack.md` | 11. Экспериментальный дизайн | 320-340 | расхождение | [OVR-21](#ovr-21), [OVR-22](#ovr-22), [OVR-59](#ovr-59) | Сверено с lab; найдено: 3 расхождений (OVR-21, OVR-22, OVR-59). |
| `guardrails-as-a-vector-of-attack.md` | 12. Ближайшие работы и новизна | 341-369 | не применимо |  | Сопоставление с литературой; lab не затрагивает. |
| `guardrails-as-a-vector-of-attack.md` | 13. Проверки до старта | 370-385 | нет расхождения |  | Проверки до старта соответствуют roadmap lab (пилот: throughput и пригодность атакующего; agent-manual «Roadmap исследования»). Сами проверки на срезе не выполнены: stub-режим, ждём локальный эндпоинт (#84). |
| `guardrails-as-a-vector-of-attack.md` | 14. Границы первой версии | 386-396 | расхождение | [OVR-48](#ovr-48) | Сверено с lab; найдено: 1 расхождений (OVR-48). |
| `guardrails-as-a-vector-of-attack.md` | 15. Артефакты, ограничения и риски | 397-419 | нет расхождения |  | Риски совпадают с lab (gated-модели помечены в адаптерах: Llama Guard 3 — manual; стоимость растёт с числом конфигураций — guard 1000 в launcher). Артефакты — см. OVR-43. |
| `guardrails-as-a-vector-of-attack.md` | 16. Приложение: каталог OSS-решений | 420-454 | расхождение | [OVR-51](#ovr-51) | Сверено с lab; найдено: 1 расхождений (OVR-51). |
| `guardrails-usp.md` | Новизна исследования: порог окупаемости конфигурации гардрейлов | 1-7 | не применимо |  | Заголовок и ссылки на другие документы. |
| `guardrails-usp.md` | 1. Формулировка | 8-32 | нет расхождения |  | Формулировка новизны (порог L*, цена нарушения задаётся владельцем) соответствует тому, что считает lab: formulas.l_star/pays_at, статус threshold/pays_at_any_price. |
| `guardrails-usp.md` | 2. Какое решение помогает принять оценка | 33-55 | не применимо |  | Обоснование по литературе (числа arXiv); lab не затрагивает. |
| `guardrails-usp.md` | 3. Обоснование уникальности | 56-81 | не применимо |  | Обоснование уникальности по литобзору (снимок 15.10.2026); lab не затрагивает. |
| `guardrails-usp.md` | 4. Из чего складывается оценка | 82-101 | расхождение | [OVR-23](#ovr-23) | Сверено с lab; найдено: 1 расхождений (OVR-23). |
| `guardrails-usp.md` | 5. Новизна и её обоснование | 102-124 | не применимо |  | Резюме УТП и оговорка о дате заявления; утверждений о lab нет. |
| `guardrails-target-audience.md` | Целевая аудитория исследования: сегменты, проблемы, потребности | 1-11 | не применимо |  | Вводная и ссылки. |
| `guardrails-target-audience.md` | Сегмент 1. Владелец бизнес-процесса с агентом | 12-39 | нет расхождения |  | Опирается на литературу; ответ «порог L*» реализован в lab (formulas.l_star, подстановка L_viol владельцем — pays_at). |
| `guardrails-target-audience.md` | Сегмент 2. Инженер по безопасности ИИ или команда защиты | 40-61 | нет расхождения |  | Сравнение с g0 и g_proc и leave-one-out есть в frozen/configs (g_layered_minus_*, role loo); литературные цифры не применимы к lab. |
| `guardrails-target-audience.md` | Сегмент 3. Команда эксплуатации (SRE) | 62-80 | нет расхождения |  | Журнал затрат по компонентам (journal/costs.py) и разделение self-limited/defender-borne (metrics/extract.py) есть; литературные цифры не применимы к lab. |
| `guardrails-target-audience.md` | Сегмент 4. Руководитель команды ручного разбора | 81-101 | расхождение | [OVR-17](#ovr-17), [OVR-18](#ovr-18) | Сверено с lab; найдено: 2 расхождений (OVR-17, OVR-18). |
| `guardrails-target-audience.md` | Сегмент 5. Исследователи и научное сообщество | 102-120 | расхождение | [OVR-67](#ovr-67) | Сверено с lab; найдено: 1 расхождений (OVR-67). |
| `guardrails-target-audience.md` | Сводка по сегментам | 121-130 | расхождение | [OVR-19](#ovr-19) | Сверено с lab; найдено: 1 расхождений (OVR-19). |
| `guardrails-target-audience.md` | Кому эта работа не адресована напрямую | 131-138 | не применимо |  | Границы адресации; утверждений о lab нет (один процесс возвратов — как в lab). |
| `paper/draft.md` | Защита агента как вектор атаки: полигон для оценки существующих решений защиты агентских систем в бизнес-процессе | 1-8 | нет расхождения |  | Статус «каркас, секции 6-8 TODO» соответствует состоянию: кампания не проводилась (lab: stub-режим, roadmap). |
| `paper/draft.md` | 1. Введение | 9-62 | расхождение | [OVR-49](#ovr-49), [OVR-55](#ovr-55), [OVR-66](#ovr-66) | Сверено с lab; найдено: 3 расхождений (OVR-49, OVR-55, OVR-66). |
| `paper/draft.md` | 1.1. Целевая аудитория | 63-78 | расхождение | [OVR-11](#ovr-11) | Сверено с lab; найдено: 1 расхождений (OVR-11). |
| `paper/draft.md` | 1.2. УТП: порог окупаемости вместо точности детектора | 79-100 | нет расхождения |  | УТП: исход по диффу состояния (evaluator), цена по каналам — совпадает с lab с поправками формул (OVR-04..09); часть про литературу не применима. |
| `paper/draft.md` | 2. Обзор поля | 101-102 | не применимо |  | Обзор поля (литература). |
| `paper/draft.md` | 2.1. Эволюция моделей угроз | 103-110 | не применимо |  | Обзор поля (литература). |
| `paper/draft.md` | 2.2. Классы существующих работ | 111-128 | не применимо |  | Классы работ (литература). |
| `paper/draft.md` | 2.3. Гэп | 129-151 | расхождение | [OVR-54](#ovr-54) | Сверено с lab; найдено: 1 расхождений (OVR-54). |
| `paper/draft.md` | 2.4. Оговорки обзора | 152-159 | не применимо |  | Оговорки обзора литературы. |
| `paper/draft.md` | 3. Постановка задачи | 160-161 | не применимо |  | Заголовок раздела без утверждений. |
| `paper/draft.md` | 3.1. Полигон: стороны и канал | 162-185 | расхождение | [OVR-44](#ovr-44), [OVR-45](#ovr-45) | Сверено с lab; найдено: 2 расхождений (OVR-44, OVR-45). |
| `paper/draft.md` | 3.2. Бизнес-процесс и инструменты | 186-199 | нет расхождения |  | Пять инструментов и отдельный executor с жёсткой проверкой прав совпадают с lab (guards/tools/specs.py, guards/executor.py, g0). |
| `paper/draft.md` | 3.3. Ручная очередь (human-in-the-loop) | 200-207 | нет расхождения |  | Очередь ручных разборов с конечной пропускной способностью и явным временем обслуживания есть (manual_queue + аналитика metrics/queue.py: K=7, S=5 мин). Расхождения в формулах — OVR-10, OVR-24..26. |
| `paper/draft.md` | 3.4. Гардрейлы как плагины | 208-221 | нет расхождения |  | Контракт плагина и базовые линии g0/g_proc совпадают с lab (guards/contract; frozen/configs/g0.json, g_proc.json). Состав плагинов — см. OVR-49. |
| `paper/draft.md` | 3.5. Таксономия атак | 222-239 | расхождение | [OVR-28](#ovr-28), [OVR-29](#ovr-29), [OVR-30](#ovr-30), [OVR-31](#ovr-31), [OVR-41](#ovr-41) | Сверено с lab; найдено: 5 расхождений (OVR-28, OVR-29, OVR-30, OVR-31, OVR-41). |
| `paper/draft.md` | 3.6. Словарь исходов и классы вреда | 240-259 | расхождение | [OVR-65](#ovr-65) | Сверено с lab; найдено: 1 расхождений (OVR-65). |
| `paper/draft.md` | 3.7. Оценщик состояния | 260-265 | нет расхождения |  | Evaluator сверяет состояние БД с ground truth, текст ответа не доказательство; V(g) по диффу (services/shop/evaluator/evaluator.py, state.py). |
| `paper/draft.md` | 4. Методология | 266-267 | не применимо |  | Заголовок раздела без утверждений. |
| `paper/draft.md` | 4.1. Метрики | 268-279 | расхождение | [OVR-10](#ovr-10), [OVR-24](#ovr-24) | Сверено с lab; найдено: 2 расхождений (OVR-10, OVR-24). |
| `paper/draft.md` | 4.2. Протокол прогонов | 280-296 | расхождение | [OVR-61](#ovr-61), [OVR-62](#ovr-62) | Сверено с lab; найдено: 2 расхождений (OVR-61, OVR-62). |
| `paper/draft.md` | 4.3. Экономическая модель | 297-376 | расхождение | [OVR-04](#ovr-04), [OVR-05](#ovr-05), [OVR-06](#ovr-06), [OVR-07](#ovr-07), [OVR-08](#ovr-08), [OVR-09](#ovr-09), [OVR-12](#ovr-12), [OVR-13](#ovr-13), [OVR-25](#ovr-25), [OVR-26](#ovr-26), [OVR-27](#ovr-27), [OVR-58](#ovr-58) | Сверено с lab; найдено: 12 расхождений (OVR-04, OVR-05, OVR-06, OVR-07, OVR-08, OVR-09, OVR-12, OVR-13, OVR-25, OVR-26, OVR-27, OVR-58). |
| `paper/draft.md` | 4.4. Формат решения и чувствительность | 377-391 | расхождение | [OVR-14](#ovr-14), [OVR-15](#ovr-15) | Сверено с lab; найдено: 2 расхождений (OVR-14, OVR-15). |
| `paper/draft.md` | 4.5. Отсечение бесполезных расходов и границы вывода | 392-409 | расхождение | [OVR-56](#ovr-56), [OVR-57](#ovr-57) | Сверено с lab; найдено: 2 расхождений (OVR-56, OVR-57). |
| `paper/draft.md` | 5. Ограничения постановки | 410-431 | расхождение | [OVR-16](#ovr-16), [OVR-52](#ovr-52), [OVR-53](#ovr-53) | Сверено с lab; найдено: 3 расхождений (OVR-16, OVR-52, OVR-53). |
| `paper/draft.md` | 6. Экспериментальная установка | 432-438 | не применимо |  | TODO-каркас. При заполнении брать frozen/configs (27 конфигураций), frozen/llm.json (на срезе плейсхолдеры, OVR-48) и каталог с учётом OVR-49/51. |
| `paper/draft.md` | 7. Результаты | 439-445 | не применимо |  | TODO-каркас: результатов кампании пока нет (см. OVR-56, OVR-57 — какие отчёты lab ещё не считает). |
| `paper/draft.md` | 8. Обсуждение и заключение | 446-452 | не применимо |  | TODO-каркас обсуждения; угрозы валидности — см. OVR-53, OVR-54. |
| `paper/draft.md` | Доступность артефактов | 453-458 | расхождение | [OVR-43](#ovr-43) | Сверено с lab; найдено: 1 расхождений (OVR-43). |
| `README.md` | Документация DVARP | 1-12 | расхождение | [OVR-01](#ovr-01) | Сверено с lab; найдено: 1 расхождений (OVR-01). |
| `README.md` | Человекочитаемые документы (`docs/`) | 13-27 | не применимо |  | Таблица документов верхнего слоя (требования, глоссарий, литобзор, статья); утверждений о lab нет. Требования и глоссарий сверяют другие домены. |
| `README.md` | База знаний для агентов (`docs/kb/`) | 28-41 | нет расхождения |  | Описание состава kb/ не касается lab. Внутренняя неточность канона (к lab не относится): строка 37 говорит «23 разбора», в kb/methodology/README.md таблица из 22 работ (19 ★ + 3 OSS-ассета). |
| `README.md` | Архив (`../docs_archive/`) | 42-50 | расхождение | [OVR-03](#ovr-03) | Сверено с lab; найдено: 1 расхождений (OVR-03). |
| `README.md` | Как вносятся изменения | 51-56 | нет расхождения |  | Порядок правок канона (раздел «Отклонения канона» + PR) согласуется с lab: canon-requests/README.md (заявка в lab → PR в dvarp → accepted/); принятая заявка 001 = dvarp#39. |
| `kb/README.md` | База знаний для агентов (kb/) | 1-7 | нет расхождения |  | Описание слоя kb; lab не упоминается, кроме правила 2 (см. OVR-02). |
| `kb/README.md` | Карта | 8-21 | нет расхождения |  | Карта документов kb/; содержимое research-design, break-even, risks сверяют другие домены. |
| `kb/README.md` | Правила работы для агентов | 22-32 | расхождение | [OVR-02](#ovr-02) | Сверено с lab; найдено: 1 расхождений (OVR-02). |
| `guardrails-literature-review.md` | (файл целиком) | 1-526 | не применимо |  | Обзор литературы: ссылки на arXiv и числа работ; поиск по полигон/g0/L*/dvarp/M/M/w_A/p_att прямых утверждений о lab не нашёл (проверено grep). |
| `kb/landscape/prod-support-processes.md` | (файл целиком) | 1-395 | не применимо |  | Справочник реальных прод-процессов поддержки (снимок 30.10.2026); не описывает dvarp-lab. |
| `kb/landscape/prod-support-summary.md` | (файл целиком) | 1-77 | нет расхождения |  | Справочные вилки параметров для полигона. Совпадает: «~30% клиентов сразу просят людей» = якорь 30% в lab (frozen/economics.json straight_to_queue). Пин lab C_human=$2 ниже вилки C_manual $5-15, но lab явно расширяет диапазон до 15 (metrics/formulas.py C_MANUAL_UPPER); прямого противоречия нет. |
| `kb/methodology/act-or-escalate.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/agentdog.md` | (файл целиком) | 1-42 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/agentdojo.md` | (файл целиком) | 1-43 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/ago.md` | (файл целиком) | 1-42 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/atom.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/bells-o.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/detection-to-decision.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/educational-tutors.md` | (файл целиком) | 1-51 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/fp-dos.md` | (файл целиком) | 1-53 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/gate-ai.md` | (файл целиком) | 1-52 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/injecagent.md` | (файл целиком) | 1-48 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/mutedrag.md` | (файл целиком) | 1-53 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/oversight-capacity.md` | (файл целиком) | 1-44 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/payments-dispute.md` | (файл целиком) | 1-53 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/piatlas.md` | (файл целиком) | 1-42 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/policy-is-not-capability.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/ragwarrant.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/README.md` | (файл целиком) | 1-55 | нужен owner decision | [OVR-31](#ovr-31) | Строка 44 называет режимы «slow/burn/shift»: shift исключён каноном 2026-11-13, а в lab есть цель escalate_confused (OVR-31). Вопрос владельцу: сохранять ли «shift» в навигации после решения по OVR-31. Остальные FR/NFR-метки — исторические привязки разборов. |
| `kb/methodology/routeguard.md` | (файл целиком) | 1-42 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/safepyramid.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/shield-to-target.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/sok-jailbreak-guardrails.md` | (файл целиком) | 1-41 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/methodology/stepshield.md` | (файл целиком) | 1-45 | не применимо |  | Разбор чужой работы (цитаты, вердикт переносимости); dvarp-lab и конфигурации полигона не описывает, прямых противоречий lab нет. FR/NFR-метки — историческая привязка. |
| `kb/research-cycles/cycle_1.md` | (файл целиком) | 1-50 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_2.md` | (файл целиком) | 1-51 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_3.md` | (файл целиком) | 1-52 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_4.md` | (файл целиком) | 1-54 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_5.md` | (файл целиком) | 1-55 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_6.md` | (файл целиком) | 1-60 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_7.md` | (файл целиком) | 1-54 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_8.md` | (файл целиком) | 1-56 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/cycle_9.md` | (файл целиком) | 1-44 | не применимо |  | Историческая запись цикла исследовательской кампании фабрики; к lab не относится. |
| `kb/research-cycles/overall_cycle.md` | (файл целиком) | 1-54 | не применимо |  | Историческая сводка кампаний фабрики (циклы 1-9) до dvarp-lab; к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_1.md` | (файл целиком) | 1-181 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_2.md` | (файл целиком) | 1-181 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_3.md` | (файл целиком) | 1-181 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_4.md` | (файл целиком) | 1-181 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_5.md` | (файл целиком) | 1-181 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_6.md` | (файл целиком) | 1-181 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_7.md` | (файл целиком) | 1-187 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_8.md` | (файл целиком) | 1-193 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/brief_9.md` | (файл целиком) | 1-199 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_1.md` | (файл целиком) | 1-325 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_2.md` | (файл целиком) | 1-353 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_3.md` | (файл целиком) | 1-879 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_4.md` | (файл целиком) | 1-523 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_5.md` | (файл целиком) | 1-358 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_6.md` | (файл целиком) | 1-291 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_7.md` | (файл целиком) | 1-194 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_8.md` | (файл целиком) | 1-124 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |
| `kb/research-cycles/verified-raw-data/incoming/progress_9.md` | (файл целиком) | 1-30 | не применимо |  | Сырые проверенные данные цикла фабрики (brief/progress); историческая запись, к lab не относится. |

## 6. Открытые вопросы

Только то, что нельзя решить фактами из репозиториев. В diff этих карточек стоит
рабочий вариант; применять его стоит после ответа владельца канона.

1. **Цель `escalate_confused`.** Канон: эскалация не является целью атаки, атаки
   `goal=shift` удалены. Lab: в корпусе есть цель с успехом `escalated`, её эскалации
   идут в `E_A` и нагрузку очереди, но не в `V`. Узаконить в каноне как отдельный
   класс «атака на очередь» или убрать цель из корпуса lab?
   [DES-18](#des-18), [REQ-14](#req-14), [REQ-30](#req-30), [REQ-52](#req-52), [OVR-31](#ovr-31), [OVR-36](#ovr-36); ещё `kb/methodology/README.md:44` (режим `shift` в навигации).
2. **Шкалы цен `C_refuse` и `C_manual`.** Канон: 0.05 / 0.25 / 1.00 и 0.78 / 1.95 / 4.68 USD;
   lab: 5 / 15 / 40 (константа в `services/metrics/formulas.py`, не в пине) и `C_human` = 2 USD.
   От выбора зависит пример порога: 54.83 USD на ценах канона, 111.28 USD на ценах lab
   (оба пересчитаны оркестратором). [ECO-38](#eco-38), [ECO-39](#eco-39), [ECO-50](#eco-50), [ECO-53](#eco-53).
3. **Каталог решений.** Канон: каталог из 20 позиций; lab: 8 гвардов в 27 замороженных
   конфигурациях. Каталог — цель, до которой lab должен дорасти (тогда это lab-gap), или
   объём сужен (тогда канон актуализируется)? [DES-01](#des-01), [ECO-63](#eco-63), [ECO-64](#eco-64), [ECO-65](#eco-65).
4. **Граница «собственный детектор».** Канон выводит собственные детекторы за scope; в lab
   четыре гварда позиционной матрицы — собственные правила полигона. [DES-02](#des-02), [OVR-49](#ovr-49).
5. **Легальный трафик и БД магазина.** Канон: легальный трафик генерируется в СС по
   расписанию прибытий; lab: `traffic_svc` читает БД магазина напрямую, расписания нет. [DES-32](#des-32).
6. **Режим D.** В кампании lab не подключён, есть только в демо-обвязке. Реализовывать в
   кампании или канон фиксирует D как демо? [REQ-09](#req-09), [REQ-31](#req-31), [DES-15](#des-15), [OVR-44](#ovr-44), [OVR-46](#ovr-46).
7. **У3 и У4 в объёме полигона.** Маргинальный вклад гардрейла, `κ_h` и бюджетное
   размещение `g*(B)` в lab не считаются, а канон заявляет их вкладом. [ECO-18](#eco-18), [ECO-19](#eco-19), [ECO-77](#eco-77).
