# Panzer Dragoon Orta – language and difficulty patch

This patch lets **Panzer Dragoon Orta** (original Xbox) run in any of the six languages on its disc: **English, German, French, Spanish, Italian or Japanese**, whatever console you play on. It also lets you choose the difficulty levels, and uses the **US difficulty levels** by default.

Every region's disc has all six languages on it, but the game doesn't let you choose. It picks one from your console: Japanese on a Japanese console, English on an American one, and the system language on a European one. With the patch, the game always starts in the language you pick.

## What changes

| Without the patch | With the patch |
|---|---|
| The language depends on your console (a Japanese console is stuck on Japanese) | The language you choose, on any console |
| Japanese difficulty levels on a Japanese console, US levels everywhere else | US difficulty levels on any console (or Japanese ones, if you prefer) |

**About the difficulty:** the American release made the game a little easier. Its Easy and Normal both play like Japanese Easy, and its Hard plays like Japanese Normal. If you'd rather have the Japanese challenge, pick "Japanese difficulty" when the patcher asks.

Your saves keep working. Saves you load use the difficulty you picked in the patcher.

The voices are in the series' own made-up language in every version, so they stay the same.

Tested on a Japanese Xbox 360 (RGH, playing original Xbox games through backward compatibility) with English text and both difficulty settings.

## What you need

- **Your own copy of the game** (any region), copied to a folder (a `default.xbe` file plus the game's other files). This download contains no game files. The patcher changes the file you already have.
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

- If your `default.xbe` isn't one the patcher recognises, or was already changed by another tool, the patcher changes **nothing** and tells you why.
- **To undo it:** your original file is kept next to the new one as `default.xbe.bak`. Delete `default.xbe` and rename `default.xbe.bak` to `default.xbe`.

## Credits

- Panzer Dragoon Orta © SEGA. This is an unofficial fan patch, not connected with SEGA or Microsoft.

How the patch works, for developers: see [TECHNICAL.md](TECHNICAL.md).

## License

The patcher is free to use and share under the MIT license (see `LICENSE`). No game files are included.
