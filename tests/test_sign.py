from pathlib import Path

from ledger_bitcoin import WalletPolicy, PartialSignature

from ledger_bitcoin.psbt import PSBT

from ragger_bitcoin import RaggerClient
from ragger_bitcoin.ragger_instructions import Instructions
from ragger.navigator import Navigator
from ragger.firmware import Firmware
tests_root: Path = Path(__file__).parent


CURRENCY_TICKER = "TEST"


def sign_psbt_instruction_approve(model: Firmware) -> Instructions:
    instructions = Instructions(model)

    if model.name.startswith("nano"):
        instructions.new_request("Accept")
        instructions.same_request("Accept")
    else:
        instructions.review_start()
        instructions.review_fees()
        instructions.confirm_transaction()
    return instructions


def sign_psbt_instruction_approve_2(model: Firmware) -> Instructions:
    instructions = Instructions(model)

    if model.name.startswith("nano"):
        instructions.new_request("Accept")
        instructions.new_request("Accept")
    else:
        instructions.review_start()
        instructions.review_fees(fees_on_same_request=False)
        instructions.confirm_transaction()
    return instructions


def open_psbt_from_file(filename: str) -> PSBT:
    raw_psbt_base64 = open(filename, "r").read()

    psbt = PSBT()
    psbt.deserialize(raw_psbt_base64)
    return psbt


def test_sign_psbt_singlesig_pkh_1to1(
        navigator: Navigator, firmware: Firmware, client: RaggerClient, test_name: str):

    # PSBT for a legacy 1-input 1-output spend (no change address)
    psbt = open_psbt_from_file(f"{tests_root}/psbt/singlesig/pkh-1to1.psbt")

    wallet = WalletPolicy(
        "",
        "pkh(@0/**)",
        ["[f5acc2fd/44'/1'/0']tpubDCwYjpDhUdPGP5rS3wgNg13mTrrjBuG8V9VpWbyptX6TRPbNoZVXsoVUSkCjmQ8jJycjuDKBb9eataSymXakTTaGifxR6kmVsfFehH1ZgJT"],
    )

    # expected sigs:
    # #0:
    #  "pubkey" : "02ee8608207e21028426f69e76447d7e3d5e077049f5e683c3136c2314762a4718",
    #  "signature" : "3045022100b91bc51f2219cf2be2686dc7bee10d9433988838275875e196a79ba45236009702202e1214c69dd23d17377ff8430ae71bea806a32ca7c53a1cba35bf65d86aa5b9201"
    result = client.sign_psbt(psbt, wallet, None, navigator=navigator,
                              instructions=sign_psbt_instruction_approve(firmware),
                              testname=test_name)

    assert result == [(0, PartialSignature(pubkey=bytes.fromhex("02ee8608207e21028426f69e76447d7e3d5e077049f5e683c3136c2314762a4718"), signature=bytes.fromhex(
        "3045022100b91bc51f2219cf2be2686dc7bee10d9433988838275875e196a79ba45236009702202e1214c69dd23d17377ff8430ae71bea806a32ca7c53a1cba35bf65d86aa5b9201")))]


def test_sign_psbt_singlesig_sh_wpkh_1to2(
        navigator: Navigator, firmware: Firmware, client: RaggerClient, test_name: str):

    # PSBT for a wrapped segwit 1-input 2-output spend (1 change address)
    psbt = open_psbt_from_file(f"{tests_root}/psbt/singlesig/sh-wpkh-1to2.psbt")

    wallet = WalletPolicy(
        "",
        "sh(wpkh(@0/**))",
        ["[f5acc2fd/49'/1'/0']tpubDC871vGLAiKPcwAw22EjhKVLk5L98UGXBEcGR8gpcigLQVDDfgcYW24QBEyTHTSFEjgJgbaHU8CdRi9vmG4cPm1kPLmZhJEP17FMBdNheh3"],
    )

    # expected sigs:
    # #0:
    #  "pubkey" : "024ba3b77d933de9fa3f9583348c40f3caaf2effad5b6e244ece8abbfcc7244f67",
    #  "signature" : "30440220020819092acc4891f166c0e013c60ac8763a03b7f8ec434a2673b21476fc7b73022074074418823aa86568930945fd968f2d1be7de4f1eeead8b030ebb21245ddb8201"
    result = client.sign_psbt(psbt, wallet, None, navigator=navigator,
                              instructions=sign_psbt_instruction_approve_2(firmware),
                              testname=test_name)

    assert len(result) == 1

    assert result == [(
        0,
        PartialSignature(
            pubkey=bytes.fromhex(
                "024ba3b77d933de9fa3f9583348c40f3caaf2effad5b6e244ece8abbfcc7244f67"),
            signature=bytes.fromhex(
                "30440220020819092acc4891f166c0e013c60ac8763a03b7f8ec434a2673b21476fc7b73022074074418823aa86568930945fd968f2d1be7de4f1eeead8b030ebb21245ddb8201"
            )
        )
    )]


def test_sign_psbt_singlesig_wpkh_1to2(
        navigator: Navigator, firmware: Firmware, client: RaggerClient, test_name: str):

    # PSBT for a legacy 1-input 2-output spend (1 change address)
    psbt = open_psbt_from_file(f"{tests_root}/psbt/singlesig/wpkh-1to2.psbt")

    wallet = WalletPolicy(
        "",
        "wpkh(@0/**)",
        ["[f5acc2fd/84'/1'/0']tpubDCtKfsNyRhULjZ9XMS4VKKtVcPdVDi8MKUbcSD9MJDyjRu1A2ND5MiipozyyspBT9bg8upEp7a8EAgFxNxXn1d7QkdbL52Ty5jiSLcxPt1P"],
    )

    result = client.sign_psbt(psbt, wallet, None, navigator=navigator,
                              instructions=sign_psbt_instruction_approve_2(firmware),
                              testname=test_name)
    result = client.sign_psbt(psbt, wallet, None, navigator=navigator,
                              instructions=sign_psbt_instruction_approve_2(firmware),
                              testname=f"{test_name}_2")

    # expected sigs
    # #0:
    #   "pubkey" : "03ee2c3d98eb1f93c0a1aa8e5a4009b70eb7b44ead15f1666f136b012ad58d3068",
    #   "signature" : "304402206de1deba599ef916991e627309541178b79c3de82d766322e223af46de82f98802203b5d9a0211f8386d0d48e1b3b6e76e7f269d0db7a5f3c728242e53e2fecb36bd01"

    assert result == [(0, PartialSignature(pubkey=bytes.fromhex("03ee2c3d98eb1f93c0a1aa8e5a4009b70eb7b44ead15f1666f136b012ad58d3068"), signature=bytes.fromhex(
        "304402206de1deba599ef916991e627309541178b79c3de82d766322e223af46de82f98802203b5d9a0211f8386d0d48e1b3b6e76e7f269d0db7a5f3c728242e53e2fecb36bd01")))]


def test_sign_psbt_singlesig_wpkh_2to2(
        navigator: Navigator, firmware: Firmware, client: RaggerClient, test_name: str):
    # PSBT for a legacy 2-input 2-output spend (1 change address)

    psbt = open_psbt_from_file(f"{tests_root}/psbt/singlesig/wpkh-2to2.psbt")

    wallet = WalletPolicy(
        "",
        "wpkh(@0/**)",
        ["[f5acc2fd/84'/1'/0']tpubDCtKfsNyRhULjZ9XMS4VKKtVcPdVDi8MKUbcSD9MJDyjRu1A2ND5MiipozyyspBT9bg8upEp7a8EAgFxNxXn1d7QkdbL52Ty5jiSLcxPt1P"],
    )

    result = client.sign_psbt(psbt, wallet, None, navigator=navigator,
                              instructions=sign_psbt_instruction_approve(firmware),
                              testname=test_name)

    assert result == [(
        0,
        PartialSignature(
            pubkey=bytes.fromhex(
                "03455ee7cedc97b0ba435b80066fc92c963a34c600317981d135330c4ee43ac7a3"),
            signature=bytes.fromhex(
                "3044022009845fe16ff35aea18b0e90916a40abbba274ccd8494ad1a4d8292cc5723869602207f5b7ff2f417e700472845325ffd6e4e29cc9d2cfa02e808db5466bcd468a3cd01"
            )
        )
    ), (
        1,
        PartialSignature(
            pubkey=bytes.fromhex(
                "0271b5b779ad870838587797bcf6f0c7aec5abe76a709d724f48d2e26cf874f0a0"),
            signature=bytes.fromhex(
                "30440220162dfd5561c9df00f4ad833896f63fbb58411561c96daefdf327dfd0c4da4c95022043c275f057d2a3a87e3c7619e7fa3f96b20cab9aeea56697f6ccddb97111664301"
            )
        )
    )]
