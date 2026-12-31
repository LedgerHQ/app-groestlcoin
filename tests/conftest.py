import hashlib
import pytest
from pathlib import Path

from ragger.conftest import configuration
from ragger.backend.interface import BackendInterface
from ragger_bitcoin import createRaggerClient, RaggerClient
from ledger_bitcoin import tx as _btc_tx

# Groestlcoin transaction IDs are single SHA-256 instead of Bitcoin's double
# SHA-256. Adapt the test client's transaction hashing so the PSBT fixtures and
# non-witness UTXO checks follow Groestlcoin rules.
def _calc_sha256_groestlcoin(self, with_witness: bool = False):
    if with_witness:
        return _btc_tx.uint256_from_str(
            hashlib.sha256(self.serialize_with_witness()).digest()
        )
    if self.sha256 is None:
        self.sha256 = _btc_tx.uint256_from_str(
            hashlib.sha256(self.serialize_without_witness()).digest()
        )
    self.hash = hashlib.sha256(self.serialize_without_witness()).digest()
    return None


_btc_tx.CTransaction.calc_sha256 = _calc_sha256_groestlcoin

###########################
### CONFIGURATION START ###
###########################

# You can configure optional parameters by overriding the value of ragger.configuration.OPTIONAL_CONFIGURATION
# Please refer to ragger/conftest/configuration.py for their descriptions and accepted values

MNEMONIC = "glory promote mansion idle axis finger extra february uncover one trip resource lawn turtle enact monster seven myth punch hobby comfort wild raise skin"
configuration.OPTIONAL.CUSTOM_SEED = MNEMONIC
configuration.OPTIONAL.BACKEND_SCOPE = "function"


#########################
### CONFIGURATION END ###
#########################
TESTS_ROOT_DIR = Path(__file__).parent

# Pull all features from the base ragger conftest using the overridden configuration
pytest_plugins = ("ragger.conftest.base_conftest", )


@pytest.fixture
def client(backend: BackendInterface) -> RaggerClient:
    return createRaggerClient(backend, screenshot_dir=TESTS_ROOT_DIR)
