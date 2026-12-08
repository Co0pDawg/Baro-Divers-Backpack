"""Generate the Diver's Backpack package from the installed game's vanilla backpack.

The Diver's Backpack is a new item (identifier divers_backpack), not an override. It is
a deep copy of the current vanilla backpack with only the changes in CHANGES applied, so
it keeps up with every game update: rebuild after an update and the rest stays vanilla.
Its art is the original Workshop mod's backpackLK.png, copied from assets/ (CREDITS.md).

Usage: python -I tools/build.py "<Barotrauma install dir>" [--out DIR]
"""

from __future__ import annotations

import argparse
import copy
import shutil
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import TypedDict

MOD_NAME = "Diver's Backpack - H&H Updated"  # equals the Workshop title
MOD_ALTNAMES = "Backpack,Diver's Backpack"  # earlier names, for local copies
MOD_VERSION = "2.0.0"
# The Workshop item id, pasted here after the first publish (docs/workshop/PUBLISHING.md).
# Empty until then: the filelist gets no steamworkshopid attribute.
STEAM_WORKSHOP_ID = "3852991110"
VANILLA_ID = "backpack"
ITEM_FILE = "Items/divers_backpack.xml"
ART_FILE = "Items/backpackLK.png"  # packaged path of the art
REPO_DIR = Path(__file__).resolve().parent.parent
ART_SOURCE = REPO_DIR / "assets" / "backpackLK.png"
ART_TEXTURE = f"%ModDir%/{ART_FILE}"

# An element written out whole: (tag, attributes, children).
Spec = tuple[str, dict[str, str], list["Spec"]]


class Changes(TypedDict):
    """The planned differences from the vanilla backpack, and nothing else."""

    item: dict[str, str]  # attributes on the <Item> itself
    replace: list[Spec]  # direct children replaced whole, matched by tag, kept in place
    itemcontainer: dict[str, str]  # attributes on the one <ItemContainer>
    containable: dict[str, str]  # attributes on that container's one <Containable>
    wearable_statvalues: dict[str, str]  # <Wearable><StatValue stattype=key value=...>
    icon: dict[str, str]  # attributes on the one <InventoryIcon>
    sprite: dict[str, str]  # attributes on the one <Sprite>
    wearable_sprite: dict[str, str]  # attributes on the one <Wearable><sprite>
    body: dict[str, str]  # attributes on the one <Body>


CHANGES: Changes = {
    "item": {
        "identifier": "divers_backpack",
        "name": "Diver's Backpack",
        "description": (
            "A sturdy diving backpack with an external frame. Holds more than a "
            "standard backpack and slows you down a little less."
        ),
        "waterproof": "true",
        "scale": "0.45",
    },
    "replace": [
        (
            "Fabricate",
            {"suitablefabricators": "fabricator", "requiredtime": "30"},
            [
                ("RequiredSkill", {"identifier": "mechanical", "level": "30"}, []),
                ("Item", {"identifier": "backpack"}, []),
                ("Item", {"identifier": "aluminium", "amount": "2"}, []),
                ("Item", {"identifier": "rubber", "amount": "2"}, []),
            ],
        ),
        (
            "Deconstruct",
            {"time": "10"},
            [
                ("Item", {"identifier": "aluminium"}, []),
                ("Item", {"identifier": "rubber"}, []),
                ("Item", {"identifier": "organicfiber", "amount": "2"}, []),
            ],
        ),
        (
            "Price",
            {"baseprice": "400", "minleveldifficulty": "65"},
            [
                (
                    "Price",
                    {"storeidentifier": "merchantoutpost", "minavailable": "1"},
                    [],
                ),
                (
                    "Price",
                    {
                        "storeidentifier": "merchantmine",
                        "multiplier": "1.25",
                        "minavailable": "2",
                    },
                    [],
                ),
                (
                    "Price",
                    {
                        "storeidentifier": "merchantengineering",
                        "multiplier": "0.9",
                        "minavailable": "1",
                    },
                    [],
                ),
            ],
        ),
    ],
    "itemcontainer": {"capacity": "15"},
    "containable": {
        "items": "smallitem,tool",
        "excludeditems": (
            "toolbelt,toolbox,bandolier,backpack,divers_backpack,mobilecontainer"
        ),
    },
    "wearable_statvalues": {"MovementSpeed": "-0.25", "PropulsionSpeed": "-0.25"},
    # The old mod's rect 0,7,74,149 runs past the 150 px image, so it is clipped to it.
    "icon": {"texture": ART_TEXTURE, "sourcerect": "0,7,74,143", "origin": "0.5,0.5"},
    "sprite": {"texture": ART_TEXTURE, "sourcerect": "0,7,74,143", "origin": "0.5,0.6"},
    "wearable_sprite": {
        "texture": ART_TEXTURE,
        "sourcerect": "0,7,74,143",
        "origin": "1.3,0.6",
    },
    "body": {"width": "65", "height": "135"},
}


def lower_attrs(el: ET.Element) -> dict[str, str]:
    """Map each attribute name, lowercased, to the element's own spelling of it."""
    return {k.lower(): k for k in el.attrib}


def set_attr(el: ET.Element, name: str, value: str) -> None:
    """Set an attribute, keeping the element's own spelling of its name."""
    el.set(lower_attrs(el).get(name.lower(), name), value)


def get_attr(el: ET.Element, name: str) -> str | None:
    """Return an attribute's value, matching the name case-insensitively."""
    key = lower_attrs(el).get(name.lower())
    return None if key is None else el.get(key)


def children(el: ET.Element, tag: str) -> list[ET.Element]:
    """Return the direct children whose tag matches, case-insensitively."""
    return [c for c in el if c.tag.lower() == tag.lower()]


def one_child(el: ET.Element, tag: str) -> ET.Element:
    """Return the only direct child with this tag.

    Raises:
        SystemExit: if there is not exactly one, so a vanilla change stops the build.
    """
    found = children(el, tag)
    if len(found) != 1:
        raise SystemExit(f"{VANILLA_ID}: expected one <{tag}>, found {len(found)}")
    return found[0]


def make(spec: Spec) -> ET.Element:
    """Build an element tree from a Spec."""
    tag, attrs, kids = spec
    el = ET.Element(tag, dict(attrs))
    el.extend(make(k) for k in kids)
    return el


def top_level_items(root: ET.Element) -> Iterator[tuple[str, ET.Element]]:
    """Yield (identifier, element) for items under the root or an <override>."""
    for child in root:
        if child.tag.lower() == "override":
            yield from top_level_items(child)
            continue
        ident = get_attr(child, "identifier")
        if ident:
            yield ident.lower(), child


def find_vanilla(
    game_dir: Path, wanted: Iterable[str]
) -> dict[str, tuple[Path, ET.Element]]:
    """Map each wanted identifier to (path under Content/Items, first definition)."""
    keys = {w.lower() for w in wanted}
    items_dir = Path(game_dir) / "Content" / "Items"
    found: dict[str, tuple[Path, ET.Element]] = {}
    for path in sorted(p for p in items_dir.rglob("*") if p.suffix.lower() == ".xml"):
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        for ident, el in top_level_items(root):
            if ident in keys and ident not in found:
                found[ident] = (path.relative_to(items_dir), el)
    return found


def vanilla_backpack(game_dir: Path) -> ET.Element:
    """Return the installed game's vanilla backpack element.

    Raises:
        SystemExit: if the game has no backpack item.
    """
    found = find_vanilla(game_dir, [VANILLA_ID])
    if VANILLA_ID not in found:
        raise SystemExit(f"Not found in vanilla Content/Items: {VANILLA_ID}")
    return found[VANILLA_ID][1]


def set_attrs(el: ET.Element, attrs: dict[str, str]) -> None:
    """Set each attribute in place, keeping the element's other attributes."""
    for name, value in attrs.items():
        set_attr(el, name, value)


def apply_changes(el: ET.Element) -> None:
    """Apply the planned changes to a copy of the vanilla backpack, in place.

    Raises:
        SystemExit: if vanilla no longer has the structure a change expects.
    """
    set_attrs(el, CHANGES["item"])
    for spec in CHANGES["replace"]:
        old = one_child(el, spec[0])
        index = list(el).index(old)
        el.remove(old)
        el.insert(index, make(spec))
    container = one_child(el, "ItemContainer")
    set_attrs(container, CHANGES["itemcontainer"])
    set_attrs(one_child(container, "Containable"), CHANGES["containable"])
    set_attrs(one_child(el, "InventoryIcon"), CHANGES["icon"])
    set_attrs(one_child(el, "Sprite"), CHANGES["sprite"])
    set_attrs(one_child(el, "Body"), CHANGES["body"])
    wearable = one_child(el, "Wearable")
    set_attrs(one_child(wearable, "sprite"), CHANGES["wearable_sprite"])
    for stattype, value in CHANGES["wearable_statvalues"].items():
        stats = [
            s
            for s in children(wearable, "StatValue")
            if (get_attr(s, "stattype") or "").lower() == stattype.lower()
        ]
        if len(stats) != 1:
            raise SystemExit(f"{VANILLA_ID}: expected one Wearable {stattype}")
        set_attr(stats[0], "value", value)


def game_version(game_dir: Path) -> str:
    """Return the installed game's version from its Vanilla content package."""
    vanilla_xml = Path(game_dir) / "Content" / "ContentPackages" / "Vanilla.xml"
    return ET.parse(vanilla_xml).getroot().get("gameversion", "")


def write_xml(root: ET.Element, path: Path) -> None:
    """Indent and write an element tree as UTF-8 with an XML declaration."""
    ET.indent(root, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def build(game_dir: Path, out_dir: Path) -> None:
    """Write the package (filelist.xml, the item file and the art) to out_dir.

    Raises:
        SystemExit: if the art is missing from assets/.
    """
    if not ART_SOURCE.is_file():
        raise SystemExit(f"Missing art: {ART_SOURCE}")
    item = copy.deepcopy(vanilla_backpack(game_dir))
    apply_changes(item)
    items = ET.Element("Items")
    items.append(item)
    write_xml(items, out_dir / ITEM_FILE)
    shutil.copyfile(ART_SOURCE, out_dir / ART_FILE)

    header = {
        "name": MOD_NAME,
        "altnames": MOD_ALTNAMES,
        "modversion": MOD_VERSION,
        "corepackage": "false",
        "gameversion": game_version(game_dir),
    }
    if STEAM_WORKSHOP_ID:
        header["steamworkshopid"] = STEAM_WORKSHOP_ID
    package = ET.Element("contentpackage", header)
    ET.SubElement(package, "Item", {"file": f"%ModDir%/{ITEM_FILE}"})
    write_xml(package, out_dir / "filelist.xml")
    print(f"Wrote {CHANGES['item']['identifier']} to {out_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("game_dir", type=Path, help="Barotrauma install directory")
    parser.add_argument(
        "--out", type=Path, default=REPO_DIR / "DiversBackpack", help="output directory"
    )
    args = parser.parse_args()
    build(args.game_dir, args.out)
