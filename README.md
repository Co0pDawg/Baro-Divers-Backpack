**This is not my original work.** [DJ EBAN](https://steamcommunity.com/profiles/76561198007223170)
made the original mod, [Backpack](https://steamcommunity.com/sharedfiles/filedetails/?id=2451803481).
All original art and design are theirs; I only updated and rebalanced it. If they ask, this comes
down.

# Diver's Backpack - H&H Updated

A modest upgrade of the vanilla Backpack for the current game: a bigger, lighter, waterproof bag you wear in your bag slot. It is a separate item; the vanilla Backpack is never overridden.

<!-- screenshot: docs/images/divers-backpack.png (in-game, added later) -->

## Get it

[Diver's Backpack - H&H Updated on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3852991110).

To install from this repo instead, build the package (see [For developers](#for-developers)), copy `DiversBackpack/` to `<Barotrauma>/LocalMods/DiversBackpack` and enable **Diver's Backpack - H&H Updated** in the Mods menu.

- Barotrauma 1.15.38.1. Home & Harbor is not needed.
- Disable the old Workshop **Backpack** mod ([2451803481](https://steamcommunity.com/sharedfiles/filedetails/?id=2451803481)). Both define the same item, so only one may be enabled.

## What it does

- **Storage:** 15 slots, each holding a stack of up to 32. It takes small items: ores, tools,
  oxygen and fuel tanks, flares and so on. Bags don't fit inside it: no toolbelts, toolboxes, bandoliers or other
  backpacks.
- **Worn:** you walk and swim 25% slower while it's on your back.
- **Waterproof:** it keeps its contents dry.
- **On your back:** it shows over normal diving suits and the PUCS. The Exosuit (and the clown's
  exosuit) hides it.
- **DLC:** Home & Harbor is not needed.

**Getting one**

- **Craft it** at a Fabricator in 30 seconds from 1 Backpack, 2 Aluminum and 2 Rubber. You need
  Mechanical Engineering 30. No recipe or talent is needed for this step.
- You need a vanilla Backpack first. An Assistant with the **Bag It Up** talent can fabricate one,
  or you can buy one in a shop from level difficulty 50.
- **Buy it** from level difficulty 65, at a base price of 400: at outposts, at mining stores
  (1.25× price) and at engineering stores (0.9× price).
- **Deconstruct it** for 1 Aluminum, 1 Rubber and 2 Organic Fiber. You don't get the Backpack back.

**Carrying it and filling it**

- Double-click the backpack on your back to move it into your hands. If your hands are full, the
  game first stows what you're holding; if it can't, nothing moves and nothing drops.
- While you hold it, you move at 0.7× speed and swim 30% slower, as with the vanilla Backpack.
- While you hold it, double-click items in an open cabinet or crate to drop them straight into it.
- Put it back on your back when you're done.

Compared with the vanilla Backpack it has 15 slots instead of 12, a 25% speed penalty instead of 30%, and it is waterproof. The full comparison with the vanilla Backpack and the original mod is in [docs/development.md](docs/development.md).

**Switching from the original Backpack mod**

The item keeps the original mod's id, so backpacks in your saves carry over. The original had 16
slots and took explosives. **Before you switch, empty slot 16 and take out any explosives**, or
those items may be lost. Don't enable both mods: they define the same item.

## Testing status

- Published on the Workshop after a boot test. It has not been play-tested in game.
- A script, `tests/verify.py`, compares the built item with the installed vanilla backpack and fails on any difference other than the planned changes.
- Multiplayer has not been tested. Everyone on a server needs the same mods, this one included.

## Credits

The original mod, [Backpack](https://steamcommunity.com/sharedfiles/filedetails/?id=2451803481)
(Workshop 2451803481), and its art are by [DJ EBAN](https://steamcommunity.com/profiles/76561198007223170).
The art is used unchanged with credit and removed if the author asks. See `CREDITS.md`.

## For developers

The item is generated from the installed game's vanilla backpack, so it stays current after a game update: rebuild and republish. The balance table, why it is generated, build and verify details, deploy steps and the Workshop notes are in [docs/development.md](docs/development.md).

```
python -I tools/build.py "<Barotrauma install dir>"
python -I tests/verify.py "<Barotrauma install dir>"
```

## License

MIT, see `LICENSE`. The license covers the code, not the backpack art (see `CREDITS.md`). The
vanilla backpack data the build copies stays in the game install and is not part of this repo.

<sub>🤖 Generated with [Claude Code](https://claude.com/claude-code), built with [Orc-istration](https://github.com/Co0pDawg/Orc-istration) 🧌 in [Orca ADE](https://github.com/stablyai/orca) 🐋</sub>
