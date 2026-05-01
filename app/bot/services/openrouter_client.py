import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://api.proxyapi.ru/openrouter.ai/api/v1",
    api_key=os.getenv("VOICE_TOKEN")
)

completion = client.chat.completions.create(
  extra_headers={
    "HTTP-Referer": "<YOUR_SITE_URL>", # Optional. Site URL for rankings on openrouter.ai.
    "X-OpenRouter-Title": "<YOUR_SITE_NAME>", # Optional. Site title for rankings on openrouter.ai.
  },
  extra_body={},
  model="google/gemini-2.5-pro",
  messages=[
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "What is in this image, audio and video?"
        },
        {
          "type": "image_url",
          "image_url": {
            "url": "https://live.staticflickr.com/3851/14825276609_098cac593d_b.jpg"
          }
        },
        {
          "type": "input_audio",
          "input_audio": {
            "data": "UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB",
            "format": "wav"
          }
        },
        {
          "type": "video_url",
          "video_url": {
            "url": "https://storage.googleapis.com/cloud-samples-data/video/JaneGoodall.mp4"
          }
        }
      ]
    }
  ]
)
print(completion.choices[0].message.content)