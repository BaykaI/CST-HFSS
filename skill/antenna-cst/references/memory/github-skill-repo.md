---
name: github-skill-repo
description: Приватный репозиторий BaykaI/HFSS-CST.microwaveModeling — навык antenna-cst + библиотека «Антенны в продакшн»; как обновлять
metadata:
  node_type: memory
  type: reference
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-10-11T09:45:57.234Z
---

11.10.2026 по просьбе пользователя (перенос приёмов на другое устройство) создан навык Claude Code «antenna-cst» и залит в
приватный GitHub https://github.com/BaykaI/HFSS-CST.microwaveModeling (git push с этого ПК работает — учётные данные в
Git Credential Manager). Рабочая копия: C:\WORK\claude_skill\antenna-cst.
Структура: skill/antenna-cst/ (SKILL.md, references/memory — копия памяти, scripts/<проект>), «Антенны в продакшн/»
(библиотека БЕЗ папок Result/Temp проектов CST — 2,4 ГБ результатов не грузим), update_repo.py.
Обновление («обнови навык/репозиторий»): поправить SKILL.md при новых приёмах, затем
"C:\Program Files\CST Studio Suite 2026\Python\python.exe" C:\WORK\claude_skill\antenna-cst\update_repo.py "сообщение"
(зеркалит память, скрипты, библиотеку robocopy /MIR /XD Result Temp, commit + push). Пользователь: «будем время от времени обновлять».
Связано: [[feedback-production-package]].
