import re


def clean_output(text: str) -> str:
    """
    Sanitize raw output from the Copilot CLI for display in the UI.

    Steps:
      1. Strip leading/trailing whitespace.
      2. Collapse runs of 3+ consecutive blank lines down to 2,
         preventing excessive vertical whitespace in the output widget.
    """
    text = text.strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text
