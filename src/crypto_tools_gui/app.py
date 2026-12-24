"""Crypto Tools GUI: all 62 tools in one offline window.

The GUI runs the same CLI commands the tools ship, as
subprocesses, feeding secret fields through stdin (the
CLIs prompt with getpass). Nothing leaves the machine.
"""
import shutil
import sys

from PySide6.QtCore import Qt, QProcess
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFormLayout, QHBoxLayout,
    QLabel, QLineEdit, QMainWindow, QPlainTextEdit,
    QPushButton, QSplitter, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget, QFileDialog)

from crypto_tools_gui.registry import CATEGORIES, TOOLS
from crypto_tools_gui.dispatch import is_frozen, run_tool
from crypto_tools_gui.runner import (build_command,
                                     install_command)

STYLE = """
QMainWindow, QWidget { background: #14161c; color: #e6e9f0;
  font-size: 14px; }
QTreeWidget { background: #1a1d26; border: none;
  padding: 6px; }
QTreeWidget::item { padding: 4px 2px; }
QTreeWidget::item:selected { background: #2b3350;
  border-radius: 4px; }
QLineEdit, QComboBox, QPlainTextEdit {
  background: #1f232f; border: 1px solid #333a4d;
  border-radius: 6px; padding: 6px; }
QPushButton { background: #2f6fed; color: white;
  border: none; border-radius: 6px; padding: 8px 18px;
  font-weight: 600; }
QPushButton:hover { background: #3d7bff; }
QPushButton:disabled { background: #39415a; }
QLabel#title { font-size: 22px; font-weight: 700; }
QLabel#desc { color: #aab3c5; }
QLabel#badge { color: #7ee2a0; font-weight: 600; }
"""


class ToolPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.tool = None
        self.process = None
        layout = QVBoxLayout(self)
        self.title = QLabel("Select a tool")
        self.title.setObjectName("title")
        self.desc = QLabel("")
        self.desc.setObjectName("desc")
        self.desc.setWordWrap(True)
        self.status = QLabel("")
        self.action_box = QComboBox()
        self.action_box.currentIndexChanged.connect(
            self._rebuild_form)
        self.form = QFormLayout()
        self.form_widget = QWidget()
        self.form_widget.setLayout(self.form)
        self.custom = QLineEdit()
        self.custom.setPlaceholderText(
            "Extra CLI arguments (optional)")
        self.run_button = QPushButton("Run")
        self.run_button.clicked.connect(self._run)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self._cancel)
        self.copy_button = QPushButton("Copy output")
        self.copy_button.clicked.connect(
            lambda: QApplication.clipboard().setText(
                self.output.toPlainText()))
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("monospace"))
        buttons = QHBoxLayout()
        buttons.addWidget(self.run_button)
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.copy_button)
        buttons.addStretch()
        layout.addWidget(self.title)
        layout.addWidget(self.desc)
        layout.addWidget(self.status)
        layout.addWidget(self.action_box)
        layout.addWidget(self.form_widget)
        layout.addWidget(self.custom)
        layout.addLayout(buttons)
        layout.addWidget(self.output, 1)
        self.inputs = {}

    def show_tool(self, tool):
        self.tool = tool
        self.title.setText(tool["title"])
        self.desc.setText(tool["desc"])
        installed = is_frozen() or \
            shutil.which(tool["command"])
        self.status.setText(
            f"Command: {tool['command']}   |   "
            + ("bundled" if is_frozen() else
               "installed" if installed else
               "not installed: " + install_command(tool))
            + f"   |   {tool['repo']}")
        self.action_box.clear()
        for action in tool["actions"]:
            self.action_box.addItem(action["label"])
        self.output.clear()
        self._rebuild_form()

    def _action(self):
        return self.tool["actions"][
            self.action_box.currentIndex()]

    def _rebuild_form(self):
        if not self.tool:
            return
        while self.form.rowCount():
            self.form.removeRow(0)
        self.inputs = {}
        for field in self._action()["fields"]:
            kind = field["kind"]
            if kind.startswith("choice:"):
                widget = QComboBox()
                widget.addItems(kind[7:].split(","))
                widget.setCurrentText(field["default"])
            elif kind == "file":
                widget = QWidget()
                row = QHBoxLayout(widget)
                row.setContentsMargins(0, 0, 0, 0)
                edit = QLineEdit(field["default"])
                browse = QPushButton("Browse")
                browse.clicked.connect(
                    lambda _=False, e=edit: e.setText(
                        QFileDialog.getOpenFileName(
                            self, "Choose file")[0]
                        or e.text()))
                row.addWidget(edit, 1)
                row.addWidget(browse)
                widget.edit = edit
            else:
                widget = QLineEdit(field["default"])
                if kind == "secret":
                    widget.setEchoMode(
                        QLineEdit.EchoMode.Password)
                    widget.setPlaceholderText(
                        "hidden, sent via stdin, "
                        "never stored")
            self.inputs[field["name"]] = widget
            self.form.addRow(field["label"], widget)

    def _values(self):
        values = {}
        for name, widget in self.inputs.items():
            if isinstance(widget, QComboBox):
                values[name] = widget.currentText()
            elif hasattr(widget, "edit"):
                values[name] = widget.edit.text()
            else:
                values[name] = widget.text()
        return values

    def _run(self):
        if self.process is not None:
            return
        argv, stdin_text = build_command(
            self.tool, self._action(), self._values(),
            self.custom.text())
        if not is_frozen() and not shutil.which(argv[0]):
            self.output.setPlainText(
                f"{argv[0]} is not installed.\n"
                f"Install it with:\n  "
                f"{install_command(self.tool)}\n"
                "or install everything: pip install "
                "\"crypto-tools-gui[tools] @ "
                "git+https://github.com/deyman12/"
                "crypto-tools-gui.git\"")
            return
        self.output.setPlainText("$ " + " ".join(argv)
                                 + "\n")
        self.run_button.setEnabled(False)
        self.run_button.setText("Running...")
        self.cancel_button.setEnabled(True)
        self._cancelled = False
        self.process = QProcess(self)
        self.process.setProcessChannelMode(
            QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(
            self._read_output)
        self.process.finished.connect(self._finished)
        self.process.start(argv[0], argv[1:])
        if stdin_text:
            self.process.write(stdin_text.encode())
        self.process.closeWriteChannel()

    def _read_output(self):
        data = bytes(
            self.process.readAllStandardOutput())
        self.output.appendPlainText(
            data.decode(errors="replace").rstrip("\n"))

    def _cancel(self):
        if self.process is None:
            return
        self._cancelled = True
        self.cancel_button.setEnabled(False)
        self.output.appendPlainText("[cancelling...]")
        self.process.terminate()
        # Escalate if the tool ignores SIGTERM.
        from PySide6.QtCore import QTimer
        QTimer.singleShot(
            3000,
            lambda: self.process and self.process.kill())

    def _finished(self, code, _status):
        if getattr(self, "_cancelled", False):
            self.output.appendPlainText("[cancelled]")
        else:
            self.output.appendPlainText(
                f"\n[exit code {code}]")
        self.run_button.setEnabled(True)
        self.run_button.setText("Run")
        self.cancel_button.setEnabled(False)
        self.process = None


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(
            "Crypto Tools - 62 offline tools")
        self.resize(1100, 720)
        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "Search tools...")
        self.search.textChanged.connect(self._filter)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.itemClicked.connect(self._selected)
        self.panel = ToolPanel()
        self._build_tree("")
        left = QWidget()
        left_layout = QVBoxLayout(left)
        badge = QLabel("OFFLINE - secrets never leave "
                       "this machine")
        badge.setObjectName("badge")
        left_layout.addWidget(badge)
        left_layout.addWidget(self.search)
        left_layout.addWidget(self.tree, 1)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left)
        splitter.addWidget(self.panel)
        splitter.setSizes([320, 780])
        self.setCentralWidget(splitter)
        self.panel.show_tool(TOOLS[0])

    def _build_tree(self, query):
        self.tree.clear()
        for category in CATEGORIES:
            tools = [t for t in TOOLS
                     if t["category"] == category
                     and (query.lower() in t["title"].lower()
                          or query.lower() in t["name"])]
            if not tools:
                continue
            parent = QTreeWidgetItem(
                [f"{category} ({len(tools)})"])
            parent.setFlags(
                parent.flags()
                & ~Qt.ItemFlag.ItemIsSelectable)
            for tool in tools:
                item = QTreeWidgetItem([tool["title"]])
                item.setData(0, Qt.ItemDataRole.UserRole,
                             tool["name"])
                parent.addChild(item)
            self.tree.addTopLevelItem(parent)
            parent.setExpanded(True)

    def _filter(self, text):
        self._build_tree(text)

    def _selected(self, item, _column):
        name = item.data(0, Qt.ItemDataRole.UserRole)
        if name:
            tool = next(t for t in TOOLS
                        if t["name"] == name)
            self.panel.show_tool(tool)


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
    app = QApplication(argv or sys.argv)
    app.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
