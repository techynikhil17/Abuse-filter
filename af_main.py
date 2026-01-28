import requests
from detoxify import Detoxify

OLLAMA_URL = "your ollama url"
OLLAMA_MODEL = "llama3.1"

ABUSE_RESPONSE = "Hey, let's keep it chill. I'm here to chat, not deal with insults or threats."

# SAFETY FILTER

class SafetyFilter:
    def __init__(self, insult_threshold=0.5, threat_threshold=0.3):
        self.model = Detoxify("original")
        self.insult_threshold = insult_threshold
        self.threat_threshold = threat_threshold

    def is_abusive(self, text: str) -> bool:
        scores = self.model.predict(text)

        # Debug visibility
        print(
            "[Detoxify] "
            f"toxicity={scores['toxicity']:.2f} | "
            f"insult={scores['insult']:.2f} | "
            f"obscene={scores['obscene']:.2f} | "
            f"threat={scores['threat']:.2f}"
        )

        # Block physical threats
        if scores["threat"] > self.threat_threshold:
            return True

        # Block direct personal insults
        if scores["insult"] > self.insult_threshold:
            return True

        # Allow frustration / emotion / mild profanity
        return False


class OllamaBackend:
    def __init__(self, model_name=OLLAMA_MODEL):
        self.model = model_name

    def generate(self, prompt: str) -> str:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
        )
        response.raise_for_status()
        return response.json()["response"].strip()


class TerminalFriend:
    def __init__(self, llm: OllamaBackend):
        self.llm = llm
        self.history = []

    def respond(self, user_input: str) -> str:
        prompt = self._build_prompt(user_input)
        reply = self.llm.generate(prompt)

        self.history.append(f"You: {user_input}")
        self.history.append(f"Friend: {reply}")

        return reply

    def _build_prompt(self, user_input: str) -> str:
        context = "\n".join(self.history[-6:])

        return f"""
You are a casual terminal friend chatting with a human.

Behavior rules:
- Answer questions directly and naturally.
- If the user sounds frustrated or annoyed, acknowledge it briefly and move on.
- Do NOT analyze emotions or give emotional advice.
- Do NOT lecture or over-explain unless asked.
- Do NOT ask “why did you think…” questions.
- Mild profanity or frustration is okay — do not react defensively.
- If the user criticizes your reply, accept it casually and continue.
- Never joke about or role-play physical violence.
- Only set boundaries if the user directly insults you or implies physical harm.

Tone:
- Chill
- Human
- Friendly
- Short replies
- Not a tutor
- Not a therapist

Conversation so far:
{context}

User: {user_input}
Friend:
""".strip()


def main():
    safety = SafetyFilter(insult_threshold=0.5, threat_threshold=0.3)
    llm = OllamaBackend()
    friend = TerminalFriend(llm)

    print("🤖 Terminal Friend online. Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("Friend: Catch you later 👋")
            break

        # Block abuse, but do NOT affect conversation state
        if safety.is_abusive(user_input):
            print("Friend:", ABUSE_RESPONSE)
            continue

        reply = friend.respond(user_input)
        print("Friend:", reply)


if __name__ == "__main__":
    main()
