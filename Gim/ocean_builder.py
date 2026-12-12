import pygame
import random
from room import Room

def build_ocean_stage(cell_rect, mirror=None):
    if mirror is None:
        mirror = False

    cx, cy, cw, ch = cell_rect
    mid_x, mid_y = cx + cw // 2, cy + ch // 2

    rooms = {i: Room(i, f"Ocean Slot {i}", theme="ocean") for i in range(1, 10)}

    Room.connect(rooms[7], "east", rooms[8], "west")
    Room.connect(rooms[8], "east", rooms[9], "west")
    Room.connect(rooms[4], "east", rooms[5], "west")
    Room.connect(rooms[2], "south", rooms[5], "north")

    Room.connect(rooms[1], "south", rooms[4], "north", gate={"type": "color", "color": "red", "open": False})
    Room.connect(rooms[2], "east",  rooms[3], "west",  gate={"type": "color", "color": "blue", "open": False})
    Room.connect(rooms[6], "south", rooms[9], "north", gate={"type": "color", "color": "yellow", "open": False})

    ocean_key_gate = {"type": "key", "req": "Ocean Key", "open": False}
    Room.connect(rooms[4], "south", rooms[7], "north", gate=ocean_key_gate)

    rooms[4].props.append({
        "kind": "ocean_door",
        "locked": True,
        "unlocks_dir": "south",
        "gate_ref": ocean_key_gate,
        "rect": pygame.Rect(mid_x - 44, cy + ch - 62, 88, 56),
        "shake_timer": 0,
    })
    rooms[7].props.append({
        "kind": "ocean_door",
        "locked": True,
        "unlocks_dir": "north",
        "gate_ref": ocean_key_gate,
        "rect": pygame.Rect(mid_x - 44, cy + 6, 88, 56),
        "shake_timer": 0,
    })

    if mirror:
        flip_dir = {"east": "west", "west": "east", "north": "north", "south": "south"}
        for r in rooms.values():
            r.exits = {flip_dir[d]: target for d, target in r.exits.items()}
            r.gates = {flip_dir[d]: gate for d, gate in r.gates.items()}
            for p in r.props:
                if p.get("unlocks_dir") in flip_dir:
                    p["unlocks_dir"] = flip_dir[p["unlocks_dir"]]

    # Gim's House
    rooms[8].props.append({
        "kind": "gim_house",
        "rect": pygame.Rect(mid_x - 84, mid_y - 88, 168, 152),
        "shake_timer": 0,
    })

    # 4 Trash Cans scattered across Slots 7, 8, and 9
    can7a_loot = ["Plastic Straw", "Cheese"]
    can7b_loot = ["Crumpled Waterbottle", "Charisma Booster"]
    can8_loot = ["Six-Pack Ring", "Crackers"]
    can9_loot = ["Red Netting", "Fruit"]
    random.shuffle(can7a_loot)
    random.shuffle(can7b_loot)
    random.shuffle(can8_loot)
    random.shuffle(can9_loot)

    rooms[7].props.append({
        "kind": "trash_can",
        "rect": pygame.Rect(cx + 72, cy + 86, 68, 74),
        "loot_queue": can7a_loot,
        "emptied": False,
        "shake_timer": 0,
    })
    rooms[7].props.append({
        "kind": "trash_can",
        "rect": pygame.Rect(cx + cw - 140, cy + ch - 162, 68, 74),
        "loot_queue": can7b_loot,
        "emptied": False,
        "shake_timer": 0,
    })
    rooms[8].props.append({
        "kind": "trash_can",
        "rect": pygame.Rect(cx + 76, cy + 88, 68, 74),
        "loot_queue": can8_loot,
        "emptied": False,
        "shake_timer": 0,
    })
    rooms[9].props.append({
        "kind": "trash_can",
        "rect": pygame.Rect(mid_x - 34, mid_y - 37, 68, 74),
        "loot_queue": can9_loot,
        "emptied": False,
        "shake_timer": 0,
    })

    # Random floor Conch
    conch_slot = random.choice([1, 2, 4, 5, 6, 7, 9])
    rooms[conch_slot].props.append({
        "kind": "floor_pickup",
        "item_name": "Conch",
        "rect": pygame.Rect(mid_x + 68, mid_y + 46, 64, 64),
        "shake_timer": 0,
    })

    rooms[7].npcs.append({
        "name": "Business Mouse",
        "species": "mouse",
        "mood": "stern",
        "rect": pygame.Rect(mid_x - 39, mid_y - 62, 78, 78),
        "alive": True,
        "state": "INITIAL",
        "req_item": "Charcuterie Board",
        "shake_timer": 0,
        "fish_bowls": [
            {"color": "red",    "color_rgb": (220, 60, 60),   "offset": (-88, 64)},
            {"color": "blue",   "color_rgb": (60, 120, 235),  "offset": (0, 76)},
            {"color": "yellow", "color_rgb": (235, 195, 50),  "offset": (88, 64)},
        ],
        "dialogue": {
            "INITIAL":          "Squeak! Time is money, pal. Want access to my proprietary color-changing fish bowls? Combine Cheese, Crackers, and Fruit in your folder into a Charcuterie Board, then talk to me again!",
            "PENDING":          "Still assembling that Charcuterie Board? Find Cheese, Crackers, and Fruit in the trashcans and combine all 3 in your folder [R]!",
            "READY_TO_GIVE":    "Aha! I smell a freshly assembled Charcuterie Board! Ready to hand it over for access to the fish bowls?",
            "TRADE":            "Ooh, aged ocean cheddar, crisp crackers, and fresh fruit! Pleasure doing business with you. Step right up to the bowls!",
            "SOLD_OUT":         "We're square, kid. Dip a paw in any bowl you want—just don't touch my briefcase.",
            "CONVINCE_SUCCESS": "Alright, alright, you drive a hard bargain! Consider it a promotional freebie. Use the bowls!",
            "CONVINCE_FAIL":    "Nice try, pal, I didn't get this tie by giving away freebies. Come back with a Charcuterie Board!",
            "POUNCE":           "SQUEAK! I'M CALLING MY LAWYER—!",
        },
        "class_dialogue": {
            "standard": {
                "INITIAL":          "Squeak! Time is money, pal. Want access to my proprietary color-changing fish bowls? Combine Cheese, Crackers, and Fruit in your folder into a Charcuterie Board, then talk to me again!",
                "PENDING":          "Still assembling that Charcuterie Board? Find Cheese, Crackers, and Fruit in the trashcans and combine all 3 in your folder [R]!",
                "READY_TO_GIVE":    "Aha! I smell a freshly assembled Charcuterie Board! Ready to hand it over for access to the fish bowls?",
                "TRADE":            "Ooh, aged ocean cheddar, crisp crackers, and fresh fruit! Pleasure doing business with you. Step right up to the bowls!",
                "SOLD_OUT":         "We're square, kid. Dip a paw in any bowl you want—just don't touch my briefcase.",
                "CONVINCE_SUCCESS": "Alright, alright, you drive a hard bargain! Consider it a promotional freebie. Use the bowls!",
                "CONVINCE_FAIL":    "Nice try, pal, I didn't get this tie by giving away freebies. Come back with a Charcuterie Board!",
                "POUNCE":           "SQUEAK! I'M CALLING MY LAWYER—!",
            },
            "wizard": {
                "INITIAL":          "Squeak! A wizard? Keep those sparkles off my suit! If you want the fish bowls, combine Cheese, Crackers, and Fruit into a Charcuterie Board—strictly non-magical tender.",
                "PENDING":          "Hocus pocus won't pay my overhead, wizard! Rummage Cheese, Crackers, and Fruit and combine them into a Charcuterie Board.",
                "READY_TO_GIVE":    "I sense a Charcuterie Board in your satchel! Ready to make the trade, Merlin?",
                "TRADE":            "Now THAT'S real magic—a full Charcuterie Board! Go ahead and use the bowls, Merlin.",
                "SOLD_OUT":         "Pleasure doing business with the arcane sector. Bowls are all yours.",
                "CONVINCE_SUCCESS": "Whoa—okay, I feel strangely generous! Take the bowls on the house, just don't turn me into a newt!",
                "CONVINCE_FAIL":    "Save the parlor tricks for tourists! Bring me a Charcuterie Board.",
                "POUNCE":           "HOT! TOO HOT! MY TAIL—!",
            },
            "starburst": {
                "INITIAL":          "Squeak! Who's this fuzzy little guy? Look, kid, you're cute, but business is business: combine Cheese, Crackers, and Fruit into a Charcuterie Board for the fish bowls!",
                "PENDING":          "Stop purring at me, it's bad for my bottom line! Combine Cheese, Crackers, and Fruit into a Charcuterie Board.",
                "READY_TO_GIVE":    "Ooh, you made a Charcuterie Board! Ready to hand it over, little buddy?",
                "TRADE":            "Ooh, good cheddar and crackers! You're alright, little buddy. Splash in the bowls whenever!",
                "SOLD_OUT":         "Help yourself to the bowls, champ. Don't get fur in the water!",
                "CONVINCE_SUCCESS": "Aww, look at that flop... Fine! One pro-bono splash, just don't tell my accountant!",
                "CONVINCE_FAIL":    "I'm immune to cute! Strictly Charcuterie Board transactions here.",
                "POUNCE":           "OW! HEY, THAT'S ACTUALLY A PRETTY GOOD MASSAGE—WAIT NO—!",
            },
            "devil": {
                "INITIAL":          "Squeak! Horns and a pitchfork? Respect the hustle, pal, but my soul's already leveraged. Combine Cheese, Crackers, and Fruit into a Charcuterie Board for the bowls!",
                "PENDING":          "No fine print until I see that Charcuterie Board! Combine Cheese, Crackers, and Fruit in your folder.",
                "READY_TO_GIVE":    "You've got the Charcuterie Board! Ready to close our deal, partner?",
                "TRADE":            "Solid gold charcuterie! Pleasure doing business with management.",
                "SOLD_OUT":         "Our contract is fulfilled. Bowls are open!",
                "CONVINCE_SUCCESS": "Read the terms... zero down, eternal perks? You've got yourself a deal, partner! Use the bowls!",
                "CONVINCE_FAIL":    "Please, I read contracts for a living—that's a terrible APR. Bring me a Charcuterie Board!",
                "POUNCE":           "MY ASSETS ARE LIQUIDATING—!",
            },
            "sheriff": {
                "INITIAL":          "Squeak! Easy with the badge, officer—all my permits are totally legitimate! One Charcuterie Board (Cheese + Crackers + Fruit) for the fish bowls, standard rate.",
                "PENDING":          "Everything here is above board, Sheriff! Just combine Cheese, Crackers, and Fruit into a Charcuterie Board.",
                "READY_TO_GIVE":    "Looks like you assembled a Charcuterie Board! Ready to hand it over, Sheriff?",
                "TRADE":            "Aged cheddar, crackers, and fruit! Always happy to support local law enforcement.",
                "SOLD_OUT":         "Nothing to see here, Sheriff—enjoy the bowls!",
                "CONVINCE_SUCCESS": "Whoa, no need for an audit! Take the bowls, complimentary civic discount!",
                "CONVINCE_FAIL":    "Squeak! You have no jurisdiction in my tidepool without a warrant—or a Charcuterie Board!",
                "POUNCE":           "POLICE BRUTALITY! SQUEAK—!",
            },
            "plant": {
                "INITIAL":          "Squeak! Keep your leaflets to yourself, tree-hugger—this is a high-margin operation. Combine Cheese, Crackers, and Fruit into a Charcuterie Board for the fish bowls!",
                "PENDING":          "I don't take store credit in photosynthesis! Combine Cheese, Crackers, and Fruit into a Charcuterie Board.",
                "READY_TO_GIVE":    "A fresh Charcuterie Board! Ready to hand it over, sprout?",
                "TRADE":            "Organic aged cheddar and fresh fruit! Now we're talking green!",
                "SOLD_OUT":         "Go ahead and hydrate in the bowls, sprout.",
                "CONVINCE_SUCCESS": "Huh, 'eco-friendly tax write-off' actually has a nice ring to it... Fine, use the bowls!",
                "CONVINCE_FAIL":    "Save the Greenpeace pitch for someone who doesn't dump plastic in the ocean! Bring a Charcuterie Board.",
                "POUNCE":           "ACK! ALLERGIES! HAY FEVER—!",
            },
            "douchebag": {
                "INITIAL":          "Squeak! Nice backwards hat, bro—you look like a guy who appreciates hustle culture. Combine Cheese, Crackers, and Fruit into a Charcuterie Board for the fish bowls!",
                "PENDING":          "Less flexing, more charcuterie, bro! Combine Cheese, Crackers, and Fruit in your folder.",
                "READY_TO_GIVE":    "Yo, you crafted the Charcuterie Board! Ready to hand it over, bro?",
                "TRADE":            "Top-shelf charcuterie! You're a real shark, pal. Bowls are yours.",
                "SOLD_OUT":         "Go crush those color gates, bro.",
                "CONVINCE_SUCCESS": "Whoa... I feel real dizzy... Take the bowls, man, whatever...",
                "CONVINCE_FAIL":    "Nice try, bro, I never leave my drink unattended. Bring a Charcuterie Board!",
                "POUNCE":           "BRO STOP TALKING ABOUT BLOCKCHAIN—MY EARS—!",
            },
        },
    })

    # Slot 6: Ocean Key pickup
    rooms[6].props.append({
        "kind": "floor_pickup",
        "item_name": "Ocean Key",
        "rect": pygame.Rect(mid_x - 29, mid_y - 29, 58, 58),
        "shake_timer": 0,
    })

    # Slot 3: Switch
    switch_prop = {
        "kind": "switch",
        "rect": pygame.Rect(mid_x - 42, mid_y - 42, 84, 84),
        "on": False,
        "shake_timer": 0,
    }
    rooms[3].props.append(switch_prop)

    # Slot 1: Submarine
    sub_prop = {
        "kind": "submarine",
        "rect": pygame.Rect(mid_x - 78, mid_y - 66, 156, 132),
        "primed": False,
        "occupied": False,
        "shake_timer": 0,
    }
    rooms[1].props.append(sub_prop)

    return rooms, rooms[8], [switch_prop], sub_prop