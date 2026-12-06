**This is not my original work.** [DJ EBAN](https://steamcommunity.com/profiles/76561198007223170)
made the original mod, [Backpack](https://steamcommunity.com/sharedfiles/filedetails/?id=2451803481).
All original art and design are theirs; I only updated and rebalanced it. If they ask, this comes
down.

# Diver's Backpack - H&H Updated

A Barotrauma mod that adds the **Diver's Backpack** (`divers_backpack`), a modest upgrade of the
vanilla Backpack for the current game. It is a separate item: the vanilla `backpack` is never
overridden.

| | Diver's Backpack | Vanilla Backpack |
|---|---|---|
| Slots | 15, stacks of 32 | 12, stacks of 32 |
| Holds | small items; also lists the `tool` tag, but no bags (toolbelt, toolbox, bandolier, backpacks, other mobile containers) | small items (no toolbelt, toolbox, bandolier) |
| Worn in the Bag slot | -25% movement and swimming speed | -30% |
| Held in hands | 0.7 speed, as vanilla | 0.7 speed |
| Waterproof | yes | no |
| Fabricate (fabricator) | 30 s: 1 Backpack + 2 aluminium + 2 rubber, mechanical 30, no recipe needed | 20 s: 5 organic fiber, needs the Bag It Up recipe |
| Deconstruct | 1 aluminium, 1 rubber, 2 organic fiber (no backpack back) | 3 organic fiber |
| Shops | base price 400 from level difficulty 65, at outposts, mines and engineering stores | 200 from level difficulty 50 |

In game 1.15.34.1 the `tool` tag admits nothing new: every tool-tagged item that is not a small
item is a bag, and bags are excluded. Ordinary tools (wrench, welding tool) are small items and
fit in both backpacks.

Needing a vanilla Backpack to craft it puts the Diver's Backpack behind the Assistant talent
Bag It Up, or a late-game Backpack purchase, with no talent changes.

It uses the original Workshop mod's art (`assets/backpackLK.png`, see `CREDITS.md`) for its icon,
world and worn sprite, with a body sized to it. Worn, it shows on the back over normal diving suits
and the PUCS and is hidden under the large deep-diving suits (the exosuits), as the vanilla
backpack is.

Everything else (holdable, preferred containers, tags) is the current vanilla backpack. Works with
or without the Home & Harbor DLC.

## Why it is generated

The original Workshop mod was built for game 0.12 and drifted from the vanilla backpack with every
update. This repo ships no item data, only the original art. `tools/build.py` copies the installed
game's current vanilla backpack and applies only the changes listed in its `CHANGES`, so after a
game update you rebuild and the rest of the item is vanilla again.

## Build

Requires Python 3.10+.

```
python -I tools/build.py "<Barotrauma install dir>"
```

The package is written to `DiversBackpack/` (`--out DIR` to change it), with the art copied to
`Items/backpackLK.png`. Its `filelist.xml` is named **Diver's Backpack - H&H Updated**, with the
earlier names `Backpack` and `Diver's Backpack` as `altnames`, and takes the installed game's version.
Once the mod is on the Workshop, `STEAM_WORKSHOP_ID` in `tools/build.py` adds its `steamworkshopid`.

## Verify

```
python -I tests/verify.py "<Barotrauma install dir>"
```

It compares the built item with the installed vanilla backpack and fails on any difference other
than the planned changes. It also checks the filelist (name, altnames, game version, one item file,
and the Workshop id only when `STEAM_WORKSHOP_ID` is set) and that the package holds only
`filelist.xml`, `Items/divers_backpack.xml` and `Items/backpackLK.png`, the last byte-identical to
`assets/backpackLK.png`.

## Deploy

Copy `DiversBackpack/` to `<Barotrauma>/LocalMods/DiversBackpack`, enable **Diver's Backpack - H&H
Updated** in the Mods menu, and disable the old Workshop **Backpack** mod (2451803481). Both define
`divers_backpack`, so only one may be enabled.

### Switching from the old Workshop mod

The identifier stays `divers_backpack`, so backpacks in an existing save carry over. The old bag
had 16 slots and accepted explosives. **Before switching, empty slot 16 and take any explosives
out**, or those items may be lost.

## Workshop

The Workshop page, publishing steps and author note are in `docs/workshop/` (start with
`docs/workshop/PUBLISHING.md`), and changes are in `CHANGELOG.md`. The preview image
`docs/workshop/previews/base.png` is drawn by `python -I tools/make_preview.py`.

## Credits

The original mod, [Backpack](https://steamcommunity.com/sharedfiles/filedetails/?id=2451803481)
(Workshop 2451803481), and its art are by [DJ EBAN](https://steamcommunity.com/profiles/76561198007223170).
The art is used unchanged with credit and removed if the author asks. See `CREDITS.md`.

## License

MIT, see `LICENSE`. The license covers the code, not the backpack art (see `CREDITS.md`). The
vanilla backpack data the build copies stays in the game install and is not part of this repo.
