import re


def get_response(user_input):
    cleaned = re.sub(r"[^\w\s]", "", user_input.lower()).strip()

    rules = {
        r"\b(hi|hello|hey)\b": "Hello! How can I help you today?",
        r"\b(hours|open|time)\b": "We are open Monday to Friday, 9 AM to 5 PM.",
        r"\b(bye|exit|quit)\b": "Goodbye!",
    }

    for pattern, reply in rules.items():
        if re.search(pattern, cleaned):
            return reply

    return "I'm not sure I understand. Could you rephrase that?"


while True:
    query = input("You: ")
    print("Bot:", get_response(query))
    if re.search(r"\b(bye|exit|quit)\b", query.lower()):
        break
