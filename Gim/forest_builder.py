import pygame
import random
from room import Room

def _rotate_slot(slot_id, rotation):
    r, c = divmod(slot_id - 1, 3)
    steps = (rotation // 90) % 4
    for _ in range(steps):
        r, c = c, 2 - r
    return r * 3 + c + 1

def _rotate_dir(direction, rotation):
    dirs = ["north", "east", "south", "west"]
    steps = (rotation // 90) % 4
    return dirs[(dirs.index(direction) + steps) % 4]

def build_forest_stage(cell_rect, rotation=0):
    cx, cy, cw, ch = cell_rect
    mid_x, mid_y = cx + cw // 2, cy + ch // 2

    rooms = {i: Room(i, f"Forest Slot {i}", theme="forest") for i in range(1, 10)}

    def S(base_slot):
        return rooms[_rotate_slot(base_slot, rotation)]

    def D(base_dir):
        return _rotate_dir(base_dir, rotation)

    Room.connect(S(7), D("north"), S(4), D("south"))
    Room.connect(S(4), D("east"),  S(5), D("west"))
    Room.connect(S(5), D("south"), S(8), D("north"))

    Room.connect(S(4), D("north"), S(1), D("south"), gate={"type": "color", "color": "red",    "open": False})
    Room.connect(S(5), D("north"), S(2), D("south"), gate={"type": "color", "color": "blue",   "open": False})
    Room.connect(S(6), D("north"), S(3), D("south"), gate={"type": "color", "color": "yellow", "open": False})
    Room.connect(S(6), D("south"), S(9), D("north"), gate={"type": "color", "color": "red",    "open": False})

    east_dir = D("east")
    west_dir = D("west")
    forest_key_gate = {"type": "key", "req": "Forest Key", "open": False}
    Room.connect(S(5), east_dir, S(6), west_dir, gate=forest_key_gate)

    def _door_rect_for_dir(d):
        if d == "east":
            return pygame.Rect(cx + cw - 62, mid_y - 44, 56, 88)
        elif d == "west":
            return pygame.Rect(cx + 6, mid_y - 44, 56, 88)
        elif d == "north":
            return pygame.Rect(mid_x - 44, cy + 6, 88, 56)
        return pygame.Rect(mid_x - 44, cy + ch - 62, 88, 56)

    S(5).props.append({
        "kind": "forest_door",
        "locked": True,
        "unlocks_dir": east_dir,
        "gate_ref": forest_key_gate,
        "hidden_visual": True,
        "rect": _door_rect_for_dir(east_dir),
        "shake_timer": 0,
    })
    S(6).props.append({
        "kind": "forest_door",
        "locked": True,
        "unlocks_dir": west_dir,
        "gate_ref": forest_key_gate,
        "hidden_visual": True,
        "rect": _door_rect_for_dir(west_dir),
        "shake_timer": 0,
    })

    bird_gate = {"type": "bird", "open": False}
    door_dir = D("east")
    Room.connect(S(8), door_dir, S(9), D("west"), gate=bird_gate)

    # 3 Rummage Leaf Piles (each contains 1 Big Stick + junk/booster)
    pile1_loot = ["Baseball", "Dry Leaf", "Big Stick"]
    pile2_loot = ["Cigarette Butt", "Red Netting", "Big Stick"]
    pile3_loot = ["Charisma Booster", "Dry Leaf", "Big Stick"]
    random.shuffle(pile1_loot)
    random.shuffle(pile2_loot)
    random.shuffle(pile3_loot)

    S(7).props.append({
        "kind": "leaf_pile",
        "rect": pygame.Rect(mid_x - 125, mid_y - 90, 98, 72),
        "loot_queue": pile1_loot,
        "shake_timer": 0,
    })
    S(4).props.append({
        "kind": "leaf_pile",
        "rect": pygame.Rect(mid_x - 49, mid_y - 36, 98, 72),
        "loot_queue": pile2_loot,
        "shake_timer": 0,
    })
    S(5).props.append({
        "kind": "leaf_pile",
        "rect": pygame.Rect(mid_x + 55, mid_y - 82, 98, 72),
        "loot_queue": pile3_loot,
        "shake_timer": 0,
    })

    # Special Grasses
    grass_slot = random.choice([1, 4, 5, 6, 7, 8])
    S(grass_slot).props.append({
        "kind": "floor_pickup",
        "item_name": "Special Grasses",
        "rect": pygame.Rect(mid_x + 62, mid_y + 48, 76, 68),
        "shake_timer": 0,
    })

    # Floor Big Sticks (Slot 2 removed so Forest Key spawns there instead)
    stick_spots = [
        (S(4), (-105, -65)),
        (S(4), (95, 60)),
        (S(5), (-90, 70)),
        (S(7), (95, 75)),
    ]
    for target_room, (ox, oy) in stick_spots:
        target_room.props.append({
            "kind": "stick_pickup",
            "item_name": "Big Stick",
            "rect": pygame.Rect(mid_x + ox - 24, mid_y + oy - 18, 48, 36),
            "shake_timer": 0,
        })

    # Forest Key in Slot 2
    S(2).props.append({
        "kind": "floor_pickup",
        "item_name": "Forest Key",
        "rect": pygame.Rect(mid_x - 24, mid_y - 24, 48, 48),
        "shake_timer": 0,
    })

    # Scaled-up Switches (76x76)
    sw1 = {"kind": "switch", "rect": pygame.Rect(mid_x - 38, mid_y - 38, 76, 76), "on": False, "shake_timer": 0}
    sw6 = {"kind": "switch", "rect": pygame.Rect(mid_x - 38, mid_y - 38, 76, 76), "on": False, "shake_timer": 0}
    sw8 = {"kind": "switch", "rect": pygame.Rect(mid_x - 110, mid_y - 38, 76, 76), "on": False, "shake_timer": 0}
    S(1).props.append(sw1)
    S(6).props.append(sw6)
    S(8).props.append(sw8)

    # Nest in Slot 9 (perch for Lobby Bird)
    nest_prop = {
        "kind": "nest",
        "rect": pygame.Rect(mid_x - 48, mid_y - 96, 96, 68),
        "has_key": False,
        "shake_timer": 0,
    }
    S(9).props.append(nest_prop)

    berries = [
        ("red",    (230, 55, 70),  (-85, 54)),
        ("blue",   (65, 130, 245), (0, 64)),
        ("yellow", (245, 200, 45), (85, 54)),
    ]
    for col_name, col_rgb, (ox, oy) in berries:
        S(9).props.append({
            "kind": "berry_bush",
            "color": col_name,
            "color_rgb": col_rgb,
            "rect": pygame.Rect(mid_x + ox - 24, mid_y + oy - 24, 48, 48),
            "shake_timer": 0,
        })

    door_offsets = {
        "east":  (cx + cw - 122, mid_y - 42),
        "west":  (cx + 38,       mid_y - 42),
        "north": (mid_x - 42,    cy + 38),
        "south": (mid_x - 42,    cy + ch - 122),
    }
    bx, by = door_offsets[door_dir]
    nest_perch_pos = (mid_x - 42, mid_y - 122)

    S(8).npcs.append({
        "name": "Lobby Bird",
        "species": "crow",
        "mood": "confrontational",
        "rect": pygame.Rect(bx, by, 84, 84),
        "alive": True,
        "state": "INITIAL",
        "req_item": "Stick Bundle",
        "unlocks_gate": door_dir,
        "move_to_room": S(9),
        "move_to_pos": nest_perch_pos,
        "shake_timer": 0,
        "fish_bowls": [],
        "dialogue": {
            "INITIAL":          "Chirp! Nobody gets a free handout into my nest! Back in my day we built our own twigs—bring me a Stick Bundle!",
            "PENDING":          "Pull yourself up by your tailfeathers! Gather 3 Big Sticks and combine them in your folder [R]!",
            "TRADE":            "Tweet! Now THAT'S honest, hard-earned timber! I'm heading back to my nest—help yourself to the berries!",
            "SOLD_OUT":         "Cozy right here in my nest! Nibble any berries you need.",
            "CONVINCE_SUCCESS": "Well, I suppose a go-getter with gumption deserves a break! I'll hop back to my nest—go on through!",
            "CONVINCE_FAIL":    "No free rides in this forest! Earn your way in with a Stick Bundle!",
            "POUNCE":           "SQUAWK! BIG GOVERNMENT STRIKES AGAIN—!",
        },
        "class_dialogue": {
            "standard": {
                "INITIAL":          "Chirp! Nobody gets a free handout into my nest! Back in my day we built our own twigs—bring me a Stick Bundle!",
                "PENDING":          "Pull yourself up by your tailfeathers! Gather 3 Big Sticks and combine them in your folder [R]!",
                "TRADE":            "Tweet! Now THAT'S honest, hard-earned timber! I'm heading back to my nest—help yourself to the berries!",
                "SOLD_OUT":         "Cozy right here in my nest! Nibble any berries you need.",
                "CONVINCE_SUCCESS": "Well, I suppose a go-getter with gumption deserves a break! I'll hop back to my nest—go on through!",
                "CONVINCE_FAIL":    "No free rides in this forest! Earn your way in with a Stick Bundle!",
                "POUNCE":           "SQUAWK! BIG GOVERNMENT STRIKES AGAIN—!",
            },
            "wizard": {
                "INITIAL":          "Chirp! Waving a wand around doesn't replace good old-fashioned elbow grease! Bring me a Stick Bundle!",
                "PENDING":          "Stop expecting magic handouts! Combine 3 Big Sticks in your folder.",
                "TRADE":            "Fine craftsmanship—no magic shortcuts! Heading back to my nest now.",
                "SOLD_OUT":         "Try the berries!",
                "CONVINCE_SUCCESS": "Chirp?! My heart is swelling with... trickle-down generosity! I'll head to my nest!",
                "CONVINCE_FAIL":    "Keep your voodoo economics out of my grove! Bring a Stick Bundle.",
                "POUNCE":           "MY FEATHERS ARE SINGED—!",
            },
            "starburst": {
                "INITIAL":          "Chirp! Look at you lounging around—nobody wants to work anymore! Bring me a Stick Bundle if you want past!",
                "PENDING":          "Napping on the job won't build a nest! Combine 3 Big Sticks.",
                "TRADE":            "See what happens when you apply yourself? Sturdy bundle! Back to my nest I go.",
                "SOLD_OUT":         "Take a berry, kid—you earned it.",
                "CONVINCE_SUCCESS": "Chirp! Alright, that flop showed real American spirit! Back to my nest!",
                "CONVINCE_FAIL":    "Flopping on the ground won't get you past this gate! Bring a Stick Bundle.",
                "POUNCE":           "CHIRP?! WHY IS THIS ACTUALLY RELAXING—!",
            },
            "devil": {
                "INITIAL":          "Chirp! I don't care what big-city syndicate you represent—this nest was built on family values and Stick Bundles!",
                "PENDING":          "Take your red tape elsewhere! Bring me a Stick Bundle.",
                "TRADE":            "Honest timber! Even a devil can respect private property. Heading to my nest!",
                "SOLD_OUT":         "Berries are ripe, help yourself.",
                "CONVINCE_SUCCESS": "Deregulation AND zero taxes?! Sign me up! Heading back to my nest!",
                "CONVINCE_FAIL":    "Nice try, slick, I don't sign bloated omnibus bills! Bring a Stick Bundle.",
                "POUNCE":           "TELL NANCY I LOVED HER—!",
            },
            "sheriff": {
                "INITIAL":          "Chirp! I support our local law enforcement, Sheriff, I really do—but private property is sacred! Bring me a Stick Bundle.",
                "PENDING":          "Even a badge has to respect hard work! Combine 3 Big Sticks.",
                "TRADE":            "Law, order, and quality lumber! Heading back to my nest.",
                "SOLD_OUT":         "Safe patrolling, Sheriff! Grab some berries.",
                "CONVINCE_SUCCESS": "Well, I'm a law-and-order bird first and foremost! Heading back to my nest, officer!",
                "CONVINCE_FAIL":    "Squawk! A badge doesn't build a nest without a Stick Bundle!",
                "POUNCE":           "ET TU, SHERIFF?! SQUAWK—!",
            },
            "plant": {
                "INITIAL":          "Chirp! Oh great, another environmentalist trying to regulate my timber! Bring me a Stick Bundle!",
                "PENDING":          "Trees are meant to be harvested, pal! Combine 3 Big Sticks.",
                "TRADE":            "See? Productive forestry! Heading back to my nest.",
                "SOLD_OUT":         "Enjoy the berries!",
                "CONVINCE_SUCCESS": "Hmm, good mulch DOES boost property values... Alright, heading to my nest!",
                "CONVINCE_FAIL":    "I'm not hugging any trees without a Stick Bundle in hand!",
                "POUNCE":           "THE WEEDS ARE TAKING OVER—!",
            },
            "douchebag": {
                "INITIAL":          "Chirp! Pull your hat forward and tuck your shirt in! Nobody passes without a Stick Bundle!",
                "PENDING":          "Stop loitering and put in the hours! Combine 3 Big Sticks.",
                "TRADE":            "Finally showing some work ethic! Heading back to my nest.",
                "SOLD_OUT":         "Help yourself to the berries.",
                "CONVINCE_SUCCESS": "Chirp... feeling real sluggish... heading to my nest, whatever...",
                "CONVINCE_FAIL":    "Get that garbage out of my nest, punk! Bring a Stick Bundle.",
                "POUNCE":           "STOP EXPLAINING THE GOLD STANDARD TO ME—!",
            },
        },
    })

    exit_prop = {
        "kind": "rocket",
        "rect": pygame.Rect(mid_x - 40, mid_y - 50, 80, 100),
        "primed": False,
        "occupied": False,
        "shake_timer": 0,
    }
    S(3).props.append(exit_prop)

    return rooms, S(7), [sw1, sw6, sw8], exit_prop