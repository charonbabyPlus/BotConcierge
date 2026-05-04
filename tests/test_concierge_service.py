from app.bot.services.concierge_service import _format_transcript


def test_transcript_counts_one_speaker():
    raw = "S1 [0:00]: Привет\nS1 [0:04]: Как дела"
    result = _format_transcript(raw)
    assert "✅ Расшифровка (спикеров: 1):" in result
    assert "S1 [0:00]: Привет" in result


def test_transcript_counts_multiple_speakers():
    raw = "S1 [0:00]: Привет\nS2 [0:02]: Здарова\nS1 [0:05]: Как сам"
    result = _format_transcript(raw)
    assert "✅ Расшифровка (спикеров: 2):" in result


def test_transcript_falls_back_to_one_when_no_match():
    raw = "просто текст без меток спикеров"
    result = _format_transcript(raw)
    assert "✅ Расшифровка (спикеров: 1):" in result
