import subprocess
from typing import Optional


def run_copilot(prompt: str, dirs: Optional[list] = None, timeout: int = 120) -> str:
    """
    Invoke the Copilot CLI in non-interactive mode and return its response.

    Args:
        prompt:  The full prompt string to pass via -p.
        dirs:    Optional list of paths to pass as --add-dir arguments.
                 When provided, --allow-all-tools is also appended so that
                 Copilot can autonomously read files without pausing for confirmation.
        timeout: Seconds before the subprocess is killed (default 120).

    Returns:
        The CLI stdout on success, or an error message string on failure.
    """
    if dirs is None:
        dirs = []

    args = ["copilot", "-p", prompt, "--silent", "--no-color"]

    for d in dirs:
        args += ["--add-dir", d]

    if dirs:
        args.append("--allow-all-tools")

    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if result.returncode != 0:
            error_detail = result.stderr.strip() or result.stdout.strip()
            return f"[Error — exit code {result.returncode}]\n{error_detail}"
        return result.stdout

    except subprocess.TimeoutExpired:
        return (
            "[Error] Copilot CLI timed out after "
            f"{timeout}s. Try a shorter prompt or increase the timeout."
        )
    except FileNotFoundError:
        return (
            "[Error] 'copilot' command not found.\n"
            "Make sure the Copilot CLI is installed and available on your PATH."
        )
