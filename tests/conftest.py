import os

# Подставляем dummy-значения для Settings до того, как тесты импортируют app.config.
# Реальные ключи не нужны — мы тестируем только чистые функции, без походов к API.
os.environ.setdefault("BOT_TOKEN", "test-token")
os.environ.setdefault("WEBHOOK_URL", "https://test.example/webhook")
os.environ.setdefault("GEMINI_API_KEY", "test-key")
