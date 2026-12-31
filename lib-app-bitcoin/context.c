/*******************************************************************************
 *   Ledger App - Bitcoin Wallet
 *   (c) 2016-2019 Ledger
 *
 *  Licensed under the Apache License, Version 2.0 (the "License");
 *  you may not use this file except in compliance with the License.
 *  You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 *  Unless required by applicable law or agreed to in writing, software
 *  distributed under the License is distributed on an "AS IS" BASIS,
 *  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 *  See the License for the specific language governing permissions and
 *  limitations under the License.
 ********************************************************************************/

#include "context.h"
#include "filesystem.h"
#include "ledger_assert.h"

context_t context;
storage_t const N_real;

/*
 * A known trusted input key lets the host forge input amounts, because the
 * legacy sighash does not commit to them. An all-zero key is therefore treated
 * as uninitialized even if the record claims otherwise.
 */
static bool trusted_input_key_is_usable(void) {
  uint8_t acc = 0;

  if (g_nvram_data.magic != STORAGE_MAGIC) {
    return false;
  }
  for (size_t i = 0; i < sizeof(g_nvram_data.bkp.trustedinput_key); i++) {
    acc |= g_nvram_data.bkp.trustedinput_key[i];
  }
  return acc != 0;
}

static void init_trusted_input_key(void) {
  storage_t fresh;

  if (trusted_input_key_is_usable()) {
    return;
  }

  memset(&fresh, 0, sizeof(fresh));
  fresh.magic = STORAGE_MAGIC;
  cx_rng(fresh.bkp.trustedinput_key, sizeof(fresh.bkp.trustedinput_key));
  nvm_write((void *)&N_real, &fresh, sizeof(fresh));
  explicit_bzero(&fresh, sizeof(fresh));

  // Refuse to serve trusted inputs under a key we failed to persist.
  LEDGER_ASSERT(trusted_input_key_is_usable(),
                "Trusted input key init failed\n");
}

/**
 * Initialize the application context on boot
 */
void context_init() {
  PRINTF("Context init\n");
  PRINTF("Backup size %d\n", sizeof(g_nvram_data.bkp));
  init_trusted_input_key();
  memset(&context, 0, sizeof(context));
  context.currentOutputOffset = 0;
  context.outputParsingState = OUTPUT_PARSING_NUMBER_OUTPUTS;
  memset(context.totalOutputAmount, 0, sizeof(context.totalOutputAmount));
  context.changeOutputFound = 0;
  context.segwitWarningSeen = 0;
}
