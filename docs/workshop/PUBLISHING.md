# Publishing to the Steam Workshop

The in-game steps for Barotrauma 1.15.34.1, for the one package, **Diver's Backpack - H&H Updated**.
UI names in quotes are the game's English texts, cited as `EnglishVanilla.xml:<line>` (in
`<Barotrauma>/Content/Texts/English/`). Names marked *(Steam)* are Steam's own web pages, not game
texts.

## Before you start

- [ ] The in-game boot test passes. Don't upload before it does.
- [ ] Send the author note in [notify-authors.md](notify-authors.md) the same day as the upload, once
  the page is public.
- [ ] The preview image is `docs/workshop/previews/base.png` (512x512, drawn by
  `tools/make_preview.py`). It must be under 1 MB (`EnglishVanilla.xml:230`).
- [ ] Build and verify the package, then copy `DiversBackpack/` to `<Barotrauma>/LocalMods/DiversBackpack/`,
  replacing the old copy completely:

  ```
  python -I tools/build.py "<Barotrauma install dir>"
  python -I tests/verify.py "<Barotrauma install dir>"
  ```

- [ ] Disable the old Workshop **Backpack** mod (2451803481). Both define `divers_backpack`.

**The Title is the package name.** Leave the Title exactly as the filelist's `name`, with a plain `'`
and a plain `&`: `Diver's Backpack - H&H Updated`.

## 1. Publish as Hidden

1. Main menu: "Mods" (`settingstab.mods`, `EnglishVanilla.xml:177`).
2. The "Publish" tab (`workshopmenutab.publish`, `EnglishVanilla.xml:277`).
3. Under "Not published" (`EnglishVanilla.xml:285`), select **Diver's Backpack - H&H Updated**.

## 2. Fill in the form

| Field | Text key | Value |
|---|---|---|
| "Preview Image", "Browse..." | `EnglishVanilla.xml:205-206` | `docs/workshop/previews/base.png` |
| "Title" | `EnglishVanilla.xml:201` | Leave it: `Diver's Backpack - H&H Updated` |
| "Description" | `EnglishVanilla.xml:202` | Paste all of `docs/workshop/base.bbcode` |
| "Mod version" | `EnglishVanilla.xml:283` | Check it reads `2.0.0`, the filelist's `modversion` |
| "Change note" | `EnglishVanilla.xml:211` | The 2.0.0 section of `CHANGELOG.md`, without the `#` marks and backticks |
| "Tags" | `EnglishVanilla.xml:203`, `240`, `9472` | "Item", "Equipment" |
| "Visibility" | `EnglishVanilla.xml:259`, `263` | "Hidden" |

Then press "Publish item" (`EnglishVanilla.xml:215`). On success the game says "... is now available
in the Steam Workshop!" (`EnglishVanilla.xml:227`). If Steam asks you to accept the Workshop legal
agreement *(Steam)*, accept it.

## 3. Put the Workshop id in the build

1. Find the id: it is the `?id=` number in the item's Steam page URL *(Steam)*.
2. Paste it into `STEAM_WORKSHOP_ID` in `tools/build.py`: `STEAM_WORKSHOP_ID = "<id>"`. Change nothing
   else there.
3. Rebuild and verify. The built `filelist.xml` now carries `steamworkshopid`, and verify expects it.
4. Redeploy: copy `DiversBackpack/` to `LocalMods/DiversBackpack/` again, replacing it.

The id lives in the repo, so every rebuild keeps it, and an update goes to this Workshop item instead
of publishing a new one.

## 4. Subscribe test

1. "Mods", then "Installed mods" (`EnglishVanilla.xml:275`). Disable the LocalMods copy first.
2. Subscribe on Steam *(Steam)* if the Workshop copy isn't listed yet; as the owner you can see a Hidden
   item. Enable the Workshop copy.
3. Check that the mod list shows **Diver's Backpack - H&H Updated**, that the Diver's Backpack appears
   in the sub editor, and that one spawned in a test game has 15 slots and the original art.
4. Disable the Workshop copy and enable the LocalMods copy again for development.

## 5. Switch to Public

Set the item's visibility to Public on its Steam page *(Steam)*, or in the game: "Publish" tab, select
the item under "Published" (`EnglishVanilla.xml:284`), "Visibility" "Public" (`EnglishVanilla.xml:261`),
then "Update" (`EnglishVanilla.xml:314`).

Then send the author note in [notify-authors.md](notify-authors.md), the same day.

## 6. Mod Support Bot

Give Mod Support Bot the Workshop link.

## 7. Updating later

1. Bump `MOD_VERSION` in `tools/build.py` and add a `CHANGELOG.md` entry.
2. Rebuild, verify and copy `DiversBackpack/` to `LocalMods/` as before. `STEAM_WORKSHOP_ID` keeps
   the id on the filelist, so the game updates this item.
3. "Mods", "Publish" tab, select the item under "Published" (`EnglishVanilla.xml:284`). Check that
   "Mod version" (`EnglishVanilla.xml:283`) reads the new version, paste the new CHANGELOG entry as the
   "Change note" (`EnglishVanilla.xml:211`) and press "Update" (`EnglishVanilla.xml:314`).
