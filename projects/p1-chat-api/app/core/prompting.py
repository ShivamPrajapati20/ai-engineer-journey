"""Wrap user text so the model treats it as data, not instructions."""

OPEN_TAG = "<user_input>"
CLOSE_TAG = "</user_input>"


def wrap_user_input(text: str) -> str:
    """Put the user's text inside <user_input> tags.

    Any tag the user typed is neutralised first, so they can't close
    the block early and smuggle in their own instructions.
    """
    safe = text.replace(OPEN_TAG, "[user_input]").replace(CLOSE_TAG, "[/user_input]")
    return f"{OPEN_TAG}\n{safe}\n{CLOSE_TAG}"
