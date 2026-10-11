---
name: github-skill-repo
description: Приватный репозиторий BaykaI/HFSS-CST.microwaveModeling — навык antenna-cst + библиотека «Антенны в продакшн»; как обновлять
metadata:
  node_type: memory
  type: reference
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-10-11T09:49:14.980Z
---

11.10.2026 по просьбе пользователя (перенос приёмов на другое устройство) создан навык Claude Code «antenna-cst» и залит в
приватный GitHub https://github.com/BaykaI/HFSS-CST.microwaveModeling (git push с этого ПК работает — учётные данные в
Git Credential Manager). Рабочая копия: C:\WORK\claude_skill\antenna-cst.
Структура: skill/antenna-cst/ (SKILL.md, references/memory — копия памяти, scripts/<проект>), «Антенны в продакшн/»
(библиотека БЕЗ папок Result/Temp проектов CST — 2,4 ГБ результатов не грузим), update_repo.py.
Обновление («обнови навык/репозиторий»): поправить SKILL.md при новых приёмах, затем
"C:\Program Files\CST Studio Suite 2026\Python\python.exe" C:\WORK\claude_skill\antenna-cst\update_repo.py "сообщение"
(pull --rebase --autostash; память ДВУСТОРОННЕ по времени; скрипты ПК->репо; библиотека в обе стороны robocopy /E /XO без /MIR
и без Result/Temp; commit + push, без --force; EXCLUDE — 3 случайных docx). Пользователь: «будем время от времени обновлять».
ОБНОВЛЯТЬ БЕЗ ОТДЕЛЬНОЙ ПРОСЬБЫ, когда появилось ценное (приём, грабли, правило, новое/исправленное изделие) — SKILL.md раздел 6;
сообщать одной строкой. На других устройствах Claude получает те же указания из setup/CLAUDE.md (-> ~/.claude/CLAUDE.md).
Связано: [[feedback-production-package]].
