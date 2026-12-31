# End-to-end tests using Groestlcoin Testnet

These tests are implemented in Python and can be executed either using the [Speculos](https://github.com/LedgerHQ/speculos) emulator or a Ledger device.

All the commands in this folder are meant to be run from the root.

Python dependencies are listed in [requirements.txt](requirements.txt), install them using [pip](https://pypi.org/project/pip/)

```
pip install -r requirements.txt
```

## Launch with Speculos

Build the Groestlcoin Testnet application first:

```
make TARGET=nanox COIN=groestlcoin_testnet
```

Then run all the tests using:

```
pytest --device nanox --backend speculos
```

## Launch with your Ledger device

Compile and install the Groestlcoin Testnet app on your device as normal.

Be sure to have your device connected through USB (without any other software interacting with it) and run

```
pytest --device nanox --backend ledgerwallet
```
