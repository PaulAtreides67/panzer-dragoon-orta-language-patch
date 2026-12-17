#!/usr/bin/env python3
r"""Panzer Dragoon Orta (Japanese Xbox disc): choose the game language and difficulty.

Give it the game's default.xbe, or the game folder that contains it:

  python pdo_patch.py                      (asks what to pick)
  python pdo_patch.py --lang de --difficulty us "D:\Games\Panzer Dragoon Orta"
  python pdo_patch.py --lang en --out patched.xbe default.xbe

Without --out the file is patched in place. The original is first saved as
default.xbe.bak. Running the script again reads that backup, so you can change
your choice at any time. With --out, the input file is only read.

Language codes: jp (Japanese), en, de, fr, es, it.
Difficulty: us (the American release's levels) or jp (as the Japanese release).
"""
import argparse
import hashlib
import os
import shutil
import struct
import sys

EXPECTED_SIZE = 4292608
STOCK_SHA1 = "03f99b30b170213c7837620bec2b706154ba89c8"
BASE = 0x10000
SECTION_COUNT_OFF = 0x11C
SECTION_VA_OFF = 0x120
HEADER_SIZE = 0x38
DIGEST_IN_HEADER = 0x24
DIGEST_LEN = 20

# (code, language byte, name shown to players), in menu order.
LANGUAGES = [
    ("jp", 0, "Japanese"),
    ("en", 1, "English"),
    ("de", 2, "German"),
    ("fr", 3, "French"),
    ("es", 4, "Spanish"),
    ("it", 5, "Italian"),
]
LANG_BYTE = dict((code, byte) for code, byte, _name in LANGUAGES)
LANG_NAME = dict((code, name) for code, _byte, name in LANGUAGES)
DIFFICULTY_PHRASE = {"us": "US difficulty", "jp": "Japanese difficulty"}


def build_patches(lang, difficulty):
    """Return the (VA, old hex, new hex) patches for the chosen language and difficulty."""
    ll = "%02x" % LANG_BYTE[lang]
    patches = [
        (0x11843, "00", ll),                              # L1: push LL on the Japanese-console path
        (0x11850, "83 f8 02 75 04", "6a %s eb 30 90" % ll),  # L2: push LL; jmp 0x11884 elsewhere
    ]
    if difficulty == "us":
        patches += [
            (0x1183E, "00 00 00 00", "01 00 00 00"),      # A
            (0x333B4,                                     # C
             "b8 07 00 00 00 33 c9 89 0d 48 26 34 00",
             "33 c9 41 89 0d 48 26 34 00 49 6a 07 58"),
            (0x33414, "a1 f8 ef 41 00", "b8 01 00 00 00"),          # D
            (0x3346A, "8b 0d 18 f0 41 00", "b9 01 00 00 00 90"),    # E
            (0x337F7, "8b 0d a0 ed 41 00", "b9 01 00 00 00 90"),    # F
        ]
    else:
        patches += [
            (0x1184C, "01 00 00 00", "00 00 00 00"),                # G
            (0x33414, "a1 f8 ef 41 00", "b8 00 00 00 00"),          # D'
            (0x3346A, "8b 0d 18 f0 41 00", "b9 00 00 00 00 90"),    # E'
            (0x337F7, "8b 0d a0 ed 41 00", "b9 00 00 00 00 90"),    # F'
        ]
    return patches


def xbe_digest(raw_size, raw):
    """XBE section digest: SHA1(u32 LE raw_size || section raw bytes)."""
    return hashlib.sha1(struct.pack("<I", raw_size) + raw).digest()


def parse_sections(orig):
    """Return a list of (hdr_offset, va, vsize, raw_addr, raw_size) from the XBE section table."""
    count = struct.unpack_from("<I", orig, SECTION_COUNT_OFF)[0]
    sec_va = struct.unpack_from("<I", orig, SECTION_VA_OFF)[0]
    hdr_base = sec_va - BASE
    if hdr_base < 0 or hdr_base + count * HEADER_SIZE > len(orig):
        return None
    sections = []
    for i in range(count):
        hdr = hdr_base + i * HEADER_SIZE
        _flags, va, vsize, raw_addr, raw_size = struct.unpack_from("<5I", orig, hdr)
        sections.append((hdr, va, vsize, raw_addr, raw_size))
    return sections


def va_to_file(sections, va, n):
    """Map a VA range of n bytes to (section index, file offset), or None if not inside one section."""
    for idx, (_hdr, sva, _vsize, raw_addr, raw_size) in enumerate(sections):
        if sva <= va and va + n <= sva + raw_size:
            return idx, raw_addr + (va - sva)
    return None


def plan_patch(orig, lang, difficulty):
    """Check the input and return (sections, todo, None) or (None, None, (kind, detail)).

    todo is a list of (VA, section index, file offset, new bytes). Nothing is
    written unless every old-bytes check passes.
    """
    if len(orig) != EXPECTED_SIZE:
        return None, None, ("size", "wrong size: %d bytes, expected %d" % (len(orig), EXPECTED_SIZE))
    sections = parse_sections(orig)
    if sections is None:
        return None, None, ("sections", "the section table is not valid")
    todo = []
    for va, old_hex, new_hex in build_patches(lang, difficulty):
        old = bytes.fromhex(old_hex)
        new = bytes.fromhex(new_hex)
        if len(old) != len(new):
            return None, None, ("sections", "internal error: patch at 0x%X changes length" % va)
        loc = va_to_file(sections, va, len(old))
        if loc is None:
            return None, None, ("sections", "address 0x%X is not inside any section" % va)
        idx, off = loc
        _hdr, _sva, _vsize, raw_addr, raw_size = sections[idx]
        if raw_addr + raw_size > len(orig):
            return None, None, ("sections", "section data runs past the end of the file")
        cur = orig[off:off + len(old)]
        if cur != old:
            return None, None, ("bytes", "bytes at address 0x%X are %s, expected %s"
                                % (va, cur.hex(" "), old.hex(" ")))
        todo.append((va, idx, off, new))
    return sections, todo, None


def build_output(orig, sections, todo, verbose):
    """Apply the patches and recompute the digest of each touched section that verified first."""
    new = bytearray(orig)
    for _va, _idx, off, new_bytes in todo:
        new[off:off + len(new_bytes)] = new_bytes
    for idx in sorted(set(idx for _va, idx, _off, _nb in todo)):
        hdr, _sva, _vsize, raw_addr, raw_size = sections[idx]
        stored = bytes(orig[hdr + DIGEST_IN_HEADER:hdr + DIGEST_IN_HEADER + DIGEST_LEN])
        if xbe_digest(raw_size, orig[raw_addr:raw_addr + raw_size]) != stored:
            if verbose:
                print("  section at header 0x%X: stored digest did not match the original, left unchanged" % hdr)
            continue
        new_digest = xbe_digest(raw_size, bytes(new[raw_addr:raw_addr + raw_size]))
        new[hdr + DIGEST_IN_HEADER:hdr + DIGEST_IN_HEADER + DIGEST_LEN] = new_digest
        if verbose:
            print("  section at header 0x%X: digest recomputed (header offset 0x%X-0x%X)"
                  % (hdr, hdr + DIGEST_IN_HEADER, hdr + DIGEST_IN_HEADER + DIGEST_LEN - 1))
    return bytes(new)


def problem_text(kind, detail, is_backup):
    if is_backup:
        return ("default.xbe.bak is not an original file (%s). Delete default.xbe.bak, "
                "put the original default.xbe back in place, and run this again." % detail)
    text = ("this doesn't look like default.xbe from the Japanese Panzer Dragoon Orta disc (%s)."
            % detail)
    if kind == "bytes":
        text += (" It may already have been patched by another tool. Use the original "
                 "default.xbe from the Japanese disc.")
    return text


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    return 1


def is_tty():
    try:
        return sys.stdin is not None and sys.stdin.isatty()
    except (AttributeError, ValueError):
        return False


def ask_choice(question, options, default_index):
    """Show a numbered menu; Enter picks the default. Re-asks on bad input."""
    print(question)
    for i, text in enumerate(options, 1):
        print("  %d. %s" % (i, text))
    while True:
        raw = input("Type a number from 1 to %d, or press Enter for %d: "
                    % (len(options), default_index + 1)).strip()
        if raw == "":
            return default_index
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return int(raw) - 1
        print("Please type a number from 1 to %d, or just press Enter." % len(options))


def read_input(path):
    try:
        with open(path, "rb") as f:
            return f.read(), None
    except OSError as e:
        return None, "can't read %s: %s" % (path, e)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Choose the language and difficulty of the Japanese Panzer Dragoon Orta disc.")
    ap.add_argument("--lang", choices=[code for code, _b, _n in LANGUAGES],
                    help="game language: jp, en, de, fr, es or it (asked if left out)")
    ap.add_argument("--difficulty", choices=["us", "jp"],
                    help="us = American release's levels, jp = as the Japanese release (asked if left out)")
    ap.add_argument("--out", metavar="OUTPUT",
                    help="write the patched file here and leave the input alone (no backup)")
    ap.add_argument("--verbose", action="store_true",
                    help="also print the changed byte offsets and SHA-1 values")
    ap.add_argument("target", nargs="?",
                    help="default.xbe, or the game folder that contains it")
    args = ap.parse_args(argv)

    target = args.target
    if target is None:
        if not is_tty():
            return fail("no default.xbe or game folder was given")
        try:
            target = input("Path to default.xbe or the game folder: ")
        except EOFError:
            return fail("cancelled")
    target = target.strip().strip('"').strip()
    if not target:
        return fail("no default.xbe or game folder was given")
    path = os.path.join(target, "default.xbe") if os.path.isdir(target) else target
    if not os.path.isfile(path):
        return fail("can't find %s" % path)

    lang = args.lang
    difficulty = args.difficulty
    if (lang is None or difficulty is None) and is_tty():
        try:
            if lang is None:
                idx = ask_choice("Which language should the game use?",
                                 [name for _c, _b, name in LANGUAGES], 1)
                lang = LANGUAGES[idx][0]
            if difficulty is None:
                idx = ask_choice("Which difficulty levels should the game use?",
                                 ["US difficulty (the American release's Easy/Normal/Hard, a little easier)",
                                  "Japanese difficulty (as the Japanese release)"], 0)
                difficulty = ["us", "jp"][idx]
        except (EOFError, KeyboardInterrupt):
            print()
            return fail("cancelled, nothing was changed")
    lang = lang or "en"
    difficulty = difficulty or "us"

    summary = "%s with %s" % (LANG_NAME[lang], DIFFICULTY_PHRASE[difficulty])

    if args.out:
        out = args.out
        if os.path.realpath(path) == os.path.realpath(out) or (
                os.path.exists(out) and os.path.samefile(path, out)):
            return fail("the output file is the same file as the input; refusing to overwrite the input")
        source = path
    else:
        out = path
        bak = path + ".bak"
        source = bak if os.path.exists(bak) else path
    is_backup = (not args.out) and source != path

    orig, err = read_input(source)
    if err:
        return fail(err)
    sections, todo, problem = plan_patch(orig, lang, difficulty)
    if problem:
        return fail(problem_text(problem[0], problem[1], is_backup))

    sha_in = hashlib.sha1(orig).hexdigest()
    if sha_in != STOCK_SHA1:
        print("note: this file is not the stock Japanese default.xbe (SHA-1 differs), "
              "but all the bytes the patch needs match, so going on.")

    data = build_output(orig, sections, todo, args.verbose)

    if args.out:
        try:
            with open(out, "wb") as f:
                f.write(data)
        except OSError as e:
            return fail("can't write %s: %s" % (out, e))
        print("Done. Wrote the patched file to %s. Panzer Dragoon Orta will now start in %s."
              % (out, summary))
    else:
        bak = path + ".bak"
        try:
            if source == path:
                shutil.copy2(path, bak)
            tmp = path + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, path)
        except OSError as e:
            return fail("can't write %s: %s" % (path, e))
        print("Done. Panzer Dragoon Orta will now start in %s. Your original file is saved as %s."
              % (summary, os.path.basename(bak)))

    if args.verbose:
        sha_out = hashlib.sha1(data).hexdigest()
        print("input  SHA-1: %s (%s)" % (sha_in, source))
        print("output SHA-1: %s" % sha_out)
        changed = [i for i in range(len(orig)) if orig[i] != data[i]]
        for i in changed:
            print("  0x%X: %02X -> %02X" % (i, orig[i], data[i]))
        print("bytes changed: %d" % len(changed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
