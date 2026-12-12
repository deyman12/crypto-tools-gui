import os
import sys
sys.path.insert(0, "src")
from crypto_tools_gui.registry import CATEGORIES, TOOLS
from crypto_tools_gui.runner import build_command


def test_registry_complete():
    assert len(TOOLS) == 53
    names = [t["name"] for t in TOOLS]
    assert len(set(names)) == 53
    for tool in TOOLS:
        assert tool["category"] in CATEGORIES
        assert tool["actions"], tool["name"]
        for action in tool["actions"]:
            field_names = {f["name"]
                           for f in action["fields"]}
            for name in action["stdin"]:
                assert name in field_names, tool["name"]
            for token in action["argv"]:
                for placeholder in ("{", "}"):
                    assert token.count(placeholder) in (0, 1)


def test_build_command():
    tool = next(t for t in TOOLS
                if t["name"] == "cardano-address")
    argv, stdin = build_command(
        tool, tool["actions"][0],
        {"payment": "ab" * 32, "stake": ""})
    assert argv == ["cardano-address", "ab" * 32]
    argv, _ = build_command(
        tool, tool["actions"][0],
        {"payment": "ab" * 32, "stake": "cd" * 32})
    assert "--stake-pubkey" in argv


def test_secret_goes_to_stdin_not_argv():
    tool = next(t for t in TOOLS
                if t["name"] == "musig2-coordinator")
    action = tool["actions"][1]
    argv, stdin = build_command(
        tool, action,
        {"message": "hello", "keys": "aa,bb"})
    assert "aa,bb" not in " ".join(argv)
    assert stdin == "aa,bb\n"


def test_dispatch_table():
    from crypto_tools_gui.dispatch import TOOL_MODULES
    assert set(TOOL_MODULES) == {t["name"] for t in TOOLS}
    assert len(TOOL_MODULES) == 53


def test_gui_smoke():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from PySide6.QtWidgets import QApplication
    except ImportError:
        print("SKIP gui smoke: PySide6 not installed")
        return
    app = QApplication([])
    from crypto_tools_gui.app import MainWindow
    window = MainWindow()
    assert window.tree.topLevelItemCount() == 9
    # every tool panel builds without error
    for tool in TOOLS:
        window.panel.show_tool(tool)
        for index in range(len(tool["actions"])):
            window.panel.action_box.setCurrentIndex(index)
    # Cancel stops a long-running tool.
    import shutil
    import time
    if shutil.which("vanity-address"):
        tool = next(t for t in TOOLS
                    if t["name"] == "vanity-address")
        window.panel.show_tool(tool)
        window.panel.inputs["prefix"].setText("zzzzzzzz")
        window.panel._run()
        for _ in range(30):
            app.processEvents()
            time.sleep(0.1)
            if window.panel.process is not None:
                break
        assert window.panel.process is not None
        assert window.panel.cancel_button.isEnabled()
        window.panel._cancel()
        for _ in range(50):
            app.processEvents()
            time.sleep(0.1)
            if window.panel.process is None:
                break
        assert window.panel.process is None
        assert "[cancelled]" in \
            window.panel.output.toPlainText()
        assert window.panel.run_button.isEnabled()
    window.close()
    app.quit()


if __name__ == "__main__":
    for _name, _fn in sorted(list(globals().items())):
        if _name.startswith("test_"):
            _fn()
            print(f"PASS {_name}")
