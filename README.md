# Fuji Receipt Verifier

A small read-only tool for Avalanche Fuji C-Chain developers who need to distinguish a faucet success message from a confirmed native transfer. It checks chain ID 43113, transaction and receipt identity, block identity, success status, recipient and exact amount in wei. Current balance is reported separately and is not proof of the particular transfer.

## Run
Python 3.10+; no third-party dependencies. Run `python -m unittest -v` for 10 deterministic fixture tests. For a live check, run `python fuji_receipt.py <transaction-hash> <recipient-address> 0.5` with your own public transaction details. Exit codes: 0 verified, 1 pending/mismatch/reverted, 2 error.

## Status and boundaries
Initial CLI prototype; 10 local mock-RPC tests passed. No live RPC verification by this CLI has yet been confirmed. No custody, private keys, wallet permissions, faucet requests or signing. This does not certify economic finality or identify the transfer sender as an official faucet. No claimed adoption or grant award. Intended next steps: live integration fixture, explicit source-address validation, user-facing receipt reports, support for documented Avalanche testnet L1 endpoints and reproducible failure cases.

Official network specification: https://build.avax.network/docs/primary-network

MIT license. Not affiliated with or endorsed by Avalanche or Ava Labs.
