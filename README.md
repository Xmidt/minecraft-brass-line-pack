# The Brass Line

A Create-focused survival modpack for Minecraft 1.20.1 (Forge) — railways, automation, and industrial charm, managed with [packwiz](https://packwiz.infra.link/) for automatic client/server sync.

This repo **is** the pack. Both the dedicated server and every player's client point at `pack.toml` in this repo and stay in sync automatically — no manual mod-matching, no "you're a version behind" errors.

## Minecraft / Loader

| | |
|---|---|
| Minecraft | 1.20.1 |
| Modloader | Forge |
| Forge build | 47.4.10 |

## For players — Prism Launcher setup

**Quick way (recommended):** in Prism choose **Add Instance → Import** and paste:

```
https://raw.githubusercontent.com/Xmidt/minecraft-brass-line-pack/main/prism/Brass-Line.zip
```

That one zip sets everything up: Minecraft 1.20.1 + Forge 47.4.10, Java (automatic), 6 GB memory, the packwiz pre-launch command, the server in the multiplayer list, the Brass Line icon and the starter settings below. Click **Launch**; the first start downloads all mods.

- **Starter settings:** the game starts in **fullscreen** (F11 for a 1600×900 window), render distance 10, simulation distance 8, max 120 FPS, VSync off, auto GUI scale, toggle sprint (tap Ctrl), auto-jump, narrator, entity blob shadows and the Realms advert off, and the first-launch screens are skipped. These are only starting values; change anything in Options as usual.
- **Shaders:** *Complementary Reimagined* is selected and switched on with the *Medium* profile (Complementary's own default is High). **F6** turns shaders on/off, **F7** opens the shader pack screen (profiles: *Low* on weaker PCs, *High* on strong ones). Create contraptions render on the CPU while shaders are on (no Flywheel shader-compat mod for this Oculus version), so big moving builds and trains may cost FPS; press F6 if it stutters.
- **Keys:** the zip comes with the Brass Line keymap: every mod key has its own key, nothing is bound twice. Create: **Left Alt** (hold) nearby toolboxes, **X** (hold) schematic menu, **C** bogey menu, **Y** cycle menu, **N** train route overlay, **,** (hold) cannon aim mode, hold **W** over an item in a menu for its Ponder guide. Building: **R** (hold) block variants, **K** rotation lock, **Z** (hold) hotbar swapper. Map: **M** world map, **Ctrl+M** minimap, **B** new waypoint, **U** waypoint list. **V** quiver, **H** space-suit flight, **I** radio, **'** claims, **F6/F7** shaders, **F12** camera mode, numpad 0–5 Jade. Full list: `prism/keybinds.json`. It only seeds a new instance; change keys freely afterwards (Options → Controls → Key Binds, Controlling adds search).
- **Controller:** Controlify works out of the box, and the zip switches on the *brass-line-controller* resource pack: **B** (hold) nearby toolboxes, **D-pad ◀** world map, the rest is Controlify's default layout (A jump, Y inventory, RT/LT attack/use, LB/RB hotbar, D-pad ▶ radial menu). Change buttons under Options → Controls → Controlify. A controller that was set up before the pack keeps its old buttons until *Reset All Binds* there.
- **Cheat sheets:** keyboard and controller maps to print or keep open: [keyboard](https://github.com/Xmidt/minecraft-brass-line-pack/blob/main/controls/brass-line-controls.pdf) · [controller](https://github.com/Xmidt/minecraft-brass-line-pack/blob/main/controls/brass-line-controller.pdf) (SVG versions in [`controls/`](https://github.com/Xmidt/minecraft-brass-line-pack/blob/main/controls)).

**Manual way:**

1. Create a new instance on **Minecraft 1.20.1** with **Forge 47.4.10**.
2. Download [`packwiz-installer-bootstrap.jar`](https://github.com/packwiz/packwiz-installer-bootstrap/releases) and place it in the instance's `.minecraft` folder (same folder as `options.txt`).
3. In Prism: **Edit Instance → Settings → Custom Commands** → enable Custom Commands, and set the **pre-launch command** to:
   ```
   "$INST_JAVA" -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/Xmidt/minecraft-brass-line-pack/main/pack.toml
   ```
4. Launch. Every time you start the game, Prism checks this repo and pulls down anything new or changed — you'll never be out of sync with the server again.

## For the server

The server (itzg's `docker-minecraft-server` image via Podman Quadlet) has built-in packwiz support. Point it at the same URL:

```
Environment=PACKWIZ_URL=https://raw.githubusercontent.com/Xmidt/minecraft-brass-line-pack/main/pack.toml
```

```bash
systemctl --user daemon-reload
systemctl --user restart minecraft-brass-line
```

## Updating the pack

```bash
cd brass-line-pack

# Update everything to the latest compatible version
packwiz update --all

# Or update one mod
packwiz update biomes-o-plenty

# Add something new — pin by exact version URL, not just the slug (see gotcha below)
packwiz mr add https://modrinth.com/mod/<slug>/version/<version>

# Always refresh + commit + push after changes
packwiz refresh
git add .
git commit -m "Update mods"
git push
```

Push, then restart the server and relaunch Prism — both pull the change automatically. No re-uploading jars, no resending zip files.

## ⚠️ Known gotcha: JourneyMap and beta channels

**Do not run `packwiz update --all` or a bare `packwiz mr add journeymap` without checking the result.** packwiz does not distinguish release vs. beta channels when resolving "latest" — it picked JourneyMap's `6.0.0-beta.x` line for us once, purely because it was the most recently published file matching 1.20.1 + Forge, alpha/beta status notwithstanding.

This isn't a random pick to avoid — **Create ships its own JourneyMap compatibility mixins**, written against JourneyMap 5.x's internal class layout (`GridRenderer`, `MapRenderer`, `Fullscreen`, etc.). The 6.0.0 beta is a ground-up rewrite that renamed those exact classes, so Create's compat mixins fail to find their target and the whole client refuses to launch (`MixinTransformerError` / `ClassMetadataNotFoundException`). As long as Create is part of this pack, JourneyMap must stay on the `5.10.x` release line.

**After any update touching JourneyMap**, always verify:
```bash
cat mods/journeymap.pw.toml | grep filename
```
It should read `journeymap-1.20.1-5.10.3-forge.jar` (or a later `5.10.x` release) — never a `6.0.0-beta.x` build.

## Mod list

Mods are tagged `client`, `server`, or `both` in their `.pw.toml` files — packwiz filters automatically depending on which side is asking (`PACKWIZ_URL` on the server pulls `server` + `both`; the Prism pre-launch pulls `client` + `both`).

Check what's currently in the pack, and on which side, with:
```bash
packwiz list -s client
packwiz list -s server
```

### Create ecosystem (both)
Create · Create: Steam 'n' Rails · Create Railways Navigator · Create Crafts & Additions · Create: Bells & Whistles · Create: Interiors · Create Slice & Dice · Create Big Cannons (with Ritchie's Projectile Library)

> Big Cannons adds cannons, autocannons and shells that you build and load yourself. Shots and shells break blocks. On a cannon carriage: **left mouse** fires, hold **,** (comma) to aim up/down. A Prism instance made before this mod was added gets **C** for aiming, which is also the bogey menu: change it under Options → Controls → Key Binds.

### Survival & world (both)
Farmer's Delight · Supplementaries · Amendments · Quark · Waystones · Alex's Mobs · Biomes O' Plenty · GlitchCore · Serene Seasons · Open Parties and Claims

### Combat & weapons (both)
Simply Swords · Better Combat

> Simply Swords' unique weapons are loot-only (not craftable) and appear in newly generated chests, so explore new chunks to find them. Better Combat adds swing animations and combos; each player can tune its client settings (e.g. hold-to-attack) in its config screen.

### Space (both)
Ad Astra

> Ad Astra adds rockets, space suits, oxygen and the Moon, Mars, Venus, Mercury and Glacio. It ships its own Create recipes: the Mechanical Press makes steel, desh, ostrum and calorite plates, and the Crushing Wheels process the planet ores. Its machines run on Forge Energy, so Create Crafts & Additions alternators can power them. Steel is made in Ad Astra's Etrionic Blast Furnace from iron ingot + coal. Planets are new dimensions, so they generate fresh in an existing world. Overworld oil wells only appear in ocean chunks generated after this mod was added.

### UI / QoL (client only)
Mouse Tweaks · Inventory Profiles Next · libIPN · Controlling · Searchables · Controlify: Forgified · Simply Tooltips (required by Simply Swords on the client only)

> JEI, Jade, JourneyMap, and AppleSkin are tagged **both**, not client-only — each needs a server-side counterpart to sync data the vanilla protocol doesn't send by default (recipes, block/entity info, saturation values).

### Performance & graphics (client only)
Entity Culling · Embeddium · Oculus · Complementary Shaders – Reimagined (shaderpack)

> FerriteCore is tagged **both**: it is a pure memory optimisation that works on the dedicated server as well as the client.

### Server only
AntiXray

### Required libraries (both)
Moonlight Lib · Zeta · Citadel · Balm · TerraBlender · DragonLib · Kotlin for Forge · YetAnotherConfigLib (YACL) · Architectury API · Fzzy Config · playerAnimator · Cloth Config API · Botarium · Resourceful Lib · Resourceful Config

### Auto-pulled dependencies
A handful of libraries get pulled in automatically by the mods above and aren't added directly — Flywheel & Ponder (Create), KumaAPI & Common Networking (Controlify), TRender & MixinSquared (EntityCulling family), TRansition, and JourneyMap API. These don't need managing by hand; packwiz keeps them in step with whatever mod requires them.

`packwiz list` (no `-s` flag) is always the authoritative full list — this README is a categorized summary for humans, not the source of truth.

## Why packwiz?

Modded Minecraft requires the client and server to run the *exact* same mod versions. Before this pack existed, keeping everyone in sync meant manually diffing jar files after every server restart. Now:

- The server pulls its mod list from this repo via `PACKWIZ_URL`.
- Every player's Prism instance pulls the same list via a pre-launch hook.
- One `git push` here updates both, automatically, next restart/launch.
