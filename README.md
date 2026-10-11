# HFSS-CST.microwaveModeling

Приватный репозиторий: навык Claude Code для расчёта антенн и библиотека готовых изделий.

## Состав
- **`skill/antenna-cst/`** — навык Claude Code «antenna-cst»: правила, приёмы CST, память по проектам, рабочие скрипты.
  Установка: скопировать папку `skill/antenna-cst` в `~/.claude/skills/antenna-cst` (на Windows `%USERPROFILE%\.claude\skills\antenna-cst`),
  перезапустить Claude Code. Подробнее — `skill/antenna-cst/README.md`.
- **`Антенны в продакшн/`** — производственные пакеты изделий (Gerber/STEP, проекты CST, макросы .bas для CST 2024, чертежи,
  характеристики, паспорта, измерения). Из проектов CST исключены папки `Result` и `Temp` (тяжёлые результаты, 2,4 ГБ):
  проект открывается без результатов — пересчитать в CST или собрать заново макросом `.bas`. Графики — в `04_Характеристики`.
- **`update_repo.py`** — двусторонняя синхронизация с основным ПК (память, скрипты, библиотека; pull → commit → push, без --force).
- **`setup/CLAUDE.md`** — глобальные инструкции для нового устройства: скопировать в `~/.claude/CLAUDE.md`
  (Claude будет сверяться с репозиторием и сам дополнять навык, когда появляется что-то ценное).

## Новое устройство — по шагам
1. `git clone https://github.com/BaykaI/HFSS-CST.microwaveModeling.git` (вход в GitHub — свой).
2. Папку `skill/antenna-cst` скопировать в `~/.claude/skills/antenna-cst/`.
3. `setup/CLAUDE.md` скопировать в `~/.claude/CLAUDE.md` (если там уже есть свой — дописать в конец).
4. Перезапустить Claude Code и сказать, где лежит клон репозитория.
