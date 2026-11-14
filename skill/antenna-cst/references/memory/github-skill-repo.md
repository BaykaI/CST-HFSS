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

13.10.2026: библиотека разложена по группам (Патчи, Решётки, Диэлектрические, Вивальди, Диполи_и_монополи, Рупоры, Щелевые, !Элементы волноводного тракта; !На обработку - пользователя). Перенос/переименование/удаление - ТОЛЬКО через library_moves.json в корне репозитория (update_repo.apply_moves применяет к репозиторию и к библиотеке каждого устройства, вытесненное -> «Антенны в продакшн_резерв»); update_repo перезапускает себя, если pull принёс новую версию. Генераторы берут путь пакета через C:\WORK\gostlib\libpath.pkg_dir(имя) (группы + старые имена). Латинские имена переведены на русские (GSM -> Диполь_печатный_B8-B3_..., Patch_Uslot -> Патч_две_U-щели_..., Rod_ABS -> Стержень_ABS_..., Vivaldi_2.4 -> Вивальди_антиподная_..., package_rezonit/td12 -> Патч_КП_правая_..._пакет...), package_air(_LHCP) - в резерв как устаревшие дубли.

14.11.2026 «всё, что не выгружено, выгрузить»: update_repo.py копировал только верхний уровень 19 проектов, многое не попадало.
Добавлен список EXTRA (подпапки reshetca2/62/7, prod, diel, valknut, tees_pkg, gost_redo/*, eeg, meteo, boat, esp-rs (wbmp,
bluepill), watch_lh710, shirma, pres и др.; шаблоны SRC: py/ps1/sh/md/rs/toml/c/h/bas/patch) и NOSYNC (.local., wifi_local,
channel_key, secrets, .env): в C:\WORK\esp-rs\wbmp\wifi.local.ps1 лежит НАСТОЯЩИЙ пароль Wi-Fi - не выгружать никогда.
Прочие git-репозитории ПК: C:\Git\DPAA (BaykaI, ветка claude/upbeat-maxwell-q3vm2p, ведомость xlsx выгружена 14.11),
C:\Git\au3 (Meruprogramm/IU3.2, отстаёт на 11 коммитов, локально только .vscode - не выгружал), PM-CC/PM-alarmer чистые,
WioE5-Meshtastic чистый; БЕЗ удалённого адреса: esp-rs/wbmp (своя история коммитов), diel/stand_ctrl/stand_fw, esp-rs/hello -
их исходники идут в skill-репозиторий через EXTRA; DAPLink (ARMmbed, чужой) - правки сохранены патчем
C:\WORK\daplink_build\daplink_v2_stm32f103.patch. Новую папку в EXTRA добавлять только после поиска password/ssid/key/token.
