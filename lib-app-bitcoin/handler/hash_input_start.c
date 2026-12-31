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

#include "io.h"

#include "apdu_constants.h"
#include "context.h"
#include "display_variables.h"
#include "extensions.h"
#include "swap.h"
#include "transaction.h"
#include "ui.h"

#define P1_FIRST 0x00
#define P1_NEXT 0x80
#define P2_NEW 0x00
#define P2_NEW_SEGWIT 0x02
#define P2_NEW_SEGWIT_CASHADDR 0x03
#define P2_NEW_SEGWIT_OVERWINTER 0x04
#define P2_NEW_SEGWIT_SAPLING 0x05
#define P2_CONTINUE 0x80

int user_action_segwit_warning(unsigned char confirming) {
  if (confirming) {
    context.segwitWarningSeen = 1;
    return io_send_response_pointer(G_io_apdu_buffer, context.outLength, SW_OK);
  }
  // The parse may already be complete, so a rejection must end the
  // transaction, not only this APDU.
  context.transactionContext.transactionState = TRANSACTION_NONE;
  context.outLength = 0;
  return io_send_sw(SW_CONDITIONS_OF_USE_NOT_SATISFIED);
}

/*
 * Function: handler_hash_input_start
 * -----------------------------------
 * Handles the start of input hashing for a transaction.
 * This function is defined as WEAK and can be overridden in the application own
 * sources.
 *
 * The function manages the initialization and parsing of input data for hashing
 * a transaction. It sets transaction parameters based on the instruction
 * parameters, including flags for SegWit, CashAddr, Overwinter, and Sapling. It
 * handles warnings for SegWit inputs, requests approval if needed, and starts
 * parsing the transaction data for signature. Finally, it sends the response
 * after parsing is complete.
 *
 * Parameters:
 *   - buffer: Pointer to the buffer containing transaction data.
 *   - p1: Instruction parameter 1.
 *   - p2: Instruction parameter 2.
 *
 */
WEAK unsigned short handler_hash_input_start(buffer_t *buffer, uint8_t p1,
                                             uint8_t p2) {
  if (p1 == P1_FIRST) {
    // Initialize
    context.transactionContext.transactionState = TRANSACTION_NONE;
    context.transactionHashOption = TRANSACTION_HASH_BOTH;
    // The hashes restart here, so an output review left unfinished must not
    // carry its buffer, subtotal or open screen into the new pass.
    hash_input_finalize_full_reset();
    if (context.transactionContext.firstSigned) {
      ui_transaction_abandon();
    }
  } else if (p1 != P1_NEXT) {
    return io_send_sw(SW_INCORRECT_P1_P2);
  } else if (context.transactionContext.transactionState == TRANSACTION_NONE) {
    // The parser would read this chunk as a new header and skip the reset
    // above, keeping the old review, so a new transaction must use P1_FIRST.
    return io_send_sw(SW_CONDITIONS_OF_USE_NOT_SATISFIED);
  }

  if ((p2 == P2_NEW) || (p2 == P2_NEW_SEGWIT) ||
      (p2 == P2_NEW_SEGWIT_CASHADDR) || (p2 == P2_NEW_SEGWIT_OVERWINTER) ||
      (p2 == P2_NEW_SEGWIT_SAPLING)) {
    if (p1 == P1_FIRST) {
      unsigned char usingSegwit =
          (p2 == P2_NEW_SEGWIT) || (p2 == P2_NEW_SEGWIT_CASHADDR) ||
          (p2 == P2_NEW_SEGWIT_OVERWINTER) || (p2 == P2_NEW_SEGWIT_SAPLING);
      // The signature count cannot bound the session, because a host can pad
      // the input total with inputs this device never signs. Bind the approval
      // to the first master transaction instead; later passes are P2_CONTINUE.
      if (G_called_from_swap) {
        if (G_swap_data.master_transaction_started) {
          PRINTF("Second master transaction refused in swap mode\n");
          return io_send_sw(SW_CONDITIONS_OF_USE_NOT_SATISFIED);
        }
        G_swap_data.master_transaction_started = 1;
      }
      // Master transaction reset
      context.transactionContext.firstSigned = 1;
      context.transactionContext.consumeP2SH = 0;
      context.transactionContext.relaxed = 0;
      context.usingSegwit = usingSegwit;

      if (COIN_KIND == COIN_KIND_BITCOIN_CASH) {
        unsigned char usingCashAddr = (p2 == P2_NEW_SEGWIT_CASHADDR);
        context.usingCashAddr = usingCashAddr;
      } else {
        context.usingCashAddr = 0;
      }

      context.usingOverwinter = 0;
      if ((COIN_KIND == COIN_KIND_ZCASH) || (COIN_KIND == COIN_KIND_KOMODO) ||
          (COIN_KIND == COIN_KIND_ZCLASSIC) ||
          (COIN_KIND == COIN_KIND_RESISTANCE)) {
        if (p2 == P2_NEW_SEGWIT_OVERWINTER) {
          context.usingOverwinter = ZCASH_USING_OVERWINTER;
        } else if (p2 == P2_NEW_SEGWIT_SAPLING) {
          context.usingOverwinter = ZCASH_USING_OVERWINTER_SAPLING;
        }
      }
      context.overwinterSignReady = 0;
      context.segwitParsedOnce = 0;
      // Initialize for screen pairing
      memset(&context.tmpCtx.output, 0, sizeof(context.tmpCtx.output));
      context.tmpCtx.output.changeAccepted = 1;
      // Continuing passes (P2=0x80) keep both, so the warning shows once per
      // transaction
      context.segwitWarningSeen = 0;
      context.segwitUnverifiedInput = 0;
    }
  } else if (p2 != P2_CONTINUE) {
    return io_send_sw(SW_INCORRECT_P1_P2);
  }

  // Start parsing of the 1st chunk
  context.transactionBufferPointer = (uint8_t *)buffer->ptr;
  context.transactionDataRemaining = buffer->size;

  transaction_parse(PARSE_MODE_SIGNATURE);

  // Warn on what the parser read rather than on the APDU shape, which the host
  // chooses. Swap never gets here: the parser refuses untrusted inputs there.
  if (context.segwitUnverifiedInput && !context.segwitWarningSeen) {
    request_segwit_input_approval();
    return 0;
  }

  return io_send_response_pointer(G_io_apdu_buffer, context.outLength, SW_OK);
}
