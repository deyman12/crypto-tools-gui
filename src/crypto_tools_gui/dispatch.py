"""Run a bundled tool CLI inside this process.

The frozen executable bundles all 62 tool packages.
Panels invoke ``<exe> --run-tool <name> <args...>`` so
each tool still runs as its own subprocess with its own
stdin, exactly like the installed CLI.
"""
import importlib
import sys

TOOL_MODULES = {
    "seed-rescue": "seed_rescue.cli",
    "seedsplit": "seedsplit.cli",
    "seedforge": "seedforge.cli",
    "wif-rescue": "wif_rescue.cli",
    "electrum-seed": "electrum_seed.cli",
    "shamir-secret": "shamir_secret.cli",
    "keystore-tool": "keystore_tool.cli",
    "brainwallet-auditor": "brainwallet_auditor.cli",
    "chainkeys": "chainkeys.cli",
    "xpub-toolkit": "xpub_toolkit.cli",
    "descriptor-toolkit": "descriptor_toolkit.cli",
    "solana-wallet": "solana_wallet.cli",
    "monero-address": "monero_address.cli",
    "vanity-address": "vanity_address.cli",
    "oniongen": "oniongen.cli",
    "btc-tx-signer": "btc_tx_signer.cli",
    "eth-tx-signer": "eth_tx_signer.cli",
    "sign-message": "sign_message.cli",
    "psbt-inspector": "psbt_inspector.cli",
    "htlc-builder": "htlc_builder.cli",
    "taproot-tree": "taproot_tree.cli",
    "miniscript-policy": "miniscript_policy.cli",
    "sigaudit": "sigaudit.cli",
    "silent-pay": "silent_pay.cli",
    "bolt11-inspector": "bolt11_inspector.cli",
    "coinjoin-analyzer": "coinjoin_analyzer.cli",
    "sealbox": "sealbox.cli",
    "timecapsule": "timecapsule.cli",
    "merkle-tree": "merkle_tree.cli",
    "address-validator": "address_validator.cli",
    "tx-decoder": "tx_decoder.cli",
    "descriptor-addresses": "descriptor_addresses.cli",
    "multisig-address": "multisig_address.cli",
    "coin-selection": "coin_selection.cli",
    "diceware-generator": "diceware_generator.cli",
    "musig2-coordinator": "musig2_coordinator.cli",
    "frost-dealer": "frost_dealer.cli",
    "adaptor-swap": "adaptor_swap.cli",
    "dlc-oracle": "dlc_oracle.cli",
    "vrf-tool": "vrf_tool.cli",
    "pedersen-commit": "pedersen_commit.cli",
    "cardano-address": "cardano_address.cli",
    "xrp-toolkit": "xrp_toolkit.cli",
    "cosmos-toolkit": "cosmos_toolkit.cli",
    "tron-toolkit": "tron_toolkit.cli",
    "zcash-transparent": "zcash_transparent.cli",
    "lightning-keys": "lightning_keys_tool.cli",
    "entropy-auditor": "entropy_auditor.cli",
    "nonce-bias-detector": "nonce_bias_detector.cli",
    "puzzle-calculator": "puzzle_calculator.cli",
    "hash-toolkit": "hash_toolkit.cli",
    "base-converter": "base_converter.cli",
    "totp-tool": "totp_tool.cli",
    "seasign": "seasign.cli",
    "randstorm-audit": "randstorm_auditor.cli",
    "wallet-dat-audit": "wallet_dat_auditor.cli",
    "csidh-tool": "csidh_tool.cli",
    "kangaroo-solver": "kangaroo_solver.cli",
    "hnp-lattice": "hnp_lattice.cli",
    "ckks-bootstrap-bench": "ckks_bootstrap_bench.cli",
    "coldcard-entropy-auditor": "coldcard_entropy_auditor.cli",
    "burn-address": "burn_address.cli",
}


def run_tool(name, argv):
    module_name = TOOL_MODULES.get(name)
    if module_name is None:
        print(f"unknown tool: {name}", file=sys.stderr)
        return 2
    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        print(f"{name} is not bundled/installed: {exc}",
              file=sys.stderr)
        return 1
    result = module.main(argv)
    return result if isinstance(result, int) else 0


def is_frozen():
    return getattr(sys, "frozen", False)
