# Summarization Benchmark: LLM vs. TF-IDF

## Execution Time Summary

| Sample | Language | Chars | LLM (sec) | TF-IDF (sec) |
| --- | --- | ---: | ---: | ---: |
| `01_ru_tech_article` | ru | 947 | 0.893 | 0.009 |
| `02_en_product_release` | en | 709 | 1.125 | 0.004 |
| `03_ru_meeting_notes` | ru | 562 | 1.072 | 0.003 |
| `04_en_climate_research` | en | 583 | 0.784 | 0.003 |
| `05_ru_short_note` | ru | 397 | 0.577 | 0.000 |
| `06_ru_product_comparison` | ru | 461 | 0.903 | 0.000 |

---

## 01_ru_tech_article — Статья о локальных моделях и кэшировании ответов

### Expected Key Points
1. Кэширование повторяющихся запросов снижает задержку и расходы на API.
2. Локальные модели удобны для черновиков и приватных данных, но требуют больше памяти.
3. Гибридный подход направляет простые задачи на быструю модель, а сложные — на более сильную.

### LLM (`0.893s`)
• Кэширование ответов на уровне приложения ускоряет повторные запросы, если исходный текст не изменился, но плохо подходит для уникальных и быстро устаревающих данных, где важна свежесть информации.  
• Локальные языковые модели позволяют хранить чувствительные файлы на сервере или ноутбуке и не зависят от внешних тарифов, однако даже компактные модели требуют значительного объёма оперативной или видеопамяти и могут уступать облачным моделям в сложных рассуждениях.  
• На практике чаще выбирают маршрутизацию запросов: лёгкие задачи, такие как классификация или короткая выжимка, отправляются в быструю модель с низкой задержкой.  
• Тяжёлые случаи передаются в более мощную модель только при необходимости.

### TF-IDF (`0.009s`)
• Многие команды внедряют кэширование ответов на уровне приложения, чтобы не платить повторно за одинаковые запросы пользователей.
• Запуск локальных языковых моделей привлекает тем, что чувствительные файлы не покидают сервер или рабочий ноутбук, а стоимость одного запроса не привязана к внешнему тарифу.
• При этом даже компактные модели требуют заметного объёма оперативной или видеопамяти и могут уступать крупным облачным моделям в сложных рассуждениях.

### Manual Evaluation
- **Key points covered by LLM:** 
- **Key points covered by TF-IDF:** 
- **Unsupported claims / hallucinations (LLM):** 
- **Unsupported claims / hallucinations (TF-IDF):** 

---

## 02_en_product_release — Release notes for a lightweight task tracker

### Expected Key Points
1. Version 2.4 adds keyboard shortcuts, offline editing, and CSV export.
2. Sync conflicts are now highlighted before overwriting local edits.
3. Older mobile clients below version 1.8 will lose background sync next month.

### LLM (`1.125s`)
• TaskFlow 2.4 adds keyboard shortcuts for creating, completing, and filtering tasks directly on the board.  
• Offline mode lets users edit notes while offline and automatically syncs changes when connectivity returns.  
• Teams can export filtered project views to CSV for reporting.  
• Sync conflict handling now flags both versions when two people edit the same card offline instead of silently overwriting.  
• Mobile apps older than version 1.8 will lose background sync support next month, so users should update early.

### TF-IDF (`0.004s`)
• First, you can now create, complete, and filter tasks using keyboard shortcuts without leaving the board.
• Second, offline mode lets you edit notes on a train or plane and queues changes automatically once connectivity returns.
• We also reworked sync conflict handling so that when two people edit the same card offline, the app flags both versions instead of silently overwriting recent changes.

### Manual Evaluation
- **Key points covered by LLM:** 
- **Key points covered by TF-IDF:** 
- **Unsupported claims / hallucinations (LLM):** 
- **Unsupported claims / hallucinations (TF-IDF):** 

---

## 03_ru_meeting_notes — Заметки со встречи по запуску бота

### Expected Key Points
1. Ограничение размера входного файла поставили на уровне 30 000 символов.
2. Перед релизом нужно добавить обработку ошибок сети и таймаутов.
3. Тестирование на реальных файлах назначено на четверг.

### LLM (`1.072s`)
• На созвоне договорились обрезать входящий текст на отметке 30 000 символов, чтобы запросы не упирались в лимиты контекста и работали предсказуемо по времени.  
• Короткие заметки и пустые сообщения бот должен отсекать сразу, не тратя лишние вызовы.  
• При сбоях связи пользователь должен получить понятное сообщение, а не зависший диалог, если провайдер вернёт ошибку или превысит таймаут.  
• Проверку на наборе реальных TXT‑файлов планируют провести в четверг после обновления обработчика.

### TF-IDF (`0.003s`)
• Договорились обрезать входящий текст на отметке 30 000 символов, чтобы запросы не упирались в лимиты контекста и работали предсказуемо по времени.
• Короткие заметки и пустые сообщения бот должен отсекать сразу, не тратя лишние вызовы.
• Отдельно отметили стабильность при сбоях связи: если провайдер вернёт ошибку или превысит таймаут, пользователь должен получить понятное сообщение, а не зависший диалог.

### Manual Evaluation
- **Key points covered by LLM:** 
- **Key points covered by TF-IDF:** 
- **Unsupported claims / hallucinations (LLM):** 
- **Unsupported claims / hallucinations (TF-IDF):** 

---

## 04_en_climate_research — Summary of urban tree canopy study

### Expected Key Points
1. Street trees lowered afternoon surface temperatures on nearby sidewalks in summer heatwaves.
2. Cooling effects depended on canopy continuity and soil moisture rather than tree count alone.
3. Maintenance costs rose in districts that planted species poorly suited to dry summers.

### LLM (`0.784s`)
• A two‑year municipal study measured heat distribution across twelve neighborhoods during peak summer heatwaves.  
• Blocks with continuous tree canopies recorded noticeably lower afternoon pavement temperatures than treeless streets with identical traffic.  
• Planting scattered saplings alone did not produce immediate cooling; continuous shade cover and adequate soil moisture were decisive.  
• Districts that selected drought‑sensitive species faced higher watering and replacement expenses during prolonged dry spells.

### TF-IDF (`0.003s`)
• A two-year municipal study measured heat distribution across twelve neighborhoods during peak summer heatwaves.
• Researchers emphasized that simply planting scattered saplings did not produce immediate cooling; continuous shade cover and adequate soil moisture played a decisive role.
• In addition, districts that selected drought-sensitive species faced higher watering and replacement expenses during prolonged dry spells.

### Manual Evaluation
- **Key points covered by LLM:** 
- **Key points covered by TF-IDF:** 
- **Unsupported claims / hallucinations (LLM):** 
- **Unsupported claims / hallucinations (TF-IDF):** 

---

## 05_ru_short_note — Короткая инструкция по резервному копированию

### Expected Key Points
1. Ежедневный бэкап базы данных запускается в 03:00 по UTC.
2. Архивы хранятся 14 дней, а критичные снимки переносятся в холодное хранилище.
3. Восстановление из копии нужно проверять раз в месяц на тестовом стенде.

### LLM (`0.577s`)
• Автоматическое резервное копирование базы данных проводится ежедневно в 03:00 UTC.  
• Суточные архивы хранятся 14 дней, после чего удаляются по расписанию, а еженедельные контрольные точки копируются в холодное хранилище.  
• Резервная копия сама по себе не гарантирует спасения данных.  
• Раз в месяц необходимо проверять восстановление на изолированном тестовом стенде.

### TF-IDF (`0.000s`)
• Автоматическое резервное копирование базы данных выполняется каждый день в 03:00 UTC.
• Обычные суточные архивы хранятся 14 дней, после чего удаляются по расписанию, тогда как еженедельные контрольные точки дополнительно копируются в холодное хранилище.
• Сама по себе резервная копия не гарантирует спасения данных, поэтому раз в месяц нужно проверять восстановление на изолированном тестовом стенде.

### Manual Evaluation
- **Key points covered by LLM:** 
- **Key points covered by TF-IDF:** 
- **Unsupported claims / hallucinations (LLM):** 
- **Unsupported claims / hallucinations (TF-IDF):** 

---

## 06_ru_product_comparison — Сравнение двух подходов к поиску по документам

### Expected Key Points
1. Лексический поиск по ключевым словам хорошо находит точные термины, коды и артикулы.
2. Векторный поиск лучше улавливает синонимы и смысл, но может путать похожие по теме разделы.
3. Сочетание обоих подходов повышает точность на смешанных запросах.

### LLM (`0.903s`)
• Поиск по ключевым словам быстро находит точные совпадения, но не справляется с перефразированными запросами.  
• Семантический поиск по векторным представлениям лучше понимает смысл и перефразирования, но иногда привлекает документы, лишь отдалённо похожие по теме.  
• Объединение ключевого и векторного поиска обычно даёт более ровное качество на практических запросах.  
• Ключевой поиск эффективен для номеров ошибок, идентификаторов и редких терминов.

### TF-IDF (`0.000s`)
• Поиск по ключевым словам быстро находит точные совпадения — например, номера ошибок, идентификаторы или редкие термины — но не справляется, когда пользователь формулирует вопрос другими словами.
• Семантический поиск по векторным представлениям лучше понимает смысл и перефразирования, однако иногда подтягивает документы, которые лишь отдалённо похожи по теме.
• Объединение ключевого и векторного поиска обычно даёт более ровное качество на практических запросах.

### Manual Evaluation
- **Key points covered by LLM:** 
- **Key points covered by TF-IDF:** 
- **Unsupported claims / hallucinations (LLM):** 
- **Unsupported claims / hallucinations (TF-IDF):** 

---
