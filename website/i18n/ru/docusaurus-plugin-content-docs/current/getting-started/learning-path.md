---
sidebar_position: 3
title: "Путь обучения"
description: "Подберите путь по документации Hermes Agent в зависимости от опыта и целей."
---

# Путь обучения

Hermes Agent умеет многое: CLI-ассистент, бот для Telegram/Discord, автоматизация задач, RL-обучение и многое другое. Эта страница помогает понять, с чего начать и что читать дальше в зависимости от вашего опыта и задач.

:::tip С чего начать
Если Hermes Agent ещё не установлен, сначала откройте [руководство по установке](/docs/getting-started/installation), а затем пройдите [Быстрый старт](/docs/getting-started/quickstart). Всё ниже предполагает, что у вас уже есть рабочая установка.
:::

## Как пользоваться этой страницей

- **Знаете свой уровень?** Переходите к таблице [По уровню опыта](#po-urovnyu-opyta) и следуйте рекомендуемому порядку чтения.
- **Есть конкретная цель?** Сразу откройте раздел [По сценарию использования](#po-stsenariyu-ispolzovaniya) и найдите подходящий сценарий.
- **Просто просматриваете документы?** Посмотрите таблицу [Ключевые возможности](#klyuchevye-vozmozhnosti-v-odnom-vzglyade) для быстрого обзора того, что умеет Hermes Agent.

## По уровню опыта {#po-urovnyu-opyta}

| Уровень | Цель | Рекомендуемое чтение | Оценка времени |
|---|---|---|---|
| **Новичок** | Запуститься, вести базовые диалоги, использовать встроенные инструменты | [Установка](/docs/getting-started/installation) → [Быстрый старт](/docs/getting-started/quickstart) → [Использование CLI](/docs/user-guide/cli) → [Конфигурация](/docs/user-guide/configuration) | ~1 час |
| **Средний уровень** | Настроить ботов для мессенджеров, использовать память, cron-задачи и навыки | [Сеансы](/docs/user-guide/sessions) → [Шлюз сообщений](/docs/user-guide/messaging) → [Инструменты](/docs/user-guide/features/tools) → [Навыки](/docs/user-guide/features/skills) → [Память](/docs/user-guide/features/memory) → [Cron](/docs/user-guide/features/cron) | ~2–3 часа |
| **Продвинутый** | Создавать собственные инструменты, навыки, обучать модели с RL и вносить вклад в проект | [Архитектура](/docs/developer-guide/architecture) → [Добавление инструментов](/docs/developer-guide/adding-tools) → [Создание навыков](/docs/developer-guide/creating-skills) → [RL-обучение](/docs/user-guide/features/rl-training) → [Вклад в проект](/docs/developer-guide/contributing) | ~4–6 часов |

## По сценарию использования {#po-stsenariyu-ispolzovaniya}

Ниже собраны сценарии, которые чаще всего встречаются на практике. Каждый из них ведёт к нужным страницам в том порядке, в котором их удобнее читать.

### «Хочу CLI-ассистента для работы с кодом»

Используйте Hermes Agent как интерактивного терминального ассистента для написания, ревью и запуска кода.

1. [Установка](/docs/getting-started/installation)
2. [Быстрый старт](/docs/getting-started/quickstart)
3. [Использование CLI](/docs/user-guide/cli)
4. [Выполнение кода](/docs/user-guide/features/code-execution)
5. [Контекстные файлы](/docs/user-guide/features/context-files)
6. [Советы и приёмы](/docs/guides/tips)

:::tip
Передавайте файлы прямо в диалог через context files. Hermes Agent умеет читать, редактировать и запускать код в ваших проектах.
:::

### «Хочу бота для Telegram/Discord»

Разверните Hermes Agent как бота на любимой платформе сообщений.

1. [Установка](/docs/getting-started/installation)
2. [Конфигурация](/docs/user-guide/configuration)
3. [Обзор шлюза сообщений](/docs/user-guide/messaging)
4. [Настройка Telegram](/docs/user-guide/messaging/telegram)
5. [Настройка Discord](/docs/user-guide/messaging/discord)
6. [Голосовой режим](/docs/user-guide/features/voice-mode)
7. [Использование голосового режима с Hermes](/docs/guides/use-voice-mode-with-hermes)
8. [Безопасность](/docs/user-guide/security)

Полные примеры проектов:
- [Daily Briefing Bot](/docs/guides/daily-briefing-bot)
- [Team Telegram Assistant](/docs/guides/team-telegram-assistant)

### «Хочу автоматизировать задачи»

Планируйте повторяющиеся задачи, запускайте batch jobs или связывайте действия агента в цепочки.

1. [Быстрый старт](/docs/getting-started/quickstart)
2. [Планирование через cron](/docs/user-guide/features/cron)
3. [Пакетная обработка](/docs/user-guide/features/batch-processing)
4. [Делегирование](/docs/user-guide/features/delegation)
5. [Хуки](/docs/user-guide/features/hooks)

:::tip
Cron jobs позволяют Hermes Agent запускать задачи по расписанию — ежедневные сводки, периодические проверки, автоматические отчёты — без вашего присутствия.
:::

### «Хочу создавать собственные инструменты/навыки»

Расширяйте Hermes Agent своими инструментами и переиспользуемыми пакетами навыков.

1. [Плагины](/docs/user-guide/features/plugins)
2. [Создание Hermes-плагина](/docs/guides/build-a-hermes-plugin)
3. [Обзор инструментов](/docs/user-guide/features/tools)
4. [Обзор навыков](/docs/user-guide/features/skills)
5. [MCP (Model Context Protocol)](/docs/user-guide/features/mcp)
6. [Архитектура](/docs/developer-guide/architecture)
7. [Добавление инструментов](/docs/developer-guide/adding-tools)
8. [Создание навыков](/docs/developer-guide/creating-skills)

:::tip
Для большинства пользовательских инструментов начинайте с плагинов. Страница [Добавление инструментов](/docs/developer-guide/adding-tools)
относится к разработке встроенного ядра Hermes, а не к обычному пути для пользовательских инструментов.
:::

### «Хочу обучать модели»

Используйте reinforcement learning, чтобы тонко настраивать поведение модели с помощью встроенного RL-пайплайна Hermes Agent.

1. [Быстрый старт](/docs/getting-started/quickstart)
2. [Конфигурация](/docs/user-guide/configuration)
3. [RL-обучение](/docs/user-guide/features/rl-training)
4. [Маршрутизация провайдеров](/docs/user-guide/features/provider-routing)
5. [Архитектура](/docs/developer-guide/architecture)

:::tip
RL-обучение лучше всего работает, когда вы уже понимаете базовые принципы работы Hermes Agent с диалогами и tool calls. Если вы только начинаете, сначала пройдите путь новичка.
:::

### «Хочу использовать его как Python-библиотеку»

Интегрируйте Hermes Agent в собственные Python-приложения программно.

1. [Установка](/docs/getting-started/installation)
2. [Быстрый старт](/docs/getting-started/quickstart)
3. [Руководство по Python-библиотеке](/docs/guides/python-library)
4. [Архитектура](/docs/developer-guide/architecture)
5. [Инструменты](/docs/user-guide/features/tools)
6. [Сеансы](/docs/user-guide/sessions)

## Ключевые возможности в одном взгляде {#klyuchevye-vozmozhnosti-v-odnom-vzglyade}

Не уверены, что уже доступно? Вот краткий список основных возможностей:

| Возможность | Что делает | Ссылка |
|---|---|---|
| **Инструменты** | Встроенные инструменты, которые агент может вызывать (файлы, поиск, shell и т. д.) | [Инструменты](/docs/user-guide/features/tools) |
| **Навыки** | Устанавливаемые пакеты-плагины, которые добавляют новые возможности | [Навыки](/docs/user-guide/features/skills) |
| **Память** | Постоянная память между сеансами | [Память](/docs/user-guide/features/memory) |
| **Контекстные файлы** | Передавайте файлы и каталоги в диалоги | [Контекстные файлы](/docs/user-guide/features/context-files) |
| **MCP** | Подключайте внешние серверы инструментов через Model Context Protocol | [MCP](/docs/user-guide/features/mcp) |
| **Cron** | Планируйте повторяющиеся задачи агента | [Cron](/docs/user-guide/features/cron) |
| **Делегирование** | Запускайте subagents для параллельной работы | [Делегирование](/docs/user-guide/features/delegation) |
| **Выполнение кода** | Запускайте Python-скрипты, которые программно вызывают инструменты Hermes | [Выполнение кода](/docs/user-guide/features/code-execution) |
| **Браузер** | Веб-навигация и извлечение данных | [Браузер](/docs/user-guide/features/browser) |
| **Hooks** | Событийные callback-и и middleware | [Хуки](/docs/user-guide/features/hooks) |
| **Пакетная обработка** | Обрабатывайте несколько входов пачкой | [Пакетная обработка](/docs/user-guide/features/batch-processing) |
| **RL-обучение** | Тонко настраивайте модели с reinforcement learning | [RL-обучение](/docs/user-guide/features/rl-training) |
| **Маршрутизация провайдеров** | Распределяйте запросы между несколькими LLM-провайдерами | [Маршрутизация провайдеров](/docs/user-guide/features/provider-routing) |

## Что читать дальше

В зависимости от того, где вы сейчас находитесь:

- **Только что установили?** → Откройте [Быстрый старт](/docs/getting-started/quickstart), чтобы провести первый диалог.
- **Закончили Быстрый старт?** → Читайте [Использование CLI](/docs/user-guide/cli) и [Конфигурация](/docs/user-guide/configuration), чтобы настроить окружение под себя.
- **Уже уверенно ориентируетесь в базовых вещах?** → Изучайте [Инструменты](/docs/user-guide/features/tools), [Навыки](/docs/user-guide/features/skills) и [Память](/docs/user-guide/features/memory), чтобы раскрыть возможности агента полностью.
- **Настраиваете всё для команды?** → Читайте [Безопасность](/docs/user-guide/security) и [Сеансы](/docs/user-guide/sessions), чтобы понять управление доступом и диалогами.
- **Готовы строить своё?** → Переходите в [Руководство разработчика](/docs/developer-guide/architecture), чтобы разобраться во внутреннем устройстве и начать вносить вклад.
- **Нужны практические примеры?** → Загляните в раздел [Гайды](/docs/guides/tips) за реальными проектами и советами.

:::tip
Вам не нужно читать всё подряд. Выберите путь, который соответствует вашей цели, идите по ссылкам в нужном порядке, и вы довольно быстро начнёте работать продуктивно. К этой странице всегда можно вернуться, чтобы выбрать следующий шаг.
:::
