"""Pure command-building logic, testable without Qt."""
import re
import shlex
import sys

from crypto_tools_gui.dispatch import is_frozen

_FIELD = re.compile(r"\{(\w+)\}")


def build_command(tool, action, values, custom_args=""):
    """Return (argv, stdin_text) for one action.

    Template tokens may contain {field} placeholders.
    A token wrapped in [brackets] is optional: dropped
    when its field is empty. Space-separated field values
    split into multiple argv items when the token is a
    bare placeholder (e.g. "{pubkeys}").
    """
    if is_frozen():
        argv = [sys.executable, "--run-tool",
                tool["command"]]
    else:
        argv = [tool["command"]]
    for token in action["argv"]:
        optional = token.startswith("[") and \
            token.endswith("]")
        inner = token[1:-1] if optional else token
        fields = _FIELD.findall(inner)
        if optional and any(
                not str(values.get(f, "")).strip()
                for f in fields):
            continue
        if _FIELD.fullmatch(inner):
            value = str(values.get(fields[0], "")).strip()
            argv.extend(shlex.split(value))
            continue
        rendered = _FIELD.sub(
            lambda m: str(values.get(m.group(1), "")),
            inner)
        argv.extend(shlex.split(rendered))
    if custom_args.strip():
        argv.extend(shlex.split(custom_args))
    stdin_text = "".join(
        str(values.get(name, "")) + "\n"
        for name in action["stdin"])
    return argv, stdin_text


def install_command(tool):
    repo = tool["repo"].rstrip("/").split("/")[-1]
    return ("pip install git+https://github.com/"
            f"deyman12/{repo}.git")
