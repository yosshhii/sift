"""Run and log a side-by-side benchmark of LLM vs. TF-IDF summarization."""

from __future__ import annotations

import asyncio
import importlib.util
import os
import time
from pathlib import Path
from types import ModuleType
from typing import Any

from groq import APIError


def _load_env_if_present(start_dir: Path) -> None:
    """Load key=value pairs from a nearby .env file without overriding existing env vars."""
    candidates = [
        start_dir / ".env",
        *(parent / ".env" for parent in start_dir.parents),
    ]
    env_path = next((path for path in candidates if path.is_file()), None)
    if env_path is None:
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def _load_summarizer_module() -> ModuleType:
    """Load `summarization.py` directly from the directory containing `benchmark.py`."""
    here = Path(__file__).resolve().parent
    target = here / "summarization.py"
    if not target.exists():
        raise FileNotFoundError(f"Could not find summarization module at {target}.")

    spec = importlib.util.spec_from_file_location("summarization", target)
    if spec is None or spec.loader is None:
        raise ImportError(f"Failed to create module spec for {target}.")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SAMPLES: list[dict[str, Any]] = [
    {
        "id": "01_ru_tech_article",
        "title": "Статья о локальных моделях и кэшировании ответов",
        "language": "ru",
        "key_points": [
            "Кэширование повторяющихся запросов снижает задержку и расходы на API.",
            "Локальные модели удобны для черновиков и приватных данных, но требуют больше памяти.",
            "Гибридный подход направляет простые задачи на быструю модель, а сложные — на более сильную.",
        ],
        "text": (
            "Многие команды внедряют кэширование ответов на уровне приложения, чтобы не платить "
            "повторно за одинаковые запросы пользователей. Если запрос уже встречался и исходный текст "
            "не изменился, система отдаёт сохранённый результат за миллисекунды вместо ожидания "
            "сетевого ответа. Однако кэш плохо подходит для уникальных документов и быстро устаревающих "
            "данных, где важна свежесть информации.\n\n"
            "Запуск локальных языковых моделей привлекает тем, что чувствительные файлы не покидают "
            "сервер или рабочий ноутбук, а стоимость одного запроса не привязана к внешнему тарифу. "
            "При этом даже компактные модели требуют заметного объёма оперативной или видеопамяти и "
            "могут уступать крупным облачным моделям в сложных рассуждениях.\n\n"
            "На практике чаще всего выбирают маршрутизацию запросов. Лёгкие задачи вроде классификации "
            "или короткой выжимки отправляются в быструю модель с низкой задержкой, а тяжёлые случаи "
            "передаются более мощной модели только при необходимости."
        ),
    },
    {
        "id": "02_en_product_release",
        "title": "Release notes for a lightweight task tracker",
        "language": "en",
        "key_points": [
            "Version 2.4 adds keyboard shortcuts, offline editing, and CSV export.",
            "Sync conflicts are now highlighted before overwriting local edits.",
            "Older mobile clients below version 1.8 will lose background sync next month.",
        ],
        "text": (
            "TaskFlow 2.4 is rolling out this week with three major improvements requested by daily users. "
            "First, you can now create, complete, and filter tasks using keyboard shortcuts without leaving "
            "the board. Second, offline mode lets you edit notes on a train or plane and queues changes "
            "automatically once connectivity returns. Third, teams can export filtered project views to CSV "
            "for reporting.\n\n"
            "We also reworked sync conflict handling so that when two people edit the same card offline, "
            "the app flags both versions instead of silently overwriting recent changes. Finally, please note "
            "that mobile apps older than version 1.8 will stop supporting background sync starting next month, "
            "so we recommend updating early."
        ),
    },
    {
        "id": "03_ru_meeting_notes",
        "title": "Заметки со встречи по запуску бота",
        "language": "ru",
        "key_points": [
            "Ограничение размера входного файла поставили на уровне 30 000 символов.",
            "Перед релизом нужно добавить обработку ошибок сети и таймаутов.",
            "Тестирование на реальных файлах назначено на четверг.",
        ],
        "text": (
            "На созвоне обсудили подготовку бота к первому закрытому тесту. Договорились обрезать "
            "входящий текст на отметке 30 000 символов, чтобы запросы не упирались в лимиты контекста "
            "и работали предсказуемо по времени. Короткие заметки и пустые сообщения бот должен отсекать "
            "сразу, не тратя лишние вызовы.\n\n"
            "Отдельно отметили стабильность при сбоях связи: если провайдер вернёт ошибку или превысит "
            "таймаут, пользователь должен получить понятное сообщение, а не зависший диалог. Проверку "
            "на наборе реальных TXT-файлов решили провести в четверг после обновления обработчика."
        ),
    },
    {
        "id": "04_en_climate_research",
        "title": "Summary of urban tree canopy study",
        "language": "en",
        "key_points": [
            "Street trees lowered afternoon surface temperatures on nearby sidewalks in summer heatwaves.",
            "Cooling effects depended on canopy continuity and soil moisture rather than tree count alone.",
            "Maintenance costs rose in districts that planted species poorly suited to dry summers.",
        ],
        "text": (
            "A two-year municipal study measured heat distribution across twelve neighborhoods during peak "
            "summer heatwaves. Blocks with continuous tree canopies recorded noticeably lower afternoon "
            "surface temperatures on pavements compared to treeless streets with identical traffic.\n\n"
            "Researchers emphasized that simply planting scattered saplings did not produce immediate "
            "cooling; continuous shade cover and adequate soil moisture played a decisive role. In addition, "
            "districts that selected drought-sensitive species faced higher watering and replacement expenses "
            "during prolonged dry spells."
        ),
    },
    {
        "id": "05_ru_short_note",
        "title": "Короткая инструкция по резервному копированию",
        "language": "ru",
        "key_points": [
            "Ежедневный бэкап базы данных запускается в 03:00 по UTC.",
            "Архивы хранятся 14 дней, а критичные снимки переносятся в холодное хранилище.",
            "Восстановление из копии нужно проверять раз в месяц на тестовом стенде.",
        ],
        "text": (
            "Автоматическое резервное копирование базы данных выполняется каждый день в 03:00 UTC. "
            "Обычные суточные архивы хранятся 14 дней, после чего удаляются по расписанию, тогда как "
            "еженедельные контрольные точки дополнительно копируются в холодное хранилище. Сама по себе "
            "резервная копия не гарантирует спасения данных, поэтому раз в месяц нужно проверять "
            "восстановление на изолированном тестовом стенде."
        ),
    },
    {
        "id": "06_ru_product_comparison",
        "title": "Сравнение двух подходов к поиску по документам",
        "language": "ru",
        "key_points": [
            "Лексический поиск по ключевым словам хорошо находит точные термины, коды и артикулы.",
            "Векторный поиск лучше улавливает синонимы и смысл, но может путать похожие по теме разделы.",
            "Сочетание обоих подходов повышает точность на смешанных запросах.",
        ],
        "text": (
            "Поиск по ключевым словам быстро находит точные совпадения — например, номера ошибок, "
            "идентификаторы или редкие термины — но не справляется, когда пользователь формулирует "
            "вопрос другими словами. Семантический поиск по векторным представлениям лучше понимает "
            "смысл и перефразирования, однако иногда подтягивает документы, которые лишь отдалённо "
            "похожи по теме. Объединение ключевого и векторного поиска обычно даёт более ровное "
            "качество на практических запросах."
        ),
    },
]


async def _run_single_sample(
    summarize_fn: Any, tfidf_fn: Any, sample: dict[str, Any]
) -> dict[str, Any]:
    """Run both LLM and TF-IDF summarizers on one sample and measure execution time.

    Only API errors (network, rate limit, auth, timeout) are caught for the LLM call,
    so one failed request does not stop the whole run. Any other exception is a bug
    in our code and is allowed to propagate.
    """
    text: str = sample["text"]

    t0 = time.perf_counter()
    llm_error: str | None = None
    try:
        llm_summary = await summarize_fn(text)
    except APIError as exc:
        llm_summary = ""
        llm_error = f"{type(exc).__name__}: {exc}"
    llm_elapsed = time.perf_counter() - t0

    t1 = time.perf_counter()
    tfidf_summary = tfidf_fn(text, k=3)
    tfidf_elapsed = time.perf_counter() - t1

    return {
        "sample": sample,
        "input_chars": len(text.strip()),
        "llm_summary": llm_summary,
        "llm_error": llm_error,
        "llm_elapsed": llm_elapsed,
        "tfidf_summary": tfidf_summary,
        "tfidf_elapsed": tfidf_elapsed,
    }


def _build_markdown_report(results: list[dict[str, Any]]) -> str:
    """Render a Markdown report with outputs, timings, and manual evaluation checklists."""
    lines: list[str] = [
        "# Summarization Benchmark: LLM vs. TF-IDF",
        "",
        "## Execution Time Summary",
        "",
        "| Sample | Language | Chars | LLM (sec) | TF-IDF (sec) |",
        "| --- | --- | ---: | ---: | ---: |",
    ]

    for item in results:
        sample = item["sample"]
        llm_time_str = (
            f"{item['llm_elapsed']:.3f}" if not item["llm_error"] else "error"
        )
        lines.append(
            f"| `{sample['id']}` | {sample['language']} | {item['input_chars']} | "
            f"{llm_time_str} | {item['tfidf_elapsed']:.3f} |"
        )

    lines.append("")
    lines.append("---")
    lines.append("")

    for item in results:
        sample = item["sample"]
        lines.append(f"## {sample['id']} — {sample['title']}")
        lines.append("")
        lines.append("### Expected Key Points")
        for idx, kp in enumerate(sample["key_points"], start=1):
            lines.append(f"{idx}. {kp}")
        lines.append("")

        lines.append(f"### LLM (`{item['llm_elapsed']:.3f}s`)")
        if item["llm_error"]:
            lines.append(f"**Error:** `{item['llm_error']}`")
        else:
            lines.append(item["llm_summary"] or "_(empty response)_")
        lines.append("")

        lines.append(f"### TF-IDF (`{item['tfidf_elapsed']:.3f}s`)")
        lines.append(item["tfidf_summary"] or "_(empty response)_")
        lines.append("")

        lines.append("### Manual Evaluation")
        lines.append("- **Key points covered by LLM:** ")
        lines.append("- **Key points covered by TF-IDF:** ")
        lines.append("- **Unsupported claims / hallucinations (LLM):** ")
        lines.append("- **Unsupported claims / hallucinations (TF-IDF):** ")
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


async def main() -> None:
    """Run the benchmark across sample texts and write a Markdown report."""
    here = Path(__file__).resolve().parent
    _load_env_if_present(here)
    mod = _load_summarizer_module()

    summarize_fn = getattr(mod, "summarize", None)
    tfidf_fn = getattr(mod, "summarize_tf_idf", None)
    if not callable(summarize_fn) or not callable(tfidf_fn):
        raise TypeError(
            "Expected callable 'summarize' and 'summarize_tf_idf' functions in summarization module."
        )

    results: list[dict[str, Any]] = []
    for sample in SAMPLES:
        res = await _run_single_sample(summarize_fn, tfidf_fn, sample)
        results.append(res)

        print(f"=== {sample['id']} ({sample['title']}) ===")
        print("Key points:")
        for kp in sample["key_points"]:
            print(f"  - {kp}")
        print(f"\n[LLM | {res['llm_elapsed']:.3f}s]")
        print(res["llm_error"] or res["llm_summary"])
        print(f"\n[TF-IDF | {res['tfidf_elapsed']:.3f}s]")
        print(res["tfidf_summary"])
        print("=" * 60)

    report_path = here / "benchmark_report.md"
    report_path.write_text(_build_markdown_report(results), encoding="utf-8")
    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    asyncio.run(main())
