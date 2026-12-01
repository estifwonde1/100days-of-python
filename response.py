conversation_history = [
    {"role": "system", "content": "You are a helpful assistant."}
]

def chat(user_message):
    # 1. Add the new user message to the history list
    conversation_history.append({"role": "user", "content": user_message})
    
    # 2. Send the ENTIRE list to the AI model
    ai_response = call_llm_api(conversation_history) 
    
    # 3. Save the AI's reply to the list for the next turn
    conversation_history.append({"role": "assistant", "content": ai_response})
    
    return ai_response
