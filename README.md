**This is not my original work.** [DJ EBAN](https://steamcommunity.com/profiles/76561198007223170)
made the original mod, [Backpack](https://steamcommunity.com/sharedfiles/filedetails/?id=2451803481).
All original art and design are theirs; I only updated and rebalanced it. If they ask, this comes
down.

# Diver's Backpack - H&H Updated

A Barotrauma mod that adds the **Diver's Backpack** (`divers_backpack`), a modest upgrade of the
vanilla Backpack for the current game. It is a separate item: the vanilla `backpack` is never
overridden.

## How it works

**The Diver's Backpack** is a bigger, lighter version of the vanilla Backpack. You wear it in your
bag slot, like the vanilla one.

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

**Switching from the original Backpack mod**

The item keeps the original mod's id, so backpacks in your saves carry over. The original had 16
slots and took explosives. **Before you switch, empty slot 16 and take out any explosives**, or
those items may be lost. Don't enable both mods: they define the same item.

## Changes and balance

Compared with the vanilla Backpack in Barotrauma 1.15.38.1, and with
[DJ EBAN's original Backpack](https://steamcommunity.com/sharedfiles/filedetails/?id=2451803481)
(built for game 0.12).

| Stat | Vanilla Backpack | Original Backpack | This mod | Why |
|---|---|---|---|---|
| Slots | 12 | 16 | 15 | More room than vanilla. 15 fills the inventory grid's top row. |
| Stack size | 32 | not set | 32 | Same as vanilla. |
| Holds | small items | small items, explosives, tools, ore | small items (no bags) | Same as vanilla. Ores and ordinary tools are already small items. |
| Speed while worn | −30% walking and swimming | −5% (old speed effect) | −25% walking and swimming | A little lighter than vanilla, not the original's near-free −5%. |
| Speed while held | 0.7× speed, −30% swimming | can't be held | 0.7× speed, −30% swimming | Same as vanilla. |
| Waterproof | no | yes | yes | Kept from the original: it's a diving backpack. |
| Fireproof | yes | no | yes | Same as vanilla. |
| Crafting | Fabricator, 20 s: 5 Organic Fiber; needs the Bag It Up recipe | Fabricator, 10 s: Aluminum, Toolbox, Organic Fiber; Mechanical Engineering 20 | Fabricator, 30 s: Backpack, 2 Aluminum, 2 Rubber; Mechanical Engineering 30 | It's an upgrade, so it uses up a vanilla Backpack. That puts it after Bag It Up or a late-game purchase. |
| Deconstruct | 3 Organic Fiber | Aluminum, Toolbox, Organic Fiber (everything back) | 1 Aluminum, 1 Rubber, 2 Organic Fiber | Gives back less than it costs, so crafting and deconstructing it never makes a profit. |
| Shop | 200, from difficulty 50 | 390, in an old price format | 400, from difficulty 65 | Later and more expensive than vanilla. |
| Loot spawns | none set | diving cabinets 50%, crew cabinets 20%, wreck storage 6% | none set | Same as vanilla. You get it by upgrading, not by finding it. |
| Look | vanilla backpack sprite | original art | original art | Kept from the original, with credit. |
| Hidden under | Exosuits | every diving suit | Exosuits | Same as vanilla: a diving backpack should show on a diving suit. |

Everything not in this table (how it's held, where it's stored, tags) is copied from the
current vanilla Backpack each time the mod is built.

<sub>Source: `tools/build.py` (the changes), the built `DiversBackpack/Items/divers_backpack.xml`,
the original mod on branch `upstream` (`DiversBackpack/items/backpack.xml`), and the game's
`Content/Items/Tools/tools.xml` and `Content/Talents/Assistant/TalentsAssistant.xml`.</sub>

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
