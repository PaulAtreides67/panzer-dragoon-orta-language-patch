# Technical notes

Target: Panzer Dragoon Orta `default.xbe` (title ID 53450007), 4,292,608 bytes,
SHA-1 `03f99b30b170213c7837620bec2b706154ba89c8` (taken from a Japanese disc; every region ships the same
language data, and the patcher accepts any file whose patched bytes match).

## How the game picks its language

At boot, the function at VA `0x11820` calls `XGetGameRegion` (`0x22DC9E`) and stores the result at `[0x34264C]`
(the region also picks the date/time format):

- region 2 (Japan): `[0x342648] = 0`, language 0 (Japanese)
- region 1 (North America): `[0x342648] = 1`, language 1 (English)
- any other region: `[0x342648] = 1`, language from `XGetLanguage` (`0x22DCC6`): 3..6 map to German, French,
  Spanish, Italian, anything else to English

The language id is passed to `0x2A970`, which stores it at `[0x342620]`
(0 Japanese, 1 English, 2 German, 3 French, 4 Spanish, 5 Italian). All six languages' data is on the disc.

`[0x342648]` is a "not Japan" flag. About 60 places compute the effective difficulty as
`max(0, [0x342638] - [0x342648])`, where `[0x342638]` is the menu difficulty (0/1/2). So with the flag set,
US Easy = US Normal = JP Easy and US Hard = JP Normal. One exception, at `0x7D090`, sets two floats
(`[0x35E510]`/`[0x35E500]`) to 150/200/300 in US mode against 150/200/200 in JP mode. The flag is also stored in
save data and restored on load.

## Patches

Language byte `LL`: 0 Japanese, 1 English, 2 German, 3 French, 4 Spanish, 5 Italian.

| VA | Original | Patched | Purpose |
|---|---|---|---|
| `0x11843` | `00` | `LL` | `push LL` on the Japan path |
| `0x11850` | `83 F8 02 75 04` | `6A LL EB 30 90` | `push LL; jmp 0x11884` on every other path |

US difficulty (default):

| VA | Original | Patched | Purpose |
|---|---|---|---|
| `0x1183E` | `00 00 00 00` | `01 00 00 00` | flag = 1 at boot on the Japan path |
| `0x333B4` | `B8 07 00 00 00 33 C9 89 0D 48 26 34 00` | `33 C9 41 89 0D 48 26 34 00 49 6A 07 58` | old-save default: flag = 1, eax = 7, ecx = 0 |
| `0x33414` | `A1 F8 EF 41 00` | `B8 01 00 00 00` | save load: flag = 1 |
| `0x3346A` | `8B 0D 18 F0 41 00` | `B9 01 00 00 00 90` | save load: flag = 1 |
| `0x337F7` | `8B 0D A0 ED 41 00` | `B9 01 00 00 00 90` | save load: flag = 1 |

Japanese difficulty:

| VA | Original | Patched | Purpose |
|---|---|---|---|
| `0x1184C` | `01 00 00 00` | `00 00 00 00` | flag = 0 at boot on the other paths |
| `0x33414` | `A1 F8 EF 41 00` | `B8 00 00 00 00` | save load: flag = 0 |
| `0x3346A` | `8B 0D 18 F0 41 00` | `B9 00 00 00 00 90` | save load: flag = 0 |
| `0x337F7` | `8B 0D A0 ED 41 00` | `B9 00 00 00 00 90` | save load: flag = 0 |

(The old-save default at `0x333B4` already sets the flag to 0.)

VAs map to file offsets through the XBE section table. The patcher checks every original byte first and changes
nothing if one differs. It then recomputes the stored SHA-1 digest of each section it touched
(`SHA1(u32 LE raw size || raw data)`), but only if that section's stored digest matched before.

## Command line

```
python pdo_patch.py [--lang jp|en|de|fr|es|it] [--difficulty us|jp] [--out OUTPUT] [--verbose] <default.xbe or game folder>
```

Without `--out`, the file is patched in place and the original is kept as `default.xbe.bak`. Later runs read the
`.bak`, so the language can be changed again. Without `--lang`/`--difficulty`, the patcher asks (or uses
English + US when it has no console to ask on).
