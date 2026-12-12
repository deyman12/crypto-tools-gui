"""Entry point: tool dispatch without importing Qt."""
import sys

from crypto_tools_gui.dispatch import run_tool


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv[1:])
    if args[:1] == ["--run-tool"]:
        if len(args) < 2:
            print("usage: --run-tool <name> [args...]",
                  file=sys.stderr)
            return 2
        return run_tool(args[1], args[2:])
    if args[:1] in (["--version"], ["-V"]):
        from crypto_tools_gui import __version__
        print(f"crypto-tools-gui {__version__}")
        return 0
    from crypto_tools_gui.app import main as gui_main
    return gui_main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
