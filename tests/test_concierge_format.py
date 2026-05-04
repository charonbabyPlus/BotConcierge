from datetime import datetime, timedelta, timezone

import pytest

from app.bot.routes.concierge import (
    _format_breakdown,
    _format_priority,
    _format_when,
)
from app.bot.services.schemas import (
    Breakdown,
    Category,
    Confidence,
    Priority,
    Task,
    TimeRange,
)

MOSCOW = timezone(timedelta(hours=3))


def make_task(**overrides) -> Task:
    defaults = dict(
        title="title",
        description="description",
        category=Category.other,
        source_fragment="fragment",
        confidence=Confidence.medium,
        needs_clarification=False,
    )
    defaults.update(overrides)
    return Task(**defaults)


# ---------- _format_when ----------

@pytest.mark.parametrize(
    "delta_days, expected_prefix",
    [(0, "сегодня"), (1, "завтра"), (2, "послезавтра")],
)
def test_format_when_relative_days(delta_days, expected_prefix):
    now = datetime(2026, 5, 4, 10, 0, tzinfo=MOSCOW)
    task = make_task(datetime=now + timedelta(days=delta_days, hours=4))
    assert _format_when(task, now) == f"{expected_prefix} 14:00"


def test_format_when_far_future_uses_date():
    now = datetime(2026, 5, 4, 10, 0, tzinfo=MOSCOW)
    task = make_task(datetime=datetime(2026, 5, 15, 9, 30, tzinfo=MOSCOW))
    assert _format_when(task, now) == "15.05 09:30"


def test_format_when_falls_back_to_time_range():
    now = datetime(2026, 5, 4, 10, 0, tzinfo=MOSCOW)
    task = make_task(time_range=TimeRange.evening)
    assert _format_when(task, now) == "вечером"


def test_format_when_returns_none_when_nothing_known():
    now = datetime(2026, 5, 4, 10, 0, tzinfo=MOSCOW)
    task = make_task()
    assert _format_when(task, now) is None


def test_format_when_converts_utc_to_moscow():
    # 11:00 UTC → 14:00 MSK
    now = datetime(2026, 5, 4, 10, 0, tzinfo=MOSCOW)
    task = make_task(datetime=datetime(2026, 5, 4, 11, 0, tzinfo=timezone.utc))
    assert _format_when(task, now) == "сегодня 14:00"


# ---------- _format_priority ----------

@pytest.mark.parametrize(
    "priority, expected",
    [
        (Priority.urgent, "🔴 срочно"),
        (Priority.high, "🔴 срочно"),
        (Priority.normal, None),
        (Priority.low, None),
    ],
)
def test_format_priority(priority, expected):
    assert _format_priority(priority) == expected


# ---------- _format_breakdown ----------

def test_format_breakdown_header_counts_tasks():
    breakdown = Breakdown(
        tasks=[
            make_task(title="t1"),
            make_task(title="t2"),
            make_task(title="t3"),
        ]
    )
    text = _format_breakdown(breakdown)
    assert text.startswith("📋 Задач: 3")


def test_format_breakdown_includes_clarification_questions():
    breakdown = Breakdown(
        tasks=[
            make_task(
                title="Встреча",
                needs_clarification=True,
                clarification_questions=["Когда?", "Где?"],
            )
        ]
    )
    text = _format_breakdown(breakdown)
    assert "❓ Нужно уточнить:" in text
    assert "• Когда?" in text
    assert "• Где?" in text


def test_format_breakdown_skips_questions_when_not_needed():
    breakdown = Breakdown(
        tasks=[
            make_task(
                needs_clarification=False,
                clarification_questions=["should be ignored"],
            )
        ]
    )
    text = _format_breakdown(breakdown)
    assert "❓" not in text


def test_format_breakdown_includes_ignored_context():
    breakdown = Breakdown(
        tasks=[make_task()],
        ignored_context="фоновый контекст",
    )
    text = _format_breakdown(breakdown)
    assert "ℹ️ Контекст без задач:" in text
    assert "фоновый контекст" in text
