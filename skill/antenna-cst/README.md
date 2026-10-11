# Навык Claude Code «antenna-cst»

Приёмы, правила и скрипты расчёта антенн в CST Studio Suite 2026, накопленные в работе (сентябрь–октябрь 2026).

## Установка на новом устройстве
1. Склонировать репозиторий (приватный):
   `git clone https://github.com/BaykaI/HFSS-CST.microwaveModeling.git`
2. Скопировать папку `skill/antenna-cst` в пользовательские навыки Claude Code:
   - Windows: `%USERPROFILE%\.claude\skills\antenna-cst\`
   - Linux/macOS: `~/.claude/skills/antenna-cst/`
   (нужен файл `SKILL.md` в корне этой папки; `references/` и `scripts/` — рядом).
3. Перезапустить Claude Code. Навык подхватывается автоматически, когда речь идёт об антеннах/CST; можно вызвать явно: `/antenna-cst`.
4. По желанию — память: файлы из `references/memory/` скопировать в папку памяти проекта
   `~/.claude/projects/<закодированный путь рабочей папки>/memory/` (тогда они будут подгружаться как память).
5. Скрипты из `scripts/` разложить в рабочую папку (например, `C:\WORK\<проект>\`) и поправить пути `ROOT`/`C:\WORK\...`.
   Нужен CST Studio Suite 2026 (его Python: numpy, scipy, matplotlib, ezdxf).

## Состав
- `SKILL.md` — правила пользователя, грабли CST, проверенные методики, конструкторские выводы.
- `references/memory/` — подробные заметки по проектам (индекс — `MEMORY.md`).
- `scripts/` — рабочие скрипты по проектам (viv12kv — ВВ Вивальди; rod143 — стержневая антенна и `meas_cmp.py`;
  patch24 — патчи 2,4 ГГц, Gerber для Резонита; gsm80 — печатные диполи; tee/tee5 — волноводные тройники;
  viv, fps — ФАР Ku и ферритовые фазовращатели; rodarr — ФАР на диэлектрических стержнях с ферритовыми ФВ (второй ПК, CST 2024); gh_ant — перенос моделей GitHub; prod — оформление пакетов).
