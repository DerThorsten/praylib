"""raylib [core] example - compute hash

Ported from raylib/examples/core/core_compute_hash.c (original by Ramon Santamaria, zlib license).

ComputeCRC32() / ComputeMD5() / ComputeSHA1() / ComputeSHA256() / EncodeDataBase64()
are not bound: python's zlib, hashlib and base64 do the same.
"""
import base64
import hashlib
import zlib

import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - compute hash")

# UI controls variables
text_input = "The quick brown fox jumps over the lazy dog."
text_box_edit_mode = False
btn_compute_hashes = False

# Data hash values (hex text)
EMPTY_HASH = "00000000"
hash_crc32 = hash_md5 = hash_sha1 = hash_sha256 = EMPTY_HASH

# Base64 encoded data
base64_text = ""

pr.set_target_fps(60)


def frame(dt):
    global text_input, text_box_edit_mode, btn_compute_hashes
    global hash_crc32, hash_md5, hash_sha1, hash_sha256, base64_text
    # Update
    if btn_compute_hashes:
        data = text_input.encode()
        base64_text = base64.b64encode(data).decode()  # Encode data to Base64 string

        hash_crc32 = f"{zlib.crc32(data):08X}"  # Compute CRC32 hash code (4 bytes)
        hash_md5 = hashlib.md5(data).hexdigest().upper()  # Compute MD5 hash code (16 bytes)
        hash_sha1 = hashlib.sha1(data).hexdigest().upper()  # Compute SHA1 hash code (20 bytes)
        hash_sha256 = hashlib.sha256(data).hexdigest().upper()  # Compute SHA256 hash code (32 bytes)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, 20)
    gui.set_style(gui.DEFAULT, gui.TEXT_SPACING, 2)
    gui.label((40, 26, 720, 32), "INPUT DATA (TEXT):")
    gui.set_style(gui.DEFAULT, gui.TEXT_SPACING, 1)
    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, 10)

    result, text_input = gui.text_box((40, 64, 720, 32), text_input, 95, text_box_edit_mode)
    if result:
        text_box_edit_mode = not text_box_edit_mode

    btn_compute_hashes = gui.button((40, 64 + 40, 720, 32), "COMPUTE INPUT DATA HASHES")

    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, 20)
    gui.set_style(gui.DEFAULT, gui.TEXT_SPACING, 2)
    gui.label((40, 160, 720, 32), "INPUT DATA HASH VALUES:")
    gui.set_style(gui.DEFAULT, gui.TEXT_SPACING, 1)
    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, 10)

    gui.set_style(gui.TEXTBOX, gui.TEXT_READONLY, 1)
    gui.label((40, 200, 120, 32), "CRC32 [32 bit]:")
    gui.text_box((40 + 120, 200, 720 - 120, 32), hash_crc32, 120, False)
    gui.label((40, 200 + 36, 120, 32), "MD5 [128 bit]:")
    gui.text_box((40 + 120, 200 + 36, 720 - 120, 32), hash_md5, 120, False)
    gui.label((40, 200 + 36 * 2, 120, 32), "SHA1 [160 bit]:")
    gui.text_box((40 + 120, 200 + 36 * 2, 720 - 120, 32), hash_sha1, 120, False)
    gui.label((40, 200 + 36 * 3, 120, 32), "SHA256 [256 bit]:")
    gui.text_box((40 + 120, 200 + 36 * 3, 720 - 120, 32), hash_sha256, 120, False)

    gui.set_state(gui.STATE_FOCUSED)
    gui.label((40, 200 + 36 * 5 - 30, 320, 32), "BONUS - BAS64 ENCODED STRING:")
    gui.set_state(gui.STATE_NORMAL)
    gui.label((40, 200 + 36 * 5, 120, 32), "BASE64 ENCODING:")
    gui.text_box((40 + 120, 200 + 36 * 5, 720 - 120, 32), base64_text, 120, False)
    gui.set_style(gui.TEXTBOX, gui.TEXT_READONLY, 0)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
