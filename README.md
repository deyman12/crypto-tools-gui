# Crypto Tools GUI

All 62 crypto production tools in one offline desktop
window: wallet recovery, address derivation, signing,
inspection, encryption, threshold signing, other chains,
and forensics utilities.

![Python 3.10+](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

## Install

GUI only (panels show the install command for any tool
that is missing):

```bash
pip install git+https://github.com/deyman12/crypto-tools-gui.git
crypto-tools-gui
```

GUI plus every tool:

```bash
pip install "crypto-tools-gui[tools] @ git+https://github.com/deyman12/crypto-tools-gui.git"
crypto-tools-gui
```

## Executable (no Python needed)

Each release ships single-file executables for Linux,
Windows, and macOS with all 62 tools bundled inside:
download `crypto-tools-gui-linux`,
`crypto-tools-gui-windows.exe`, or
`crypto-tools-gui-macos.zip` (unzip, then open
the app) from the
[releases page](https://github.com/deyman12/crypto-tools-gui/releases)
and run it. On Linux/macOS: `chmod +x` first.

The same binary doubles as every tool's CLI:

```bash
./crypto-tools-gui --run-tool hash-toolkit sha256 hello
./crypto-tools-gui --run-tool seed-rescue check "..."
```

Build it yourself:

```bash
pip install ".[tools]" pyinstaller
python packaging/build_executable.py
```

## How it works

- Searchable sidebar grouped by category, one panel per
  tool with its actions as forms.
- The GUI runs the exact CLI commands the tools ship, as
  local subprocesses. What the panel runs is printed in
  the output pane, so the GUI teaches the CLI instead of
  hiding it.
- Secret fields are masked and fed to the tool through
  stdin (the CLIs prompt with getpass). Secrets are never
  stored, logged, or transmitted. Everything is offline.
- An "extra CLI arguments" field on every panel keeps
  every flag reachable, including ones without a form
  field.

## Categories

- Recovery and Backup (8): Seed Rescue, SeedSplit,
  SeedForge, WIF Rescue, Electrum Seed, Shamir Secret,
  Keystore Tool, Brainwallet Auditor
- Addresses and Derivation (7): ChainKeys, Xpub Toolkit,
  Descriptor Toolkit, Solana Wallet, Monero Address,
  Vanity Address, OnionGen
- Signing and Transactions (7): BTC Tx Signer, ETH Tx
  Signer, Sign Message, PSBT Inspector, HTLC Builder,
  Taproot Tree, Miniscript Policy
- Inspection and Privacy (4): SigAudit, Silent Pay,
  Bolt11 Inspector, CoinJoin Analyzer
- Encryption and Data (3): SealBox, TimeCapsule,
  Merkle Tree
- Wallet Operations (6): Address Validator, Tx Decoder,
  Descriptor Addresses, Multisig Address, Coin
  Selection, Diceware Generator
- Threshold and Advanced Signing (6): MuSig2
  Coordinator, FROST Dealer, Adaptor Swap, DLC Oracle,
  VRF Tool, Pedersen Commit
- Other Chains (6): Cardano Address, XRP Toolkit,
  Cosmos Toolkit, Tron Toolkit, Zcash Transparent,
  Lightning Keys
- Forensics and Utilities (6): Entropy Auditor, Nonce
  Bias Detector, Puzzle Calculator, Hash Toolkit, Base
  Converter, TOTP Tool

Full catalog with descriptions:
https://deyman12.github.io/crypto-forensics-lab/tools.html

## Rescue Kit

The five sharpest self-rescue tools, framed by the
problem they solve, on one page:
https://deyman12.github.io/rescue-kit/

## Limits

- Long-running actions (seed recovery, vanity search)
  run in the background of the panel; output streams in
  as the tool prints it, and the Cancel button stops
  the tool (SIGTERM, then SIGKILL after 3 seconds).
- Form fields cover each tool's primary actions. Rare
  flags go through the extra-arguments field.

## License

MIT
