def build_prompt(query: str, use_dir: bool = False, path: str = "") -> str:
    """
    Build the prompt string to pass to the Copilot CLI.

    If use_dir is True and a path is provided, a preamble is prepended that
    instructs Copilot to use the file or codebase at that path when answering.
    """
    query = query.strip()
    if not use_dir or not path.strip():
        return query

    preamble = (
        f"You have access to the file or codebase at: {path.strip()}\n"
        "Use it to inform your answer.\n\n"
    )
    return preamble + query
