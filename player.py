"""Player name validation."""

MAX_LENGTH = 20


def validate_name(name):
    """Return the cleaned name, or raise ValueError with a message."""
    name = name.strip()

    if not name:
        raise ValueError("Please enter your name.")
    if len(name) > MAX_LENGTH:
        raise ValueError(f"Use at most {MAX_LENGTH} characters.")
    if not all(ch.isalnum() or ch in " _-" for ch in name):
        raise ValueError("Use only letters, numbers, spaces, - and _.")

    return name