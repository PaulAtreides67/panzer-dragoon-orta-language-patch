# Panzer Dragoon Orta (Japanese disc) – language and difficulty patch

This patch lets the **Japanese** release of **Panzer Dragoon Orta** (original Xbox) run in any of the six languages the game already contains: **English, German, French, Spanish, Italian or Japanese**. It also switches the game to the **US difficulty levels** by default.

The Japanese disc has every language on it, but the game picks one from your console's region. On a Japanese console it is always Japanese, with no way to change it in the game. With the patch, the game starts in the language you choose, whatever console you play on.

## What changes

| Without the patch | With the patch |
|---|---|
| Menus, subtitles and story text in Japanese only (on a Japanese console) | In the language you choose |
| Japanese difficulty levels | US difficulty levels (or keep the Japanese ones, your choice) |

**About the difficulty:** the American release made the game a little easier. Its Easy and Normal both play like Japanese Easy, and its Hard plays like Japanese Normal. If you'd rather keep the original Japanese challenge, pick "Japanese difficulty" when the patcher asks.

Your saves keep working. Saves you load use the difficulty you picked in the patcher.

The voices are in the series' own made-up language in every version, so they stay the same.

Tested on a Japanese Xbox 360 (RGH, playing original Xbox games through backward compatibility) with English text.

## What you need

- **Your own copy of the Japanese disc**, copied to a folder (a `default.xbe` file plus the game's other files). This download contains no game files. The patcher changes the file you already have.
- A console that runs modified games: an **RGH/JTAG Xbox 360** with backward compatibility, or a modded original Xbox. Only the Xbox 360 has been tested.
- A Windows PC with **Python 3** ([python.org](https://www.python.org/downloads/)). When you install it, tick **"Add python.exe to PATH"**.

## How to install

1. Download `pdo_patch-1.0.zip` from the [Releases](../../releases) page and unzip it.
2. Copy the game folder from your console to your PC (or just its `default.xbe`).
3. Drag the game folder (or `default.xbe`) onto **`pdo_patch.bat`**.
4. Type the number of the language you want and press Enter (just Enter = English).
5. Choose the difficulty and press Enter (just Enter = US difficulty).
6. Copy the new `default.xbe` back to your console, replacing the old one.

That's it.

## Changing your mind

Run the patcher again and pick another language or difficulty. It always starts from your original file, so you can switch as often as you like.

## If something goes wrong

- If your `default.xbe` isn't the one from the Japanese disc, or was already changed by another tool, the patcher changes **nothing** and tells you why.
- **To undo it:** your original file is kept next to the new one as `default.xbe.bak`. Delete `default.xbe` and rename `default.xbe.bak` to `default.xbe`.

## Credits

- Panzer Dragoon Orta © SEGA. This is an unofficial fan patch, not connected with SEGA or Microsoft.

How the patch works, for developers: see [TECHNICAL.md](TECHNICAL.md).

## License

The patcher is free to use and share under the MIT license (see `LICENSE`). No game files are included.
