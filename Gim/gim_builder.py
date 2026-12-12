import pygame
from room import Room

def build_gim_stage(room_rect):
    cx, cy, cw, ch = room_rect
    mid_x, mid_y = cx + cw // 2, cy + ch // 2

    room = Room(1, "Gim's Bedroom", theme="gim")
    # North gate starts locked until Interact -> Rummage -> Inventory -> Hatguy sequence completes
    room.gates["north"] = {"type": "gim_exit", "open": False}

    # Cat Bed (bottom left)
    room.props.append({
        "kind": "sleep_bed",
        "rect": pygame.Rect(cx + 42, cy + ch - 135, 118, 92),
        "shake_timer": 0,
    })

    # Clothes Pile (top-left rummage station)
    room.props.append({
        "kind": "clothes_pile",
        "rect": pygame.Rect(cx + 95, cy + 125, 110, 82),
        "loot_queue": ["Green Crayon", "Paper", "Red Netting"],
        "shake_timer": 0,
    })

    # Outfit Closet (top-right, right next to Hatguy)
    room.props.append({
        "kind": "outfit_closet",
        "rect": pygame.Rect(cx + cw - 155, cy + 90, 96, 86),
        "shake_timer": 0,
    })

    # Front Door on top wall
    room.props.append({
        "kind": "gim_front_door",
        "locked": True,
        "unlocks_dir": "north",
        "rect": pygame.Rect(mid_x - 44, cy + 6, 88, 56),
        "shake_timer": 0,
    })

    # 1. Interact Guide (near bed / starting area)
    room.npcs.append({
        "name": "Interact Plush",
        "species": "plush",
        "plush_id": "interactguy",
        "mood": "happy",
        "step_order": 1,
        "rect": pygame.Rect(cx + 215, cy + ch - 145, 64, 64),
        "alive": True,
        "state": "INITIAL",
        "req_item": "__NONE__",
        "shake_timer": 0,
        "fish_bowls": [],
        "dialogue": {
            "INITIAL": "Hi Gim! Welcome! Walk around with [WASD] and press [E] to interact. Head over to Rummage Plush by the clothes pile next!",
            "PENDING": "You've got [E] mastered! Go chat with Rummage Plush up by the messy clothes pile.",
            "SOLD_OUT": "Great job! Follow the trail: Rummage Plush -> Inventory Plush -> Hatguy!",
            "CONVINCE_SUCCESS": "Ooh, smooth talking! Now go see Rummage Plush by the clothes pile!",
            "CONVINCE_FAIL": "Haha, nice try! Go talk to Rummage Plush by the clothes pile.",
            "POUNCE": "Whoa, what a pounce! Look at those reflexes—I'm so proud! Go see Rummage Plush next!",
        },
        "class_dialogue": {},
    })

    # 2. Rummage Guide (next to the clothes pile)
    room.npcs.append({
        "name": "Rummage Plush",
        "species": "plush",
        "plush_id": "rummageguy",
        "mood": "happy",
        "step_order": 2,
        "rect": pygame.Rect(cx + 225, cy + 135, 64, 64),
        "alive": True,
        "state": "INITIAL",
        "req_item": "__NONE__",
        "shake_timer": 0,
        "fish_bowls": [],
        "dialogue": {
            "INITIAL": "Hey Gim! Press [E] on that clothes pile to rummage for supplies—grab everything inside, then talk to Inventory Plush!",
            "PENDING": "Keep pressing [E] on the clothes pile until you grab the Green Crayon, Paper, and Red Netting!",
            "SOLD_OUT": "Nice haul! Head down to Inventory Plush to craft your Motivation.",
            "CONVINCE_SUCCESS": "Alright, alright—rummage the clothes pile with [E], then visit Inventory Plush!",
            "CONVINCE_FAIL": "No shortcuts! Press [E] on the clothes pile first, then see Inventory Plush.",
            "POUNCE": "Ow! Hey, don't pounce on me—pounce on the clothes pile with [E] instead!",
        },
        "class_dialogue": {},
    })

    # 3. Inventory Guide (bottom-right)
    room.npcs.append({
        "name": "Inventory Plush",
        "species": "plush",
        "plush_id": "inventoryguy",
        "mood": "happy",
        "step_order": 3,
        "rect": pygame.Rect(cx + cw - 230, cy + ch - 145, 64, 64),
        "alive": True,
        "state": "INITIAL",
        "req_item": "__CHECK_INVENTORY__",
        "shake_timer": 0,
        "fish_bowls": [],
        "dialogue": {
            "INITIAL": "Press [R] to open your folder! Combine Green Crayon + Paper to make Motivation, discard the Red Netting, then show me!",
            "PENDING": "Almost! Make sure Motivation is crafted and Red Netting is discarded in [R], then talk to me again!",
            "TRADE": "Spotless folder and fresh Motivation! Go talk to Hatguy by the closet—he has something cool for you!",
            "SOLD_OUT": "Your folder is ready! Go talk to Hatguy up by the closet.",
            "CONVINCE_SUCCESS": "Make sure you still craft Motivation and toss Red Netting in [R], then go see Hatguy!",
            "CONVINCE_FAIL": "Check your folder with [R]: combine Green Crayon + Paper, discard Red Netting!",
            "POUNCE": "Oof! Watch the claws—press [R] to organize your folder instead!",
        },
        "class_dialogue": {},
    })

    # 4. Hatguy (top-right, next to the Outfit Closet & front door)
    room.npcs.append({
        "name": "Hatguy",
        "species": "plush",
        "plush_id": "hatguy",
        "mood": "happy",
        "step_order": 4,
        "rect": pygame.Rect(cx + cw - 245, cy + 115, 64, 64),
        "alive": True,
        "state": "INITIAL",
        "req_item": "__HATGUY_CHECK__",
        "unlocks_gate": "north",
        "shake_timer": 0,
        "fish_bowls": [],
        "dialogue": {
            "INITIAL": "Hey there! I'm Hatguy! Check out the Outfit Closet right next to me with [E] to try on hats & styles—and I've unlocked the front door so you can head out whenever you're ready!",
            "PENDING": "Make sure you've checked in with Interact, Rummage, and Inventory Plush first so you have your Motivation ready!",
            "TRADE": "Looking sharp! Try on any outfit at the closet with [E], or head right out the front door to visit Gom!",
            "SOLD_OUT": "Use [E] on the Outfit Closet anytime to swap looks, then head through the front door!",
            "CONVINCE_SUCCESS": "Haha, I love the enthusiasm! Try the Outfit Closet with [E]—the front door is unlocked!",
            "CONVINCE_FAIL": "Finish prepping your Motivation with the other plushes first, then come see my outfits!",
            "POUNCE": "Hey! Don't wrinkle the hats! Use [E] on the closet to try one on properly!",
        },
        "class_dialogue": {},
    })

    rooms = {1: room}
    return rooms, room, [], None