import pygame
import sys
import os
import json
import math
import random
import copy
from gim_builder import build_gim_stage
from ocean_builder import build_ocean_stage
from forest_builder import build_forest_stage
from space_builder import build_space_stage
from gom_builder import build_gom_stage, tint_gom_bed
from ui import (
    MainMenu, FolderInventory, PauseMenu,
    draw_rounded_card, draw_star_row, draw_chunky_button,
    draw_quest_modal, draw_corner_quest_banner, draw_scrolling_credits_modal
)

def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)

if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(sys.executable))
else:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

WIDTH, HEIGHT = 960, 720
CELL_SIZE = 560
CELL_RECT = ((WIDTH - CELL_SIZE) // 2, (HEIGHT - CELL_SIZE) // 2, CELL_SIZE, CELL_SIZE)
GIM_ROOM_RECT = (50, 56, WIDTH - 100, HEIGHT - 106)
TILE_SIZE = 120
GIM_SIZE = 72
MAX_INVENTORY_ITEMS = 8

AUDIO_TRACKS = {
    "loading":    "loading.wav",
    "ocean":      "ocean.wav",
    "forest":     "forest.wav",
    "space":      "space.wav",
}

current_track_key = None

# 7 Gim Outfits & their 4 Interaction Options
OUTFIT_DATA = {
    "standard": {
        "label": "Standard Gim",
        "desc": "Classic Gim with no tweaks.",
        "actions": [
            {"label": "Talk",     "kind": "talk",     "rate": 1.0,  "rep": 1,  "tag": "Kind (+1)"},
            {"label": "Convince", "kind": "convince", "rate": 0.50, "rep": 0,  "tag": "Neutral (0)"},
            {"label": "Pounce",   "kind": "pounce",   "rate": 1.0,  "rep": -1, "tag": "Mean (-1)"},
            {"label": "Skitter",  "kind": "exit",     "rate": 1.0,  "rep": 0,  "tag": "Exit"},
        ],
    },
    "wizard": {
        "label": "Wizard Gim",
        "desc": "Mystical hat & arcane charm.",
        "actions": [
            {"label": "*chant*",      "kind": "talk",     "rate": 1.0,  "rep": 1,  "tag": "Kind (+1)"},
            {"label": "*love spell*", "kind": "convince", "rate": 1.0,  "rep": 1,  "tag": "Kind (+1, 100%)"},
            {"label": "*fireball*",   "kind": "pounce",   "rate": 1.0,  "rep": -1, "tag": "Mean (-1)"},
            {"label": "*portal out*", "kind": "exit",     "rate": 1.0,  "rep": 0,  "tag": "Exit"},
        ],
    },
    "starburst": {
        "label": "Starburst Gim",
        "desc": "The one and only Starburst!",
        "actions": [
            {"label": "*mrrrrowr*",      "kind": "talk",     "rate": 1.0, "rep": 1,  "tag": "Kind (+1)"},
            {"label": "*endearing flop*", "kind": "convince", "rate": 1.0, "rep": 1,  "tag": "Kind (+1, 100%)"},
            {"label": "*big bite*",       "kind": "pounce",   "rate": 1.0, "rep": -1, "tag": "Mean (-1)"},
            {"label": "*hallway time*",   "kind": "exit",     "rate": 1.0, "rep": 0,  "tag": "Exit"},
        ],
    },
    "devil": {
        "label": "Devil Gim",
        "desc": "Horns & questionable contracts.",
        "actions": [
            {"label": "*evil cackle*",        "kind": "talk",     "rate": 1.0,  "rep": 1,  "tag": "Kind (+1)"},
            {"label": "*offer soul contract*", "kind": "convince", "rate": 0.25, "rep": 1,  "tag": "Kind (+1, 25%)"},
            {"label": "*damnation*",          "kind": "pounce",   "rate": 1.0,  "rep": -1, "tag": "Mean (-1)"},
            {"label": "*exodus*",             "kind": "exit",     "rate": 1.0,  "rep": 0,  "tag": "Exit"},
        ],
    },
    "sheriff": {
        "label": "Sheriff Gim",
        "desc": "Hat and badge. Law of the land.",
        "actions": [
            {"label": "*yeehaw*",             "kind": "talk",      "rate": 1.0,  "rep": 1,  "tag": "Kind (+1)"},
            {"label": "*leverage authority*", "kind": "authority", "rate": 0.50, "rep": 0,  "tag": "Varies by NPC"},
            {"label": "*gun*",                "kind": "pounce",    "rate": 1.0,  "rep": -1, "tag": "Mean (-1)"},
            {"label": "*giddyup*",            "kind": "exit",      "rate": 1.0,  "rep": 0,  "tag": "Exit"},
        ],
    },
    "plant": {
        "label": "Plant Gim",
        "desc": "Sprout and vine enthusiast.",
        "actions": [
            {"label": "*give Greenpeace pitch*", "kind": "talk",     "rate": 1.0,  "rep": 1,  "tag": "Kind (+1)"},
            {"label": "*fertilize*",            "kind": "convince", "rate": 0.69, "rep": 0,  "tag": "Neutral (0, 69%)"},
            {"label": "*rot*",                  "kind": "pounce",   "rate": 1.0,  "rep": -1, "tag": "Mean (-1)"},
            {"label": "*uproot*",               "kind": "exit",     "rate": 1.0,  "rep": 0,  "tag": "Exit"},
        ],
    },
    "douchebag": {
        "label": "Douchebag Gim",
        "desc": "Backwards hat & shitty mustache.",
        "disclaimer": "Disclaimer: We do not condone his actions; he is intentionally a bad character.",
        "actions": [
            {"label": "*mansplain*",      "kind": "talk",     "rate": 1.0, "rep": 1,  "tag": "Kind (+1)"},
            {"label": "*roofie*",         "kind": "convince", "rate": 1.0, "rep": -1, "tag": "Mean (-1, 100%)"},
            {"label": "*explain crypto*", "kind": "pounce",   "rate": 1.0, "rep": 0,  "tag": "Neutral (0)"},
            {"label": "*skateboard*",     "kind": "exit",     "rate": 1.0, "rep": 0,  "tag": "Exit"},
        ],
    },
}

OUTFIT_ORDER = ["standard", "wizard", "starburst", "devil", "sheriff", "plant", "douchebag"]

# Standard Gim fur white (#ebede9)
GIM_STANDARD_WHITE = (235, 237, 233)

def play_music(track_key, volume):
    global current_track_key
    if track_key == current_track_key:
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(volume)
        return

    filename = AUDIO_TRACKS.get(track_key)
    if not filename:
        return

    music_path = resource_path(os.path.join("assets", "audio", filename))
    if os.path.exists(music_path) and pygame.mixer.get_init():
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)
        current_track_key = track_key

def _safe_load(path, alpha=True, colorkey_white=False):
    full = resource_path(path)
    if not os.path.exists(full):
        return None
    img = pygame.image.load(full)
    img = img.convert_alpha() if alpha else img.convert()
    if colorkey_white:
        img.set_colorkey((255, 255, 255))
    return img

def load_ocean_art():
    base = os.path.join("assets", "ocean")
    return {
        "bg":           _safe_load(os.path.join(base, "oceanBigBackground.png"), alpha=False),
        "floor":        _safe_load(os.path.join(base, "oceanFloor.png"), alpha=False),
        "wall_full":    _safe_load(os.path.join(base, "oceanWallFull.png")),
        "ns_gap":       _safe_load(os.path.join(base, "oceanNorthSouth.png")),
        "ew_full":      _safe_load(os.path.join(base, "oceanEastWest.png")),
        "ew_gap":       _safe_load(os.path.join(base, "oceanEastWestgap.png")),
        "red":          _safe_load(os.path.join(base, "red_fishbowl.png")),
        "blue":         _safe_load(os.path.join(base, "blue_fishbowl.png")),
        "yellow":       _safe_load(os.path.join(base, "yellow_fishbowl.png")),
        "color_gate":   _safe_load(os.path.join(base, "coral_gate.png")),
        "door":         _safe_load(os.path.join(base, "ocean_door.png")),
        "gim_house":    _safe_load(os.path.join(base, "gimHouse.png")),
        "trash_full":   _safe_load(os.path.join(base, "trash_can_1.png")),
        "trash_empty":  _safe_load(os.path.join(base, "trash_can_2.png")),
        "sub_empty":    _safe_load(os.path.join(base, "empty_submarine.png")),
        "sub_gim":      _safe_load(os.path.join(base, "gim_submarine.png")),
    }

def load_forest_art():
    base = os.path.join("assets", "forest")
    art = {
        "bg":             _safe_load(os.path.join(base, "forestBigBackground.png"), alpha=False),
        "floor":          _safe_load(os.path.join(base, "forestFloor.png"), alpha=False),
        "wall_full":      _safe_load(os.path.join(base, "forestWallFull.png")),
        "ns_gap":         _safe_load(os.path.join(base, "forestWall.png"), colorkey_white=True),
        "ew_full":        _safe_load(os.path.join(base, "forestEastWest.png")),
        "ew_gap":         _safe_load(os.path.join(base, "forestEastWestGap.png"), colorkey_white=True),
        "red":            _safe_load(os.path.join(base, "berry_red.png"), colorkey_white=True),
        "blue":           _safe_load(os.path.join(base, "berry_blue.png"), colorkey_white=True),
        "yellow":         _safe_load(os.path.join(base, "berry_yellow.png"), colorkey_white=True),
        "color_gate":     _safe_load(os.path.join(base, "bush_gate.png")),
        "door":           _safe_load(os.path.join(base, "forest_door.png")),
        "leaf_pile":      _safe_load(os.path.join(base, "leaf_pile.png"), colorkey_white=True),
        "nest":           _safe_load(os.path.join(base, "nest.png")),
        "specialgrasses": _safe_load(os.path.join(base, "specialgrasses.png")),
        "rocket_empty":   _safe_load(os.path.join(base, "empty_rocket.png")),
        "rocket_gim":     _safe_load(os.path.join(base, "gim_rocket.png")),
    }
    for wall_key in ("wall_full", "ns_gap", "ew_full", "ew_gap"):
        if art.get(wall_key):
            bright = art[wall_key].copy()
            bright.fill((38, 46, 24, 0), special_flags=pygame.BLEND_RGB_ADD)
            art[wall_key] = bright
    return art

def load_space_art():
    base = os.path.join("assets", "space")
    return {
        "bg":              _safe_load(os.path.join(base, "spaceBigBackground.png"), alpha=False),
        "floor":           _safe_load(os.path.join(base, "spaceFloor.png"), alpha=False),
        "terrarium_floor": _safe_load(os.path.join(base, "terrariumFloor.png"), alpha=False),
        "wall_full":       _safe_load(os.path.join(base, "spaceWallFull.png")),
        "ns_gap":          _safe_load(os.path.join(base, "spaceWall.png"), colorkey_white=True),
        "ew_full":         _safe_load(os.path.join(base, "spaceEastWest.png")),
        "ew_gap":          _safe_load(os.path.join(base, "spaceEastWestgap.png"), colorkey_white=True),
        "red":             _safe_load(os.path.join(base, "puddle_red.png")),
        "blue":            _safe_load(os.path.join(base, "puddle_blue.png")),
        "yellow":          _safe_load(os.path.join(base, "puddle_yellow.png")),
        "color_gate":      _safe_load(os.path.join(base, "non_slip_gate.png")),
        "door":            _safe_load(os.path.join(base, "space_door.png")),
        "desk":            _safe_load(os.path.join(base, "desk.png")),
        "lost_and_found":  _safe_load(os.path.join(base, "lost_and_found.png")),
    }

def load_locale_art(space_bg):
    gim_base = os.path.join("assets", "gimhouse")
    gom_base = os.path.join("assets", "gomhouse")
    forest_base = os.path.join("assets", "forest")
    space_base = os.path.join("assets", "space")
    locales_base = os.path.join("assets", "locales")

    terrarium_tile = (
        _safe_load(os.path.join(space_base, "terrariumFloor.png"))
        or _safe_load(os.path.join(locales_base, "terrariumFloor.png"))
        or _safe_load(os.path.join(locales_base, "terrarium.png"))
    )

    return {
        "gim_bg":         _safe_load(os.path.join(gim_base, "gimBigBackground.png"), alpha=False),
        "gim_floor":      _safe_load(os.path.join(gim_base, "gimfloor.png"), alpha=False),
        "gim_wall":       _safe_load(os.path.join(gim_base, "gimWall.png")),
        "clothes_pile":   _safe_load(os.path.join(gim_base, "clothes_pile.png")),
        "lost_and_found": _safe_load(os.path.join(space_base, "lost_and_found.png")),
        "forest_door":    _safe_load(os.path.join(forest_base, "forest_door.png")),
        "terrarium_bg":   space_bg,
        "terrarium_tile": terrarium_tile,
        "gom_house":      _safe_load(os.path.join(space_base, "gomHouse.png")),
        "gom_bg":         _safe_load(os.path.join(gom_base, "gomBigBackground.png"), alpha=False),
        "gom_floor":      _safe_load(os.path.join(gom_base, "gomFloor.png"), alpha=False),
        "gom_wall":       _safe_load(os.path.join(gom_base, "gomWall.png")),
        "gom_table":      _safe_load(os.path.join(gom_base, "gom_table.png")),
        "gom_tv":         _safe_load(os.path.join(gom_base, "gomTV.png")),
    }

def load_shared_sprites_and_icons():
    items_dir = os.path.join("assets", "items")
    ocean_dir = os.path.join("assets", "ocean")
    forest_dir = os.path.join("assets", "forest")
    space_dir = os.path.join("assets", "space")
    npc_dir = os.path.join("assets", "npc")

    base_bed = _safe_load(os.path.join(items_dir, "bed.png"))
    key1_img = _safe_load(os.path.join(items_dir, "key_1.png"))
    key2_img = _safe_load(os.path.join(items_dir, "key_2.png")) or key1_img
    if key2_img is None:
        key2_img = pygame.Surface((36, 36), pygame.SRCALPHA)
        pygame.draw.circle(key2_img, (245, 200, 65), (12, 18), 8)
        pygame.draw.rect(key2_img, (245, 200, 65), (18, 15, 14, 6))
        pygame.draw.rect(key2_img, (245, 200, 65), (26, 21, 5, 5))

    gom_gift_img = _safe_load(os.path.join(items_dir, "gom_gift.png"))
    purple_crayon_img = _safe_load(os.path.join(space_dir, "purple_crayon.png"))
    formal_crayon_img = (
        _safe_load(os.path.join(space_dir, "formal_purple_crayon.png"))
        or purple_crayon_img
    )

    sprites = {
        "off_switch":      _safe_load(os.path.join(items_dir, "off_switch.png")),
        "on_switch":       _safe_load(os.path.join(items_dir, "on_switch.png")),
        "key_1":           key1_img,
        "key_2":           key2_img,
        "stick":           _safe_load(os.path.join(forest_dir, "stick.png")),
        "permission_slip": _safe_load(os.path.join(space_dir, "permission_slip.png")),
        "wear_id":         _safe_load(os.path.join(space_dir, "id_2.png")),
        "gom_gift":        gom_gift_img,
        "gim_bed":         base_bed,
        "gom_bed":         tint_gom_bed(base_bed),

        # NPCs
        "mouse_content":         _safe_load(os.path.join(npc_dir, "wetmouse", "content_wetmouse.png")),
        "mouse_frustrated":      _safe_load(os.path.join(npc_dir, "wetmouse", "frustrated_wetmouse.png")),
        "mouse_stern":           _safe_load(os.path.join(npc_dir, "wetmouse", "stern_wetmouse.png")),
        "bird_confrontational":  _safe_load(os.path.join(npc_dir, "bird", "confrontational_bird.png")),
        "bird_neutral":          _safe_load(os.path.join(npc_dir, "bird", "neutral_bird.png")),
        "bird_suspicious":       _safe_load(os.path.join(npc_dir, "bird", "suspicious_bird.png")),
        "roomba_content":        _safe_load(os.path.join(npc_dir, "roomba", "content_roomba.png")),
        "roomba_skeptical":      _safe_load(os.path.join(npc_dir, "roomba", "skeptical_roomba.png")),
        "roomba_stern":          _safe_load(os.path.join(npc_dir, "roomba", "stern_roomba.png")),
    }

    for plush_folder in ("interactguy", "rummageguy", "inventoryguy", "hatguy"):
        for mood_key, prefix in (("happy", "content"), ("neutral", "neutral"), ("disappointed", "disappointed")):
            candidates = [
                f"{prefix}_{plush_folder}.png",
                f"{prefix}{plush_folder}.png",
            ]
            if mood_key == "happy":
                candidates.extend([f"happy_{plush_folder}.png", f"happy{plush_folder}.png"])
            loaded = None
            for fname in candidates:
                loaded = _safe_load(os.path.join(npc_dir, plush_folder, fname))
                if loaded:
                    break
            sprites[f"{plush_folder}_{mood_key}"] = loaded

    gom_walk, gom_stim = [], []
    for i in range(1, 5):
        w = _safe_load(os.path.join(npc_dir, "gom", f"gomwalk{i}.png"))
        s = _safe_load(os.path.join(npc_dir, "gom", f"gomstim{i}.png"))
        if w:
            gom_walk.append(w)
        if s:
            gom_stim.append(s)
    sprites["gom_walk"] = gom_walk
    sprites["gom_stim"] = gom_stim

    cheese_ico = _safe_load(os.path.join(ocean_dir, "cheese.png"))
    crackers_ico = _safe_load(os.path.join(ocean_dir, "crackers.png"))
    fruit_ico = _safe_load(os.path.join(ocean_dir, "fruit.png"))
    charcuterie_ico = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.ellipse(charcuterie_ico, (176, 118, 68), (2, 18, 44, 24))
    pygame.draw.ellipse(charcuterie_ico, (92, 54, 38), (2, 18, 44, 24), width=2)
    if crackers_ico:
        charcuterie_ico.blit(pygame.transform.scale(crackers_ico, (26, 22)), (4, 16))
    if cheese_ico:
        charcuterie_ico.blit(pygame.transform.scale(cheese_ico, (24, 24)), (19, 10))
    if fruit_ico:
        charcuterie_ico.blit(pygame.transform.scale(fruit_ico, (18, 18)), (15, 22))

    icons = {
        "Motivation":           _safe_load(os.path.join(items_dir, "motivation.png")),
        "Gom's Gift":           gom_gift_img,
        "Green Crayon":         _safe_load(os.path.join(items_dir, "greencrayon.png")),
        "Paper":                _safe_load(os.path.join(items_dir, "paper.png")),
        "Charisma Booster":     _safe_load(os.path.join(items_dir, "charisma_booster.png")),
        "Red Netting":          _safe_load(os.path.join(items_dir, "communaljunk_1.png")),
        "Ocean Key":            key1_img,
        "Forest Key":           key2_img,
        "Access Key":           key1_img,
        "Maintenance Key":      key1_img,
        "Utility Key":          key2_img,
        "Cheese":               cheese_ico,
        "Conch":                _safe_load(os.path.join(ocean_dir, "conch.png")),
        "Crackers":             crackers_ico,
        "Fruit":                fruit_ico,
        "Charcuterie Board":    charcuterie_ico,
        "Plastic Straw":        _safe_load(os.path.join(ocean_dir, "ocean_junk_1.png")),
        "Crumpled Waterbottle": _safe_load(os.path.join(ocean_dir, "ocean_junk_2.png")),
        "Six-Pack Ring":        _safe_load(os.path.join(ocean_dir, "ocean_junk_3.png")),
        "Big Stick":            _safe_load(os.path.join(forest_dir, "stick.png")),
        "Stick Bundle":         _safe_load(os.path.join(forest_dir, "stickbundle.png")),
        "Special Grasses":      _safe_load(os.path.join(forest_dir, "specialgrasses.png")),
        "Baseball":             _safe_load(os.path.join(forest_dir, "forest_junk_1.png")),
        "Cigarette Butt":       _safe_load(os.path.join(forest_dir, "forest_junk_2.png")),
        "Dry Leaf":             _safe_load(os.path.join(forest_dir, "forest_junk_3.png")),
        "Thumbtack":            _safe_load(os.path.join(space_dir, "office_junk_1.png")),
        "Pen Cap":              _safe_load(os.path.join(space_dir, "office_junk_2.png")),
        "Loose Wire":           _safe_load(os.path.join(space_dir, "officejunk_3.png")),
        "Green Wire Bundle":    _safe_load(os.path.join(space_dir, "green_wire_bundle.png")),
        "Purple Crayon":        purple_crayon_img,
        "Formal Purple Crayon": formal_crayon_img,
        "Blank ID":             _safe_load(os.path.join(space_dir, "id_1.png")),
        "Filled-out ID":        _safe_load(os.path.join(space_dir, "id_2.png")),
        "Permission Slip":      _safe_load(os.path.join(space_dir, "permission_slip.png")),
    }
    return sprites, icons

def load_gim_animations():
    walk_dir = os.path.join("assets", "player", "plainWalk")
    stim_dir = os.path.join("assets", "player", "stim")

    walk_frames, stim_frames = [], []
    for i in range(1, 5):
        w = _safe_load(os.path.join(walk_dir, f"gim walk {i}.png"), colorkey_white=True)
        if w:
            walk_frames.append(pygame.transform.scale(w, (GIM_SIZE, GIM_SIZE)))
        s = _safe_load(os.path.join(stim_dir, f"stim gim {i}.png"), colorkey_white=True)
        if s:
            stim_frames.append(pygame.transform.scale(s, (GIM_SIZE, GIM_SIZE)))

    pounce_img = _safe_load(os.path.join("assets", "player", "pounce.png"), colorkey_white=True)
    if pounce_img:
        pounce_img = pygame.transform.scale(pounce_img, (GIM_SIZE, GIM_SIZE))

    overlays = {}
    for outfit in ("wizard", "cowboy", "devil", "plant", "douchebag"):
        o_walk, o_stim = [], []
        for i in range(1, 5):
            wf = _safe_load(os.path.join("assets", "player", outfit, f"{outfit}walk{i}.png"))
            sf = _safe_load(os.path.join("assets", "player", outfit, f"{outfit}stim{i}.png"))
            o_walk.append(pygame.transform.scale(wf, (GIM_SIZE, GIM_SIZE)) if wf else None)
            o_stim.append(pygame.transform.scale(sf, (GIM_SIZE, GIM_SIZE)) if sf else None)
        overlays[outfit] = {"walk": o_walk, "stim": o_stim}

    sb_dir = os.path.join("assets", "player", "starburst")
    starburst = {"walk_left": [], "walk_right": [], "stim_left": [], "stim_right": []}
    for i in range(1, 5):
        for side in ("left", "right"):
            wf = _safe_load(os.path.join(sb_dir, f"burstwalk{side}{i}.png"), colorkey_white=True)
            sf = _safe_load(os.path.join(sb_dir, f"burststim{side}{i}.png"), colorkey_white=True)
            if wf:
                wf_scaled = pygame.transform.scale(wf, (GIM_SIZE, GIM_SIZE))
                if side == "right":
                    wf_scaled = pygame.transform.flip(wf_scaled, True, False)
                starburst[f"walk_{side}"].append(wf_scaled)
            if sf:
                sf_scaled = pygame.transform.scale(sf, (GIM_SIZE, GIM_SIZE))
                if side == "right":
                    sf_scaled = pygame.transform.flip(sf_scaled, True, False)
                starburst[f"stim_{side}"].append(sf_scaled)

    return {
        "walk": walk_frames,
        "stim": stim_frames,
        "pounce": pounce_img,
        "overlays": overlays,
        "starburst": starburst,
    }

def tint_sprite(surface, color_name, color_rgb, white_fur_only=False):
    if color_name == "default" or surface is None:
        return surface
    if not white_fur_only:
        tinted = surface.copy()
        tinted.fill(color_rgb[color_name], special_flags=pygame.BLEND_MULT)
        return tinted

    tinted = surface.copy()
    tr, tg, tb = color_rgb[color_name]
    px = pygame.PixelArray(tinted)
    for x in range(tinted.get_width()):
        for y in range(tinted.get_height()):
            r, g, b, a = tinted.unmap_rgb(px[x, y])
            if a == 0:
                continue
            is_std_white = (
                (abs(r - GIM_STANDARD_WHITE[0]) <= 18 and abs(g - GIM_STANDARD_WHITE[1]) <= 18 and abs(b - GIM_STANDARD_WHITE[2]) <= 18)
                or (r > 195 and g > 195 and b > 195 and abs(r - b) < 30)
            )
            if is_std_white:
                px[x, y] = (
                    min(255, int(round(r * tr / GIM_STANDARD_WHITE[0]))),
                    min(255, int(round(g * tg / GIM_STANDARD_WHITE[1]))),
                    min(255, int(round(b * tb / GIM_STANDARD_WHITE[2]))),
                    a,
                )
    del px
    return tinted

def desaturate_surface(surface):
    if surface is None:
        return None
    gray = surface.copy()
    px = pygame.PixelArray(gray)
    for x in range(gray.get_width()):
        for y in range(gray.get_height()):
            r, g, b, a = gray.unmap_rgb(px[x, y])
            if a == 0:
                continue
            lum = int(0.299 * r + 0.587 * g + 0.114 * b)
            lum = max(35, int(lum * 0.78))
            px[x, y] = (lum, lum, lum, a)
    del px
    return gray

def render_gim_frame(gim_anims, player, color_rgb, force_stim=False, force_left=False):
    outfit = player.get("outfit", "standard")
    anim_key = "stim" if (force_stim or not player["is_moving"]) else "walk"
    idx = player["anim_idx"] % 4
    facing_right = False if force_left else player["facing_right"]

    if outfit == "starburst":
        side = "right" if facing_right else "left"
        opp_side = "left" if facing_right else "right"
        seq = gim_anims["starburst"].get(f"{anim_key}_{side}")
        if seq:
            base = seq[idx % len(seq)]
        else:
            opp_seq = gim_anims["starburst"].get(f"{anim_key}_{opp_side}") or gim_anims["starburst"].get("stim_left")
            if opp_seq:
                base = pygame.transform.flip(opp_seq[idx % len(opp_seq)], True, False)
            else:
                base = gim_anims[anim_key][idx]
        return tint_sprite(base, player["color"], color_rgb, white_fur_only=True)

    base = gim_anims[anim_key][idx]
    if facing_right:
        base = pygame.transform.flip(base, True, False)
    result = base.copy()

    folder_key = "cowboy" if outfit == "sheriff" else outfit
    if folder_key in gim_anims["overlays"]:
        ov_list = gim_anims["overlays"][folder_key][anim_key]
        ov = ov_list[idx % len(ov_list)]
        if ov:
            if facing_right:
                ov = pygame.transform.flip(ov, True, False)
            result.blit(ov, (0, 0))

    return tint_sprite(result, player["color"], color_rgb, white_fur_only=True)

def render_gim_wipe_frame(gim_anims, player, color_rgb):
    t_info = player.get("color_wipe")
    if not t_info:
        return render_gim_frame(gim_anims, player, color_rgb)

    progress = min(1.0, t_info["timer"] / t_info["duration"])
    from_col = t_info["from_color"]

    old_player = dict(player, color=from_col)
    from_surf = render_gim_frame(gim_anims, old_player, color_rgb)
    to_surf = render_gim_frame(gim_anims, player, color_rgb)

    w, h = to_surf.get_size()
    cutoff_y = int(round(h * (1.0 - progress)))

    blended = from_surf.copy()
    if cutoff_y < h:
        bottom_strip = pygame.Rect(0, cutoff_y, w, h - cutoff_y)
        blended.blit(to_surf, (0, cutoff_y), area=bottom_strip)
        if 2 < cutoff_y < h - 2:
            pygame.draw.line(blended, (255, 255, 240), (14, cutoff_y), (w - 14, cutoff_y), 2)
    return blended

def draw_mosaic_bg(screen, tile, time_ms):
    if not tile:
        screen.fill((32, 30, 42))
        return
    tw, th = tile.get_size()
    offset_x = int(math.sin(time_ms * 0.0015) * 6)
    offset_y = int(math.cos(time_ms * 0.002) * 4)
    for x in range(-tw + offset_x, WIDTH + tw, tw):
        for y in range(-th + offset_y, HEIGHT + th, th):
            screen.blit(tile, (x, y))

def draw_pixel_heart(screen, cx, cy, scale=2, color=(255, 92, 142)):
    # pixel heart
    pattern = [
        "01100110",
        "12211221",
        "12222221",
        "12222221",
        "01222210",
        "00122100",
        "00011000",
    ]
    outline = (78, 34, 48)
    w = len(pattern[0]) * scale
    h = len(pattern) * scale
    ox = cx - w // 2
    oy = cy - h // 2
    for r_idx, row in enumerate(pattern):
        for c_idx, ch in enumerate(row):
            if ch == "1":
                pygame.draw.rect(screen, outline, (ox + c_idx * scale, oy + r_idx * scale, scale, scale))
            elif ch == "2":
                pygame.draw.rect(screen, color, (ox + c_idx * scale, oy + r_idx * scale, scale, scale))

def find_nearest_interactable(player_rect, room):
    if not room:
        return None
    interact_box = player_rect.inflate(44, 44)
    candidates = []

    for npc in room.npcs:
        if npc["alive"] and not npc.get("walking_away") and interact_box.colliderect(npc["rect"]):
            dist = math.hypot(player_rect.centerx - npc["rect"].centerx, player_rect.centery - npc["rect"].centery)
            candidates.append((0, dist, npc))

    for prop in room.props:
        if prop.get("kind") in ("decor", "gim_house"):
            continue
        if interact_box.colliderect(prop["rect"]):
            dist = math.hypot(player_rect.centerx - prop["rect"].centerx, player_rect.centery - prop["rect"].centery)
            priority = 1 if prop.get("kind") == "nest" else 2
            candidates.append((priority, dist, prop))

    if not candidates:
        return None
    candidates.sort(key=lambda item: (item[0], item[1]))
    return candidates[0][2]

def spawn_npc_color_props(room, npc):
    if npc.get("bowls_placed") or not npc.get("fish_bowls"):
        return
    npc["bowls_placed"] = True
    cx, cy, cw, ch = CELL_RECT
    mid_x, mid_y = cx + cw // 2, cy + ch // 2

    has_gate = bool(npc.get("unlocks_gate") or npc.get("unlocks_gates"))
    anchor_x = mid_x if has_gate else npc["rect"].centerx
    anchor_y = mid_y if has_gate else npc["rect"].centery

    for bowl in npc["fish_bowls"]:
        ox, oy = bowl["offset"]
        room.props.append({
            "kind": bowl.get("prop_kind", "fish_bowl"),
            "color": bowl["color"],
            "color_rgb": bowl["color_rgb"],
            "rect": pygame.Rect(anchor_x + ox - 27, anchor_y + oy - 27, 54, 54),
            "shake_timer": 0,
        })

def _get_npc_portrait(npc, shared_sprites, gim_anims, anim_idx):
    species = npc.get("species", "mouse")
    mood = npc.get("mood", "neutral")
    if species == "gim":
        return gim_anims["stim"][0]
    if species == "gom":
        seq = shared_sprites.get("gom_stim") or gim_anims["stim"]
        return seq[anim_idx % len(seq)]
    if species == "crow":
        return shared_sprites.get(f"bird_{mood}") or shared_sprites.get("bird_confrontational")
    if species == "roomba":
        return shared_sprites.get(f"roomba_{mood}") or shared_sprites.get("roomba_stern")
    if species == "plush":
        pid = npc.get("plush_id", "interactguy")
        return shared_sprites.get(f"{pid}_{mood}") or shared_sprites.get(f"{pid}_happy") or shared_sprites.get(f"{pid}_neutral")
    return shared_sprites.get(f"mouse_{mood}") or shared_sprites.get("mouse_stern")

def draw_solo_gim_dialogue(screen, speaker_name, dialogue_text, font, gim_portrait):
    dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    dim.fill((0, 0, 0, 128))
    screen.blit(dim, (0, 0))

    if gim_portrait:
        big_gim = pygame.transform.scale(gim_portrait, (260, 260))
        screen.blit(big_gim, (WIDTH // 2 - 130, 210))

    box = pygame.Rect(140, 445, 680, 170)
    draw_rounded_card(screen, box, (255, 246, 228), radius=24)

    name_tag = pygame.Rect(165, 425, 245, 38)
    pygame.draw.rect(screen, (255, 212, 118), name_tag, border_radius=12)
    pygame.draw.rect(screen, (92, 54, 38), name_tag, width=3, border_radius=12)
    screen.blit(font.render(speaker_name, True, (72, 38, 24)), (182, 433))

    words = dialogue_text.split(" ")
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= 630:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    for idx, line in enumerate(lines[:3]):
        screen.blit(font.render(line, True, (65, 40, 22)), (168, 478 + idx * 30))

    screen.blit(font.render("[E / SPACE] Continue", True, (165, 78, 42)), (168, 578))

def draw_four_point_dialogue(
    screen, speaker_name, dialogue_text, font,
    gim_portrait, npc_portrait,
    corner_actions, active_speaker="npc",
    simple_continue=False
):
    dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    dim.fill((0, 0, 0, 120))
    screen.blit(dim, (0, 0))

    npc_card = pygame.Rect(65, 195, 210, 220)
    gim_card = pygame.Rect(WIDTH - 275, 195, 210, 220)

    npc_active = (active_speaker == "npc")
    gim_active = (active_speaker == "gim")

    draw_rounded_card(screen, npc_card, (255, 246, 228) if npc_active else (185, 180, 174), radius=26)
    draw_rounded_card(screen, gim_card, (255, 246, 228) if gim_active else (185, 180, 174), radius=26)

    if npc_portrait:
        p_npc = pygame.transform.scale(npc_portrait, (160, 160))
        if not npc_active:
            p_npc = desaturate_surface(p_npc)
        screen.blit(p_npc, (npc_card.centerx - 80, npc_card.centery - 80))

    if gim_portrait:
        p_gim = pygame.transform.scale(gim_portrait, (160, 160))
        if not gim_active:
            p_gim = desaturate_surface(p_gim)
        screen.blit(p_gim, (gim_card.centerx - 80, gim_card.centery - 80))

    box = pygame.Rect(140, 445, 680, 170)
    draw_rounded_card(screen, box, (255, 246, 228), radius=24)

    name_tag = pygame.Rect(165, 425, 245, 38)
    pygame.draw.rect(screen, (255, 212, 118), name_tag, border_radius=12)
    pygame.draw.rect(screen, (92, 54, 38), name_tag, width=3, border_radius=12)
    screen.blit(font.render(speaker_name, True, (72, 38, 24)), (182, 433))

    words = dialogue_text.split(" ")
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= 630:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    for idx, line in enumerate(lines[:3]):
        screen.blit(font.render(line, True, (65, 40, 22)), (168, 478 + idx * 30))

    if simple_continue:
        screen.blit(font.render("[E / SPACE] Continue", True, (165, 78, 42)), (168, 578))
        return []

    corner_rects = [
        pygame.Rect(42, 44, 290, 52),
        pygame.Rect(WIDTH - 332, 44, 290, 52),
        pygame.Rect(42, HEIGHT - 76, 290, 52),
        pygame.Rect(WIDTH - 332, HEIGHT - 76, 290, 52),
    ]
    corner_cols = [
        (166, 234, 194),
        (176, 222, 255),
        (255, 174, 184),
        (245, 226, 185),
    ]
    mouse_pos = pygame.mouse.get_pos()
    btn_pairs = []
    for i, act in enumerate(corner_actions[:4]):
        r = corner_rects[i]
        lbl = act["display_label"]
        draw_chunky_button(screen, r, lbl, font, hovered=r.collidepoint(mouse_pos), base_col=corner_cols[i], radius=18)
        btn_pairs.append((r, i))
    return btn_pairs

def _step_entity_toward(rect, target_pos, speed=2.6):
    dx = target_pos[0] - rect.x
    dy = target_pos[1] - rect.y
    dist = math.hypot(dx, dy)
    if dist <= speed:
        rect.topleft = (int(target_pos[0]), int(target_pos[1]))
        return True, (dx > 0 if abs(dx) > 0.2 else None)
    rect.x += int(round((dx / dist) * speed))
    rect.y += int(round((dy / dist) * speed))
    facing_right = (dx > 0) if abs(dx) > 0.2 else None
    return False, facing_right

def main():
    pygame.init()
    is_fullscreen = False

    def set_display_mode(fullscreen):
        flags = (pygame.FULLSCREEN | pygame.SCALED) if fullscreen else pygame.SCALED
        return pygame.display.set_mode((WIDTH, HEIGHT), flags)

    screen = set_display_mode(is_fullscreen)
    pygame.display.set_caption("GIM.")
    icon_path = resource_path(os.path.join("assets", "game", "GIMgame.png"))
    if os.path.exists(icon_path):
        pygame.display.set_icon(pygame.image.load(icon_path))

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 19, bold=True)
    small_font = pygame.font.SysFont("arial", 16, bold=True)
    title_font = pygame.font.SysFont("arial", 26, bold=True)
    big_title_font = pygame.font.SysFont("arial", 64, bold=True)

    music_volume = 0.50
    debug_hud = False  # Toggled with F3

    stage_arts = {
        "ocean":  load_ocean_art(),
        "forest": load_forest_art(),
        "space":  load_space_art(),
    }
    locale_art = load_locale_art(stage_arts["space"]["bg"])
    shared_sprites, item_icons = load_shared_sprites_and_icons()
    gim_anims = load_gim_animations()

    main_menu = MainMenu()
    inventory_ui = FolderInventory()
    pause_ui = PauseMenu()

    player = {
        "rect": pygame.Rect(WIDTH // 2 - 24, HEIGHT // 2 - 24, 48, 48),
        "facing_right": False,
        "is_moving": False,
        "anim_timer": 0,
        "anim_idx": 0,
        "color": "default",
        "outfit": "standard",
        "reputation": 0,
        "items": [],
        "active_item": None,
        "color_wipe": None,
        "pounce": None,
    }

    color_rgb = {
        "default": GIM_STANDARD_WHITE,
        "red":     (255, 110, 110),
        "blue":    (110, 175, 255),
        "yellow":  (255, 235, 110),
    }

    npc_survival = {
        "Business Mouse": True,
        "Lobby Bird": True,
        "Station Roomba": True,
    }

    # Standalone Terrarium floating sky-bridge layout
    terrarium_patches = [
        pygame.Rect(120, 275, 195, 165),
        pygame.Rect(295, 245, 205, 175),
        pygame.Rect(480, 295, 205, 175),
        pygame.Rect(665, 255, 195, 185),
    ]
    terrarium_exit_rect = pygame.Rect(775, 310, 68, 76)

    current_stage = "gim_room"
    current_rotation = 0
    current_mirror = False
    art = stage_arts["ocean"]
    rooms, current_room, stage_switches, exit_prop = {}, None, [], None
    bg_tile = pygame.transform.scale(locale_art["gim_bg"], (TILE_SIZE, TILE_SIZE)) if locale_art["gim_bg"] else None

    game_state = "TITLE"  # TITLE, PLAYING, INVENTORY, PAUSED, DIALOGUE, OUTFIT_CAROUSEL, QUESTS, GOM_CUTSCENE, CREDITS_ROLL
    play_music("loading", music_volume)

    active_npc = None
    active_dialogue = ""
    active_speaker = "npc"
    simple_dialogue_mode = False
    ending_data = None
    gom_npc = None
    gom_cutscene = None
    scene_transition = None
    vehicle_launch = None
    pickup_toast = None
    carousel_idx = 0
    level_snapshot = None
    credits_scroll_y = 0.0

    def trigger_toast(item_name):
        nonlocal pickup_toast
        pickup_toast = {"item": item_name, "timer": 150}

    def _active_play_rect():
        return GIM_ROOM_RECT if current_stage == "gim_room" else CELL_RECT

    def snapshot_level():
        return {
            "stage": current_stage,
            "rotation": current_rotation,
            "mirror": current_mirror,
            "player_pos": list(player["rect"].topleft),
            "color": player["color"],
            "outfit": player["outfit"],
            "reputation": 0 if current_stage == "gim_room" else player["reputation"],
            "items": list(player["items"]),
            "active_item": player["active_item"],
            "npc_survival": dict(npc_survival),
        }

    def get_active_quests():
        quests = []
        target_rooms = list(rooms.values()) if rooms else ([current_room] if current_room else [])
        seen = set()
        for r in target_rooms:
            for n in r.npcs:
                if n["name"] in seen:
                    continue
                if n.get("req_item") in (None, "__NONE__", "__DUMMY__") and not n.get("req_items"):
                    continue
                if n.get("state") == "INITIAL":
                    continue
                seen.add(n["name"])
                if n.get("req_items"):
                    req = ", ".join(n["req_items"])
                elif n.get("req_item") == "__CHECK_INVENTORY__":
                    req = "Only Motivation in folder"
                elif n.get("req_item") == "__HATGUY_CHECK__":
                    req = "Talk to Hatguy with Motivation"
                else:
                    req = n["req_item"]
                quests.append({
                    "title": n["name"],
                    "desc": f"Needs: {req}",
                    "done": (n["state"] == "SOLD_OUT" or not n["alive"]),
                })
        return quests

    def get_banner_quest():
        if current_stage == "gim_room" and current_room:
            interact_n = next((n for n in current_room.npcs if n["name"] == "Interact Plush"), None)
            rummage_n = next((n for n in current_room.npcs if n["name"] == "Rummage Plush"), None)
            inv_n = next((n for n in current_room.npcs if n["name"] == "Inventory Plush"), None)
            hat_n = next((n for n in current_room.npcs if n["name"] == "Hatguy"), None)

            if interact_n and interact_n["state"] == "INITIAL":
                return ("Step 1: Interact", "Talk to Interact Plush [E]")
            if rummage_n and rummage_n["state"] == "INITIAL":
                return ("Step 2: Rummage", "Talk to Rummage Plush [E]")
            has_mot = "Motivation" in player["items"]
            has_junk = "Red Netting" in player["items"]
            if not has_mot and ("Paper" not in player["items"] or "Green Crayon" not in player["items"]):
                return ("Step 2: Rummage", "Search clothes pile [E]")
            if not has_mot:
                return ("Step 3: Inventory", "Combine Crayon+Paper [R]")
            if has_junk:
                return ("Step 3: Inventory", "Discard Red Netting [R]")
            if inv_n and inv_n["state"] != "SOLD_OUT":
                return ("Step 3: Inventory", "Show Motivation to Inventory Plush")
            if hat_n and hat_n["state"] != "SOLD_OUT":
                return ("Step 4: Hatguy", "Talk to Hatguy by the closet [E]")
            return ("Bedroom Prep", "Exit north door [E] or walk out!")

        if current_stage == "terrarium":
            return ("The Terrarium", "Cross the floating bridge to Gom!")

        discovered = get_active_quests()
        for q in discovered:
            if not q["done"]:
                return (q["title"], q["desc"])
        if current_stage in ("ocean", "forest", "space"):
            if not discovered:
                return ("Explore", "Find the local critter!")
            return ("Stage Goal", "Prime switches & exit!")
        return ("Visit Gom", "Talk to Gom [E]")

    def get_npc_line(npc, state_key):
        class_map = npc.get("class_dialogue", {})
        outfit_lines = class_map.get(player["outfit"], class_map.get("standard", {}))
        if state_key in outfit_lines:
            return outfit_lines[state_key]
        return npc.get("dialogue", {}).get(state_key, "")

    def load_stage(stage_name, show_intro=False, forced_rotation=None, forced_mirror=None):
        nonlocal current_stage, current_rotation, current_mirror, art, rooms, current_room
        nonlocal stage_switches, exit_prop, bg_tile
        nonlocal game_state, active_npc, active_dialogue, active_speaker, simple_dialogue_mode
        nonlocal ending_data, gom_npc, gom_cutscene, level_snapshot, vehicle_launch

        current_stage = stage_name
        player["color"] = "default"
        player["color_wipe"] = None
        player["active_item"] = None
        player["pounce"] = None
        vehicle_launch = None
        ending_data = None
        gom_npc = None
        gom_cutscene = None

        if stage_name == "gim_room":
            current_rotation = 0
            current_mirror = False
            rooms, current_room, stage_switches, exit_prop = build_gim_stage(GIM_ROOM_RECT)
            bg_tile = pygame.transform.scale(locale_art["gim_bg"], (TILE_SIZE, TILE_SIZE)) if locale_art["gim_bg"] else None
            player["rect"].topleft = (GIM_ROOM_RECT[0] + 115, GIM_ROOM_RECT[1] + GIM_ROOM_RECT[3] - 135)
            player["reputation"] = 0
            play_music("gimRoom", music_volume)
            if show_intro:
                active_npc = {"name": "Gim", "species": "gim", "state": "SOLD_OUT"}
                active_dialogue = "gim is lonely."
                active_speaker = "gim"
                simple_dialogue_mode = True
                game_state = "DIALOGUE"
            else:
                game_state = "PLAYING"

        elif stage_name == "ocean":
            current_rotation = 0
            current_mirror = random.choice([True, False]) if forced_mirror is None else forced_mirror
            art = stage_arts["ocean"]
            bg_tile = pygame.transform.scale(art["bg"], (TILE_SIZE, TILE_SIZE)) if art["bg"] else None
            rooms, current_room, stage_switches, exit_prop = build_ocean_stage(CELL_RECT, mirror=current_mirror)
            cx, cy, cw, ch = CELL_RECT
            player["rect"].topleft = (cx + cw // 2 - 24, cy + ch // 2 + 68)
            play_music("ocean", music_volume)
            game_state = "PLAYING"

        elif stage_name == "forest":
            current_rotation = random.choice([0, 90, 180, 270]) if forced_rotation is None else forced_rotation
            current_mirror = False
            art = stage_arts["forest"]
            bg_tile = pygame.transform.scale(art["bg"], (TILE_SIZE, TILE_SIZE)) if art["bg"] else None
            player["rect"].topleft = (WIDTH // 2 - 24, HEIGHT // 2 - 24)
            rooms, current_room, stage_switches, exit_prop = build_forest_stage(CELL_RECT, rotation=current_rotation)
            play_music("forest", music_volume)
            game_state = "PLAYING"

        elif stage_name == "space":
            current_rotation = random.choice([0, 90, 180, 270]) if forced_rotation is None else forced_rotation
            current_mirror = False
            art = stage_arts["space"]
            bg_tile = pygame.transform.scale(art["bg"], (TILE_SIZE, TILE_SIZE)) if art["bg"] else None
            player["rect"].topleft = (WIDTH // 2 - 24, HEIGHT // 2 - 24)
            rooms, current_room, stage_switches, exit_prop = build_space_stage(CELL_RECT, rotation=current_rotation)
            play_music("space", music_volume)
            game_state = "PLAYING"

        elif stage_name == "terrarium":
            current_rotation = 0
            current_mirror = False
            rooms, current_room, stage_switches, exit_prop = {}, None, [], None
            bg_tile = pygame.transform.scale(locale_art["terrarium_bg"], (TILE_SIZE, TILE_SIZE)) if locale_art["terrarium_bg"] else None
            player["rect"].topleft = (175, 336)
            player["facing_right"] = True
            play_music("inTheSky", music_volume)
            game_state = "PLAYING"

        elif stage_name == "gom_room":
            current_rotation = 0
            current_mirror = False
            has_gift = ("Gom's Gift" in player["items"])
            rooms, current_room, gom_npc, ending_data = build_gom_stage(
                CELL_RECT, player["reputation"], has_gift, npc_survival
            )
            stage_switches, exit_prop = [], None
            bg_tile = pygame.transform.scale(locale_art["gom_bg"], (TILE_SIZE, TILE_SIZE)) if locale_art["gom_bg"] else None
            cx, cy, cw, ch = CELL_RECT
            mid_x, mid_y = cx + cw // 2, cy + ch // 2
            player["rect"].topleft = (mid_x - 135, mid_y - 24)
            player["facing_right"] = True
            player["is_moving"] = False
            gom_npc["rect"].topleft = (mid_x + 150, mid_y - 32)
            gom_npc["facing_right"] = False
            gom_npc["is_walking"] = True
            play_music(ending_data["track"], music_volume)

            gom_cutscene = {
                "phase": "APPROACH",
                "line_idx": 0,
                "gift_dropped": False,
                "kiss_timer": 0,
            }
            game_state = "GOM_CUTSCENE"

        level_snapshot = snapshot_level()

    def begin_scene_transfer(target_stage, travel_caption, arrival_status):
        nonlocal scene_transition
        scene_transition = {
            "target_stage": target_stage,
            "caption": travel_caption,
            "arrival_status": arrival_status,
            "phase": "OUT",
            "alpha": 0,
            "hold_timer": 0,
        }

    def serialize_rooms():
        if not rooms:
            return None
        out = {}
        for rid, r in rooms.items():
            out[str(rid)] = {
                "gates": {d: {"open": g["open"]} for d, g in r.gates.items()},
                "props": [
                    {
                        "kind": p["kind"],
                        "on": p.get("on", False),
                        "locked": p.get("locked", False),
                        "has_key": p.get("has_key", False),
                        "primed": p.get("primed", False),
                        "occupied": p.get("occupied", False),
                        "loot_queue": list(p.get("loot_queue", [])),
                        "name": p.get("name"),
                    }
                    for p in r.props
                ],
                "npcs": [
                    {
                        "name": n["name"],
                        "alive": n["alive"],
                        "state": n["state"],
                        "mood": n.get("mood", "neutral"),
                        "bowls_placed": n.get("bowls_placed", False),
                        "sheriff_bypassed": n.get("sheriff_bypassed", False),
                        "req_item": n.get("req_item"),
                        "req_items": list(n["req_items"]) if n.get("req_items") else None,
                        "unlocks_gate": n.get("unlocks_gate"),
                        "move_to_room": n["move_to_room"].slot_id if n.get("move_to_room") else None,
                        "pos": list(n["rect"].topleft),
                    }
                    for n in r.npcs
                ],
            }
        return out

    def save_to_slot(slot_num):
        room_title = current_room.name if current_room else current_stage.replace("_", " ").title()
        payload = {
            "stage": current_stage,
            "rotation": current_rotation,
            "mirror": current_mirror,
            "room_id": current_room.slot_id if current_room else 1,
            "room_name": room_title,
            "player_pos": list(player["rect"].topleft),
            "color": player["color"],
            "outfit": player["outfit"],
            "reputation": 0 if current_stage == "gim_room" else player["reputation"],
            "items": list(player["items"]),
            "active_item": player["active_item"],
            "npc_survival": dict(npc_survival),
            "rooms_state": serialize_rooms(),
        }
        with open(f"save_slot_{slot_num}.json", "w") as f:
            json.dump(payload, f, indent=2)

    def load_from_slot(slot_num):
        nonlocal current_room
        path = f"save_slot_{slot_num}.json"
        if not os.path.exists(path):
            return False
        try:
            with open(path, "r") as f:
                data = json.load(f)
        except Exception:
            return False

        saved_stage = data.get("stage", "ocean")
        load_stage(
            saved_stage,
            show_intro=False,
            forced_rotation=data.get("rotation", 0),
            forced_mirror=data.get("mirror", False),
        )
        player["reputation"] = 0 if saved_stage == "gim_room" else max(-4, min(4, data.get("reputation", 0)))
        player["items"] = list(data.get("items", []))[:MAX_INVENTORY_ITEMS]
        player["active_item"] = data.get("active_item")
        player["color"] = data.get("color", "default")
        player["outfit"] = data.get("outfit", "standard")
        player["rect"].topleft = tuple(data.get("player_pos", (WIDTH // 2 - 24, HEIGHT // 2 - 24)))
        if "npc_survival" in data:
            npc_survival.update(data["npc_survival"])

        rooms_state = data.get("rooms_state")
        if rooms and rooms_state:
            rid = data.get("room_id", 1)
            if rid in rooms:
                current_room = rooms[rid]

            npc_templates = {}
            for r_obj in rooms.values():
                for n_obj in r_obj.npcs:
                    npc_templates[n_obj["name"]] = n_obj

            for rid_str, r_data in rooms_state.items():
                r_obj = rooms.get(int(rid_str))
                if not r_obj:
                    continue
                for d, g_info in r_data.get("gates", {}).items():
                    if d in r_obj.gates:
                        r_obj.gates[d]["open"] = g_info.get("open", False)
                saved_props = r_data.get("props", [])
                for idx, p_info in enumerate(saved_props):
                    if idx < len(r_obj.props):
                        r_obj.props[idx]["on"] = p_info.get("on", False)
                        if "locked" in p_info:
                            r_obj.props[idx]["locked"] = p_info["locked"]
                        if "has_key" in p_info:
                            r_obj.props[idx]["has_key"] = p_info["has_key"]
                        r_obj.props[idx]["primed"] = p_info.get("primed", False)
                        r_obj.props[idx]["occupied"] = p_info.get("occupied", False)
                        if "loot_queue" in p_info:
                            r_obj.props[idx]["loot_queue"] = list(p_info["loot_queue"])

                if "npcs" in r_data:
                    restored_npcs = []
                    for n_info in r_data["npcs"]:
                        template = npc_templates.get(n_info.get("name"))
                        if not template:
                            continue
                        n_copy = copy.copy(template)
                        n_copy["rect"] = template["rect"].copy()
                        n_copy["alive"] = n_info.get("alive", True)
                        n_copy["state"] = n_info.get("state", "INITIAL")
                        n_copy["mood"] = n_info.get("mood", "neutral")
                        n_copy["sheriff_bypassed"] = n_info.get("sheriff_bypassed", False)
                        if "req_item" in n_info and n_info["req_item"] is not None:
                            n_copy["req_item"] = n_info["req_item"]
                        if "req_items" in n_info and n_info["req_items"] is not None:
                            n_copy["req_items"] = list(n_info["req_items"])
                        if "unlocks_gate" in n_info and n_info["unlocks_gate"] is not None:
                            n_copy["unlocks_gate"] = n_info["unlocks_gate"]
                        if n_info.get("move_to_room") is None:
                            n_copy.pop("move_to_room", None)
                            if "next_dialogue" in template and n_copy.get("req_item") == template.get("next_req_item"):
                                n_copy["dialogue"] = template["next_dialogue"]
                                if "next_class_dialogue" in template:
                                    n_copy["class_dialogue"] = template["next_class_dialogue"]
                        if "pos" in n_info:
                            n_copy["rect"].topleft = tuple(n_info["pos"])
                        restored_npcs.append(n_copy)
                        if n_info.get("bowls_placed"):
                            spawn_npc_color_props(r_obj, n_copy)
                    r_obj.npcs = restored_npcs
        return True

    def restart_current_level():
        if not level_snapshot:
            load_stage(current_stage, show_intro=False)
            return
        npc_survival.clear()
        npc_survival.update(level_snapshot["npc_survival"])
        load_stage(
            level_snapshot["stage"],
            show_intro=False,
            forced_rotation=level_snapshot.get("rotation", 0),
            forced_mirror=level_snapshot.get("mirror", False),
        )
        player["rect"].topleft = tuple(level_snapshot["player_pos"])
        player["color"] = level_snapshot["color"]
        player["outfit"] = level_snapshot["outfit"]
        player["reputation"] = 0 if current_stage == "gim_room" else level_snapshot["reputation"]
        player["items"] = list(level_snapshot["items"])
        player["active_item"] = level_snapshot["active_item"]

    def _gim_room_step_ready(npc):
        if current_stage != "gim_room" or not current_room:
            return True, None
        step = npc.get("step_order", 1)
        by_step = {n.get("step_order"): n for n in current_room.npcs}

        if step == 2:
            prev = by_step.get(1)
            if prev and prev["state"] == "INITIAL":
                return False, "Say hi to Interact Plush down by the bed first!"
        elif step == 3:
            prev = by_step.get(2)
            if prev and prev["state"] == "INITIAL":
                return False, "Talk to Rummage Plush up by the clothes pile first!"
        elif step == 4:
            prev = by_step.get(3)
            if not prev or prev["state"] != "SOLD_OUT":
                return False, "Talk to Inventory Plush (and prepare your Motivation) first!"
        return True, None

    def _unlock_gim_front_door():
        if current_stage != "gim_room" or not current_room:
            return
        current_room.gates["north"]["open"] = True
        for p in current_room.props:
            if p.get("kind") == "gim_front_door":
                p["locked"] = False

    def _open_npc_gates(npc_obj):
        gate_dir = npc_obj.get("unlocks_gate")
        if gate_dir and gate_dir in current_room.gates:
            current_room.gates[gate_dir]["open"] = True
        for rid, g_dir in npc_obj.get("unlocks_gates", []):
            target_r = rooms.get(rid)
            if target_r and g_dir in target_r.gates:
                target_r.gates[g_dir]["open"] = True

    def _npc_has_required_items(npc):
        req_list = npc.get("req_items")
        if req_list:
            return all(item in player["items"] for item in req_list)
        req = npc.get("req_item")
        if req == "__CHECK_INVENTORY__":
            return (player["items"] == ["Motivation"])
        if req == "__HATGUY_CHECK__":
            ready, _ = _gim_room_step_ready(npc)
            return ready and (player["items"] == ["Motivation"])
        if req and req not in ("__NONE__", "__DUMMY__"):
            return (player["active_item"] == req or req in player["items"])
        return False

    def get_dialogue_actions(npc):
        outfit_info = OUTFIT_DATA.get(player["outfit"], OUTFIT_DATA["standard"])
        base_actions = outfit_info["actions"]
        has_req = _npc_has_required_items(npc)

        built = []
        for idx, act in enumerate(base_actions):
            item = dict(act)
            if idx == 0 and has_req and npc["state"] == "PENDING":
                if npc.get("req_items"):
                    give_lbl = "Give Charcuterie"
                elif npc.get("req_item") == "__CHECK_INVENTORY__":
                    give_lbl = "Show Motivation"
                elif npc.get("req_item") == "__HATGUY_CHECK__":
                    give_lbl = "Ready to Leave!"
                else:
                    give_lbl = f"Give {npc.get('req_item')}"
                item["display_label"] = give_lbl
                item["is_give"] = True
            else:
                item["display_label"] = act["label"]
                item["is_give"] = False
            built.append(item)
        return built

    def execute_dialogue_action(action_idx):
        nonlocal game_state, active_npc, active_dialogue, active_speaker
        if not active_npc:
            return
        actions = get_dialogue_actions(active_npc)
        if action_idx < 0 or action_idx >= len(actions):
            return
        act = actions[action_idx]
        npc = active_npc
        kind = act["kind"]
        in_gim_room = (current_stage == "gim_room")

        def _apply_rep(delta):
            if in_gim_room:
                player["reputation"] = 0
                return
            player["reputation"] = max(-4, min(4, player["reputation"] + delta))

        def _start_walk_through_door(npc_obj, dest_room, dest_pos, gate_dir):
            cx, cy, cw, ch = CELL_RECT
            mid_x, mid_y = cx + cw // 2, cy + ch // 2
            door_exit_targets = {
                "east":  (cx + cw + 16, mid_y - npc_obj["rect"].height // 2),
                "west":  (cx - npc_obj["rect"].width - 16, mid_y - npc_obj["rect"].height // 2),
                "north": (mid_x - npc_obj["rect"].width // 2, cy - npc_obj["rect"].height - 16),
                "south": (mid_x - npc_obj["rect"].width // 2, cy + ch + 16),
            }
            npc_obj["walking_away"] = {
                "door_target": door_exit_targets.get(gate_dir, (cx + cw + 16, mid_y - 42)),
                "dest_room": dest_room,
                "dest_pos": dest_pos,
            }

        def _unlock_and_advance(npc_obj, speaker_line, is_pounce=False):
            nonlocal active_dialogue, active_speaker
            _open_npc_gates(npc_obj)
            spawn_npc_color_props(current_room, npc_obj)
            if in_gim_room and npc_obj.get("step_order") == 4:
                _unlock_gim_front_door()

            # Multi-checkpoint NPC (Station Roomba checkpoint 1 -> checkpoint 2)
            if npc_obj.get("move_to_room") and npc_obj.get("next_req_item"):
                dest_room = npc_obj.pop("move_to_room")
                dest_pos = npc_obj.pop("move_to_pos")
                gate_dir = npc_obj.get("unlocks_gate", "west")
                _start_walk_through_door(npc_obj, dest_room, dest_pos, gate_dir)
                npc_obj["req_item"] = npc_obj.pop("next_req_item")
                npc_obj["unlocks_gate"] = npc_obj.pop("next_unlocks_gate")
                npc_obj["dialogue"] = npc_obj.pop("next_dialogue")
                if "next_class_dialogue" in npc_obj:
                    npc_obj["class_dialogue"] = npc_obj.pop("next_class_dialogue")
                npc_obj["state"] = "INITIAL"
                active_dialogue = speaker_line
                active_speaker = "gim" if is_pounce else "npc"
                return

            # Final Roomba checkpoint moving aside into Space 1 (Airlock room)
            if npc_obj.get("final_move_to_room"):
                dest_room = npc_obj.pop("final_move_to_room")
                dest_pos = npc_obj.pop("final_move_to_pos", npc_obj["rect"].topleft)
                gate_dir = npc_obj.get("unlocks_gate", "west")
                _start_walk_through_door(npc_obj, dest_room, dest_pos, gate_dir)

            # Single-quest NPC walking through open doorway into resting room (Lobby Bird -> Nest)
            elif npc_obj.get("move_to_room"):
                dest_room = npc_obj.pop("move_to_room")
                dest_pos = npc_obj.pop("move_to_pos", npc_obj["rect"].topleft)
                gate_dir = npc_obj.get("unlocks_gate", "east")
                _start_walk_through_door(npc_obj, dest_room, dest_pos, gate_dir)

            npc_obj["state"] = "SOLD_OUT"
            npc_obj["mood"] = "content" if npc_obj.get("species") != "plush" else "happy"
            reward = npc_obj.get("reward_item")
            if reward and len(player["items"]) < MAX_INVENTORY_ITEMS and reward not in player["items"]:
                player["items"].append(reward)
                trigger_toast(reward)
            active_dialogue = speaker_line
            active_speaker = "gim" if is_pounce else "npc"

        if kind == "exit":
            game_state = "PLAYING"
            active_npc = None
            return

        if kind == "pounce":
            player["pounce"] = {
                "start": player["rect"].topleft,
                "target": npc["rect"].topleft,
                "timer": 0,
                "duration": 22,
            }
            npc["shake_timer"] = 24
            pounce_line = get_npc_line(npc, "POUNCE")

            if in_gim_room:
                player["reputation"] = 0
                if npc.get("plush_id") == "interactguy":
                    npc["mood"] = "happy"
                    if npc["state"] == "INITIAL":
                        npc["state"] = "PENDING"
                else:
                    npc["mood"] = "disappointed"
                active_dialogue = pounce_line or f"{npc['name']} looks disappointed!"
                active_speaker = "npc" if pounce_line else "gim"
                return

            _apply_rep(-1)
            npc["alive"] = False
            if npc["name"] in npc_survival:
                npc_survival[npc["name"]] = False
            _open_npc_gates(npc)
            spawn_npc_color_props(current_room, npc)
            active_dialogue = pounce_line or f"{npc['name']} fled! (-1 Star)"
            active_speaker = "npc" if pounce_line else "gim"
            return

        if act.get("is_give"):
            req_list = npc.get("req_items")
            if req_list:
                for item_r in req_list:
                    if item_r in player["items"]:
                        player["items"].remove(item_r)
                    if player["active_item"] == item_r:
                        player["active_item"] = None
                _apply_rep(1)
                _unlock_and_advance(npc, get_npc_line(npc, "TRADE"))
                return

            req = npc.get("req_item")
            if req in ("__CHECK_INVENTORY__", "__HATGUY_CHECK__"):
                npc["state"] = "SOLD_OUT"
                npc["mood"] = "happy"
                _open_npc_gates(npc)
                if in_gim_room and npc.get("step_order") == 4:
                    _unlock_gim_front_door()
                active_dialogue = get_npc_line(npc, "TRADE")
                active_speaker = "npc"
                return

            if req in player["items"]:
                player["items"].remove(req)
                if player["active_item"] == req:
                    player["active_item"] = None
            _apply_rep(1)
            _unlock_and_advance(npc, get_npc_line(npc, "TRADE"))
            return

        if kind == "talk":
            ready, block_msg = _gim_room_step_ready(npc)
            if not ready:
                active_dialogue = block_msg
                active_speaker = "npc"
                return

            if in_gim_room and npc.get("step_order") == 4:
                player["reputation"] = 0
                npc["mood"] = "happy"
                if player["items"] == ["Motivation"]:
                    npc["state"] = "SOLD_OUT"
                    _unlock_gim_front_door()
                    active_dialogue = get_npc_line(npc, "INITIAL")
                else:
                    npc["state"] = "PENDING"
                    active_dialogue = get_npc_line(npc, "PENDING")
                active_speaker = "npc"
                return

            if npc["state"] == "INITIAL":
                npc["state"] = "PENDING"
                if npc.get("species") == "plush":
                    npc["mood"] = "happy"
                active_dialogue = get_npc_line(npc, "INITIAL")
            elif npc["state"] == "PENDING":
                if npc.get("species") == "plush":
                    npc["mood"] = "happy"
                if _npc_has_required_items(npc) and get_npc_line(npc, "READY_TO_GIVE"):
                    active_dialogue = get_npc_line(npc, "READY_TO_GIVE")
                else:
                    active_dialogue = get_npc_line(npc, "PENDING")
            else:
                active_dialogue = get_npc_line(npc, "SOLD_OUT")
            active_speaker = "npc"
            return

        if kind in ("convince", "authority"):
            ready, block_msg = _gim_room_step_ready(npc)
            if not ready:
                active_dialogue = block_msg
                active_speaker = "npc"
                return

            used_booster = False
            if "Charisma Booster" in player["items"] or player["active_item"] == "Charisma Booster":
                used_booster = True
                if "Charisma Booster" in player["items"]:
                    player["items"].remove("Charisma Booster")
                if player["active_item"] == "Charisma Booster":
                    player["active_item"] = None

            if kind == "authority":
                species = npc.get("species", "")
                if used_booster:
                    success = True
                    rep_delta = 1
                elif species == "mouse":
                    success = True
                    rep_delta = 1
                elif species == "crow":
                    success = False
                    rep_delta = -1
                elif species == "roomba" and player["outfit"] == "sheriff":
                    success = True
                    rep_delta = 1
                else:
                    success = (random.random() < 0.50)
                    rep_delta = 1 if success else -1
            else:
                eff_rate = 1.0 if used_booster else act["rate"]
                success = (random.random() < eff_rate)
                rep_delta = act["rep"]

            if success:
                _apply_rep(rep_delta)
                if player["outfit"] == "sheriff":
                    npc["sheriff_bypassed"] = True
                win_line = get_npc_line(npc, "CONVINCE_SUCCESS")
                if used_booster:
                    win_line = f"(Used Charisma Booster!) {win_line}" if win_line else f"(Used Charisma Booster!) {npc['name']} agrees!"
                _unlock_and_advance(
                    npc,
                    win_line or f"It worked! {npc['name']} agrees! ({rep_delta:+d} Star)",
                    is_pounce=not bool(win_line),
                )
            else:
                if kind == "authority":
                    _apply_rep(rep_delta)
                fail_line = get_npc_line(npc, "CONVINCE_FAIL")
                active_dialogue = fail_line or f"{npc['name']} wasn't swayed! Try bringing what they asked for."
                active_speaker = "npc" if fail_line else "gim"

    def interact_with_prop(prop):
        nonlocal game_state, active_npc, active_dialogue, active_speaker, simple_dialogue_mode, carousel_idx
        nonlocal vehicle_launch
        kind = prop["kind"]

        if kind == "gom_ending_review" or (current_stage == "gom_room" and kind in ("gom_table", "gom_tv", "gom_bed")):
            if gom_npc and ending_data:
                gom_cutscene["phase"] = "TALK"
                gom_cutscene["line_idx"] = 0
                game_state = "GOM_CUTSCENE"
            return

        if kind == "outfit_closet":
            carousel_idx = OUTFIT_ORDER.index(player["outfit"]) if player["outfit"] in OUTFIT_ORDER else 0
            game_state = "OUTFIT_CAROUSEL"
            return

        if kind == "sleep_bed":
            if current_stage == "gim_room":
                if "Motivation" in player["items"]:
                    active_npc = {"name": "Gim", "species": "gim", "state": "SOLD_OUT"}
                    active_dialogue = "No time for naps! Gom is waiting—head out the front door!"
                    active_speaker = "gim"
                    simple_dialogue_mode = True
                    game_state = "DIALOGUE"
                else:
                    active_npc = {"name": "Gim", "species": "gim", "state": "SOLD_OUT"}
                    active_dialogue = "Gim curls up in bed... Zzz... (Talk to the guides to prep first!)"
                    active_speaker = "gim"
                    simple_dialogue_mode = True
                    game_state = "DIALOGUE"
            return

        if kind == "gim_front_door":
            north_gate = current_room.gates.get("north")
            hat_npc = next((n for n in current_room.npcs if n["name"] == "Hatguy"), None)
            if (north_gate and north_gate["open"]) or not prop.get("locked", True):
                begin_scene_transfer(
                    "ocean",
                    "Gim steps outside and dives into the Ocean...",
                    "Stage 1: The Ocean! Explore the reef and find the local critters."
                )
            elif hat_npc and hat_npc["state"] == "SOLD_OUT" and player["items"] == ["Motivation"]:
                _unlock_gim_front_door()
                begin_scene_transfer(
                    "ocean",
                    "Gim steps outside and dives into the Ocean...",
                    "Stage 1: The Ocean! Explore the reef and find the local critters."
                )
            else:
                active_npc = {"name": "Gim", "species": "gim", "state": "SOLD_OUT"}
                active_dialogue = "Locked! Follow the guides first: Interact -> Rummage -> Inventory -> Hatguy!"
                active_speaker = "gim"
                simple_dialogue_mode = True
                game_state = "DIALOGUE"
            return

        if kind in ("fish_bowl", "berry_bush", "puddle"):
            target_color = prop["color"]
            if player["color"] != target_color:
                player["color_wipe"] = {
                    "from_color": player["color"],
                    "timer": 0,
                    "duration": 28,
                }
                player["color"] = target_color
            return

        if kind == "switch":
            prop["on"] = not prop["on"]
            prop["shake_timer"] = 12
            if all(sw["on"] for sw in stage_switches):
                if exit_prop:
                    exit_prop["primed"] = True
            else:
                if exit_prop:
                    exit_prop["primed"] = False
            return

        if kind in ("trash_can", "leaf_pile", "desk_search", "lost_and_found", "clothes_pile", "special_grass"):
            if kind == "clothes_pile" and current_stage == "gim_room":
                rummage_n = next((n for n in current_room.npcs if n["name"] == "Rummage Plush"), None)
                if rummage_n and rummage_n["state"] == "INITIAL":
                    active_npc = {"name": "Gim", "species": "gim", "state": "SOLD_OUT"}
                    active_dialogue = "Talk to Rummage Plush right next to the pile first!"
                    active_speaker = "gim"
                    simple_dialogue_mode = True
                    game_state = "DIALOGUE"
                    return

            loot_q = prop.get("loot_queue", [])
            if loot_q:
                if len(player["items"]) >= MAX_INVENTORY_ITEMS:
                    active_npc = {"name": "Gim", "species": "gim", "state": "SOLD_OUT"}
                    active_dialogue = "Folder is full (8/8)! Press [R] and discard junk first."
                    active_speaker = "gim"
                    simple_dialogue_mode = True
                    game_state = "DIALOGUE"
                    return
                item = loot_q.pop(0)
                player["items"].append(item)
                trigger_toast(item)
                if kind == "trash_can" and not loot_q:
                    prop["emptied"] = True
            return

        if kind in ("stick_pickup", "floor_pickup"):
            if len(player["items"]) >= MAX_INVENTORY_ITEMS:
                active_npc = {"name": "Gim", "species": "gim", "state": "SOLD_OUT"}
                active_dialogue = "Folder is full (8/8)! Press [R] and discard junk first."
                active_speaker = "gim"
                simple_dialogue_mode = True
                game_state = "DIALOGUE"
                return
            item = prop.get("item_name", "Big Stick")
            player["items"].append(item)
            trigger_toast(item)
            current_room.props.remove(prop)
            return

        if kind == "nest":
            if prop.get("has_key"):
                if "Stick Bundle" in player["items"] or player["active_item"] == "Stick Bundle":
                    if "Stick Bundle" in player["items"]:
                        player["items"].remove("Stick Bundle")
                    if player["active_item"] == "Stick Bundle":
                        player["active_item"] = None
                    prop["has_key"] = False
                    player["items"].append("Forest Key")
                    trigger_toast("Forest Key")
            return

        if kind == "ocean_door":
            if prop["locked"] and ("Ocean Key" in player["items"] or player["active_item"] == "Ocean Key"):
                prop["locked"] = False
                if prop.get("gate_ref"):
                    prop["gate_ref"]["open"] = True
                if "Ocean Key" in player["items"]:
                    player["items"].remove("Ocean Key")
                if player["active_item"] == "Ocean Key":
                    player["active_item"] = None
                for d, g_info in current_room.gates.items():
                    if g_info.get("type") == "key" or g_info.get("req") == "Ocean Key" or d == prop.get("unlocks_dir"):
                        g_info["open"] = True
                for r_obj in rooms.values():
                    for other_p in r_obj.props:
                        if other_p.get("kind") == "ocean_door":
                            other_p["locked"] = False
            return

        if kind == "forest_door":
            if prop["locked"] and ("Forest Key" in player["items"] or player["active_item"] == "Forest Key"):
                prop["locked"] = False
                if prop.get("gate_ref"):
                    prop["gate_ref"]["open"] = True
                if "Forest Key" in player["items"]:
                    player["items"].remove("Forest Key")
                if player["active_item"] == "Forest Key":
                    player["active_item"] = None
                for d, g_info in current_room.gates.items():
                    if g_info.get("type") == "key" or g_info.get("req") == "Forest Key" or d == prop.get("unlocks_dir"):
                        g_info["open"] = True
                for r_obj in rooms.values():
                    for other_p in r_obj.props:
                        if other_p.get("kind") == "forest_door":
                            other_p["locked"] = False
            return

        if kind == "space_door":
            door_type = prop.get("door_type", "maintenance")
            key_by_type = {
                "maintenance": "Maintenance Key",
                "utility": "Utility Key",
                "access": "Access Key",
            }
            needed_key = key_by_type.get(door_type, "Access Key")
            if prop["locked"] and (needed_key in player["items"] or player["active_item"] == needed_key):
                prop["locked"] = False
                if prop.get("gate_ref"):
                    prop["gate_ref"]["open"] = True
                if needed_key in player["items"]:
                    player["items"].remove(needed_key)
                if player["active_item"] == needed_key:
                    player["active_item"] = None
                unlock_dir = prop.get("unlocks_dir", "north")
                if unlock_dir in current_room.gates:
                    current_room.gates[unlock_dir]["open"] = True
                for r_obj in rooms.values():
                    for other_p in r_obj.props:
                        if other_p.get("kind") == "space_door" and other_p.get("door_type") == door_type:
                            other_p["locked"] = False
            return

        if kind == "submarine":
            if prop.get("primed"):
                prop["occupied"] = True
                vehicle_launch = {
                    "kind": "submarine",
                    "rect": prop["rect"].copy(),
                    "timer": 0,
                    "target_stage": "forest",
                    "caption": "Boarding the Submarine... Rising toward the Forest!",
                    "arrival": "Stage 2: The Forest! Find the local critters and collect berries.",
                }
            return

        if kind == "rocket":
            if prop.get("primed"):
                prop["occupied"] = True
                vehicle_launch = {
                    "kind": "rocket",
                    "rect": prop["rect"].copy(),
                    "timer": 0,
                    "target_stage": "space",
                    "caption": "3... 2... 1... Blasting off to the Space Station!",
                    "arrival": "Stage 3: Space Station! Complete your ID and explore the decks.",
                }
            return

        if kind == "airlock":
            if prop.get("primed"):
                prop["occupied"] = True
                begin_scene_transfer(
                    "terrarium",
                    "Cycling the Airlock into the Terrarium...",
                    "Cross the floating Terrarium bridge to reach Gom's House!"
                )
            return

    running = True
    while running:
        time_ms = pygame.time.get_ticks()

        if pickup_toast:
            pickup_toast["timer"] -= 1
            if pickup_toast["timer"] <= 0:
                pickup_toast = None

        if scene_transition:
            if scene_transition["phase"] == "OUT":
                scene_transition["alpha"] = min(255, scene_transition["alpha"] + 12)
                if scene_transition["alpha"] >= 255:
                    load_stage(scene_transition["target_stage"], show_intro=False)
                    scene_transition["phase"] = "HOLD"
                    scene_transition["hold_timer"] = 45
            elif scene_transition["phase"] == "HOLD":
                scene_transition["hold_timer"] -= 1
                if scene_transition["hold_timer"] <= 0:
                    scene_transition["phase"] = "IN"
            elif scene_transition["phase"] == "IN":
                scene_transition["alpha"] = max(0, scene_transition["alpha"] - 12)
                if scene_transition["alpha"] <= 0:
                    scene_transition = None

        if vehicle_launch:
            vehicle_launch["timer"] += 1
            if vehicle_launch["kind"] == "submarine":
                vehicle_launch["rect"].x += 4
                vehicle_launch["rect"].y -= 2
            else:
                vehicle_launch["rect"].y -= 7
            if vehicle_launch["timer"] >= 50:
                vl = vehicle_launch
                vehicle_launch = None
                begin_scene_transfer(vl["target_stage"], vl["caption"], vl["arrival"])

        if game_state == "GOM_CUTSCENE" and gom_cutscene and gom_npc and ending_data and not scene_transition:
            cx, cy, cw, ch = CELL_RECT
            mid_x, mid_y = cx + cw // 2, cy + ch // 2

            if gom_cutscene["phase"] == "APPROACH":
                target_pt = (player["rect"].right + 14, player["rect"].y - 4)
                arrived, f_right = _step_entity_toward(gom_npc["rect"], target_pt, speed=2.6)
                gom_npc["is_walking"] = not arrived
                if f_right is not None:
                    gom_npc["facing_right"] = f_right
                if arrived:
                    gom_npc["is_walking"] = False
                    gom_npc["facing_right"] = (player["rect"].centerx > gom_npc["rect"].centerx)
                    gom_cutscene["phase"] = "TALK"
                    gom_cutscene["line_idx"] = 0

            elif gom_cutscene["phase"] == "MOVE_TO_SPOT":
                scene = ending_data["scene"]
                if scene == "door_kickout":
                    gim_goal = (mid_x - 24, cy + ch - 84)
                    gom_goal = (mid_x + 36, cy + ch - 110)
                elif scene in ("dinner", "dinner_party", "sleepover"):
                    gim_goal = (mid_x - 62, mid_y + 2)
                    gom_goal = (mid_x + 12, mid_y + 2)
                elif scene in ("talk", "comfort_talk"):
                    gim_goal = (mid_x - 54, mid_y - 24)
                    gom_goal = (mid_x + 18, mid_y - 24)
                elif scene in ("movie", "happy_movie"):
                    gim_goal = (mid_x - 148, mid_y - 34)
                    gom_goal = (mid_x - 86, mid_y - 34)
                elif scene == "kiss":
                    gim_goal = (mid_x - 32, mid_y - 22)
                    gom_goal = (mid_x + 12, mid_y - 30)
                else:
                    gim_goal = (mid_x - 36, mid_y - 24)
                    gom_goal = (mid_x + 18, mid_y - 24)

                g_done, g_fr = _step_entity_toward(player["rect"], gim_goal, speed=2.4)
                m_done, m_fr = _step_entity_toward(gom_npc["rect"], gom_goal, speed=2.4)
                player["is_moving"] = not g_done
                gom_npc["is_walking"] = not m_done
                if g_fr is not None:
                    player["facing_right"] = g_fr
                if m_fr is not None:
                    gom_npc["facing_right"] = m_fr

                if g_done and m_done:
                    player["is_moving"] = False
                    gom_npc["is_walking"] = False
                    player["facing_right"] = True
                    gom_npc["facing_right"] = False
                    if ending_data["show_gift"] and not gom_cutscene["gift_dropped"]:
                        gom_cutscene["gift_dropped"] = True
                        if "Gom's Gift" in player["items"]:
                            player["items"].remove("Gom's Gift")
                            if player["active_item"] == "Gom's Gift":
                                player["active_item"] = None
                        gift_y = player["rect"].bottom - 18 if scene == "kiss" else player["rect"].centery - 6
                        current_room.props.append({
                            "kind": "gom_gift_prop",
                            "rect": pygame.Rect(
                                (player["rect"].centerx + gom_npc["rect"].centerx) // 2 - 18,
                                gift_y,
                                36, 44
                            ),
                            "shake_timer": 0,
                        })
                    gom_cutscene["phase"] = "FINALE"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11 or (
                    event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT)
                ):
                    is_fullscreen = not is_fullscreen
                    screen = set_display_mode(is_fullscreen)
                    continue
                """elif event.key == pygame.K_F3:
                    debug_hud = not debug_hud
                    continue
                elif event.key in (pygame.K_F4, pygame.K_F5, pygame.K_F6, pygame.K_F7, pygame.K_F8, pygame.K_F9):
                    debug_stage_map = {
                        pygame.K_F4: "gim_room",
                        pygame.K_F5: "ocean",
                        pygame.K_F6: "forest",
                        pygame.K_F7: "space",
                        pygame.K_F8: "terrarium",
                        pygame.K_F9: "gom_room",
                    }
                    scene_transition = None
                    vehicle_launch = None
                    simple_dialogue_mode = False
                    active_npc = None
                    load_stage(debug_stage_map[event.key], show_intro=False)
                    continue""" # <-- Hacker Debug Mode B)

            if scene_transition or vehicle_launch:
                continue

            if game_state == "TITLE":
                action, slot_num, music_volume = main_menu.handle_event(event, music_volume, is_fullscreen)
                play_music("loading", music_volume)
                if action == "TOGGLE_FULLSCREEN":
                    is_fullscreen = not is_fullscreen
                    screen = set_display_mode(is_fullscreen)
                elif action == "NEW_GAME":
                    npc_survival.update({"Business Mouse": True, "Lobby Bird": True, "Station Roomba": True})
                    player["reputation"] = 0
                    player["items"] = []
                    player["active_item"] = None
                    player["outfit"] = "standard"
                    load_stage("gim_room", show_intro=True)
                elif action == "LOAD_SLOT":
                    if load_from_slot(slot_num):
                        game_state = "PLAYING"
                elif action == "QUIT_GAME":
                    running = False
                continue

            if game_state == "CREDITS_ROLL":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state = "PLAYING" if current_stage == "gom_room" else "TITLE"
                elif event.type == pygame.MOUSEWHEEL:
                    credits_scroll_y = max(0.0, credits_scroll_y - event.y * 28.0)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    close_btn = pygame.Rect(480 - 95, 76 + 568 - 58, 190, 44)
                    if close_btn.collidepoint(event.pos):
                        game_state = "PLAYING" if current_stage == "gom_room" else "TITLE"
                continue

            if game_state == "GOM_CUTSCENE" and gom_cutscene and ending_data:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    pause_ui.reset()
                    game_state = "PAUSED"
                elif gom_cutscene["phase"] == "TALK":
                    advance = (
                        (event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_SPACE, pygame.K_RETURN))
                        or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
                    )
                    if advance:
                        gom_cutscene["line_idx"] += 1
                        if gom_cutscene["line_idx"] >= len(ending_data["lines"]):
                            gom_cutscene["phase"] = "MOVE_TO_SPOT"
                elif gom_cutscene["phase"] == "FINALE":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        credits_btn = pygame.Rect(WIDTH // 2 - 210, HEIGHT - 76, 195, 46)
                        title_btn = pygame.Rect(WIDTH // 2 + 15, HEIGHT - 76, 195, 46)
                        if credits_btn.collidepoint(event.pos):
                            credits_scroll_y = 0.0
                            game_state = "CREDITS_ROLL"
                        elif title_btn.collidepoint(event.pos):
                            main_menu.reset()
                            play_music("loading", music_volume)
                            game_state = "TITLE"
                    elif event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_SPACE):
                        game_state = "PLAYING"
                continue

            if game_state == "QUESTS":
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_q, pygame.K_ESCAPE):
                    game_state = "PLAYING"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    close_btn = pygame.Rect(480 - 95, 120 + 480 - 58, 190, 44)
                    if close_btn.collidepoint(event.pos):
                        game_state = "PLAYING"
                continue

            if game_state == "OUTFIT_CAROUSEL":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_e, pygame.K_RETURN):
                        player["outfit"] = OUTFIT_ORDER[carousel_idx]
                        game_state = "PLAYING"
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        carousel_idx = (carousel_idx - 1) % len(OUTFIT_ORDER)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        carousel_idx = (carousel_idx + 1) % len(OUTFIT_ORDER)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    left_btn = pygame.Rect(140, 310, 56, 56)
                    right_btn = pygame.Rect(WIDTH - 196, 310, 56, 56)
                    wear_btn = pygame.Rect(WIDTH // 2 - 110, 555, 220, 48)
                    if left_btn.collidepoint(event.pos):
                        carousel_idx = (carousel_idx - 1) % len(OUTFIT_ORDER)
                    elif right_btn.collidepoint(event.pos):
                        carousel_idx = (carousel_idx + 1) % len(OUTFIT_ORDER)
                    elif wear_btn.collidepoint(event.pos):
                        player["outfit"] = OUTFIT_ORDER[carousel_idx]
                        game_state = "PLAYING"
                continue

            if game_state == "PAUSED":
                action, slot_num, music_volume = pause_ui.handle_event(event, music_volume, is_fullscreen)
                if pygame.mixer.get_init():
                    pygame.mixer.music.set_volume(music_volume)
                if action == "TOGGLE_FULLSCREEN":
                    is_fullscreen = not is_fullscreen
                    screen = set_display_mode(is_fullscreen)
                elif action == "RESUME":
                    game_state = "PLAYING"
                elif action == "RESTART_LEVEL":
                    restart_current_level()
                elif action == "SAVE_SLOT":
                    save_to_slot(slot_num)
                    game_state = "PLAYING"
                elif action == "LOAD_SLOT":
                    if load_from_slot(slot_num):
                        game_state = "PLAYING"
                elif action == "QUIT_TITLE":
                    main_menu.reset()
                    play_music("loading", music_volume)
                    game_state = "TITLE"
                elif action == "QUIT_GAME":
                    running = False
                continue

            if game_state == "DIALOGUE":
                if simple_dialogue_mode:
                    if event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                        simple_dialogue_mode = False
                        active_npc = None
                        game_state = "PLAYING"
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        simple_dialogue_mode = False
                        active_npc = None
                        game_state = "PLAYING"
                else:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            active_npc = None
                            game_state = "PLAYING"
                        elif event.key in (pygame.K_1, pygame.K_KP1):
                            execute_dialogue_action(0)
                        elif event.key in (pygame.K_2, pygame.K_KP2):
                            execute_dialogue_action(1)
                        elif event.key in (pygame.K_3, pygame.K_KP3):
                            execute_dialogue_action(2)
                        elif event.key in (pygame.K_4, pygame.K_KP4):
                            execute_dialogue_action(3)
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        corner_rects = [
                            pygame.Rect(42, 44, 290, 52),
                            pygame.Rect(WIDTH - 332, 44, 290, 52),
                            pygame.Rect(42, HEIGHT - 76, 290, 52),
                            pygame.Rect(WIDTH - 332, HEIGHT - 76, 290, 52),
                        ]
                        for idx, cr in enumerate(corner_rects):
                            if cr.collidepoint(event.pos):
                                execute_dialogue_action(idx)
                                break
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_state == "INVENTORY":
                        game_state = "PLAYING"
                    elif game_state == "PLAYING":
                        pause_ui.reset()
                        game_state = "PAUSED"
                    continue

                if event.key == pygame.K_q and game_state == "PLAYING":
                    game_state = "QUESTS"
                    continue

                if event.key == pygame.K_r and game_state in ("PLAYING", "INVENTORY"):
                    if game_state == "PLAYING":
                        inventory_ui.selected_idx = 0
                        inventory_ui.action_idx = 0
                        inventory_ui.combine_indices = []
                        inventory_ui.feedback = ""
                        game_state = "INVENTORY"
                    else:
                        game_state = "PLAYING"
                    continue

                if game_state == "INVENTORY":
                    inventory_ui.handle_event(event, player, on_craft=trigger_toast)
                    continue

                if game_state == "PLAYING":
                    if event.key == pygame.K_c and player["color"] != "default":
                        player["color_wipe"] = {
                            "from_color": player["color"],
                            "timer": 0,
                            "duration": 28,
                        }
                        player["color"] = "default"
                    elif event.key == pygame.K_e:
                        if current_stage == "terrarium":
                            if player["rect"].inflate(48, 48).colliderect(terrarium_exit_rect):
                                begin_scene_transfer(
                                    "gom_room",
                                    "Stepping across the threshold into Gom's House...",
                                    "You arrived at Gom's House!"
                                )
                        elif current_room:
                            target = find_nearest_interactable(player["rect"], current_room)
                            if target:
                                if "species" in target:
                                    if target.get("species") == "gom" and gom_cutscene and ending_data:
                                        gom_cutscene["phase"] = "TALK"
                                        gom_cutscene["line_idx"] = 0
                                        game_state = "GOM_CUTSCENE"
                                    else:
                                        ready, block_msg = _gim_room_step_ready(target)
                                        active_npc = target
                                        simple_dialogue_mode = False
                                        active_speaker = "npc"
                                        if not ready:
                                            active_dialogue = block_msg
                                        elif current_stage == "gim_room" and target.get("step_order") == 4:
                                            player["reputation"] = 0
                                            target["mood"] = "happy"
                                            if player["items"] == ["Motivation"]:
                                                target["state"] = "SOLD_OUT"
                                                _unlock_gim_front_door()
                                                active_dialogue = get_npc_line(target, "INITIAL")
                                            else:
                                                target["state"] = "PENDING"
                                                active_dialogue = get_npc_line(target, "PENDING")
                                        elif target["state"] == "INITIAL":
                                            target["state"] = "PENDING"
                                            if target.get("species") == "plush":
                                                target["mood"] = "happy"
                                            active_dialogue = get_npc_line(target, "INITIAL")
                                        elif target["state"] == "PENDING":
                                            if target.get("species") == "plush":
                                                target["mood"] = "happy"
                                            if _npc_has_required_items(target) and get_npc_line(target, "READY_TO_GIVE"):
                                                active_dialogue = get_npc_line(target, "READY_TO_GIVE")
                                            else:
                                                active_dialogue = get_npc_line(target, "PENDING")
                                        else:
                                            active_dialogue = get_npc_line(target, "SOLD_OUT")
                                        game_state = "DIALOGUE"
                                else:
                                    interact_with_prop(target)

            elif game_state == "INVENTORY":
                inventory_ui.handle_event(event, player, on_craft=trigger_toast)

        if game_state == "PLAYING" and not scene_transition and not vehicle_launch:
            keys = pygame.key.get_pressed()
            dx = (keys[pygame.K_d] - keys[pygame.K_a]) * 5
            dy = (keys[pygame.K_s] - keys[pygame.K_w]) * 5
            player["is_moving"] = (dx != 0 or dy != 0)
            if dx > 0:
                player["facing_right"] = True
            elif dx < 0:
                player["facing_right"] = False

            if current_stage == "terrarium":
                prev_pos = player["rect"].topleft
                player["rect"].x += dx
                player["rect"].y += dy
                foot_pt = (player["rect"].centerx, player["rect"].centery + 10)
                if not any(patch.collidepoint(foot_pt) for patch in terrarium_patches):
                    player["rect"].topleft = prev_pos
                if player["rect"].colliderect(terrarium_exit_rect):
                    begin_scene_transfer(
                        "gom_room",
                        "Stepping across the threshold into Gom's House...",
                        "You arrived at Gom's House!"
                    )

            elif current_room:
                play_rect = _active_play_rect()
                solid_rects = []
                for p in current_room.props:
                    k = p.get("kind")
                    if k == "color_gate" and player["color"] != p.get("color"):
                        solid_rects.append(p["rect"])
                    elif k in ("ocean_door", "forest_door", "space_door", "gim_front_door") and p.get("locked"):
                        door_hitbox = p["rect"].inflate(14, 14)
                        if k == "ocean_door" and ("Ocean Key" in player["items"] or player["active_item"] == "Ocean Key"):
                            if player["rect"].colliderect(door_hitbox):
                                interact_with_prop(p)
                            else:
                                solid_rects.append(door_hitbox)
                        elif k == "forest_door" and ("Forest Key" in player["items"] or player["active_item"] == "Forest Key"):
                            if player["rect"].colliderect(door_hitbox):
                                interact_with_prop(p)
                            else:
                                solid_rects.append(door_hitbox)
                        elif k == "space_door":
                            key_by_type = {
                                "maintenance": "Maintenance Key",
                                "utility": "Utility Key",
                                "access": "Access Key",
                            }
                            needed = key_by_type.get(p.get("door_type", "maintenance"), "Access Key")
                            if needed in player["items"] or player["active_item"] == needed:
                                if player["rect"].colliderect(door_hitbox):
                                    interact_with_prop(p)
                                else:
                                    solid_rects.append(door_hitbox)
                            else:
                                solid_rects.append(door_hitbox)
                        else:
                            solid_rects.append(door_hitbox)
                for n in current_room.npcs:
                    if n["alive"] and not n.get("walking_away"):
                        solid_rects.append(n["rect"])

                if dx != 0:
                    player["rect"].x += dx
                    for sr in solid_rects:
                        if player["rect"].colliderect(sr):
                            if dx > 0:
                                player["rect"].right = sr.left
                            else:
                                player["rect"].left = sr.right

                if dy != 0:
                    player["rect"].y += dy
                    for sr in solid_rects:
                        if player["rect"].colliderect(sr):
                            if dy > 0:
                                player["rect"].bottom = sr.top
                            else:
                                player["rect"].top = sr.bottom

                # Smooth walking
                for npc in list(current_room.npcs):
                    wa = npc.get("walking_away")
                    if wa:
                        done, f_right = _step_entity_toward(npc["rect"], wa["door_target"], speed=3.2)
                        if f_right is not None:
                            npc["facing_right"] = f_right
                        if done:
                            npc.pop("walking_away", None)
                            if npc in current_room.npcs:
                                current_room.npcs.remove(npc)
                            wa["dest_room"].npcs.append(npc)
                            npc["rect"].topleft = wa["dest_pos"]

                if current_stage == "gim_room" and current_room.gates.get("north", {}).get("open"):
                    for p in current_room.props:
                        if p.get("kind") == "gim_front_door" and player["rect"].colliderect(p["rect"]):
                            begin_scene_transfer(
                                "ocean",
                                "Gim steps outside and dives into the Ocean...",
                                "Stage 1: The Ocean! Explore the reef and find the local critters."
                            )
                            break

                if not scene_transition:
                    next_room, new_pos = current_room.handle_boundaries(player["rect"], play_rect, player["color"])
                    if next_room:
                        current_room = next_room
                        player["rect"].topleft = new_pos

        player["anim_timer"] += 1
        if player["anim_timer"] >= (10 if player["is_moving"] else 18):
            player["anim_timer"] = 0
            player["anim_idx"] = (player["anim_idx"] + 1) % 4

        if player.get("color_wipe"):
            player["color_wipe"]["timer"] += 1
            if player["color_wipe"]["timer"] >= player["color_wipe"]["duration"]:
                player["color_wipe"] = None

        if player["pounce"]:
            player["pounce"]["timer"] += 1
            if player["pounce"]["timer"] >= player["pounce"]["duration"]:
                player["pounce"] = None

        if game_state == "TITLE":
            gim_preview = render_gim_frame(gim_anims, player, color_rgb, force_stim=True, force_left=True)
            main_menu.draw(screen, font, title_font, big_title_font, gim_preview, music_volume, time_ms, is_fullscreen)
            pygame.display.flip()
            clock.tick(60)
            continue

        if game_state == "CREDITS_ROLL":
            draw_mosaic_bg(screen, bg_tile, time_ms)
            credits_scroll_y += 0.95
            _, max_h = draw_scrolling_credits_modal(screen, font, title_font, credits_scroll_y)
            if credits_scroll_y > max_h:
                credits_scroll_y = 0.0
            pygame.display.flip()
            clock.tick(60)
            continue

        draw_mosaic_bg(screen, bg_tile, time_ms)

        if current_stage == "terrarium":
            for patch in terrarium_patches:
                if locale_art.get("terrarium_tile"):
                    scaled_patch = pygame.transform.scale(locale_art["terrarium_tile"], patch.size)
                    screen.blit(scaled_patch, patch.topleft)
                else:
                    pygame.draw.rect(screen, (88, 168, 122), patch, border_radius=12)
                pygame.draw.rect(screen, (115, 215, 165), patch, width=3, border_radius=12)

            if locale_art.get("gom_house"):
                house_spr = pygame.transform.scale(locale_art["gom_house"], terrarium_exit_rect.size)
                screen.blit(house_spr, terrarium_exit_rect.topleft)
            else:
                pygame.draw.rect(screen, (245, 200, 95), terrarium_exit_rect, border_radius=14)
                pygame.draw.rect(screen, (92, 54, 38), terrarium_exit_rect, width=3, border_radius=14)
                gom_lbl = font.render("GOM", True, (45, 30, 10))
                screen.blit(gom_lbl, (terrarium_exit_rect.centerx - gom_lbl.get_width() // 2, terrarium_exit_rect.centery - gom_lbl.get_height() // 2))

        elif current_room:
            play_rect = _active_play_rect()
            if current_stage == "gim_room":
                room_art = {
                    "floor": locale_art["gim_floor"],
                    "wall_full": locale_art["gim_wall"],
                    "ns_gap": locale_art["gim_wall"],
                    "ew_full": locale_art["gim_wall"],
                    "ew_gap": locale_art["gim_wall"],
                }
            elif current_stage == "gom_room":
                room_art = {
                    "floor": locale_art["gom_floor"],
                    "wall_full": locale_art["gom_wall"],
                    "ns_gap": locale_art["gom_wall"],
                    "ew_full": locale_art["gom_wall"],
                    "ew_gap": locale_art["gom_wall"],
                }
            else:
                room_art = art

            current_room.draw(screen, play_rect, room_art, player["color"])

            for p in current_room.props:
                if p.get("shake_timer", 0) > 0:
                    p["shake_timer"] -= 1
                ox = random.randint(-3, 3) if p.get("shake_timer", 0) > 0 else 0
                oy = random.randint(-3, 3) if p.get("shake_timer", 0) > 0 else 0
                draw_rect = p["rect"].move(ox, oy)
                k = p["kind"]

                if k in ("fish_bowl", "berry_bush", "puddle"):
                    bowl_img = art.get(p["color"])
                    if bowl_img:
                        screen.blit(pygame.transform.scale(bowl_img, draw_rect.size), draw_rect)
                    else:
                        pygame.draw.ellipse(screen, p["color_rgb"], draw_rect)

                elif k == "color_gate":
                    g_col = p["color"]
                    gate_img = art.get("color_gate")
                    if gate_img:
                        tinted_gate = tint_sprite(
                            pygame.transform.scale(gate_img, draw_rect.size),
                            g_col, color_rgb
                        )
                        screen.blit(tinted_gate, draw_rect)
                    else:
                        pygame.draw.rect(screen, p["color_rgb"], draw_rect, border_radius=8)

                elif k == "switch":
                    sw_img = shared_sprites["on_switch"] if p["on"] else shared_sprites["off_switch"]
                    if sw_img:
                        screen.blit(pygame.transform.scale(sw_img, draw_rect.size), draw_rect)

                elif k == "trash_can":
                    tc_img = art["trash_empty"] if p.get("emptied") else art["trash_full"]
                    if tc_img:
                        screen.blit(pygame.transform.scale(tc_img, draw_rect.size), draw_rect)

                elif k == "gim_house":
                    if art.get("gim_house"):
                        screen.blit(pygame.transform.scale(art["gim_house"], draw_rect.size), draw_rect)

                elif k == "leaf_pile":
                    if art.get("leaf_pile"):
                        screen.blit(pygame.transform.scale(art["leaf_pile"], draw_rect.size), draw_rect)

                elif k == "nest":
                    if art.get("nest"):
                        screen.blit(pygame.transform.scale(art["nest"], draw_rect.size), draw_rect)
                    if p.get("has_key") and shared_sprites.get("key_2"):
                        screen.blit(pygame.transform.scale(shared_sprites["key_2"], (26, 26)), (draw_rect.centerx - 13, draw_rect.y + 8))

                elif k == "stick_pickup":
                    if shared_sprites.get("stick"):
                        screen.blit(pygame.transform.scale(shared_sprites["stick"], draw_rect.size), draw_rect)

                elif k == "floor_pickup":
                    f_icon = item_icons.get(p.get("item_name"))
                    if f_icon:
                        screen.blit(pygame.transform.scale(f_icon, draw_rect.size), draw_rect)

                elif k == "special_grass":
                    if art.get("specialgrasses"):
                        screen.blit(pygame.transform.scale(art["specialgrasses"], draw_rect.size), draw_rect)

                elif k == "desk_search":
                    if art.get("desk"):
                        screen.blit(pygame.transform.scale(art["desk"], draw_rect.size), draw_rect)

                elif k == "lost_and_found":
                    if art.get("lost_and_found"):
                        screen.blit(pygame.transform.scale(art["lost_and_found"], draw_rect.size), draw_rect)

                elif k == "clothes_pile":
                    if locale_art.get("clothes_pile"):
                        screen.blit(pygame.transform.scale(locale_art["clothes_pile"], draw_rect.size), draw_rect)

                elif k == "sleep_bed":
                    if shared_sprites.get("gim_bed"):
                        screen.blit(pygame.transform.scale(shared_sprites["gim_bed"], draw_rect.size), draw_rect)

                elif k == "gom_bed":
                    if shared_sprites.get("gom_bed"):
                        screen.blit(pygame.transform.scale(shared_sprites["gom_bed"], draw_rect.size), draw_rect)

                elif k == "gom_table":
                    if locale_art.get("gom_table"):
                        screen.blit(pygame.transform.scale(locale_art["gom_table"], draw_rect.size), draw_rect)

                elif k == "gom_tv":
                    if locale_art.get("gom_tv"):
                        screen.blit(pygame.transform.scale(locale_art["gom_tv"], draw_rect.size), draw_rect)
                    if p.get("tv_on"):
                        scr = pygame.Rect(draw_rect.x + 12, draw_rect.y + 10, draw_rect.width - 24, draw_rect.height - 26)
                        pulse = 185 + int(math.sin(time_ms * 0.008) * 35)
                        pygame.draw.rect(screen, (110, pulse, 255), scr, border_radius=4)

                elif k == "gom_gift_prop":
                    if shared_sprites.get("gom_gift"):
                        screen.blit(pygame.transform.scale(shared_sprites["gom_gift"], draw_rect.size), draw_rect)

                elif k == "outfit_closet":
                    lf_spr = locale_art.get("lost_and_found") or stage_arts["space"].get("lost_and_found")
                    if lf_spr:
                        screen.blit(pygame.transform.scale(lf_spr, draw_rect.size), draw_rect)
                    else:
                        pygame.draw.rect(screen, (195, 132, 92), draw_rect, border_radius=12)
                        pygame.draw.rect(screen, (92, 54, 38), draw_rect, width=3, border_radius=12)
                        c_lbl = small_font.render("OUTFITS", True, (255, 246, 228))
                        screen.blit(c_lbl, (draw_rect.centerx - c_lbl.get_width() // 2, draw_rect.centery - c_lbl.get_height() // 2))

                elif k == "gim_front_door":
                    door_open = current_room.gates.get("north", {}).get("open", False)
                    f_door_spr = locale_art.get("forest_door")
                    if f_door_spr:
                        spr_scaled = pygame.transform.scale(f_door_spr, draw_rect.size)
                        if door_open:
                            pygame.draw.rect(screen, (145, 226, 178), draw_rect.inflate(8, 8), border_radius=12)
                            spr_scaled.set_alpha(150)
                        screen.blit(spr_scaled, draw_rect)
                    else:
                        d_col = (145, 226, 178) if door_open else (165, 102, 72)
                        pygame.draw.rect(screen, d_col, draw_rect, border_radius=10)
                        pygame.draw.rect(screen, (92, 54, 38), draw_rect, width=3, border_radius=10)

                elif k in ("ocean_door", "forest_door", "space_door"):
                    if p["locked"] and art.get("door"):
                        screen.blit(pygame.transform.scale(art["door"], draw_rect.size), draw_rect)

                elif k == "submarine":
                    if vehicle_launch and vehicle_launch["kind"] == "submarine":
                        continue
                    sub_img = art["sub_gim"] if p["occupied"] else art["sub_empty"]
                    if sub_img:
                        screen.blit(pygame.transform.scale(sub_img, draw_rect.size), draw_rect)
                    if not p["primed"]:
                        pygame.draw.circle(screen, (255, 110, 110), (draw_rect.right - 14, draw_rect.top + 14), 8)
                    else:
                        pygame.draw.circle(screen, (120, 245, 155), (draw_rect.right - 14, draw_rect.top + 14), 8)

                elif k == "rocket":
                    if vehicle_launch and vehicle_launch["kind"] == "rocket":
                        continue
                    rk_img = art["rocket_gim"] if p["occupied"] else art["rocket_empty"]
                    if rk_img:
                        screen.blit(pygame.transform.scale(rk_img, draw_rect.size), draw_rect)
                    if not p["primed"]:
                        pygame.draw.circle(screen, (255, 110, 110), (draw_rect.right - 14, draw_rect.top + 14), 8)
                    else:
                        pygame.draw.circle(screen, (120, 245, 155), (draw_rect.right - 14, draw_rect.top + 14), 8)

                elif k == "airlock":
                    pod_col = (120, 245, 155) if p.get("primed") else (165, 175, 195)
                    pygame.draw.ellipse(screen, pod_col, draw_rect)
                    pygame.draw.ellipse(screen, (72, 48, 42), draw_rect, width=4)
                    p_lbl = small_font.render("AIRLOCK", True, (55, 35, 24))
                    screen.blit(p_lbl, (draw_rect.centerx - p_lbl.get_width() // 2, draw_rect.centery - p_lbl.get_height() // 2))

            if vehicle_launch:
                v_rect = vehicle_launch["rect"]
                if vehicle_launch["kind"] == "submarine" and art.get("sub_gim"):
                    screen.blit(pygame.transform.scale(art["sub_gim"], v_rect.size), v_rect)
                elif vehicle_launch["kind"] == "rocket" and art.get("rocket_gim"):
                    screen.blit(pygame.transform.scale(art["rocket_gim"], v_rect.size), v_rect)

            for npc in current_room.npcs:
                if not npc["alive"]:
                    continue
                if npc.get("shake_timer", 0) > 0:
                    npc["shake_timer"] -= 1
                ox = random.randint(-4, 4) if npc.get("shake_timer", 0) > 0 else 0
                oy = random.randint(-4, 4) if npc.get("shake_timer", 0) > 0 else 0
                draw_rect = npc["rect"].move(ox, oy)

                if npc.get("species") == "gom":
                    seq = shared_sprites["gom_walk"] if npc.get("is_walking") else shared_sprites["gom_stim"]
                    if seq:
                        spr = pygame.transform.scale(seq[player["anim_idx"] % len(seq)], draw_rect.size)
                        if npc.get("facing_right"):
                            spr = pygame.transform.flip(spr, True, False)
                        screen.blit(spr, draw_rect)
                else:
                    spr = _get_npc_portrait(npc, shared_sprites, gim_anims, player["anim_idx"])
                    if spr:
                        scaled_spr = pygame.transform.scale(spr, draw_rect.size)
                        if npc.get("facing_right"):
                            scaled_spr = pygame.transform.flip(scaled_spr, True, False)
                        screen.blit(scaled_spr, draw_rect)

                if npc["state"] == "SOLD_OUT" and npc.get("species") != "gom":
                    ck_rect = pygame.Rect(draw_rect.centerx - 12, draw_rect.top - 22, 24, 20)
                    pygame.draw.rect(screen, (145, 226, 178), ck_rect, border_radius=8)
                    pygame.draw.rect(screen, (72, 38, 24), ck_rect, width=2, border_radius=8)
                    ck = small_font.render("OK", True, (42, 95, 58))
                    screen.blit(ck, (ck_rect.centerx - ck.get_width() // 2, ck_rect.centery - ck.get_height() // 2))

        hide_gim = vehicle_launch is not None
        if not hide_gim:
            if player["pounce"] and gim_anims["pounce"]:
                p_data = player["pounce"]
                t = p_data["timer"] / p_data["duration"]
                px = int(p_data["start"][0] + (p_data["target"][0] - p_data["start"][0]) * t)
                py = int(p_data["start"][1] + (p_data["target"][1] - p_data["start"][1]) * t - math.sin(t * math.pi) * 42)
                p_spr = gim_anims["pounce"]
                if player["facing_right"]:
                    p_spr = pygame.transform.flip(p_spr, True, False)
                screen.blit(p_spr, (px - 12, py - 12))
            elif player.get("color_wipe"):
                spr = render_gim_wipe_frame(gim_anims, player, color_rgb)
                screen.blit(spr, (player["rect"].x - 12, player["rect"].y - 12))
            else:
                spr = render_gim_frame(gim_anims, player, color_rgb)
                screen.blit(spr, (player["rect"].x - 12, player["rect"].y - 12))

                held_item = player["active_item"]
                if held_item:
                    if player["outfit"] == "starburst":
                        held_spr = item_icons.get(held_item)
                        if held_spr:
                            bob_y = int(math.sin(time_ms * 0.008) * 3)
                            screen.blit(
                                pygame.transform.scale(held_spr, (28, 28)),
                                (player["rect"].centerx - 14, player["rect"].top - 34 + bob_y),
                            )
                    else:
                        if held_item == "Permission Slip" and shared_sprites["permission_slip"]:
                            slip_spr = pygame.transform.scale(shared_sprites["permission_slip"], (28, 28))
                            mouth_x = player["rect"].right - 4 if player["facing_right"] else player["rect"].left - 24
                            screen.blit(slip_spr, (mouth_x, player["rect"].centery - 6))
                        elif held_item == "Filled-out ID" and shared_sprites["wear_id"]:
                            id_spr = pygame.transform.scale(shared_sprites["wear_id"], (26, 20))
                            screen.blit(id_spr, (player["rect"].centerx - 13, player["rect"].centery + 4))
                        elif item_icons.get(held_item):
                            h_spr = pygame.transform.scale(item_icons[held_item], (28, 24))
                            mouth_x = player["rect"].right - 4 if player["facing_right"] else player["rect"].left - 24
                            screen.blit(h_spr, (mouth_x, player["rect"].centery - 6))

        # Little heart above Gim & Gom when they kiss in the 4-star Gom's Gift ending
        if (
            current_stage == "gom_room"
            and gom_npc
            and gom_cutscene
            and gom_cutscene["phase"] == "FINALE"
            and ending_data
            and ending_data["scene"] == "kiss"
        ):
            kiss_x = (player["rect"].centerx + gom_npc["rect"].centerx) // 2
            bob_y = int(math.sin(time_ms * 0.008) * 4)
            kiss_y = min(player["rect"].top, gom_npc["rect"].top) - 18 + bob_y
            draw_pixel_heart(screen, kiss_x, kiss_y, scale=3, color=(255, 92, 142))

        # Top Reference Bar (only visible when toggled on via F3 debug mode)
        if debug_hud:
            pygame.draw.rect(screen, (255, 246, 228), (0, 0, WIDTH, 36))
            pygame.draw.line(screen, (92, 54, 38), (0, 36), (WIDTH, 36), 3)
            hud_rep = 0 if current_stage == "gim_room" else player["reputation"]
            draw_star_row(screen, 24, 18, hud_rep, max_stars=4, radius=9, spacing=24)

            room_title = current_room.name if current_room else ("The Terrarium" if current_stage == "terrarium" else "Adventure")
            outfit_lbl = OUTFIT_DATA.get(player["outfit"], OUTFIT_DATA["standard"])["label"]
            hud = font.render(
                f"{room_title} | {outfit_lbl} | Color: {player['color'].upper()} | [Q] Quests | [R] Folder ({len(player['items'])}/8)",
                True, (72, 38, 24)
            )
            screen.blit(hud, (140, 8))

        if game_state == "PLAYING" and not scene_transition and not vehicle_launch:
            q_title, q_step = get_banner_quest()
            draw_corner_quest_banner(screen, small_font, q_title, q_step)

        if game_state == "PLAYING" and not scene_transition and not vehicle_launch:
            hint = None
            if current_stage == "terrarium":
                if player["rect"].inflate(48, 48).colliderect(terrarium_exit_rect):
                    hint = "[E] Enter Gom's House"
            elif current_room:
                target = find_nearest_interactable(player["rect"], current_room)
                if target:
                    if "species" in target:
                        hint = f"[E] Talk to {target['name']}"
                    elif target["kind"] == "outfit_closet":
                        hint = "[E] Change Outfit"
                    elif target["kind"] == "sleep_bed":
                        hint = "[E] Rest in Cat Bed"
                    elif target["kind"] == "gom_bed":
                        hint = "[E] Gom's Hue-Shifted Bed"
                    elif target["kind"] == "gom_table":
                        hint = "[E] Gom's Dinner Table"
                    elif target["kind"] == "gom_tv":
                        hint = "[E] Gom's TV"
                    elif target["kind"] == "gim_front_door":
                        hint = "[E] Head Outside"
                    elif target["kind"] in ("fish_bowl", "berry_bush", "puddle"):
                        hint = f"[E] Become {target['color'].upper()}"
                    elif target["kind"] == "switch":
                        hint = "[E] Flip Switch"
                    elif target["kind"] in ("trash_can", "leaf_pile", "desk_search", "lost_and_found", "clothes_pile", "special_grass"):
                        if target.get("loot_queue"):
                            hint = "[E] Search"
                    elif target["kind"] == "stick_pickup":
                        hint = f"[E] Pick up {target.get('item_name', 'Big Stick')}"
                    elif target["kind"] == "floor_pickup":
                        hint = f"[E] Pick up {target.get('item_name', 'Item')}"
                    elif target["kind"] == "nest" and target.get("has_key"):
                        hint = "[E] Knock down key (needs Stick Bundle)"
                    elif target["kind"] in ("ocean_door", "forest_door", "space_door") and target["locked"]:
                        hint = "[E] Unlock Door"
                    elif target["kind"] in ("submarine", "rocket", "airlock"):
                        hint = "[E] Enter Airlock!" if (target["kind"] == "airlock" and target.get("primed")) else (
                            "[E] Launch!" if target.get("primed") else "Activate all switches first!"
                        )

            if hint:
                h_surf = font.render(hint, True, (72, 38, 24))
                pill = pygame.Rect(WIDTH // 2 - h_surf.get_width() // 2 - 18, HEIGHT - 54, h_surf.get_width() + 36, 36)
                draw_rounded_card(screen, pill, (255, 246, 228), radius=14, border_w=3)
                screen.blit(h_surf, (pill.x + 18, pill.y + 7))

        if pickup_toast:
            t_item = pickup_toast["item"]
            toast_rect = pygame.Rect(WIDTH // 2 - 190, 48, 380, 56)
            draw_rounded_card(screen, toast_rect, (226, 248, 232), radius=16, border_w=3)
            t_icon = item_icons.get(t_item)
            tx = toast_rect.x + 18
            if t_icon:
                screen.blit(pygame.transform.scale(t_icon, (34, 34)), (toast_rect.x + 14, toast_rect.centery - 17))
                tx = toast_rect.x + 56
            t_lbl = font.render(f"Got: {t_item}!", True, (42, 118, 68))
            screen.blit(t_lbl, (tx, toast_rect.centery - t_lbl.get_height() // 2))

        if game_state == "GOM_CUTSCENE" and gom_cutscene and gom_npc and ending_data:
            if gom_cutscene["phase"] == "TALK":
                speaker_role, speaker_lbl, line_text = ending_data["lines"][gom_cutscene["line_idx"]]
                gim_p = render_gim_frame(gim_anims, player, color_rgb, force_stim=True, force_left=True)
                gom_p = _get_npc_portrait(gom_npc, shared_sprites, gim_anims, player["anim_idx"])
                draw_four_point_dialogue(
                    screen, speaker_lbl, line_text, font,
                    gim_p, gom_p, [],
                    active_speaker=speaker_role,
                    simple_continue=True
                )
            elif gom_cutscene["phase"] == "FINALE":
                banner = pygame.Rect(WIDTH // 2 - 275, 44, 550, 44)
                draw_rounded_card(screen, banner, (255, 246, 228), radius=16, border_w=3)
                b_lbl = font.render(ending_data["title"], True, (150, 72, 38))
                screen.blit(b_lbl, (banner.centerx - b_lbl.get_width() // 2, banner.centery - b_lbl.get_height() // 2))

                mouse_pos = pygame.mouse.get_pos()
                credits_btn = pygame.Rect(WIDTH // 2 - 210, HEIGHT - 76, 195, 46)
                title_btn = pygame.Rect(WIDTH // 2 + 15, HEIGHT - 76, 195, 46)
                draw_chunky_button(screen, credits_btn, "Roll Credits", font, hovered=credits_btn.collidepoint(mouse_pos), base_col=(224, 198, 255), radius=18)
                draw_chunky_button(screen, title_btn, "Title Screen", font, hovered=title_btn.collidepoint(mouse_pos), base_col=(166, 234, 194), radius=18)

        if game_state == "DIALOGUE" and active_npc:
            gim_p = render_gim_frame(gim_anims, player, color_rgb, force_stim=True, force_left=True)
            if active_npc.get("species") == "gim":
                draw_solo_gim_dialogue(screen, active_npc["name"], active_dialogue, font, gim_p)
            else:
                npc_p = _get_npc_portrait(active_npc, shared_sprites, gim_anims, player["anim_idx"])
                actions = [] if simple_dialogue_mode else get_dialogue_actions(active_npc)
                draw_four_point_dialogue(
                    screen, active_npc["name"], active_dialogue, font,
                    gim_p, npc_p, actions,
                    active_speaker=active_speaker,
                    simple_continue=simple_dialogue_mode
                )

        elif game_state == "OUTFIT_CAROUSEL":
            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            dim.fill((45, 30, 25, 165))
            screen.blit(dim, (0, 0))

            panel = pygame.Rect(110, 95, 740, 535)
            draw_rounded_card(screen, panel, (255, 246, 228), radius=28)

            hdr = title_font.render("GIM'S CLOSET", True, (72, 38, 24))
            screen.blit(hdr, (panel.centerx - hdr.get_width() // 2, panel.top + 18))

            sel_key = OUTFIT_ORDER[carousel_idx]
            sel_info = OUTFIT_DATA[sel_key]

            preview_player = dict(player)
            preview_player["outfit"] = sel_key
            preview_player["is_moving"] = False
            preview_spr = render_gim_frame(gim_anims, preview_player, color_rgb, force_stim=True, force_left=True)
            big_preview = pygame.transform.scale(preview_spr, (150, 150))

            preview_box = pygame.Rect(panel.centerx - 95, panel.top + 66, 190, 175)
            draw_rounded_card(screen, preview_box, (255, 234, 190), radius=24, border_w=3)
            screen.blit(big_preview, (preview_box.centerx - 75, preview_box.centery - 75))

            mouse_pos = pygame.mouse.get_pos()
            left_btn = pygame.Rect(140, 310, 56, 56)
            right_btn = pygame.Rect(WIDTH - 196, 310, 56, 56)
            draw_chunky_button(screen, left_btn, "<", title_font, hovered=left_btn.collidepoint(mouse_pos), base_col=(255, 212, 118), radius=16)
            draw_chunky_button(screen, right_btn, ">", title_font, hovered=right_btn.collidepoint(mouse_pos), base_col=(255, 212, 118), radius=16)

            name_s = title_font.render(sel_info["label"], True, (150, 72, 38))
            screen.blit(name_s, (panel.centerx - name_s.get_width() // 2, panel.top + 252))

            desc_s = font.render(sel_info["desc"], True, (65, 40, 22))
            screen.blit(desc_s, (panel.centerx - desc_s.get_width() // 2, panel.top + 286))

            act_y = panel.top + 324
            for i, act in enumerate(sel_info["actions"]):
                row = pygame.Rect(panel.left + 135, act_y + i * 32, panel.width - 270, 26)
                pygame.draw.rect(screen, (250, 236, 204), row, border_radius=8)
                a_txt = small_font.render(f"{act['label']}  ({act['tag']})", True, (72, 42, 28))
                screen.blit(a_txt, (row.x + 14, row.centery - a_txt.get_height() // 2))

            if "disclaimer" in sel_info:
                disc = small_font.render(sel_info["disclaimer"], True, (180, 55, 55))
                screen.blit(disc, (panel.centerx - disc.get_width() // 2, panel.top + 454))

            wear_btn = pygame.Rect(WIDTH // 2 - 110, 555, 220, 48)
            draw_chunky_button(screen, wear_btn, "Wear Outfit [E]", font, hovered=wear_btn.collidepoint(mouse_pos), base_col=(166, 234, 194), radius=20)

        elif game_state == "QUESTS":
            draw_quest_modal(screen, font, title_font, get_active_quests())

        elif game_state == "INVENTORY":
            inventory_ui.draw(screen, player, font, item_icons=item_icons)

        elif game_state == "PAUSED":
            pause_ui.draw(screen, player, current_room, font, title_font, music_volume, is_fullscreen)

        if scene_transition:
            fade_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fade_surf.fill((28, 22, 24, scene_transition["alpha"]))
            screen.blit(fade_surf, (0, 0))
            if scene_transition["alpha"] > 140:
                cap = title_font.render(scene_transition["caption"], True, (255, 246, 228))
                screen.blit(cap, (WIDTH // 2 - cap.get_width() // 2, HEIGHT // 2 - 16))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()