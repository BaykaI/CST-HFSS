# HFSS-CST.microwaveModeling

Инструменты расчёта антенн для Codex и Claude Code и библиотека готовых изделий.

## Актуальное исполнение антенны на ящике без воротника

[FSH_c10_fd, МГТУ.464656.592](Антенны%20в%20продакшн/Диполи_и_монополи/Монополь_B8-B3_куб300_без_воротника_FSH_c10_fd) — проверенный комплект для ящика 300 мм. Включает паспорт, Gerber, чертежи, модели для печати и проект CST с сохранёнными результатами. [Отчёт о 651 сверке](tools/cube_ant/verification/FSH_c10_fd/Сверка_пакета.txt).

[Навык Codex](.agents/skills/cube-ant/SKILL.md) и [исходники cube_ant](tools/cube_ant) находятся в этой ветке. На новом Windows-ПК скопируйте содержимое `tools/cube_ant` в `C:\WORK\cube_ant`, а `skill/antenna-cst/scripts/gostlib` в `C:\WORK\gostlib`. Для установки навыка в профиль скопируйте `.agents/skills/cube-ant` в `%USERPROFILE%\.codex\skills\cube-ant`. Сборка использует CST Studio Suite 2026, KiCad 10 и Python 3.12. В `runs` сохранены входы сборщика для номинала и 17 допусков. Команда из каталога навыка:

```powershell
.\scripts\package.ps1 -Tag FSH_c10_fd -Mode Build
```

## Состав
- **`skill/antenna-cst/`** — навык Claude Code «antenna-cst»: правила, приёмы CST, память по проектам, рабочие скрипты.
  Установка: скопировать папку `skill/antenna-cst` в `~/.claude/skills/antenna-cst` (на Windows `%USERPROFILE%\.claude\skills\antenna-cst`),
  перезапустить Claude Code. Подробнее — `skill/antenna-cst/README.md`.
- **`Антенны в продакшн/`** — производственные пакеты изделий (Gerber/STEP, проекты CST, макросы .bas для CST 2024, чертежи,
  характеристики, паспорта, измерения). Кроме проверенного комплекта FSH_c10_fd, из проектов CST исключены папки `Result` и `Temp` (тяжёлые результаты, 2,4 ГБ):
  проект открывается без результатов — пересчитать в CST или собрать заново макросом `.bas`. Графики — в `04_Характеристики`.
- **`update_repo.py`** — двусторонняя синхронизация с основным ПК (память, скрипты, библиотека; pull → commit → push, без --force).
- **`setup/CLAUDE.md`** — глобальные инструкции для нового устройства: скопировать в `~/.claude/CLAUDE.md`
  (Claude будет сверяться с репозиторием и сам дополнять навык, когда появляется что-то ценное).

## Новое устройство — по шагам
1. `git clone https://github.com/BaykaI/HFSS-CST.microwaveModeling.git` (вход в GitHub — свой).
2. Папку `skill/antenna-cst` скопировать в `~/.claude/skills/antenna-cst/`.
3. `setup/CLAUDE.md` скопировать в `~/.claude/CLAUDE.md` (если там уже есть свой — дописать в конец).
4. Перезапустить Claude Code и сказать, где лежит клон репозитория.
