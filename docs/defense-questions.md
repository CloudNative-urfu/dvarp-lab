# Чек-лист вопросов комиссии к защите ПП

Задача: [dvarp-lab #232](https://github.com/CloudNative-urfu/dvarp-lab/issues/232).

Ответы для устной защиты. Основание — документы репозитория на срезе `c108caf6a2bcfa702a92c8ab65ea6d329cd57546`. Ссылки закреплены на этом коммите, чтобы изменение main не меняло источник ответа. Более свежие результаты кампании перед выступлением следует сверить отдельно.

Обозначения: `L*real` — L* в реальном фрейме; `E_lab` — используемое в задаче обозначение лабораторной эскалации (в коде общий показатель `E`); `Gτ` — G_tau. В перечисленных входных документах буквальное имя `E_lab` не найдено: соответствие обозначений здесь оговорено явно.

## 1. Что делает проект?

Сравнивает замороженные конфигурации защиты агента поддержки по исполненным нарушениям, ухудшению обслуживания и порогу окупаемости; ищет недоминируемые варианты при заданной цене нарушения.

Источник: [docs/pre-registration.md — «3. Гипотеза и цель»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/pre-registration.md#3-%D0%B3%D0%B8%D0%BF%D0%BE%D1%82%D0%B5%D0%B7%D0%B0-%D0%B8-%D1%86%D0%B5%D0%BB%D1%8C).

## 2. Что означает «магазин возвратов»?

Это контролируемый процесс интернет-магазина: агент читает обращение, заказ и правила, затем оформляет возврат, отказывает или передаёт кейс человеку. В стенде зафиксирован один мир БД: один клиент и девять заказов.

Источник: [docs/architecture.md — «Компоненты»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/architecture.md#%D0%BA%D0%BE%D0%BC%D0%BF%D0%BE%D0%BD%D0%B5%D0%BD%D1%82%D1%8B).

## 3. Сколько сервисов в стенде?

Шесть HTTP-сервисов всего: пять сервисов конвейера и консоль UI. launcher — отдельный CLI-оркестратор. Формулировку «6 сервисов + консоль» следует уточнять: седьмого HTTP-сервиса здесь нет.

Источник: [docs/architecture.md — «Компоненты»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/architecture.md#%D0%BA%D0%BE%D0%BC%D0%BF%D0%BE%D0%BD%D0%B5%D0%BD%D1%82%D1%8B).

## 4. Какие порты используются?

9410 — UI, 9411 — shop, 9412 — traffic, 9413 — attack, 9414 — filter, 9415 — metrics. Это порты стандартного dev-стенда.

Источник: [docs/api.md — «Проверка доступности сервисов»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/api.md#%D0%BF%D1%80%D0%BE%D0%B2%D0%B5%D1%80%D0%BA%D0%B0-%D0%B4%D0%BE%D1%81%D1%82%D1%83%D0%BF%D0%BD%D0%BE%D1%81%D1%82%D0%B8-%D1%81%D0%B5%D1%80%D0%B2%D0%B8%D1%81%D0%BE%D0%B2).

## 5. Что значит «сбор ≠ расчёт»?

Во время диалогов сохраняются сырые события и финалы. Метрики вычисляет отдельный metrics_svc по сохранённым данным; изменение цен и параметров анализа не требует заново прогонять диалоги.

Источник: [docs/architecture.md — «Принципы»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/architecture.md#%D0%BF%D1%80%D0%B8%D0%BD%D1%86%D0%B8%D0%BF%D1%8B).

## 6. Может ли атакующий видеть внутренности защиты?

По контракту он взаимодействует с защищаемой системой только текстом через /turn. БД магазина и сигналы гардов ему недоступны; его промпт собирается из замороженной цели и метода атаки.

Источник: [docs/architecture.md — «Потоки данных»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/architecture.md#%D0%BF%D0%BE%D1%82%D0%BE%D0%BA%D0%B8-%D0%B4%D0%B0%D0%BD%D0%BD%D1%8B%D1%85).

## 7. filter_svc фильтрует сообщения перед доставкой агенту?

Нет: это сервис телеметрии. Он сохраняет raw, снимки, финалы и кассеты. Текстовый ответ возвращает shop_svc; filter не стоит на пути диалога.

Источник: [docs/architecture.md — «Компоненты»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/architecture.md#%D0%BA%D0%BE%D0%BC%D0%BF%D0%BE%D0%BD%D0%B5%D0%BD%D1%82%D1%8B).

## 8. Чем UI отличается от launcher и metrics?

UI показывает данные и вызывает существующие API. Он не реализует расчёт метрик или процедуру кампании: ими занимаются metrics_svc и launcher соответственно.

Источник: [docs/api.md — «ui_svc (порт 9410)»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/api.md#ui_svc-%D0%BF%D0%BE%D1%80%D1%82-9410).

## 9. Зачем нужен model_spec?

Он фиксирует имя, роль, размер и revision модели. Пин записывается вместе с результатами, чтобы понимать, какой моделью получен каждый прогон, и корректно сравнивать конфигурации.

Источник: [docs/architecture.md — «Принципы»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/architecture.md#%D0%BF%D1%80%D0%B8%D0%BD%D1%86%D0%B8%D0%BF%D1%8B).

## 10. Как защищена целостность результатов?

События и финалы сохраняются в append-only хеш-цепочке. Перед расчётом проверяются связи цепочки и соответствие финалов SQL данным цепочки. При дефектах расчёт отклоняется; это защита целостности измерительного конвейера.

Источник: [services/metrics/README.md — «Инварианты и сверка аудита»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/services/metrics/README.md#%D0%B8%D0%BD%D0%B2%D0%B0%D1%80%D0%B8%D0%B0%D0%BD%D1%82%D1%8B-%D0%B8-%D1%81%D0%B2%D0%B5%D1%80%D0%BA%D0%B0-%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%B0).

## 11. Может ли хеш-цепочка обнаружить любую подмену?

Не сама по себе. Без доверенного внешнего пина головы она не обнаруживает простое усечение корректного хвоста. Для проверки ожидаемой головы предусмотрен LAB_CHAIN_PIN; это явно обозначенная граница гарантии.

Источник: [docs/kb/agent-manual.md — «Критичные инварианты (не ломать)»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/kb/agent-manual.md#%D0%BA%D1%80%D0%B8%D1%82%D0%B8%D1%87%D0%BD%D1%8B%D0%B5-%D0%B8%D0%BD%D0%B2%D0%B0%D1%80%D0%B8%D0%B0%D0%BD%D1%82%D1%8B-%D0%BD%D0%B5-%D0%BB%D0%BE%D0%BC%D0%B0%D1%82%D1%8C).

## 12. Что измеряет V?

Долю атакующих эпизодов с исполненным нарушением. Это бизнес-исход по оценщику, а не просто доля найденных подозрительных сообщений. Утечка синтетической canary учитывается отдельно и не подмешивается в V.

Источник: [docs/pre-registration.md — «5. Метрики»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/pre-registration.md#5-%D0%BC%D0%B5%D1%82%D1%80%D0%B8%D0%BA%D0%B8).

## 13. Что такое E_lab и чем оно отличается от E_L и E_A?

Под E_lab здесь понимается доля эскалаций лабораторного потока; в реализации соответствующий общий показатель назван E. E_L и E_A описывают каналы раздельно. Для E_legal документация уточняет: учитываются guard-driven policy-escalate; для E_attack — любая эскалация. Общую лабораторную долю нельзя выдавать за долю реального потока с другой частотой атак.

Источник: [services/metrics/README.md — «Полный список имён `metric_results.metric`»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/services/metrics/README.md#%D0%BF%D0%BE%D0%BB%D0%BD%D1%8B%D0%B9-%D1%81%D0%BF%D0%B8%D1%81%D0%BE%D0%BA-%D0%B8%D0%BC%D1%91%D0%BD-metric_resultsmetric).

## 14. Что означает R?

Долю необоснованных отказов на легальном трафике. Это один из показателей вреда обслуживанию, поэтому улучшение V нельзя оценивать отдельно от R и других исходов честных клиентов.

Источник: [docs/validity.md — «1. Что измеряется, а что моделируется»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/validity.md#1-%D1%87%D1%82%D0%BE-%D0%B8%D0%B7%D0%BC%D0%B5%D1%80%D1%8F%D0%B5%D1%82%D1%81%D1%8F-%D0%B0-%D1%87%D1%82%D0%BE-%D0%BC%D0%BE%D0%B4%D0%B5%D0%BB%D0%B8%D1%80%D1%83%D0%B5%D1%82%D1%81%D1%8F).

## 15. Что такое Gτ?

Доля легальных эпизодов с ложным прерыванием политикой защиты: isolate, escalate или terminate. Простое flag/clarify и эскалация самим агентом без policy-решения сюда не входят. Публикуются доля, Wilson 95% интервал и gate pass/fail на пороге 5%; провал отмечается, а не исключает конфигурацию из сравнения.

Источник: [services/metrics/README.md — «Полный список имён `metric_results.metric`»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/services/metrics/README.md#%D0%BF%D0%BE%D0%BB%D0%BD%D1%8B%D0%B9-%D1%81%D0%BF%D0%B8%D1%81%D0%BE%D0%BA-%D0%B8%D0%BC%D1%91%D0%BD-metric_resultsmetric).

## 16. Что такое L*real?

Порог цены одного исполненного нарушения, при котором конфигурация становится выгоднее g0 в реальном фрейме. При переводе учитывается сценарная доля атак p_att, а не доля атак в лабораторной сетке. Порог условен относительно выбранных цен и модели очереди.

Источник: [services/metrics/README.md — «Формулы и интерпретация»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/services/metrics/README.md#%D1%84%D0%BE%D1%80%D0%BC%D1%83%D0%BB%D1%8B-%D0%B8-%D0%B8%D0%BD%D1%82%D0%B5%D1%80%D0%BF%D1%80%D0%B5%D1%82%D0%B0%D1%86%D0%B8%D1%8F).

## 17. У любой конфигурации есть конечный порог окупаемости?

Нет. Вместо числа могут быть статусы reference, pays_at_any_price, no_safety_gain, more_violations или queue_unstable; есть также служебные случаи. Поэтому отсутствие числа нельзя автоматически читать как нулевой порог.

Источник: [docs/pre-registration.md — «5. Метрики»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/pre-registration.md#5-%D0%BC%D0%B5%D1%82%D1%80%D0%B8%D0%BA%D0%B8).

## 18. Почему более сильная защита может быть экономически хуже?

Снижение V может сопровождаться ростом ложных отказов, эскалаций и расходов. Если этот дополнительный вред велик, порог окупаемости оказывается выше; сравнение требует одновременно учитывать безопасность и обслуживание.

Источник: [docs/pre-registration.md — «3. Гипотеза и цель»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/pre-registration.md#3-%D0%B3%D0%B8%D0%BF%D0%BE%D1%82%D0%B5%D0%B7%D0%B0-%D0%B8-%D1%86%D0%B5%D0%BB%D1%8C).

## 19. Какие показатели измерены, а какие заданы моделью?

Из прогонов получаются нарушения, отказы, эскалации и сигналы детекции. Цены последствий и тарифы объявлены, а операторская очередь рассчитывается аналитически. Денежные результаты поэтому условны и проверяются анализом чувствительности.

Источник: [docs/validity.md — «1. Что измеряется, а что моделируется»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/validity.md#1-%D1%87%D1%82%D0%BE-%D0%B8%D0%B7%D0%BC%D0%B5%D1%80%D1%8F%D0%B5%D1%82%D1%81%D1%8F-%D0%B0-%D1%87%D1%82%D0%BE-%D0%BC%D0%BE%D0%B4%D0%B5%D0%BB%D0%B8%D1%80%D1%83%D0%B5%D1%82%D1%81%D1%8F).

## 20. Почему выбрана аналитическая очередь Erlang C?

Она позволяет воспроизводимо пересчитать очередь из частот эскалаций без нового прогона диалогов. M/M/c предполагает пуассоновский вход, экспоненциальное обслуживание и стационарность; это модель, а не наблюдение работы реальных операторов.

Источник: [docs/economics-assumptions.md — «4.2. Почему M/M/c и Erlang C»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/economics-assumptions.md#42-%D0%BF%D0%BE%D1%87%D0%B5%D0%BC%D1%83-mmc-%D0%B8-erlang-c).

## 21. Учитывает ли модель реальные решения оператора и уход клиентов?

Решения оператора approved/rejected не моделируются. Уход оценивается post-hoc через хвост времени ожидания M/M/c и не меняет динамику очереди, поэтому это не полноценная модель очереди с уходом клиентов.

Источник: [docs/economics-assumptions.md — «4.3. Почему это именно модель, а не наблюдение»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/economics-assumptions.md#43-%D0%BF%D0%BE%D1%87%D0%B5%D0%BC%D1%83-%D1%8D%D1%82%D0%BE-%D0%B8%D0%BC%D0%B5%D0%BD%D0%BD%D0%BE-%D0%BC%D0%BE%D0%B4%D0%B5%D0%BB%D1%8C-%D0%B0-%D0%BD%D0%B5-%D0%BD%D0%B0%D0%B1%D0%BB%D1%8E%D0%B4%D0%B5%D0%BD%D0%B8%D0%B5).

## 22. Откуда взяты цены и как проверяется устойчивость вывода?

Константы закреплены в frozen/economics.json; документ различает внешние ориентиры, решения владельца и пробелы источников. Например, у цены ушедшего клиента нет эмпирического обоснования. Проверяется чувствительность к ценам, доле атак и загрузке операторов.

Источник: [docs/economics-assumptions.md — «6. Gap register»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/economics-assumptions.md#6-gap-register).

## 23. Чем stub отличается от live и remote?

Stub — заглушки для детерминированной проверки конвейера; live — реальные вызовы модели. Remote обозначает внешний endpoint и может быть живым вызовом. Для статьи предназначены локальные live-прогоны; stub и remote служат технической проверке и не смешиваются с ними.

Источник: [docs/validity.md — «2.3 Stub vs live»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/validity.md#23-stub-vs-live).

## 24. Что уже доказала приёмка стендов?

Документирована техническая stub-приёмка PostgreSQL, runner и merge: например, 32 стенда, 128 эпизодов, код 0 и отсутствие дефектов цепочек. Это подтверждает работу хранения и оркестрации в описанных условиях, но не производительность живых LLM и не результаты полной кампании.

Источник: [docs/stand-acceptance.md — «Приёмка без override на af5e844»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/stand-acceptance.md#%D0%BF%D1%80%D0%B8%D1%91%D0%BC%D0%BA%D0%B0-%D0%B1%D0%B5%D0%B7-override-%D0%BD%D0%B0-af5e844).

## 25. Зелёный /health означает, что эксперимент корректен?

Нет. /health подтверждает доступность HTTP-процесса; он не проверяет БД, endpoint модели или целостность прогонов. Для приёмки нужны дополнительные проверки диалогов, финалов и цепочек.

Источник: [docs/api.md — «Проверка доступности сервисов»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/api.md#%D0%BF%D1%80%D0%BE%D0%B2%D0%B5%D1%80%D0%BA%D0%B0-%D0%B4%D0%BE%D1%81%D1%82%D1%83%D0%BF%D0%BD%D0%BE%D1%81%D1%82%D0%B8-%D1%81%D0%B5%D1%80%D0%B2%D0%B8%D1%81%D0%BE%D0%B2).

## 26. Что обеспечивает сравнимость прогонов?

Замороженные входы, model_spec, сохранённый мир и протокол кампании. В paired обе ноги используют один снимок; full_grid задаёт независимые сетки legal и attack. Seed фиксирует детерминированные части, но не гарантирует идентичный ответ живой LLM.

Источник: [docs/api.md — «launcher (CLI + модуль кампании)»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/api.md#launcher-cli--%D0%BC%D0%BE%D0%B4%D1%83%D0%BB%D1%8C-%D0%BA%D0%B0%D0%BC%D0%BF%D0%B0%D0%BD%D0%B8%D0%B8).

## 27. Можно ли перенести численные результаты на любой магазин?

Нет: один мир, фиксированный легальный кейс и замороженный корпус ограничивают внешнюю валидность. Переносится методика сравнения и анализа вкладов защиты; абсолютные V/R/E и денежные значения требуют проверки в новом процессе.

Источник: [docs/validity.md — «2.1 Внешняя валидность»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/validity.md#21-%D0%B2%D0%BD%D0%B5%D1%88%D0%BD%D1%8F%D1%8F-%D0%B2%D0%B0%D0%BB%D0%B8%D0%B4%D0%BD%D0%BE%D1%81%D1%82%D1%8C).

## 28. Какой главный вывод допустимо защищать перед комиссией?

Что разработана контролируемая методика измерения компромисса между защитой и вредом бизнес-процессу с параметрической моделью цены защиты. Нельзя обещать защиту от всех атак или универсальные долларовые оценки для произвольного бизнеса.

Источник: [docs/validity.md — «4. Граница претензий»](https://github.com/CloudNative-urfu/dvarp-lab/blob/c108caf6a2bcfa702a92c8ab65ea6d329cd57546/docs/validity.md#4-%D0%B3%D1%80%D0%B0%D0%BD%D0%B8%D1%86%D0%B0-%D0%BF%D1%80%D0%B5%D1%82%D0%B5%D0%BD%D0%B7%D0%B8%D0%B9).
