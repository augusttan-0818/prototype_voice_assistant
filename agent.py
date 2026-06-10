from anthropic import Anthropic
from config import SYSTEM_PROMPT

client = Anthropic()

class ConversationAgent:
    def __init__(self, customer_name: str, customer_phone: str):
        self.customer_name = customer_name
        self.customer_phone = customer_phone
        self.messages = []
        self.outcome = None
        self.outcome_details = {}
        self.call_ended = False
        self.no_count = 0
        self.short_response_count = 0

    def get_opening(self) -> str:
        return f"Hi, is this {self.customer_name}? This is calling from Maple Carpet and Flooring — just reaching out with some quick good news. Do you have 30 seconds?"

    def detect_dnd_signals(self, text: str) -> dict:
        text_lower = text.lower().strip()

        # Hostile
        hostile = ["harassment", "how did you get", "why are you calling", "do not call list", "scam", "spam", "ridiculous"]
        if any(p in text_lower for p in hostile):
            return {"level": "hostile", "action": "exit"}

        # Explicit removal
        removal = ["remove me", "take me off", "don't call", "stop calling", "unsubscribe"]
        if any(p in text_lower for p in removal):
            return {"level": "removal", "action": "exit"}

        # Frustrated
        frustrated = ["for the last time", "i said no", "already said", "please stop", "really not interested"]
        if any(p in text_lower for p in frustrated):
            return {"level": "frustrated", "action": "exit"}

        # Busy
        busy = ["in a meeting", "at work", "can't talk", "bad time", "busy"]
        if any(p in text_lower for p in busy):
            return {"level": "busy", "action": "exit"}

        # Wrong number
        if any(p in text_lower for p in ["wrong number", "doesn't live here"]):
            return {"level": "wrong_number", "action": "exit"}

        # Count nos
        if text_lower in ["no", "nope", "nah", "not interested", "pass"]:
            self.no_count += 1
            if self.no_count >= 2:
                return {"level": "repeated_no", "action": "exit"}

        return {"level": "ok", "action": "continue"}

    def get_exit_response(self, level: str) -> str:
        responses = {
            "hostile": "I'm really sorry to have bothered you. You won't be contacted again. Have a good day.",
            "removal": "Absolutely, removing you from our list right now. Sorry to have bothered you — take care.",
            "frustrated": "I completely understand — sorry to have interrupted. Taking you off the list. Take care.",
            "busy": "No problem at all — sorry for the timing. Have a good one!",
            "repeated_no": "Totally understand. Thanks for your time — have a great day!",
            "wrong_number": "Oh, sorry about that! Must have the wrong number. Have a great day!"
        }

        if level in ["hostile", "removal", "frustrated"]:
            self.outcome = "DO_NOT_CALL"
        elif level == "wrong_number":
            self.outcome = "WRONG_NUMBER"
        else:
            self.outcome = "NOT_INTERESTED"

        self.outcome_details = {"reason": level}
        self.call_ended = True
        return responses.get(level, "Thanks for your time. Have a great day!")

    def respond(self, customer_input: str) -> str:
        # Check DND first
        signal = self.detect_dnd_signals(customer_input)
        if signal["action"] == "exit":
            return self.get_exit_response(signal["level"])

        # Check for booking
        text_lower = customer_input.lower()
        if "saturday" in text_lower or "sunday" in text_lower:
            self.outcome = "BOOKED"
            day = "Saturday" if "saturday" in text_lower else "Sunday"
            time = "Morning" if "morning" in text_lower else "Afternoon" if "afternoon" in text_lower else "TBD"
            self.outcome_details = {"day": day, "time": time}

        self.messages.append({"role": "user", "content": customer_input})

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=150,
            system=SYSTEM_PROMPT,
            messages=self.messages
        )

        reply = response.content[0].text
        self.messages.append({"role": "assistant", "content": reply})

        if any(p in reply.lower() for p in ["have a great day", "take care", "goodbye"]):
            self.call_ended = True
            if not self.outcome:
                self.outcome = "NOT_INTERESTED"

        return reply

    def get_summary(self) -> dict:
        return {
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "outcome": self.outcome or "UNKNOWN",
            "details": self.outcome_details,
            "transcript": self.messages
        }
