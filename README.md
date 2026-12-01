# Скиллы для Claude Code

Скиллы, которые я делаю для себя и использую в работе с менти. Репозиторий живой: новые скиллы добавляются по мере надобности.

Телеграм-канал: [@shel_i_doshel](https://t.me/+3s7nnVA0iUUxNDky) — заметки про ИИ, бэкенд, менторство и пет-проекты.

## Установка

```bash
git clone https://github.com/tolya231/claude-skills.git
cp -R claude-skills/skills/* ~/.claude/skills/
```

Чтобы не копировать после каждого обновления, можно поставить симлинк:

```bash
ln -s "$(pwd)/claude-skills/skills/backend-learning-cases" ~/.claude/skills/backend-learning-cases
```

После установки скилл доступен как `/backend-learning-cases` в любом проекте.

## backend-learning-cases

Читает бэкенд-репозиторий и собирает учебные кейсы для менти. Результат — один markdown-файл в `docs/learning-cases/`, в котором у каждого кейса есть:

- место в коде (`path:line`);
- объяснение, что происходит и в чём компромисс;
- план рассказа на 10 минут;
- вопросы ментора;
- эксперимент: что поменять, чтобы увидеть последствия.

Категории: Java core (исключения, коллекции, конкурентность), алгоритмы, паттерны, Spring и бины, авторизация, HTTP API, версии зависимостей, логи и метрики, тесты, БД и транзакции, запросы и индексы, миграции, кеш, Kafka, async, шедулеры, другие хранилища.

Запуск:

```text
/backend-learning-cases
```

Или словами: «найди кейсы для менти, только Spring и транзакции».

Скилл рассчитан в первую очередь на Java/Spring, но работает и с Python, Go, Node — по таблице соответствий в каталоге поиска.

[Подробнее →](skills/backend-learning-cases/SKILL.md)

## Структура

```text
skills/
  backend-learning-cases/
    SKILL.md
    references/
      detection.md
      report-template.md
    scripts/
      verify_cases.py
```

Каждый скилл — отдельная папка в `skills/` с файлом `SKILL.md`.
