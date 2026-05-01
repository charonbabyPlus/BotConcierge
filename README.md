# BotConcierge

## Запуск локально

### Требования
- Python
- [Ngrok](https://ngrok.com/)

### Установка

```bash
git clone <https://github.com/charonbabyPlus/BotConcierge.git>
cd BotConcierge
python -m venv venv
venv\Scripts\activate #Для Windows
source venv/bin/activate #Для macOS / Linux (bash/zsh)
pip install aiogram
pip install fastapi
pip install dotenv
pip install openai
```

### Переменные окружения
Переименовать .env.example -> .env

### Команды
```
/start
/help
```
