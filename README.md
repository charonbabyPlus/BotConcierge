# BotConcierge

## Запуск локально

### Требования
- Python
- [Ngrok](https://ngrok.com/)

### Установка
см. requirements.txt

В терминале запустить
```bash
ngrok http 8000    
```


```bash
git clone https://github.com/charonbabyPlus/BotConcierge.git
cd BotConcierge
python -m venv venv
venv\Scripts\activate #Для Windows
source venv/bin/activate #Для macOS / Linux (bash/zsh)
pip install aiogram
pip install fastapi
pip install dotenv
pip install openai
pip install google-genai
pip install pydantic
pip install pydantic-settings
pip install httpx
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Переменные окружения
Переименовать .env.example -> .env

### Команды
```
/start
/help
```
