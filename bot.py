import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
import json
import re
from bad_words import BAD_WORDS
from gigachat_module import ask_gigachat

with open("faq.json", "r", encoding="utf-8") as f:
    faq_data = json.load(f)

TOKEN = ''
vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)

print("Бот запущен и ждёт сообщений...")

# Проверка на нецензурную лексику
def contains_profanity(text):
    text = text.lower()
    for word in BAD_WORDS:
        if re.search(rf"{word}[а-яё]*", text):
            return True
    return False

for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        text = event.text.strip()
        user_id = event.user_id
        response = ""

        # Проверка на мат
        if contains_profanity(text):
            vk.messages.send(
                user_id=user_id,
                message="⚠️ Пожалуйста, не используй ненормативную лексику.",
                random_id=0
            )
            continue

        # Приветствие
        if any(greet in text.lower() for greet in ["привет", "здравствуй"]):
            response = "Привет! Я бот VK Education. Задай мне вопрос."

        # Ответ по FAQ
        else:
            for keyword, answer in faq_data.items():
                if keyword.lower() in text.lower():
                    response = answer
                    break

        # Если не найден ответ в FAQ, спрашиваем GigaChat
        if not response:
            try:
                response = ask_gigachat(text)
            except Exception as e:
                print("Ошибка GigaChat:", e)
                response = (
                    "Я пока не могу ответить на этот вопрос 😔 "
                    "Попробуй заглянуть на сайт: https://education.vk.company"
                )

        # Отправка ответа
        vk.messages.send(
            user_id=user_id,
            message=response,
            random_id=0
        )
