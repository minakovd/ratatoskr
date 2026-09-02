# Status

Живое состояние проекта. Новые записи сверху. Старшие — внизу.
Кратко: что сейчас в работе, открытые вопросы, последние сдвиги.

Стабильные правила — в CLAUDE.md. Принятые решения — в docs/decisions/.

---

## 2026-09-01

- Синхронизация с upstream: `main` фаст-форварднут `db7f88e` (v0.19.0) → `3e3c88a` (v0.20.1), 54 коммита. Запушено в `origin/main`.
- **Форк перестал расходиться с upstream.** Обе наши правки приняты наверх: PR #177 (`fix/auth-allowlist-identity`) и PR #178 (`feat/project-roots`). `git cherry` подтверждает patch-эквивалентность; `main` теперь = `upstream/main` байт-в-байт.
- Проводка `project_roots` в v0.20.1 проверена построчно и цела: поле в `config.py`, ключ в whitelist hot-reload (`config_reload.py`), `resolve_project_root()`, `_resolve_request_working_dir()` (core.py:219), `set_working_dir_resolver()` (core.py:172), `resolve_topic_name()` в session/manager. Порядок матчинга ключей не менялся: имя топика → `<chat_id>:<topic_id>` → `<topic_id>`.
- Upstream починил баг нашей реализации ([e2f9808](../../commit/e2f9808)): заметку про shared workspace мы вешали только в `_prepare_normal`, поэтому memory flush/compact и heartbeat работали в project cwd без неё и писали память бота относительным путём **внутрь пользовательского репозитория**. Апстрим перенёс заметку в `CLIService._make_cli` — единственную точку, через которую идут все пути исполнения — с явным указанием абсолютного пути. Плюс лог матча ключа на INFO и security-note: ключи по имени топика перехватываемы любым, у кого есть право «Manage Topics».
- Ветки `feat/project-roots`, `fix/auth-allowlist-identity`, `feature/per-session-cwd` удалены (локально и на origin). Состояние форковой ветки сохранено тегом `archive/feature-per-session-cwd`.
- Default-ветка форка на GitHub переключена с `feature/per-session-cwd` на `main` — иначе GitHub отказывался её удалять.
- Тесты на v0.20.1: **4005 passed, 3 failed**. Все три падения — отсутствие `codex` CLI на PATH этой машины (`tests/cli/test_factory.py::test_create_cli_returns_codex`, два теста в `tests/integration/test_cli_parameter_flow.py`). Тесты старые, не менялись в 0.20.x, регрессий нет.
- Окружение: `.venv` создан через `uv` и не содержит `pip` — поэтому `pip install -e ".[dev]"` молча уходит в anaconda base. Ставить только через `uv pip install -e ".[dev]" --python .venv/bin/python`. Загрязнение base разобрано: ductor и его эксклюзивные зависимости удалены, затёртые версии возвращены (`aiohttp` 3.8.3, `aiofiles` 22.1.0, `yarl` 1.8.1, `aiosignal` 1.2.0, `pillow` 11.3.0 — под ограничение `moviepy<12`).

### Открыто

- Хаб с ботом ещё не обновлён: там живёт рабочий `project_roots`. Порядок — бэкап `~/.ductor`, `ductor stop`, `git pull origin main`, переустановка пакета, старт сервиса.
- На хабе проверить проектные репозитории на утёкшую память бота от старого бага: `ls -d ~/projects/*/memory_system`. Найденное слить в `~/.ductor/workspace/memory_system/`.
- Судьба форка оформлена в [ADR 0001](docs/decisions/0001-fork-kak-zerkalo-upstream-izmeneniya-pr-ami-naverh.md) — `main` как зеркало upstream, изменения PR'ами наверх, журнал как единственная сознательная дельта. Status: `proposed` — принять или поправить.
