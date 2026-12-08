"""Check the built package against the installed game.

The built divers_backpack must equal the vanilla backpack plus the planned changes in
tools/build.py, and differ from it nowhere else. The package also carries the old mod's
art, byte-identical to assets/backpackLK.png.

Usage: python -I tests/verify.py "<Barotrauma install dir>" [built dir]
(the built dir defaults to ./DiversBackpack)
"""

from __future__ import annotations

import copy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build

Canon = tuple[str, list[tuple[str, str]], list["Canon"]]

# The spec's values, stated apart from build.CHANGES so a wrong CHANGES still fails.
EXPECTED_NAME = "Diver's Backpack - H&H Updated"
EXPECTED_ALTNAMES = "Backpack,Diver's Backpack"
EXPECTED_ITEM_ATTRS = {
    "identifier": "divers_backpack",
    "name": "Diver's Backpack",
    "waterproof": "true",
    "scale": "0.45",
}
EXPECTED_CAPACITY = "15"
EXPECTED_STATVALUES = {"movementspeed": "-0.25", "propulsionspeed": "-0.25"}
EXPECTED_CONTAINABLE_ITEMS = "smallitem,tool"
EXPECTED_EXCLUDED = {
    "toolbelt",
    "toolbox",
    "bandolier",
    "backpack",
    "divers_backpack",
    "mobilecontainer",
}
EXPECTED_PRICE = {"baseprice": "400", "minleveldifficulty": "65"}
# The unlock gate: crafting consumes a vanilla backpack and needs mechanical 30.
EXPECTED_SKILL = ("mechanical", "30")
RECIPE_IDENTIFIERS = {"backpack", "aluminium", "rubber", "organicfiber"}
# The old mod's art: every texture is this one packaged image, drawn from this rect.
EXPECTED_ART_FILE = "Items/backpackLK.png"
EXPECTED_TEXTURE = "%ModDir%/Items/backpackLK.png"
EXPECTED_SOURCERECT = "0,7,74,143"
EXPECTED_WEARABLE_ORIGIN = "1.3,0.6"
EXPECTED_BODY = {"width": "65", "height": "135"}
EXPECTED_WORN_VISIBILITY = {
    "canbehiddenbyotherwearables": "false",
    "canbehiddenbyitem": "deepdivinglarge",
}
ART_SOURCE = build.REPO_DIR / "assets" / "backpackLK.png"


def canon(el: ET.Element) -> Canon:
    """Return a comparable form: lowercased tag and names, children in order."""
    attrs = sorted((k.lower(), v) for k, v in el.attrib.items())
    return (el.tag.lower(), attrs, [canon(c) for c in el])


def first_difference(a: Canon, b: Canon, path: str = "") -> str:
    """Describe where two canonical trees first differ (a: expected, b: built)."""
    here = f"{path}/{a[0]}"
    if a[0] != b[0]:
        return f"{here}: tag {a[0]} != {b[0]}"
    if a[1] != b[1]:
        return f"{here}: attributes differ {sorted(set(a[1]) ^ set(b[1]))}"
    for i, (x, y) in enumerate(zip(a[2], b[2], strict=False)):
        if x != y:
            return first_difference(x, y, f"{here}[{i}]")
    return f"{here}: {len(a[2])} children expected, {len(b[2])} built"


def check_filelist(game_dir: Path, built_dir: Path, failures: list[str]) -> None:
    """Check the content package header and its one item file entry.

    The header holds the name, altnames, version, game version and, only once
    build.STEAM_WORKSHOP_ID is set, the steamworkshopid.
    """
    filelist = ET.parse(built_dir / "filelist.xml").getroot()
    want = {
        "name": EXPECTED_NAME,
        "altnames": EXPECTED_ALTNAMES,
        "modversion": build.MOD_VERSION,
        "corepackage": "false",
        "gameversion": build.game_version(game_dir),
    }
    if build.STEAM_WORKSHOP_ID:
        want["steamworkshopid"] = build.STEAM_WORKSHOP_ID
    got = {k.lower(): v for k, v in filelist.attrib.items()}
    if filelist.tag != "contentpackage" or got != want:
        failures.append(f"filelist header {filelist.tag} {got} != {want}")
    entries = [(e.tag, dict(e.attrib)) for e in filelist]
    if entries != [("Item", {"file": f"%ModDir%/{build.ITEM_FILE}"})]:
        failures.append(f"filelist entries {entries}: expected only the one item file")


def check_files(built_dir: Path, failures: list[str]) -> None:
    """Check the package holds exactly filelist.xml, the item file and the art."""
    files = sorted(p.relative_to(built_dir).as_posix() for p in built_dir.rglob("*"))
    files = [f for f in files if (built_dir / f).is_file()]
    want = sorted(["filelist.xml", build.ITEM_FILE, EXPECTED_ART_FILE])
    if files != want:
        failures.append(f"package files {files}, expected {want}")
    art = built_dir / EXPECTED_ART_FILE
    if not art.is_file() or not ART_SOURCE.is_file():
        failures.append(f"art missing: {art} or {ART_SOURCE}")
    elif art.read_bytes() != ART_SOURCE.read_bytes():
        failures.append(f"{EXPECTED_ART_FILE} differs from {ART_SOURCE}")


def built_item(built_dir: Path, failures: list[str]) -> ET.Element | None:
    """Return the package's one <Item>, or None after recording why it is not there."""
    root = ET.parse(built_dir / build.ITEM_FILE).getroot()
    if root.tag != "Items" or len(root) != 1 or root[0].tag != "Item":
        failures.append(f"{build.ITEM_FILE}: expected <Items> holding one <Item>")
        return None
    item = root[0]
    if build.get_attr(item, "variantof") is not None:
        failures.append("divers_backpack must not be a variantof another item")
    return item


def check_spec_values(item: ET.Element, failures: list[str]) -> None:
    """Check the spec's literal values and the attributes that must be gone or kept."""
    for name, value in EXPECTED_ITEM_ATTRS.items():
        if build.get_attr(item, name) != value:
            got = build.get_attr(item, name)
            failures.append(f"Item {name}={got!r}, expected {value!r}")
    container = build.children(item, "ItemContainer")
    capacity = build.get_attr(container[0], "capacity") if len(container) == 1 else None
    if capacity != EXPECTED_CAPACITY:
        failures.append(f"capacity={capacity!r}, expected {EXPECTED_CAPACITY}")
    wearable = build.children(item, "Wearable")
    worn = [s for w in wearable for s in build.children(w, "sprite")]
    drawn = build.children(item, "InventoryIcon") + build.children(item, "Sprite")
    if len(worn) != 1 or len(drawn) != 2:
        failures.append(f"expected one icon, sprite and worn sprite: {drawn + worn}")
    for el in drawn + worn:
        rect = build.get_attr(el, "sourcerect")
        if rect != EXPECTED_SOURCERECT:
            failures.append(f"<{el.tag} sourcerect={rect!r}>, expected the art's rect")
    for el in worn:
        origin = build.get_attr(el, "origin")
        if origin != EXPECTED_WEARABLE_ORIGIN:
            failures.append(f"worn sprite origin={origin!r}, expected 1.3,0.6")
        # Worn over diving suits, hidden only under the large deep-diving suits.
        visibility = {k: build.get_attr(el, k) for k in EXPECTED_WORN_VISIBILITY}
        if visibility != EXPECTED_WORN_VISIBILITY:
            failures.append(
                f"worn sprite visibility {visibility}, expected {EXPECTED_WORN_VISIBILITY}"
            )
    bodies = build.children(item, "Body")
    got_body = (
        {k: build.get_attr(bodies[0], k) for k in EXPECTED_BODY}
        if len(bodies) == 1
        else None
    )
    if got_body != EXPECTED_BODY:
        failures.append(f"Body {got_body}, expected {EXPECTED_BODY}")
    stats = {
        (build.get_attr(s, "stattype") or "").lower(): build.get_attr(s, "value")
        for w in wearable
        for s in build.children(w, "StatValue")
    }
    if stats != EXPECTED_STATVALUES:
        failures.append(f"Wearable StatValues {stats}, expected {EXPECTED_STATVALUES}")
    fabricates = build.children(item, "Fabricate")
    if len(fabricates) != 1:
        failures.append(f"expected one Fabricate, found {len(fabricates)}")
    for fabricate in fabricates:
        if build.get_attr(fabricate, "requiresrecipe") is not None:
            failures.append("Fabricate must not set requiresrecipe")
        inputs = [
            (build.get_attr(c, "identifier") or "").lower()
            for c in build.children(fabricate, "Item")
        ]
        if "backpack" not in inputs:
            failures.append(
                f"Fabricate inputs {inputs} must include a vanilla backpack"
            )
        skills = [
            (
                (build.get_attr(s, "identifier") or "").lower(),
                build.get_attr(s, "level"),
            )
            for s in build.children(fabricate, "RequiredSkill")
        ]
        if skills != [EXPECTED_SKILL]:
            failures.append(f"Fabricate skills {skills}, expected [{EXPECTED_SKILL}]")
    containables = [c for ic in container for c in build.children(ic, "Containable")]
    if len(containables) != 1:
        failures.append(f"expected one Containable, found {len(containables)}")
    else:
        items = build.get_attr(containables[0], "items")
        if items != EXPECTED_CONTAINABLE_ITEMS:
            failures.append(
                f"Containable items={items!r}, expected {EXPECTED_CONTAINABLE_ITEMS!r}"
            )
        excluded = set(
            (build.get_attr(containables[0], "excludeditems") or "").split(",")
        )
        if not EXPECTED_EXCLUDED <= excluded:
            failures.append(
                f"excludeditems missing {sorted(EXPECTED_EXCLUDED - excluded)}"
            )
    for deconstruct in build.children(item, "Deconstruct"):
        gives = {(build.get_attr(c, "identifier") or "").lower() for c in deconstruct}
        if gives & {"backpack", "divers_backpack"}:
            failures.append("Deconstruct must not give a backpack back")
    prices = build.children(item, "Price")
    got_price = (
        {k: build.get_attr(prices[0], k) for k in EXPECTED_PRICE}
        if len(prices) == 1
        else None
    )
    if got_price != EXPECTED_PRICE:
        failures.append(f"Price {got_price}, expected {EXPECTED_PRICE}")
    for el in item.iter():
        for key, value in el.attrib.items():
            if key.lower() == "texture" and value != EXPECTED_TEXTURE:
                failures.append(f"<{el.tag} {key}={value!r}>: must be the packaged art")
            if key.lower() == "file" and not value.startswith("Content/"):
                failures.append(f"<{el.tag} {key}={value!r}>: must be a base-game path")


def main(game_dir: Path, built_dir: Path) -> int:
    """Run every check, print the failures, and return the exit code."""
    failures: list[str] = []
    check_filelist(game_dir, built_dir, failures)
    check_files(built_dir, failures)

    known = build.find_vanilla(game_dir, RECIPE_IDENTIFIERS)
    for ident in sorted(RECIPE_IDENTIFIERS - set(known)):
        failures.append(f"recipe identifier {ident} not found in vanilla Content/Items")

    item = built_item(built_dir, failures)
    if item is not None:
        check_spec_values(item, failures)
        vanilla = build.vanilla_backpack(game_dir)
        expected = copy.deepcopy(vanilla)
        build.apply_changes(expected)
        if canon(expected) != canon(item):
            where = first_difference(canon(expected), canon(item))
            failures.append(f"differs from vanilla plus planned changes at {where}")

    for f in failures:
        print("FAIL", f)
    print(f"1 package checked, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    default = build.REPO_DIR / "DiversBackpack"
    built = Path(sys.argv[2]) if len(sys.argv) > 2 else default
    sys.exit(main(Path(sys.argv[1]), built))
