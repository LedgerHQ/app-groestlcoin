# ****************************************************************************
#    Ledger App Groestlcoin
#    (c) 2023 Ledger SAS.
#
#   Licensed under the Apache License, Version 2.0 (the "License");
#   you may not use this file except in compliance with the License.
#   You may obtain a copy of the License at
#
#       http://www.apache.org/licenses/LICENSE-2.0
#
#   Unless required by applicable law or agreed to in writing, software
#   distributed under the License is distributed on an "AS IS" BASIS,
#   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#   See the License for the specific language governing permissions and
#   limitations under the License.
# ****************************************************************************

########################################
#        Mandatory configuration       #
########################################

# Application version
APPVERSION_M = 2
APPVERSION_N = 4
APPVERSION_P = 15

APPDEVELOPPER="Ledger"
APPCOPYRIGHT="(c) 2024 Ledger"

VARIANT_VALUES = groestlcoin groestlcoin_testnet

# Application source files come from the vendored lib-app-bitcoin library.

# simplify for tests
ifndef COIN
COIN=groestlcoin
endif

# Enabling DEBUG flag will enable PRINTF and disable optimizations
#DEBUG = 1

ifeq ($(COIN),groestlcoin)
# Groestlcoin mainnet
BIP44_COIN_TYPE=17
BIP44_COIN_TYPE_2=17
COIN_P2PKH_VERSION=36
COIN_P2SH_VERSION=5
COIN_FAMILY=1
COIN_COINID=\"GroestlCoin\"
COIN_COINID_NAME="Groestlcoin"
COIN_COINID_SHORT=\"GRS\"
COIN_NATIVE_SEGWIT_PREFIX=\"grs\"
COIN_KIND=COIN_KIND_GROESTLCOIN
COIN_FLAGS=FLAG_SEGWIT_CHANGE_SUPPORT
APPNAME ="Groestlcoin"
PATH_APP_LOAD_PARAMS = "*/17'" "4541509'" "45'"

else ifeq ($(COIN),groestlcoin_testnet)
# Groestlcoin testnet
BIP44_COIN_TYPE=1
BIP44_COIN_TYPE_2=1
COIN_P2PKH_VERSION=111
COIN_P2SH_VERSION=196
COIN_FAMILY=1
COIN_COINID=\"GroestlCoin\"
COIN_COINID_NAME="Groestlcoin Test"
COIN_COINID_SHORT=\"TGRS\"
COIN_NATIVE_SEGWIT_PREFIX=\"tgrs\"
COIN_KIND=COIN_KIND_GROESTLCOIN_TESTNET
COIN_FLAGS=FLAG_SEGWIT_CHANGE_SUPPORT
APPNAME ="Groestlcoin Test"
PATH_APP_LOAD_PARAMS = "*/1'" "4541509'" "45'"

else ifeq ($(filter clean,$(MAKECMDGOALS)),)
$(error Unsupported COIN - use $(VARIANT_VALUES))
endif

# Groestlcoin uses Groestl-512 (double) for Base58 address checksums and a
# single SHA-256 for transaction, message and trusted input hashes.
DEFINES += HAVE_GROESTL
INCLUDES_PATH += $(BOLOS_SDK)/lib_cxng/src
APP_SOURCE_FILES += $(BOLOS_SDK)/lib_cxng/src/cx_Groestl-ref.c
APP_SOURCE_FILES += $(BOLOS_SDK)/lib_cxng/src/cx_utils.c
APP_SOURCE_FILES += $(BOLOS_SDK)/lib_cxng/src/cx_ram.c

include lib-app-bitcoin/Makefile
