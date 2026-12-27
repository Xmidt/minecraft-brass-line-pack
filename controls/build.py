#!/usr/bin/env python3
"""Keyboard and controller maps for this pack.

Usage (from the repo root): python3 -I controls/build.py
Writes controls/brass-line-controls.svg and controls/brass-line-controller.svg, plus a PDF of each
when ImageMagick (`magick`) is installed. Keep the entries below in step with
prism/keybinds.json (keyboard) and controller-pack/ (controller), and rerun after a keymap change.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from keyboard import keyboard, b  # noqa: E402
from controller import controller  # noqa: E402

GAMES = {}
MAPS = {}

# Keyboard (from prism/keybinds.json)
GAMES['brass-line'] = (
    {'W': ('Forward', 'move'), 'A': ('Left', 'move'), 'S': ('Back', 'move'), 'D': ('Right', 'move'),
     'Space': ('Jump', 'move'), 'LShift': ('Sneak', 'move'), 'LCtrl': ('Sprint\n(toggle)', 'move'),
     'E': ('Inventory', 'action'), 'Q': ('Drop', 'action'), 'F': ('Off-hand', 'action'), 'T': ('Chat', 'action'),
     '/': ('Command', 'action'), 'Tab': ('Players\n(hold)', 'action'), **{str(i): (f'Hotbar {i}', 'action') for i in range(1, 10)},
     'Z': ('Hotbar\nswap', 'action'), 'V': ('Quiver', 'action'), 'H': ('Suit\nflight', 'action'), 'I': ('Radio', 'action'),
     'LAlt': ('Toolbox\n(hold)', 'item'), 'X': ('Schematic\n(hold)', 'item'), 'C': ('Bogey\nmenu', 'item'),
     'Y': ('Cycle\nmenu', 'item'), 'N': ('Route\noverlay', 'item'), ',': ('Cannon\naim (hold)', 'item'), 'R': ('Variants\n(hold)', 'item'), 'K': ('Rotation\nlock', 'item'),
     'M': ('World\nmap', 'view'), 'B': ('New\nwaypoint', 'view'), 'U': ('Waypoint\nlist', 'view'),
     '[': ('Minimap\ntype', 'view'), '\\': ('Minimap\npreset', 'view'), '=': ('Zoom +', 'view'), '-': ('Zoom −', 'view'),
     'P': ('Social', 'system'), "'": ('Claims', 'system'), 'L': ('Advance-\nments', 'system'),
     'Esc': ('Pause', 'system'), 'F1': ('Hide\nHUD', 'system'), 'F2': ('Screen-\nshot', 'system'), 'F3': ('Debug', 'system'),
     'F5': ('Camera', 'system'), 'F6': ('Shaders\non/off', 'system'), 'F7': ('Shader\npacks', 'system'),
     'F11': ('Full-\nscreen', 'system'), 'F12': ('Camera\nmode', 'system')},
    'The Brass Line (Minecraft 1.20.1 Create pack)', 'Keymap from prism/keybinds.json, shipped in the Prism import zip. Every key does one thing.',
    [f'{b("Mouse:")} left attack / mine · right use / place · middle pick block · wheel hotbar · button 4 back in menus. {b("Ctrl+M:")} minimap on/off.',
     f'{b("In menus:")} hold W over an item for its Ponder guide · G next tooltip tab · JEI: hover + R recipe, U uses, A bookmark.',
     f'{b("World map:")} B waypoint · C share position · O options · arrows pan. {b("Numpad (Jade):")} 0 settings · 1 on/off · 2 fluids · 3 recipes · 4 uses · 5 details.',
     f'{b("Danish keyboard:")} [ = Å · \\ = \' · \' = Ø · = = ´ · - = + · / = - (same physical keys).',
     f'{b("Unbound on purpose:")} shader reload, Quark emotes / sorting / autorun, Better Combat, Simply Swords abilities, creative hotbar save/load.'],
    {'move': 'Move', 'action': 'Minecraft', 'item': 'Create, trains and building', 'view': 'Map and waypoints', 'system': 'Friends, screen and settings'})

# Controller (Controlify defaults + controller-pack/)
MAPS['brass-line'] = (
    {'LS': ('Move · click: sprint', 'move'), 'RS': ('Look · click: sneak', 'move'), 'A': ('Jump', 'move'),
     'Y': ('Inventory', 'action'), 'X': ('Swap off-hand', 'action'), 'LT': ('Use / place', 'action'),
     'RT': ('Attack / mine', 'action'), 'LB': ('Hotbar left', 'action'), 'RB': ('Hotbar right', 'action'),
     'DDown': ('Drop item', 'action'), 'DUp': ('Chat', 'action'),
     'B': ('Nearby toolboxes (hold, Create)', 'item'),
     'DLeft': ('World map', 'view'), 'View': ('Camera view', 'view'),
     'DRight': ('Radial menu', 'system'), 'Menu': ('Pause', 'system')},
    'The Brass Line (Controlify)', 'Controlify defaults + the brass-line-controller resource pack (switched on in the Prism import zip).',
    [f'{b("Radial menu")} (D-pad ▶, pick with the right stick): Controlify\'s own actions; add mod keys (variant selector, schematic menu, waypoints) in Controlify settings.',
     f'{b("Menus:")} A select, B back, X/Y for item actions. Pick block (D-pad ◀ by default) moved off to make room for the map.',
     f'{b("Change buttons:")} Options → Controls → Controlify. A controller set up before the pack: Reset All Binds there.'],
    {'move': 'Move', 'action': 'Minecraft', 'item': 'Create', 'view': 'Map and camera', 'system': 'Menus'})

made = []
for slug, (binds, title, sub, notes, *rest) in GAMES.items():
    if slug != 'brass-line':
        continue
    p = os.path.join(HERE, f'{slug}-controls.svg')
    with open(p, 'w') as f:
        f.write(keyboard(binds, title, sub, notes, rest[0] if rest else None))
    made.append(p)
for slug, (binds, title, sub, notes, *rest) in MAPS.items():
    if slug != 'brass-line':
        continue
    p = os.path.join(HERE, f'{slug}-controller.svg')
    with open(p, 'w') as f:
        f.write(controller(binds, title, sub, notes, rest[0] if rest else None))
    made.append(p)
magick = shutil.which('magick')
for p in made:
    print(os.path.relpath(p))
    if magick:
        pdf = p[:-4] + '.pdf'
        subprocess.run([magick, '-density', '150', p, '-compress', 'zip', pdf], check=True)
        print(os.path.relpath(pdf))
if not magick:
    print('magick not found: SVGs only, PDFs not updated')
