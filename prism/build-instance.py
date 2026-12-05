#!/usr/bin/env python3
"""Build prism/Brass-Line.zip: a Prism Launcher instance players import in one step.

Prism: Add Instance -> Import -> paste the raw URL of the zip (or pick the file).
The zip holds instance.cfg (memory, window, pre-launch packwiz command), mmc-pack.json
(Minecraft 1.20.1 + Forge), the packwiz bootstrap jar, a servers.dat with the server
already in the multiplayer list, the instance icon (prism/brassline.png, 256x256 with
transparency), config/oculus.properties with the pack's shaderpack selected,
shaderpacks/<pack>.txt with Complementary's Medium profile, and an options.txt with
starter settings (OPTIONS: fullscreen, render distance, no first-launch screens...),
the Brass Line keymap (prism/keybinds.json, no double binds) and the controller layout
resource pack switched on (built from controller-pack/ into resourcepacks/, served by packwiz).
Mods are NOT in the zip: the bootstrap pulls them from pack.toml on every launch,
so the zip rarely changes.

options.txt and the shader files only seed NEW instances; players keep their own changes
after that, since packwiz never touches them.

Rebuild after changing the Forge/Minecraft version, memory, server address, pack URL, keymap,
controller layout or shaderpack:
    python3 prism/build-instance.py
"""
import hashlib
import io
import json
import pathlib
import struct
import tomllib
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "prism" / "Brass-Line.zip"

NAME = "The Brass Line"
ICON_KEY = "brassline"  # Prism installs <ICON_KEY>.png from the zip root on import
PACK_URL = "https://raw.githubusercontent.com/Xmidt/minecraft-brass-line-pack/main/pack.toml"
SERVER_NAME = "The Brass Line"
SERVER_ADDRESS = "mining-rack.ts.passwd.dk"
MAX_MEM_MB = 6144
WINDOW_W, WINDOW_H = 1600, 900  # window size when not fullscreen (Prism sets it at launch)
# Minecraft options seeded into options.txt (new instances only).
OPTIONS = {
    "fullscreen": "true",            # F11 toggles
    "renderDistance": "10",          # balanced with shaders on
    "simulationDistance": "8",       # the server caps it anyway
    "maxFps": "120",
    "enableVsync": "false",          # maxFps already caps; less input lag
    "guiScale": "0",                 # auto
    "autoJump": "false",
    "narrator": "0",                 # off: Ctrl+B turns it on by accident
    "onboardAccessibility": "false", # skip the first-launch accessibility screen
    "tutorialStep": "none",          # no tutorial toasts
    "skipMultiplayerWarnings": "true",
    "joinedFirstServer": "true",     # no 'online play' warning
    "toggleSprint": "true",          # tap Ctrl once instead of holding it
    "realmsNotifications": "false",  # no Realms advert on the title screen
    "entityShadows": "false",        # the shader draws real shadows
}
SHADERS_ON = True
CONTROLLER_PACK = "brass-line-controller.zip"  # built from controller-pack/ into resourcepacks/, served by packwiz
# Resource packs switched on in options.txt (last = top). Forge's mod_resources and Moonlight's
# generated pack are what a fresh instance has on; they must stay listed.
RESOURCE_PACKS = ["vanilla", "mod_resources", "Moonlight Mods Dynamic Assets", f"file/{CONTROLLER_PACK}"]
# Complementary's Medium profile (copied from its shaders.properties, profile.MEDIUM).
# Its own default is High; Medium runs on more PCs. Oculus reads <shaderpack>.txt next to the zip.
SHADER_OPTIONS = {
    "SHADOW_QUALITY": "2", "shadowDistance": "128.0", "WATER_REFLECT_QUALITY": "2",
    "BLOCK_REFLECT_QUALITY": "1", "LIGHTSHAFT_QUALI_DEFINE": "1", "SSAO_QUALI_DEFINE": "2",
    "FXAA_DEFINE": "1", "DETAIL_QUALITY": "2", "CLOUD_QUALITY": "2", "ANISOTROPIC_FILTER": "0",
    "COLORED_LIGHTING": "0", "WORLD_SPACE_REFLECTIONS": "-1", "ENTITY_SHADOW": "-1", "RAIN_PUDDLES": "0",
}
MIN_MEM_MB = 2048
LWJGL = "3.3.1"  # what Prism's meta suggests for Minecraft 1.20.1

BOOTSTRAP_URL = ("https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/"
                 "v0.0.3/packwiz-installer-bootstrap.jar")
BOOTSTRAP_SHA256 = "a8fbb24dc604278e97f4688e82d3d91a318b98efc08d5dbfcbcbcab6443d116c"

versions = tomllib.loads((ROOT / "pack.toml").read_text())["versions"]
MC, FORGE = versions["minecraft"], versions["forge"]


def instance_cfg() -> str:
    cmd = f'"$INST_JAVA" -jar packwiz-installer-bootstrap.jar {PACK_URL}'
    # Prism stores values Qt-INI style: quotes inside a value are backslash-escaped.
    cmd = cmd.replace('"', '\\"')
    return "\n".join([
        "[General]",
        "AutomaticJava=true",
        "ConfigVersion=1.3",
        "InstanceType=OneSix",
        f"name={NAME}",
        f"iconKey={ICON_KEY}",
        "OverrideCommands=true",
        f"PreLaunchCommand={cmd}",
        "OverrideWindow=true",
        "LaunchMaximized=false",
        f"MinecraftWinWidth={WINDOW_W}",
        f"MinecraftWinHeight={WINDOW_H}",
        "OverrideMemory=true",
        f"MaxMemAlloc={MAX_MEM_MB}",
        f"MinMemAlloc={MIN_MEM_MB}",
        "",
    ])


def mmc_pack() -> str:
    return json.dumps({
        "components": [
            {"uid": "org.lwjgl3", "version": LWJGL, "dependencyOnly": True},
            {"uid": "net.minecraft", "version": MC, "important": True},
            {"uid": "net.minecraftforge", "version": FORGE},
        ],
        "formatVersion": 1,
    }, indent=4) + "\n"


def nbt_string(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def servers_dat() -> bytes:
    """Uncompressed NBT: {servers: [ {name, ip, acceptTextures: 1b} ]}."""
    entry = (
        b"\x08" + nbt_string("name") + nbt_string(SERVER_NAME)
        + b"\x08" + nbt_string("ip") + nbt_string(SERVER_ADDRESS)
        + b"\x01" + nbt_string("acceptTextures") + b"\x01"
        + b"\x00"
    )
    servers = b"\x09" + nbt_string("servers") + b"\x0a" + struct.pack(">i", 1) + entry
    return b"\x0a" + nbt_string("") + servers + b"\x00"


def options_txt() -> str:
    """OPTIONS plus the keymap; Minecraft fills in every other option with its default.
    A key may be used once per context: game (playing), gui (inside a screen), any (both).
    JEI's binds (ctx jei) use JEI's own screen contexts and are left at JEI's defaults."""
    km = json.loads((ROOT / "prism" / "keybinds.json").read_text())
    seen: dict[tuple[str, str], str] = {}
    lines = [f"version:{km['data_version']}"] + [f"{k}:{v}" for k, v in OPTIONS.items()]
    lines.append("resourcePacks:" + json.dumps(RESOURCE_PACKS, separators=(",", ":")))
    bound = 0
    for group in km["groups"]:
        for b in group["binds"]:
            key = b["key"] or "key.keyboard.unknown"
            ctx = b.get("ctx", "game")
            if b["key"]:
                bound += 1
                if ctx != "jei":
                    for c in (("game", "gui") if ctx == "any" else (ctx,)):
                        other = seen.get((c, key)) or seen.get(("any", key))
                        if other:
                            raise SystemExit(f"double bind: {key} -> {other} and {b['id']}")
                    seen[(ctx, key)] = b["id"]
            lines.append(f"key_{b['id']}:{key}")
    ids = [l.split(":")[0] for l in lines]
    if len(ids) != len(set(ids)):
        raise SystemExit("keybind listed twice in keybinds.json")
    print(f"options.txt: {len(OPTIONS) + 1} settings, {len(lines) - 2 - len(OPTIONS)} keybinds, {bound} bound, no double binds")
    return "\n".join(lines) + "\n"


def shaderpack_filename() -> str:
    tomls = sorted((ROOT / "shaderpacks").glob("*.pw.toml"))
    if len(tomls) != 1:
        raise SystemExit(f"expected exactly one shaderpack, found {len(tomls)}")
    return tomllib.loads(tomls[0].read_text())["filename"]


def shader_options() -> str:
    """Oculus per-shaderpack settings: shaderpacks/<filename>.txt."""
    print(f"shader settings: Complementary Medium profile ({len(SHADER_OPTIONS)} options)")
    return "".join(f"{k}={v}\n" for k, v in SHADER_OPTIONS.items())


def oculus_properties() -> str:
    """Select the pack's shaderpack in Oculus (Forge port of Iris).
    The filename comes from shaderpacks/*.pw.toml."""
    filename = shaderpack_filename()
    print(f"oculus.properties: shaderPack={filename}, enableShaders={str(SHADERS_ON).lower()}")
    return f"shaderPack={filename}\nenableShaders={str(SHADERS_ON).lower()}\n"


def controller_pack() -> None:
    """Zip controller-pack/ (Controlify default binds + radial menu) into resourcepacks/.
    Fixed timestamps and order, so the zip (and its packwiz hash) only changes with its content."""
    src = ROOT / "controller-pack"
    out = ROOT / "resourcepacks" / CONTROLLER_PACK
    out.parent.mkdir(exist_ok=True)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(p for p in src.rglob("*") if p.is_file()):
            info = zipfile.ZipInfo(f.relative_to(src).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes())
    if not out.exists() or out.read_bytes() != buf.getvalue():
        out.write_bytes(buf.getvalue())
        print(f"wrote {out.relative_to(ROOT)}: run 'packwiz refresh' before committing")
    else:
        print(f"{out.relative_to(ROOT)} unchanged")


def bootstrap() -> bytes:
    req = urllib.request.Request(BOOTSTRAP_URL, headers={"User-Agent": "brass-line-build"})
    data = urllib.request.urlopen(req).read()
    digest = hashlib.sha256(data).hexdigest()
    if BOOTSTRAP_SHA256 and digest != BOOTSTRAP_SHA256:
        raise SystemExit(f"bootstrap jar checksum mismatch: {digest}")
    print(f"bootstrap sha256 {digest}")
    return data


def main() -> None:
    controller_pack()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("instance.cfg", instance_cfg())
        z.writestr("mmc-pack.json", mmc_pack())
        z.write(ROOT / "prism" / f"{ICON_KEY}.png", f"{ICON_KEY}.png")
        z.writestr("minecraft/packwiz-installer-bootstrap.jar", bootstrap())
        z.writestr("minecraft/servers.dat", servers_dat())
        z.writestr("minecraft/options.txt", options_txt())
        z.writestr("minecraft/config/oculus.properties", oculus_properties())
        z.writestr(f"minecraft/shaderpacks/{shaderpack_filename()}.txt", shader_options())
    OUT.write_bytes(buf.getvalue())
    print(f"wrote {OUT} ({len(buf.getvalue())} bytes): Minecraft {MC}, Forge {FORGE}")


if __name__ == "__main__":
    main()
