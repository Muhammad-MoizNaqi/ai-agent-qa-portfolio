"""
A tiny mock "order-taking" conversational bot used purely to demonstrate
automated conversation testing. It mimics the kind of session-based bot
you'd find behind a WhatsApp/Messenger webhook or a Telnyx voice pipeline.

Not a real product -- built as a portfolio testing target.
"""
from dataclasses import dataclass, field


@dataclass
class Session:
    cart: list = field(default_factory=list)
    address: str | None = None
    stage: str = "ordering"  # ordering -> address -> confirm -> done


class OrderBot:
    """A minimal rule-based bot with a couple of INTENTIONAL bugs,
    so the test suite has something real to catch."""

    def __init__(self, fix_bugs: bool = False):
        self.sessions: dict[str, Session] = {}
        self.fix_bugs = fix_bugs

    def _get_session(self, user_id: str) -> Session:
        return self.sessions.setdefault(user_id, Session())

    def handle_message(self, user_id: str, text: str) -> str:
        session = self._get_session(user_id)
        lowered = text.lower().strip()

        # Global interrupt intents, should work from ANY stage
        if lowered in ("cancel", "stop", "never mind"):
            if self.fix_bugs:
                self.sessions[user_id] = Session()
                return "No problem, your order has been cancelled."
            # BUG (pre-fix): cancel is ignored once in the address stage
            if session.stage == "address":
                return "Please provide your delivery address."
            self.sessions[user_id] = Session()
            return "No problem, your order has been cancelled."

        if session.stage == "ordering":
            item = self._extract_item(lowered)
            if item:
                session.cart.append(item)
                session.stage = "address"
                return "Got it! What's your delivery address?"
            return "Sorry, I didn't catch an item name. What would you like to order?"

        if session.stage == "address":
            session.address = text
            session.stage = "confirm"
            if not self.fix_bugs:
                # BUG: cart gets wiped when moving to confirm stage
                session.cart = []
            items = ", ".join(session.cart) if session.cart else "(empty)"
            return f"Would you like to confirm your order: {items}?"

        if session.stage == "confirm":
            if "yes" in lowered or "confirm" in lowered:
                session.stage = "done"
                return "Great, your order is confirmed!"
            return "Okay, let me know if you'd like to change anything."

        return "Thanks! Anything else I can help with?"

    @staticmethod
    def _extract_item(text: str) -> str | None:
        # Simplistic keyword-based extraction (deliberately naive, like the
        # bug in the sample audit report: it won't parse mixed-language input)
        for item in ("pizza", "burger", "coke", "fries"):
            if item in text:
                return item
        return None
