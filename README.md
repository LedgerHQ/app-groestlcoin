# Ledger Groestlcoin Application

## Groestlcoin application

Groestlcoin wallet application for Ledger devices (Nano X, Nano S Plus, Stax, Flex and Apex P).

This application is based on the latest `app-bitcoin-legacy` application and the
`lib-app-bitcoin` library, with all other Bitcoin-derived coin variants removed. It only
supports Groestlcoin mainnet and testnet.

Groestlcoin-specific handling includes:

- Groestl-512 (double) for Base58 address checksums
- Single SHA-256 for transaction hashing, message signing and trusted inputs
- BIP-44 coin type `17'` on mainnet and `1'` on testnet
- Native SegWit with the `grs` (mainnet) and `tgrs` (testnet) HRPs

Ledger Blue and Nano S are no longer supported.

The original beta specification can be found at
<https://ledgerhq.github.io/btchip-doc/bitcoin-technical-beta.html> - with the regular
set of APDUs for standard wallet operations enabled.

## Building

The application follows the official Ledger application guidelines. Install the Ledger
Secure SDK and point `BOLOS_SDK` to it, then build either variant:

```sh
make COIN=groestlcoin
make COIN=groestlcoin_testnet
```

Useful targets:

- `make clean`
- `make listvariants`

## Testing

The `tests/` directory contains the upstream Ragger test suite adapted for
Groestlcoin Testnet. Build the testnet variant for the target device and run:

```sh
make TARGET=nanox COIN=groestlcoin_testnet
pytest tests --device nanox --backend speculos
```

The APDU specification is available in [`doc/grs.asc`](doc/grs.asc).

## How to use

This application adheres with Ledger latest application guidelines.

You can refer to
[app-boilerplate Quick start guide](https://github.com/LedgerHQ/app-boilerplate/blob/master/README.md#quick-start-guide)
for comprehensive up-to-date instructions.

## Are you developing a Ledger device application?

- See the developers' documentation on the [Developer Portal](https://developers.ledger.com/)
- [Go on Discord](https://developers.ledger.com/discord-pro/) to chat with developer support and the developer community.
