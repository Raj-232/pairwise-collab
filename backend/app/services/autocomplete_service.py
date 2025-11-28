from textwrap import dedent

from schemas.autocomplete import AutocompleteRequest, AutocompleteResponse


def generate_mock_suggestion(payload: AutocompleteRequest) -> AutocompleteResponse:
    """Return a simple deterministic completion for demo purposes."""
    snippet = payload.code[: payload.cursorPosition]
    last_line = snippet.splitlines()[-1] if snippet.splitlines() else snippet
    stripped = last_line.strip()

    if stripped.startswith("def ") and not stripped.endswith(":"):
        suggestion = ":\n    \"\"\"TODO: describe.\"\"\"\n    pass"
        rationale = "Auto-added function body placeholder."
    elif stripped.endswith(":") and payload.language == "python":
        suggestion = "\n    pass"
        rationale = "Ensure the block has at least one statement."
    else:
        suggestion = "\nprint('Pair programming FTW')"
        rationale = "Default friendly print to show mock behavior."

    return AutocompleteResponse(suggestion=suggestion, rationale=rationale)


