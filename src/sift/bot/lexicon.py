"""Russian copy for Sift. Messages use Telegram HTML, buttons and alerts use plain text."""

from html import escape

from sift.core.config_summarization import MAX_DOCUMENT_CHARS

_LIMIT = f"{MAX_DOCUMENT_CHARS:,}".replace(",", " ")

# Command menu and onboarding
COMMANDS = {
    "start": "Начать работу с Sift",
    "history": "Мои документы",
    "help": "Форматы, ограничения и экспорт",
}

START = (
    "👋 <b>Привет! Я Sift.</b>\n"
    "<i>Less noise. More knowledge.</i>\n\n"
    "Пришли лекцию, статью или отчёт. Я выделю главные мысли и сохраню конспект в /history.\n\n"
    "📎 <b>Прикрепи файл в личном чате</b>\n"
    f"PDF, TXT или Markdown · до {_LIMIT} символов\n\n"
    "<i>Для конспекта я передаю текст в Groq. "
    "Не отправляй конфиденциальные данные.</i>"
)

HELP = (
    "💡 <b>Как пользоваться Sift</b>\n\n"
    "<b>1. Прикрепи документ</b>\n"
    "В личном чате нажми 📎 и выбери файл.\n"
    "• PDF с текстом, который можно выделить\n"
    "• TXT или Markdown (.md) в кодировке UTF-8\n\n"
    "<b>2. Получи конспект</b>\n"
    f"В одном файле может быть до {_LIMIT} символов. "
    "Длинные тексты я обрабатываю по частям и собираю в один конспект.\n\n"
    "<b>3. Сохрани копию</b>\n"
    "Нажми «Скачать Markdown» под конспектом. "
    "Кнопка «Сохранить в Obsidian» доступна владельцу подключённого хранилища.\n\n"
    "📚 <b>Мои документы</b> · /history\n"
    "Здесь можно открыть конспект или удалить документ из Sift. "
    "Скачанные файлы и заметки в Obsidian останутся у тебя.\n\n"
    "🔒 <b>О данных</b>\n"
    "Sift хранит извлечённый текст и конспект. Для обработки текст передаётся в Groq. "
    "Не отправляй конфиденциальные данные."
)

# File handling and summarization
UNSUPPORTED_MESSAGE = (
    "📎 Прикрепи документ, и я составлю конспект.\n"
    "Подойдут PDF с текстом, TXT или Markdown (.md).\n\n"
    "/history — мои документы\n/help — как пользоваться Sift"
)
UNSUPPORTED_FILE = (
    "Этот формат пока не поддерживается. Сохрани документ как PDF с текстом, "
    "TXT или Markdown (.md) и отправь файл ещё раз."
)
DOWNLOAD_FAILED = "Не удалось скачать файл из Telegram. Отправь его ещё раз."
INVALID_ENCODING = (
    "Не удалось прочитать текст. Сохрани файл в кодировке UTF-8 и отправь его ещё раз."
)
LOCKED_PDF = "🔐 Этот PDF защищён паролем. Отправь копию без пароля."
INVALID_PDF = (
    "Не удалось открыть PDF. Проверь, открывается ли он у тебя, и отправь файл ещё раз."
)
EMPTY_PDF = (
    "В PDF не нашлось текста. Я пока не распознаю сканы.\n\n"
    "Пришли PDF, в котором можно выделить текст, или отправь текст файлом TXT."
)
EMPTY_FILE = "В файле нет текста. Добавь текст или выбери другой документ."
INVALID_TEXT = "Не удалось обработать весь текст. Раздели документ на части и отправь их по очереди."
RATE_LIMIT = "⏳ Groq временно ограничил число запросов. Попробуй отправить файл через несколько минут."
SUMMARY_FAILED = (
    "Не удалось составить конспект. Попробуй отправить документ ещё раз чуть позже."
)
SAVE_FAILED = (
    "⚠️ Конспект готов, но сохранить его в истории не удалось. "
    "Скопируй текст из чата или отправь документ позже."
)


def document_too_long(size: int) -> str:
    """Show the actual length alongside the configured limit."""
    count = f"{size:,}".replace(",", " ")
    return (
        f"📏 <b>Документ слишком длинный</b>\n\n"
        f"Символов в тексте — {count}. Лимит на один файл — {_LIMIT}.\n"
        "Раздели документ на части и отправь их по очереди."
    )


def _short_name(name: str, limit: int = 36) -> str:
    """Keep both ends of a long filename visible on narrow screens."""
    name = " ".join(name.split()) or "Без названия"
    if len(name) <= limit:
        return name
    return f"{name[: limit - 11]}…{name[-10:]}"


def processing(file_name: str) -> str:
    """Identify the pending document when several uploads are in progress."""
    return f"⏳ <b>Составляю конспект…</b>\n{escape(_short_name(file_name, 80))}"


def summary(file_name: str, text: str) -> str:
    """Format uploaded and saved summaries without interpreting their text as HTML."""
    title = _short_name(file_name, 100)
    header = f"📄 {title}\n\n"
    if len(header) + len(text) > 4096:
        if len(text) <= 4096:
            return escape(text)
        preview = text[:3900].rstrip()
        return (
            f"📄 <b>{escape(title)}</b>\n\n{escape(preview)}…\n\n"
            "<i>Показано начало конспекта. Полный текст доступен в Markdown.</i>"
        )
    return f"📄 <b>{escape(title)}</b>\n\n{escape(text)}"


# History and document actions
MY_DOCUMENTS = "📚 Мои документы"
HOW_TO = "💡 Как пользоваться"
MAIN_MENU = "🏠 Главное меню"
PREVIOUS = "⬅️ Назад"
NEXT = "Вперёд ➡️"
DOWNLOAD = "📥 Скачать Markdown"
SAVE_OBSIDIAN = "💎 Сохранить в Obsidian"
DELETE = "🗑 Удалить"
CANCEL = "Отмена"
CONFIRM_DELETE = "Да, удалить"
EMPTY_HISTORY = (
    "📚 <b>Здесь появятся твои конспекты</b>\n\n"
    "Нажми 📎 и отправь первый документ. Подойдут PDF, TXT и Markdown."
)
DELETE_PROMPT = (
    "🗑 <b>Удалить документ из Sift?</b>\n\n"
    "Текст документа и конспект исчезнут из истории. Восстановить их не получится.\n\n"
    "<i>Скачанные файлы и заметки в Obsidian останутся у тебя.</i>"
)
HISTORY_FAILED = "История временно недоступна. Попробуй открыть /history чуть позже."
MESSAGE_UNAVAILABLE = "Это сообщение уже недоступно. Открой /history заново."
DOCUMENT_FAILED = "Не удалось открыть документ. Попробуй ещё раз чуть позже."
DOCUMENT_MISSING = (
    "Документ удалён или недоступен. Открой /history, чтобы обновить список."
)
DELETE_FAILED = "Не удалось удалить документ. Попробуй ещё раз чуть позже."
DELETED = "Документ удалён из Sift."
REFRESH_FAILED = "Документ удалён. Чтобы обновить список, открой /history чуть позже."


def history(page: int) -> str:
    """Label the current page and explain the default sort order."""
    return (
        f"📚 <b>Мои документы</b>  ·  Страница {page}\n\n"
        "Выбери файл, чтобы открыть конспект. Сначала идут новые документы."
    )


def document_button(file_name: str) -> str:
    """Format plain text for a document button."""
    return f"📄 {_short_name(file_name)}"


# Export
MARKDOWN_CAPTION = "📄 <b>Конспект в Markdown</b>\nОткрой файл в Obsidian или любом текстовом редакторе."
EXPORT_FAILED = "Не удалось подготовить Markdown. Попробуй ещё раз чуть позже."
SEND_FAILED = "Не удалось отправить файл. Попробуй скачать его ещё раз."
OBSIDIAN_DISABLED = (
    "Экспорт в Obsidian отключён. Ты можешь скачать конспект в Markdown."
)
OBSIDIAN_DENIED = (
    "Сохранять заметки может только владелец хранилища. Ты можешь скачать Markdown."
)
NOTE_EXISTS = "Такая заметка уже есть в Obsidian. Файл остался без изменений."
NOTE_FAILED = (
    "Не удалось сохранить заметку. Проверь путь к хранилищу и права на запись."
)


def note_saved(file_name: str) -> str:
    """Show the saved note name without exposing the local path."""
    return f"✅ <b>Заметка сохранена в Obsidian</b>\n{escape(file_name)}"
