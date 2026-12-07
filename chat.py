from collections import Counter
import math
import re


class ChatAlgorithm:

  def __init__(self, knowledge_base):
    """
        knowledge_base: A list of tuples -> [(question_pattern, response), ...]
        """
    self.knowledge_base = knowledge_base
    self.documents = [self._tokenize(q) for q, _ in knowledge_base]
    self.idf = self._compute_idf()

  def _tokenize(self, text):
    """Lowercases text and extracts alphanumeric words."""
    return re.findall(r"\b\w+\b", text.lower())

  def _compute_idf(self):
    """Computes Inverse Document Frequency across all patterns."""
    N = len(self.documents)
    idf = {}
    all_words = set(word for doc in self.documents for word in doc)

    for word in all_words:
      doc_count = sum(1 for doc in self.documents if word in doc)
      # Smooth IDF formula to prevent division by zero
      idf[word] = math.log((N + 1) / (doc_count + 1)) + 1
    return idf

  def _compute_tfidf(self, tokens):
    """Converts a list of tokens into a TF-IDF vector (dictionary)."""
    tf = Counter(tokens)
    total_words = len(tokens) if tokens else 1
    vector = {}
    for word, count in tf.items():
      if word in self.idf:
        vector[word] = (count / total_words) * self.idf[word]
    return vector

  def _cosine_similarity(self, vec1, vec2):
    """Calculates cosine similarity between two sparse vectors."""
    common_words = set(vec1.keys()) & set(vec2.keys())
    dot_product = sum(vec1[w] * vec2[w] for w in common_words)

    norm1 = math.sqrt(sum(v**2 for v in vec1.values()))
    norm2 = math.sqrt(sum(v**2 for v in vec2.values()))

    if norm1 == 0 or norm2 == 0:
      return 0.0
    return dot_product / (norm1 * norm2)

  def get_response(self, user_input, threshold=0.25):
    """Finds the best matching response based on cosine similarity."""
    user_tokens = self._tokenize(user_input)
    user_vec = self._compute_tfidf(user_tokens)

    best_score = 0.0
    best_response = (
        "I'm not sure I understand. Could you rephrase that?"
    )

    for idx, doc_tokens in enumerate(self.documents):
      doc_vec = self._compute_tfidf(doc_tokens)
      score = self._cosine_similarity(user_vec, doc_vec)

      if score > best_score:
        best_score = score
        best_response = self.knowledge_base[idx][1]

    if best_score < threshold:
      return "I'm not sure I understand. Could you rephrase that?"

    return best_response


# --- Example Usage ---
if __name__ == "__main__":
  # Define your training data: (Input Intent/Question, Bot Response)
  training_data = [
      ("hello hi hey greetings", "Hello! How can I help you today?"),
      (
          "how are you doing today",
          "I'm just a Python script, so I'm always running smoothly!",
      ),
      (
          "what is your name who are you",
          "I am a simple TF-IDF chatbot built in Python.",
      ),
      (
          "what time is it current time",
          "I don't have a clock, check your system tray!",
      ),
      (
          "how do I reset my password forgot password",
          "Click 'Forgot Password' on the login screen to reset it.",
      ),
      ("bye goodbye see you later", "Goodbye! Have a great day."),
  ]

  bot = ChatAlgorithm(training_data)

  print("Chatbot initialized! Type 'quit' to exit.\n")
  while True:
    user_message = input("You: ")
    if user_message.lower() in ["quit", "exit"]:
      print("Bot: Goodbye!")
      break

    reply = bot.get_response(user_message)
    print(f"Bot: {reply}\n")
