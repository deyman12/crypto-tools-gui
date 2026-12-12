import multiprocessing
import sys

from crypto_tools_gui.cli import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    raise SystemExit(main(sys.argv))
