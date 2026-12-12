import pygame
from room import Room

def tint_gom_bed(surface):
    if surface is None:
        return None
    tinted = surface.copy()
    tinted.fill((150, 185, 255), special_flags=pygame.BLEND_MULT)
    return tinted

def get_ending_script(reputation, has_gift, npc_status):
    alive_names = [name for name, alive in npc_status.items() if alive]
    guests_str = ", ".join(alive_names) if alive_names else "just the two of us"

    if not has_gift:
        if reputation <= -4:
            return {
                "track": "badEnd",
                "title": "CAST OUT",
                "scene": "door_kickout",
                "show_guests": False,
                "show_gift": False,
                "tv_on": False,
                "lines": [
                    ("npc", "Gom", "Gim... stop right there. Look at your fur. You're shaking."),
                    ("npc", "Gom", "Word travels fast across the ocean, the woods, and the station. I heard what you did to everyone."),
                    ("gim", "Gim", "...mrrp."),
                    ("npc", "Gom", "I'm glad you're alive, Gim, truly. But I can't have that kind of cruelty in my home. Please leave."),
                ],
            }
        elif reputation <= -1:
            return {
                "track": "badEnd",
                "title": "HEAVY HEART",
                "scene": "talk",
                "show_guests": False,
                "show_gift": False,
                "tv_on": False,
                "lines": [
                    ("npc", "Gom", "Gim! You made it... wait. Why do you look so rattled?"),
                    ("npc", "Gom", "I heard whispers from the station and the forest that things got rough out there."),
                    ("gim", "Gim", "*ears droop* ...mew."),
                    ("npc", "Gom", "Hey. Take a breath. Sit down with me—tell me everything that happened."),
                ],
            }
        elif reputation == 0:
            return {
                "track": "neutralEnd",
                "title": "QUIET DINNER",
                "scene": "dinner",
                "show_guests": False,
                "show_gift": False,
                "tv_on": False,
                "lines": [
                    ("npc", "Gom", "Gim! You're finally here!"),
                    ("npc", "Gom", "I was watching the clock all evening—I'm just so relieved you made it here safely."),
                    ("gim", "Gim", "*purrs softly*"),
                    ("npc", "Gom", "Come on, you must be starving after that trip. Let's sit down at the dinner table."),
                ],
            }
        elif reputation <= 3:
            return {
                "track": "friendEnd",
                "title": "DINNER PARTY",
                "scene": "dinner_party",
                "show_guests": True,
                "show_gift": False,
                "tv_on": False,
                "lines": [
                    ("npc", "Gom", "Gim!! Look who finally walked through the door!"),
                    ("npc", "Gom", "I'm so glad you made it safely—and look, a few familiar faces from your journey stopped by too!"),
                    ("gim", "Gim", "*happy tail flick*"),
                    ("npc", "Gom", f"Everyone's already gathering around the table ({guests_str}). Come pull up a chair!"),
                ],
            }
        else:
            return {
                "track": "loveEnd",
                "title": "DINNER & SLEEPOVER",
                "scene": "sleepover",
                "show_guests": True,
                "show_gift": False,
                "tv_on": False,
                "lines": [
                    ("npc", "Gom", "Gim!! You made it! Everyone couldn't stop talking about how kind you were on the way here!"),
                    ("gim", "Gim", "*chirps happily*"),
                    ("npc", "Gom", f"First, dinner at the table with {guests_str}—we've got plenty of treats to go around."),
                    ("npc", "Gom", "And once the party winds down... don't even think about heading home tonight. Stay for a sleepover!"),
                ],
            }
    else:
        if reputation <= -3:
            return {
                "track": "badEnd",
                "title": "COMFORT & OFFERING",
                "scene": "comfort_talk",
                "show_guests": False,
                "show_gift": True,
                "tv_on": False,
                "lines": [
                    ("npc", "Gom", "Gim! Oh thank goodness you're safe—hey, hey, take it easy, you're trembling."),
                    ("npc", "Gom", "Whatever happened out there, you don't have to carry it alone. Let's sit on the couch and talk."),
                    ("gim", "Gim", "*nudges the wrapped gift across the floor*"),
                    ("npc", "Gom", "You... brought this for me even after everything? Thank you, Gim. I'm right here."),
                ],
            }
        elif reputation <= 0:
            return {
                "track": "neutralEnd",
                "title": "COZY MOVIE NIGHT",
                "scene": "movie",
                "show_guests": False,
                "show_gift": True,
                "tv_on": True,
                "lines": [
                    ("npc", "Gom", "Gim! I'm so glad you made it in one piece—you look completely worn out."),
                    ("npc", "Gom", "No heavy questions tonight. Let's curl up on the couch and put on a comfort movie."),
                    ("gim", "Gim", "*sets down the gift beside Gom*"),
                    ("npc", "Gom", "Wait—you made a gift for me?! Aww, Gim, this makes movie night ten times better."),
                ],
            }
        elif reputation <= 3:
            return {
                "track": "friendEnd",
                "title": "HAPPY REUNION",
                "scene": "happy_movie",
                "show_guests": False,
                "show_gift": True,
                "tv_on": True,
                "lines": [
                    ("npc", "Gom", "Gim! It makes me so happy to see you! How did the whole journey go?"),
                    ("gim", "Gim", "*polite little meow and happy purr*"),
                    ("npc", "Gom", "Haha, I'm so happy to see you too! Come on, let's hop on the couch and watch a movie."),
                    ("npc", "Gom", "AND you brought me a gift?! Gim, you really shouldn't have—I love it!"),
                ],
            }
        else:
            return {
                "track": "loveEnd",
                "title": "TRUE LOVE ENDING :)",
                "scene": "kiss",
                "show_guests": False,
                "show_gift": True,
                "tv_on": True,
                "lines": [
                    ("npc", "Gom", "Gim!! Look at you! I am SO happy to see you—tell me everything about your journey!"),
                    ("gim", "Gim", "*proud, polite meow and big cozy purr*"),
                    ("gim", "Gim", "*pushes the gift gently into Gom's paws*"),
                    ("npc", "Gom", "A gift just for me...? Gim, you're the sweetest cat in the whole universe. *mwah!*"),
                ],
            }

def build_gom_stage(cell_rect, reputation, has_gift, npc_status):
    cx, cy, cw, ch = cell_rect
    mid_x, mid_y = cx + cw // 2, cy + ch // 2

    rooms = {i: Room(i, f"Gom's House ({i})", theme="gom_room") for i in range(1, 10)}

    open_links = [
        (1, "east", 2, "west"), (2, "east", 3, "west"),
        (4, "east", 5, "west"), (5, "east", 6, "west"),
        (7, "east", 8, "west"), (8, "east", 9, "west"),
        (1, "south", 4, "north"), (4, "south", 7, "north"),
        (2, "south", 5, "north"), (5, "south", 8, "north"),
        (3, "south", 6, "north"), (6, "south", 9, "north"),
    ]
    for a, da, b, db in open_links:
        Room.connect(rooms[a], da, rooms[b], db)

    ending = get_ending_script(reputation, has_gift, npc_status)

    rooms[5].props.append({
        "kind": "gom_table",
        "rect": pygame.Rect(mid_x - 86, mid_y + 44, 172, 84),
        "shake_timer": 0,
    })
    rooms[5].props.append({
        "kind": "gom_tv",
        "rect": pygame.Rect(mid_x - 165, mid_y - 125, 102, 80),
        "tv_on": ending["tv_on"],
        "shake_timer": 0,
    })
    rooms[5].props.append({
        "kind": "gom_bed",
        "rect": pygame.Rect(mid_x + 76, mid_y - 115, 106, 68),
        "shake_timer": 0,
    })

    rooms[4].props.append({
        "kind": "gom_bed",
        "rect": pygame.Rect(mid_x - 53, mid_y - 34, 106, 68),
        "shake_timer": 0,
    })
    rooms[6].props.append({
        "kind": "gom_tv",
        "rect": pygame.Rect(mid_x - 51, mid_y - 40, 102, 80),
        "tv_on": False,
        "shake_timer": 0,
    })

    # Gom starts on the right side of Cell 5 and physically walks over to Gim
    gom_npc = {
        "name": "Gom",
        "species": "gom",
        "mood": "neutral",
        "rect": pygame.Rect(mid_x + 135, mid_y - 32, 68, 68),
        "is_walking": False,
        "facing_right": False,
        "alive": True,
        "state": "INITIAL",
        "req_item": "__NONE__",
        "shake_timer": 0,
        "fish_bowls": [],
        "dialogue": {
            "INITIAL":  ending["lines"][-1][2],
            "PENDING":  ending["lines"][-1][2],
            "TRADE":    ending["lines"][-1][2],
            "SOLD_OUT": ending["lines"][-1][2],
        },
    }
    rooms[5].npcs.append(gom_npc)

    # Dinner party guests (surviving NPCs seated around gom_table for Giftless 1..4)
    if ending["show_guests"]:
        guest_specs = [
            ("Business Mouse", "mouse", "content", (mid_x - 128, mid_y + 52), (56, 56)),
            ("Lobby Bird", "crow", "neutral", (mid_x + 92, mid_y + 46), (56, 56)),
            ("Station Roomba", "roomba", "content", (mid_x - 36, mid_y + 128), (72, 72)),
        ]
        for g_name, g_species, g_mood, g_pos, g_size in guest_specs:
            if npc_status.get(g_name, True):
                rooms[5].npcs.append({
                    "name": g_name,
                    "species": g_species,
                    "mood": g_mood,
                    "rect": pygame.Rect(g_pos[0], g_pos[1], g_size[0], g_size[1]),
                    "is_walking": False,
                    "facing_right": (g_pos[0] < mid_x),
                    "alive": True,
                    "state": "SOLD_OUT",
                    "req_item": "__NONE__",
                    "shake_timer": 0,
                    "fish_bowls": [],
                    "dialogue": {
                        "SOLD_OUT": f"So glad we could all celebrate together at Gom's place, Gim!"
                    },
                })

    return rooms, rooms[5], gom_npc, ending