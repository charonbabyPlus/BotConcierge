import logging
from datetime import datetime
from typing import Optional

from aiogram import Bot, F, Router
from aiogram.types import BufferedInputFile, Message

from app.bot.services import concierge_service
from app.bot.services.gemini_client import MOSCOW_TZ
from app.bot.services.schemas import (
    Breakdown,
    Category,
    Confidence,
    Priority,
    Task,
    TimeRange,
)

logger = logging.getLogger(__name__)
router = Router()


CATEGORY_EMOJI = {
    Category.guest: "🚪",
    Category.pool: "🏊",
    Category.pet_walk: "🐕",
    Category.cleaning: "🧹",
    Category.transport: "🚗",
    Category.delivery: "📦",
    Category.repair: "🔧",
    Category.other: "📌",
}

TIME_RANGE_RU = {
    TimeRange.morning: "утром",
    TimeRange.afternoon: "днём",
    TimeRange.evening: "вечером",
    TimeRange.night: "ночью",
}

CONFIDENCE_RU = {
    Confidence.medium: "⚠️ частично ясно",
    Confidence.low: "❌ малопонятно",
}


def _escape_markdown(s: str) -> str:
    return s.replace("\\", "\\\\").replace("`", "\\`")


def _format_when(task: Task, now: datetime) -> Optional[str]:
    if task.datetime:
        dt = task.datetime.astimezone(MOSCOW_TZ)
        days = (dt.date() - now.date()).days
        time_str = dt.strftime("%H:%M")
        if days == 0:
            return f"сегодня {time_str}"
        if days == 1:
            return f"завтра {time_str}"
        if days == 2:
            return f"послезавтра {time_str}"
        return f"{dt.strftime('%d.%m')} {time_str}"
    if task.time_range:
        return TIME_RANGE_RU.get(task.time_range)
    return None


def _format_priority(priority: Priority) -> Optional[str]:
    if priority in (Priority.urgent, Priority.high):
        return "🔴 срочно"
    return None


def _format_task(idx: int, task: Task, now: datetime) -> str:
    emoji = CATEGORY_EMOJI.get(task.category, "📌")
    title = f"{idx}. {emoji} {task.title}"
    priority = _format_priority(task.priority)
    if priority:
        title += f"  {priority}"

    lines = [title]

    when = _format_when(task, now)
    if when:
        lines.append(f"   🗓 {when}")
    if task.location:
        lines.append(f"   📍 {task.location}")
    if task.source_fragment:
        lines.append(f"   💬 «{task.source_fragment}»")

    confidence = CONFIDENCE_RU.get(task.confidence)
    if confidence:
        lines.append(f"   {confidence}")

    if task.needs_clarification and task.clarification_questions:
        lines.append("   ❓ Нужно уточнить:")
        for question in task.clarification_questions:
            lines.append(f"      • {question}")

    return "\n".join(lines)


def _format_breakdown(breakdown: Breakdown) -> str:
    now = datetime.now(MOSCOW_TZ)
    parts = [f"📋 Задач: {len(breakdown.tasks)}", ""]

    for idx, task in enumerate(breakdown.tasks, 1):
        parts.append(_format_task(idx, task, now))
        parts.append("")

    if breakdown.unclear_items:
        parts.append("🤔 Неясные моменты:")
        for item in breakdown.unclear_items:
            parts.append(f"   • {item}")
        parts.append("")

    if breakdown.ignored_context:
        parts.append("ℹ️ Контекст без задач:")
        parts.append(breakdown.ignored_context)

    return "\n".join(parts).rstrip()


async def _send_breakdown(message: Message, breakdown: Breakdown) -> None:
    json_str = breakdown.model_dump_json(indent=2)
    file = BufferedInputFile(json_str.encode("utf-8"), filename="breakdown.json")
    await message.answer_document(file, caption="📦 Разбор для CRM")
    await message.answer(
        f"```json\n{_escape_markdown(json_str)}\n```",
        parse_mode="MarkdownV2",
    )
    await message.answer(_format_breakdown(breakdown))


@router.message(F.voice)
async def voice_handler(message: Message, bot: Bot):
    notice = await message.answer("Распознаю...")
    try:
        voice_io = await bot.download(message.voice)
        voice_bytes = voice_io.read()
        result = await concierge_service.process_voice(voice_bytes)
        if result.transcript:
            await message.answer(result.transcript)
        await _send_breakdown(message, result.breakdown)
    except Exception:
        logger.exception("voice processing failed")
        await message.answer("Не получилось обработать, попробуйте ещё раз.")
    finally:
        try:
            await notice.delete()
        except Exception:
            pass


@router.message(F.text & ~F.text.startswith("/"))
async def text_handler(message: Message):
    notice = await message.answer("Разбираю...")
    try:
        result = await concierge_service.process_text(message.text)
        await _send_breakdown(message, result.breakdown)
    except Exception:
        logger.exception("text processing failed")
        await message.answer("Не получилось обработать, попробуйте ещё раз.")
    finally:
        try:
            await notice.delete()
        except Exception:
            pass
