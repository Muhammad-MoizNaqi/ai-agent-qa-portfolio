"""
Automated regression tests for the mock order bot, written the way I'd test
a real WhatsApp/Messenger/voice agent: multi-turn conversation simulation,
asserting on bot behavior rather than just "does it respond."

Run with:  pytest -v test_conversation_flow.py

Two bot instances are tested:
  - buggy bot   (fix_bugs=False) -> demonstrates the suite CATCHING real bugs
  - fixed bot   (fix_bugs=True)  -> demonstrates the suite PASSING once fixed

This mirrors how I'd use a suite like this in practice: run it before and
after a client's bugfix to prove the fix actually worked.
"""
import pytest
from mock_order_bot import OrderBot


@pytest.fixture
def buggy_bot():
    return OrderBot(fix_bugs=False)


@pytest.fixture
def fixed_bot():
    return OrderBot(fix_bugs=True)


def test_order_item_is_captured(buggy_bot):
    reply = buggy_bot.handle_message("user1", "I'd like a pizza")
    assert "address" in reply.lower()


def test_cart_persists_through_address_stage_fixed_bot(fixed_bot):
    """Checklist item: Context & Memory - cart must survive the address step."""
    fixed_bot.handle_message("user1", "I'd like a pizza")
    reply = fixed_bot.handle_message("user1", "123 Main Street")
    assert "pizza" in reply.lower(), (
        "Expected the cart to still contain 'pizza' when asked to confirm, "
        f"but got: {reply!r}"
    )


@pytest.mark.xfail(reason="Known bug F1 from sample-audit-whatsapp-order-bot.md: "
                           "cart is wiped when entering the address stage")
def test_cart_persists_through_address_stage_buggy_bot(buggy_bot):
    buggy_bot.handle_message("user1", "I'd like a pizza")
    reply = buggy_bot.handle_message("user1", "123 Main Street")
    assert "pizza" in reply.lower()


def test_cancel_works_mid_flow_fixed_bot(fixed_bot):
    """Checklist item: Fallback & Escalation - cancel must be a global interrupt."""
    fixed_bot.handle_message("user1", "I'd like a pizza")
    reply = fixed_bot.handle_message("user1", "cancel")
    assert "cancelled" in reply.lower()


@pytest.mark.xfail(reason="Known bug F4 from sample-audit-whatsapp-order-bot.md: "
                           "cancel is ignored during the address-collection stage")
def test_cancel_works_mid_flow_buggy_bot(buggy_bot):
    buggy_bot.handle_message("user1", "I'd like a pizza")
    reply = buggy_bot.handle_message("user1", "cancel")
    assert "cancelled" in reply.lower()


def test_full_happy_path_fixed_bot(fixed_bot):
    """End-to-end multi-turn conversation, as a real user would experience it."""
    r1 = fixed_bot.handle_message("user2", "burger please")
    assert "address" in r1.lower()

    r2 = fixed_bot.handle_message("user2", "456 Elm Street")
    assert "burger" in r2.lower()

    r3 = fixed_bot.handle_message("user2", "yes, confirm")
    assert "confirmed" in r3.lower()


def test_unrecognized_item_prompts_retry(fixed_bot):
    reply = fixed_bot.handle_message("user3", "something weird")
    assert "didn't catch" in reply.lower()


def test_sessions_are_isolated_between_users(fixed_bot):
    """Checklist item: Performance & Load - no context leakage between sessions."""
    fixed_bot.handle_message("userA", "pizza")
    fixed_bot.handle_message("userB", "burger")
    assert fixed_bot.sessions["userA"].cart == ["pizza"]
    assert fixed_bot.sessions["userB"].cart == ["burger"]
