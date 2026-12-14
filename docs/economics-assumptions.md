# Экономические допущения: значения, происхождение и пробелы

> Зафиксировано в issue [#191](https://github.com/CloudNative-urfu/dvarp-lab/issues/191)
> (change `economics-assumptions`). Пин: [`frozen/economics.json`](../frozen/economics.json);
> потребители: [`services/metrics/economics.py`](../services/metrics/economics.py),
> [`services/metrics/queue.py`](../services/metrics/queue.py),
> [`services/metrics/formulas.py`](../services/metrics/formulas.py).
> Документ не меняет значения пина; он фиксирует, откуда они взялись и где источника нет.

## 1. Назначение и границы

Экономический слой полигона — **заявленные допущения**, а не измерения прогона.
Документ отвечает на три вопроса:

1. откуда взято каждое значение `frozen/economics.json` (исследование/отчёт или решение
   владельца);
2. почему выбрана именно модель очереди M/M/c (Erlang C) и какие у неё ограничения;
3. где источников нет и что это значит для интерпретации `L*`.

Связанные документы: пререгистрация [`docs/pre-registration.md`](pre-registration.md) §4.2,
граница претензий [`docs/validity.md`](validity.md) §2.2, канон
[`dvarp/docs/kb/guardrails-break-even.md`](https://github.com/CloudNative-urfu/dvarp/blob/main/docs/kb/guardrails-break-even.md) §9.2.1
и [`dvarp/docs/kb/landscape/prod-support-processes.md`](https://github.com/CloudNative-urfu/dvarp/blob/main/docs/kb/landscape/prod-support-processes.md) §6.

Вне документа: `L_viol` (вход решения владельца процесса, не константа пина),
`C_queue` (non-claim: задержка публикуется временем), затраты атакующего
(`self-limited`, NFR-2.9) и протокольные константы (модели, лимиты ходов/токенов,
наборы конфигураций/стилей/методов).

## 2. Классификация и уровни доверия

Классы (как в [`docs/validity.md`](validity.md)):

- **измерено** — получено из прогона (в `frozen/economics.json` таких констант нет);
- **объявлено** — заявленная цена/тариф, не измеренная в лабе;
- **модель** — параметр аналитической модели, не наблюдение;
- **сценарий** — значение для проверки чувствительности, а не оценка реальности.

Уровни доверия к внешним источникам (дисциплина канона,
`prod-support-processes.md` §2):

- **fetched** — страница/PDF прочитаны напрямую;
- **snippet** — поисковый сниппет/вторичная публикация плюс корроборация;
- **canon** — источник приведён в канонном документе, но в этом проходе не
  пере-верифицирован (включая случаи 403/decode error);
- **vendor claim** — заявление компании/вендора о собственном продукте;
- **owner** — зафиксированное решение владельца, внешнего источника нет.

## 3. Реестр констант

### 3.1. Цены и тарифы

| Символ (`economics.json`) | Значение | Ед. | Класс | Как получено | Источник (уровень) | Канон | Код |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `agent_tariff` | in 0.50 / out 1.50 | USD / 1M токенов | объявлено | рыночное среднее между лёгкими 8B и mid-tier флагманами; не тариф одного провайдера | owner, `dvarp-lab#11` (2026-11-24); якорь Together AI Qwen3.5 9B: 0.17 / 0.25 (fetched, 2026-12-14) | `break-even` §9.2.1 | `economics.money`; `extract._episode_costs` |
| `guard_tariff` | in 0.15 / out 0.15 | USD / 1M токенов | объявлено | средний тариф 8B guard-моделей (класс Llama-Guard) | owner, `dvarp-lab#11`; отдельного публичного прайса не закреплено (gap) | `break-even` §9.2.1 | `economics.money`; `extract._episode_costs` |
| `C_human`, base `C_manual` | 2.0 | USD / тикет | объявлено | BLS-пример `break-even` §9.2.1: медиана розницы $17.96/ч × коэффициент компенсации → $23.40/ч × 5 мин ≈ $1.95 → округление 2 | BLS OEWS (canon; 403 в этом проходе), BLS ECEC (canon; 403); Gartner 2024: assisted $13.50 (snippet); owner `#11` | `break-even` §9.2.1 | `formulas.base_prices`; `formulas.price_ranges` |
| `C_manual` low / high (`C_manual_upper`) | 1.0 / 15.0 | USD / тикет | сценарий | low = `C_human × 0.5`; high = 15 — сценарная верхняя граница прототипа | owner `#11`; `break-even` §9.2.1 | `break-even` §9.2.1 | `formulas.price_ranges` |
| `C_refuse` | 5 / 15 / 40 | USD / необоснованный отказ | сценарий | **не выводится из исследования**: канон задаёт иллюстративный пример 0.05 / 0.25 / 1.00 (2.5/12.5/50% × $2), лаб-пин — отдельный стресс-диапазон | owner `#11`/`#171`; направление риска — NRF 2025: 82% важны бесплатные возвраты, 45% «сгибают правила» (fetched), NRF/Happy Returns 2024: 67% не вернутся (canon) | `break-even` §9.2.1; `landscape` §6 | `formulas.base_prices`; `formulas.price_ranges` |
| `C_churn` | 20; границы 10 / 40 | USD / ушедший легальный клиент | сценарий | **источника цены нет**: канон прямо фиксирует «данных о потерях клиентов нет»; 20 — заявленная точка, границы ×0.5/×2 | owner `#11`; LiveChat: ожидание 4:18 и dropout 27.4% (snippet/canon); NRF 2025 (fetched) | `break-even` §9.2.1; `landscape` §6 | `formulas.base_prices`; `formulas.price_ranges`; `queue.churn_member` |
| `p_att_scenarios` | 0.01 / 0.03 / 0.10 (base 0.03) | доля attack-эпизодов | сценарий | **не выводится из статьи**: выбранный владельцем диапазон чувствительности; это не доля фрода среди возвратов | owner `#11` (2026-11-24); внешний ориентир — NRF 2025: 9% возвратов мошеннические (fetched), но это другая величина | `break-even` §9.2.1; `landscape` §6 | `economics.queue_defaults`; `queue.scenario`; `formulas.real_frame_terms` |
| `price_sensitivity_factors` | 0.5 / 2.0 | множитель | сценарий | стандартная сетка чувствительности цен канона §9.4; применяется к `C_manual` и `C_churn`, не к `C_refuse` | owner `#11`/`#171`; `break-even` §9.4 | `break-even` §9.4 | `formulas.price_ranges`; `formulas.bound_prices` |

### 3.2. Очередь и её якорь

| Символ (`economics.json`) | Значение | Ед. | Класс | Как получено | Источник (уровень) | Канон | Код |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `queue.straight_to_queue` (`h`) | 0.3 | доля всех обращений | модель/сценарий | доля обращений, сразу требующих человека; задаёт базовый поток очереди | owner `#12` (2026-11-24); Klarna/Sequoia podcast 2024: ~30% клиентов сразу пишут «Agent» (canon-snippet, vendor/firsthand) | `FR-1.15`; `landscape` §6 | `queue.scenario`; `economics._queue` |
| `queue.base_rho`, `queue.rho0_scenarios` | base 0.3; сценарии 0.3 / 0.6 / 0.7 | доля загрузки | модель/сценарий | базовая загрузка операторов от потока «сразу в очередь»; сценарии покрывают недокомплект | owner `#12`; правдоподобие — occupancy 60–85% (canon: Kayako/Comm100/Call Centre Helper) | `FR-1.15`; `landscape` §6 | `queue.scenario`; `_grid_states` |
| `queue.operators` (`K`) | 7 | операторов | модель (якорь) | масштабный якорь Эрланг C; не измерение и не внешний норматив | owner `#12` (2026-11-24) | `FR-1.15`; revision 2026-11-24 | `queue.scenario`; `erlang_c` |
| `queue.service_minutes` (`S`) | 5.0 | мин / разбор | модель (якорь) | масштабный якорь Эрланг C; не измерение | owner `#12` | `FR-1.15`; revision 2026-11-24 | `queue.scenario` |
| `queue.patience_minutes` (`τ`) | 4.0 | мин | модель/сценарий | терпение = SLA-порог; ориентир — среднее ожидание в чате 4:18 и dropout 27.4% | owner `#12`; LiveChat Customer Service Report (snippet/canon); Kayako SLA (canon) | `FR-1.15`; revision 2026-11-24 | `queue.scenario`; `churn_member` |

### 3.3. Как константы читаются

- Тарифы токенов применяются в [`services/metrics/extract.py`](../services/metrics/extract.py):
  `agent` `llm_call` → `C_ep`; `guard:*` → `C_guard`; CPU не-LLM гвардов остаётся временем
  (`guard_cpu_ms`), в деньги не переводится.
- Цены входят в `L*` через [`services/metrics/formulas.py`](../services/metrics/formulas.py):
  `refuse`, `agent_cost`, `guard`, `manual`, `churn`.
- Очередь считается в [`services/metrics/queue.py`](../services/metrics/queue.py) по
  сохранённым финалам (post-hoc, без симуляции).
- Манифест кампании пинит `frozen/economics.json` хешем через `frozen.lock.json`;
  изменение любого значения — осознанная перезаморозка и новая версия пререгистрации.

## 4. Очередь: почему M/M/c (Erlang C)

### 4.1. Почему аналитика, а не симуляция

Решение зафиксировано каноном (отклонение 2026-11-13, `dvarp#18`, `dvarp-lab#12`):
дискретно-событийная симуляция при N=24 эпизодах не достигала информативного режима
насыщения. Аналитическая модель даёт воспроизводимый расчёт из измеренных `E_L`/`E_A`,
не требует перезапуска прогонов и допускает post-hoc пересчёт сетки чувствительности.
DES в лабе остаётся только проверкой формул в тестах.

### 4.2. Почему M/M/c и Erlang C

M/M/c (Эрланг C) — стандартная модель стаффинга колл-центра с `K` операторами,
пуассоновским входом и экспоненциальным обслуживанием. Она даёт замкнутую форму
через рекурсию Эрланга B: `B(k) = a·B(k−1)/(k + a·B(k−1))`,
`C = B / (1 − ρ(1 − B))`; при `K = 1` сводится к M/M/1. В лабе используется точная
рекурсия, а не приближения (Стирлинг/Халфин–Уитт), чтобы не вносить ошибку
аппроксимации в воспроизводимый пин.

Формулы лаба:

```
λ_чел = ρ₀ · K · 60 / S
λ_ИИ  = λ_чел · (1 − h) / h
esc_share = p_att · E_A + (1 − p_att) · E_L
λ_Q   = λ_ИИ · esc_share
λ     = λ_чел + λ_Q
a     = λ · S / 60;  ρ = a / K
P_wait = ErlangC(K, a)
W_q    = P_wait · 60 / (K · 60 / S − λ)
P_abandon = P_wait · exp(−(K · 60 / S − λ) · τ / 60)
Q_L    = E_L · W_q
```

### 4.3. Почему это именно модель, а не наблюдение

- **Уход не влияет на динамику очереди.** Используется хвост ожидания обычной
  M/M/c: `P(W_q > τ) = P_wait · exp(−(Kμ − λ)τ)`; терпение подставляется post-hoc,
  а не меняет стационарное распределение (полная модель была бы M/M/c+G).
- **Допущения:** пуассоновский вход, экспоненциальное обслуживание, стационарность,
  отсутствие приоритетов/`fair_share`, отсутствие решений оператора и time-varying
  интенсивности.
- **Якорь масштаба:** Erlang C зависит не только от `ρ`, но и от `K`, `S`, `τ`;
  фиксированный якорь (`K=7`, `S=5`, `τ=4`) делает сравнение конфигураций
  согласованным, но абсолютные значения `W_q`/`P_abandon` условны.
- **Чувствительность:** `ρ₀ ∈ {0.3, 0.6, 0.7}` × `p_att ∈ {1%, 3%, 10%}` × цены
  (`×0.5/×2` для `C_manual`/`C_churn`); сетка `K×S` сохраняется как частный пересчёт.

### 4.4. Библиография модели

- A. K. Erlang. Solution of some problems in the theory of probabilities of significance
  in automatic telephone exchanges. *Elektroteknikeren* 13, 1917 (цитируется по
  Garnett et al., 2002).
- D. Gross, J. F. Shortle, J. M. Thompson, C. M. Harris. *Fundamentals of Queueing
  Theory*. Wiley (учебник M/M/c и Эрланг C).
- S. Halfin, W. Whitt. Heavy-Traffic Limits for Queues with Many Exponential Servers.
  *Operations Research* 29(3):567–588, 1981. DOI: `10.1287/opre.29.3.567` (Crossref).
- O. Garnett, A. Mandelbaum, M. Reiman. Designing a Call Center with Impatient
  Customers. *Manufacturing & Service Operations Management* 4(3):208–227, 2002.
  DOI: `10.1287/msom.4.3.208.7753` (Crossref). Прямо указывает: Erlang C не учитывает
  уход; M/M/N+M с экспоненциальным терпением — простейшая модель с abandon.
- E. Zohar, A. Mandelbaum, N. Shimkin. Adaptive Behavior of Impatient Customers in
  Tele-Queues: Theory and Empirical Support. *Management Science* 48(4):566–583, 2002.
  DOI: `10.1287/mnsc.48.4.566.211` (Crossref). Эмпирика терпения/ухода в телеочередях.
- R. Makhijani et al. QUEST: Queue Simulation for Content Moderation at Scale.
  arXiv:2103.16816 (контекст очередей модерации, не формула лаба).
- M. Mitzenmacher. Queueing, Predictions, and LLMs: Challenges and Open Problems.
  arXiv:2503.07545 (контекст queueing + LLM).

## 5. Канон vs пин

| Константа | Канон (пример/вилка) | Пин `dvarp-lab` | Почему так |
| --- | --- | --- | --- |
| `C_manual` | 0.78 / 1.95 / 4.68 (`break-even` §9.2.1) | 1 / 2 / 15 | база совпадает (≈$1.95 → 2); верх 15 — сценарная граница прототипа, решение `#11` |
| `C_refuse` | 0.05 / 0.25 / 1.00 (`break-even` §9.2.1) | 5 / 15 / 40 | пин — отдельный стресс-диапазон; канон не фиксирует цены, пример иллюстративный |
| `C_churn` | 10 / 20 / 40 (канон ссылается на пин) | 10 / 20 / 40 | совпадает; источник цены отсутствует в обоих |
| `agent_tariff` | 0.17 / 0.25 за 1M (Together AI Qwen3.5 9B, fetched 2026-12-14) | 0.50 / 1.50 | пин — заявленное рыночное среднее, не прайс одного провайдера (`#11`) |
| `guard_tariff` | нет отдельного примера | 0.15 / 0.15 | заявленный средний тариф 8B guard-класса (`#11`) |
| `p_att` | 1 / 3 / 10% (base 3%) | 1 / 3 / 10% | совпадает; это сценарий, не оценка |
| Очередь | `K=7`, `S=5`, `τ=4`, `h=0.3`, `ρ₀=0.3/0.6/0.7` | те же | решение владельца `#12`/`dvarp#39` |

## 6. Gap register

| Константа | Чего нет | Что это значит | Как закрыть |
| --- | --- | --- | --- |
| `p_att` 1/3/10% | исследования доли атакующих **эпизодов** в поддержке | это сценарий чувствительности, а не измеренная распространённость; NRF 9% — доля фрода среди возвратов, не доля атакующих обращений | empirical оценка на данных магазина или обоснованный owner-брейкет; до этого — только сценарий |
| `C_refuse` 5/15/40 | прямой цены необоснованного отказа | доллары не подтверждены; есть только направление (отток/повторные обращения) | измерить в магазине (стоимость повторного контакта/потери) либо явно оставить стресс-диапазоном |
| `C_churn` 20 | данных о цене ушедшего клиента | канон сам фиксирует отсутствие данных; есть только dropout/retention-статистика | оценить LTV/потерю по данным бизнеса |
| `K=7`, `S=5` | внешнего норматива именно для этого магазина | якорь масштаба, выбранный для воспроизводимости; абсолютные `W_q`/`P_abandon` условны | пересчёт под реальный штат/время разбора; в лабе — сетка чувствительности |
| `guard_tariff` 0.15/0.15 | закреплённого прайса конкретного guard-провайдера | объявленное среднее; при смене класса гвардов тариф надо пересмотреть | привязать к прайсу используемых моделей/провайдера |

## 7. Протокол изменения константы

1. Изменение значения — решение владельца (issue), а не молчаливая правка.
2. Обновить `frozen/economics.json` и перезаморозить `frozen.lock.json` в том же коммите.
3. Если меняется смысл допущения/дизайна — новая версия пререгистрации (v4 остаётся историей).
4. Обновить этот документ (значение, источник/пробел, дата) и прогнать чувствительность
   на сохранённом raw: `metrics_svc` пересчитывает `L*` без перезапуска прогонов.
5. Проверить, что `docs/pre-registration-plan.md` и `docs/validity.md` не разошлись с
   новым значением.

## 8. Source ledger

| Источник | URL / идентификатор | Дата | Тип | Проверка в этом проходе |
| --- | --- | --- | --- | --- |
| BLS OEWS, Customer Service Representatives | https://www.bls.gov/ooh/office-and-administrative-support/customer-service-representatives.htm | страница OOH (canon-cited) | госстатистика | canon-fetched; прямой fetch 403 |
| BLS ECEC (архив) | https://www.bls.gov/news.release/archives/ecec_03202026.htm | релиз 20.03.2026 (данные декабря 2025) | госстатистика | canon-fetched; прямой fetch 403 |
| Gartner, Benchmarks to Assess Your Customer Service Costs | https://www.gartner.com/en/documents/5164231 | 2024 | аналитика | snippet (self-service $1.84, assisted $13.50) |
| Together AI Pricing | https://www.together.ai/pricing | 2026-12-14 | прайс | fetched (Qwen3.5 9B: $0.17/$0.25 за 1M) |
| NRF + Happy Returns, 2025 Retail Returns Landscape | https://cdn.nrf.com/research/2025-retail-returns-landscape | 15.10.2025 | отраслевой отчёт | fetched (9% возвратов — фрод; 19.3% онлайн-продаж возвращается; 82% важны бесплатные возвраты; 45% «сгибают правила») |
| LiveChat, Customer Service Report | https://www.livechat.com/customer-service-report/ | 2024 | вендорский отчёт | snippet (среднее ожидание 4:18; dropout 27.4% — по канону; прямой fetch decode error) |
| Klarna AI assistant press release | https://www.klarna.com/international/press/klarna-ai-assistant-handles-two-thirds-of-customer-service-chats-in-its-first-month/ | 27.02.2024 | vendor claim | canon-fetched; прямой fetch 403 |
| Sequoia podcast, Sebastian Siemiatkowski | https://sequoiacap.com/podcast/training-data-sebastian-siemiatkowski | 2024 | firsthand/vendor claim | canon-snippet (прямой fetch decode error) |
| Kayako / Comm100 / Call Centre Helper / Zendesk | домены в `landscape` §6 | 2024–2026 | vendor claim / аналитика | canon-snippet (в этом проходе не пере-верифицированы) |
| Halfin & Whitt (1981) | DOI: 10.1287/opre.29.3.567 | 1981 | статья | Crossref verified |
| Garnett, Mandelbaum, Reiman (2002) | DOI: 10.1287/msom.4.3.208.7753 | 2002 | статья | Crossref verified |
| Zohar, Mandelbaum, Shimkin (2002) | DOI: 10.1287/mnsc.48.4.566.211 | 2002 | статья | Crossref verified |
| QUEST (2021) | arXiv:2103.16816 | 2021 | статья | canon citation |
| Mitzenmacher (2025) | arXiv:2503.07545 | 2025 | статья | canon citation |
| Внутренние решения | `dvarp-lab#11`, `#12`, `#34`; `canon-requests/accepted/001`; `dvarp#18`, `dvarp#39` | 2026-11-24/25 | owner decision | GitHub / repo |

Non-claims: очередь — модель, а не живой оператор; решения оператора не моделируются;
`C_queue` не заявлена в пине и не переводится в деньги; затраты атакующего
(`self-limited`) в экономику не входят.
