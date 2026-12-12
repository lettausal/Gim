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

def build_space_stage(cell_rect, rotation=0):
    cx, cy, cw, ch = cell_rect
    mid_x, mid_y = cx + cw // 2, cy + ch // 2

    rooms = {i: Room(i, f"Space Deck {i}", theme="space") for i in range(1, 10)}

    def S(base_slot):
        return rooms[_rotate_slot(base_slot, rotation)]

    def D(base_dir):
        return _rotate_dir(base_dir, rotation)

    for r in rooms.values():
        r.use_terrarium_floor = False

    Room.connect(S(9), D("north"), S(6), D("south"))
    Room.connect(S(8), D("west"),  S(7), D("east"))

    Room.connect(S(5), D("north"), S(2), D("south"), gate={"type": "color", "color": "blue", "open": False})
    Room.connect(S(5), D("west"),  S(4), D("east"),  gate={"type": "color", "color": "red",  "open": False})

    def _door_rect_for_dir(d):
        if d == "north":
            return pygame.Rect(mid_x - 44, cy + 6, 88, 56)
        elif d == "south":
            return pygame.Rect(mid_x - 44, cy + ch - 62, 88, 56)
        elif d == "east":
            return pygame.Rect(cx + cw - 62, mid_y - 44, 56, 88)
        return pygame.Rect(cx + 6, mid_y - 44, 56, 88)

    north_dir = D("north")
    south_dir = D("south")
    access_gate = {"type": "key", "req": "Access Key", "open": False}
    maintenance_gate = {"type": "key", "req": "Maintenance Key", "open": False}
    Room.connect(S(8), north_dir, S(5), south_dir, gate=access_gate)
    Room.connect(S(6), north_dir, S(3), south_dir, gate=maintenance_gate)

    def _make_space_door(door_type, unlocks_dir, gate_ref):
        return {
            "kind": "space_door",
            "door_type": door_type,
            "unlocks_dir": unlocks_dir,
            "gate_ref": gate_ref,
            "locked": True,
            "rect": _door_rect_for_dir(unlocks_dir),
            "shake_timer": 0,
        }

    S(8).props.append(_make_space_door("access", north_dir, access_gate))
    S(5).props.append(_make_space_door("access", south_dir, access_gate))
    S(6).props.append(_make_space_door("maintenance", north_dir, maintenance_gate))
    S(3).props.append(_make_space_door("maintenance", south_dir, maintenance_gate))

    roomba_gate_1 = {"type": "roomba", "open": False}
    roomba_gate_2 = {"type": "roomba", "open": False}
    r1_dir = D("west")
    r2_dir = D("west")
    Room.connect(S(9), r1_dir, S(8), D("east"), gate=roomba_gate_1)
    Room.connect(S(2), r2_dir, S(1), D("east"), gate=roomba_gate_2)

    desk6_pools = [
        ["Thumbtack", "Purple Crayon", "Charisma Booster"],
        ["Blank ID", "Maintenance Key", "Red Netting"],
        ["Pen Cap", "Paper", "Paper"],
    ]
    random.shuffle(desk6_pools)
    for pool in desk6_pools:
        random.shuffle(pool)

    desk6_positions = [
        (-130, -45),
        (-25, 35),
        (80, -45),
    ]
    for (ox, oy), loot in zip(desk6_positions, desk6_pools):
        S(6).props.append({
            "kind": "desk_search",
            "rect": pygame.Rect(mid_x + ox, mid_y + oy, 80, 56),
            "loot_queue": loot,
            "shake_timer": 0,
        })

    # Lost and Found
    lf_loot = ["Formal Purple Crayon", "Access Key", "Green Wire Bundle", "Loose Wire"]
    random.shuffle(lf_loot)
    S(7).props.append({
        "kind": "lost_and_found",
        "rect": pygame.Rect(mid_x - 36, mid_y - 26, 72, 52),
        "loot_queue": lf_loot,
        "shake_timer": 0,
    })

    puddles = [
        ("red",    (230, 65, 75),  (-80, 0)),
        ("blue",   (65, 140, 250), (0, -60)),
        ("yellow", (245, 205, 50), (80, 0)),
    ]
    for col_name, col_rgb, (ox, oy) in puddles:
        S(3).props.append({
            "kind": "puddle",
            "color": col_name,
            "color_rgb": col_rgb,
            "rect": pygame.Rect(mid_x + ox - 28, mid_y + oy - 20, 56, 40),
            "shake_timer": 0,
        })

    sw2 = {"kind": "switch", "rect": pygame.Rect(mid_x + 35, mid_y - 38, 76, 76), "on": False, "shake_timer": 0}
    sw4 = {"kind": "switch", "rect": pygame.Rect(mid_x + 55, mid_y - 38, 76, 76), "on": False, "shake_timer": 0}
    S(2).props.append(sw2)
    S(4).props.append(sw4)

    roomba_w, roomba_h = 76, 76

    def door_guard_pos(direction):
        offsets = {
            "west":  (cx + 42,                  mid_y - roomba_h // 2),
            "east":  (cx + cw - 42 - roomba_w,  mid_y - roomba_h // 2),
            "north": (mid_x - roomba_w // 2,    cy + 42),
            "south": (mid_x - roomba_w // 2,    cy + ch - 42 - roomba_h),
        }
        return offsets[direction]

    r1x, r1y = door_guard_pos(r1_dir)
    r2x, r2y = door_guard_pos(r2_dir)

    airlock_park_pos = (mid_x + 74, mid_y + 64)

    roomba_checkpoint_2_classes = {
        "standard": {
            "INITIAL":          "BEEP-BOOP! AIRLOCK CORRIDOR RESTRICTED PER CORPORATE DIRECTIVE 404. PRESENT PERMISSION SLIP.",
            "PENDING":          "SCANNING... COMBINE FORMAL PURPLE CRAYON + PAPER IN FOLDER [R] FOR A PERMISSION SLIP.",
            "TRADE":            "BEEP! SLIP LOGGED AND ARCHIVED. MOVING ASIDE—AIRLOCK ACCESS GRANTED!",
            "SOLD_OUT":         "ACTIVATE BOTH STATION SWITCHES TO POWER THE AIRLOCK TO THE TERRARIUM.",
            "CONVINCE_SUCCESS": "OVERRIDE ACCEPTED. FILING INCIDENT REPORT AS 'VERBAL AUTHORIZATION'. PROCEED.",
            "CONVINCE_FAIL":    "VIOLATION! ATTEMPTED SOCIAL ENGINEERING LOGGED WITH HR. PRESENT PERMISSION SLIP.",
            "POUNCE":           "CRITICAL HARDWARE DAMAGE! REPORTING TO CORPORATE—!",
        },
        "wizard": {
            "INITIAL":          "BEEP-BOOP! ARCANE EXEMPTIONS DO NOT APPLY TO AIRLOCK SECURITY. PRESENT PERMISSION SLIP.",
            "PENDING":          "SCANNING... COMBINE FORMAL PURPLE CRAYON + PAPER IN FOLDER [R].",
            "TRADE":            "BEEP! SLIP VERIFIED. MOVING ASIDE—AIRLOCK ACCESS GRANTED!",
            "SOLD_OUT":         "POWER BOTH SWITCHES TO CYCLE THE AIRLOCK.",
            "CONVINCE_SUCCESS": "BEEP-BOOP... COGNITIVE INHIBITOR BYPASSED. GRANTING TEMPORARY CLEARANCE.",
            "CONVINCE_FAIL":    "MAGIC IS AGAINST COMPANY POLICY. PRESENT PERMISSION SLIP.",
            "POUNCE":           "THERMAL OVERLOAD! SYSTEM SHUTDOWN—!",
        },
        "starburst": {
            "INITIAL":          "BEEP-BOOP! FELINE UNIT AT AIRLOCK CHECKPOINT. PRESENT PERMISSION SLIP.",
            "PENDING":          "SCANNING... COMBINE FORMAL PURPLE CRAYON + PAPER FOR PERMISSION SLIP.",
            "TRADE":            "BEEP! SLIP VERIFIED. MOVING ASIDE—AIRLOCK ACCESS GRANTED!",
            "SOLD_OUT":         "SAFE TRAVELS, FELINE UNIT.",
            "CONVINCE_SUCCESS": "BZZT... OBSTRUCTION BY CUTE UNIT... UNABLE TO ENFORCE POLICY. PASS.",
            "CONVINCE_FAIL":    "CUTENESS IS NOT AN APPROVED EXEMPTION FORM. PRESENT PERMISSION SLIP.",
            "POUNCE":           "SENSORS JAMMED BY FUR! BZZT—!",
        },
        "devil": {
            "INITIAL":          "BEEP-BOOP! HIGH-RISK ENTITY AT AIRLOCK. PRESENT PERMISSION SLIP IMMEDIATELY.",
            "PENDING":          "SCANNING... COMBINE FORMAL PURPLE CRAYON + PAPER FOR PERMISSION SLIP.",
            "TRADE":            "BEEP! SLIP LOGGED. MOVING ASIDE—AIRLOCK ACCESS GRANTED!",
            "SOLD_OUT":         "COMPLIANCE VERIFIED.",
            "CONVINCE_SUCCESS": "BEEP! UPPER MANAGEMENT SIGNATURE DETECTED. AIRLOCK ACCESS GRANTED.",
            "CONVINCE_FAIL":    "UNAUTHORIZED CONTRACT REJECTED. PRESENT PERMISSION SLIP.",
            "POUNCE":           "HULL BREACH! MAYDAY—!",
        },
        "sheriff": {
            "INITIAL":          "BEEP-BOOP! AIRLOCK CORRIDOR RESTRICTED. PRESENT PERMISSION SLIP.",
            "PENDING":          "SCANNING... COMBINE FORMAL PURPLE CRAYON + PAPER FOR PERMISSION SLIP.",
            "TRADE":            "BEEP! SLIP VERIFIED. MOVING ASIDE—AIRLOCK ACCESS GRANTED!",
            "SOLD_OUT":         "SECTOR SECURED, OFFICER.",
            "CONVINCE_SUCCESS": "BEEP! SHERIFF AUTHORITY RECOGNIZED. PERMISSION SLIP WAIVED—PATH CLEARED!",
            "CONVINCE_FAIL":    "JURISDICTION UNVERIFIED. PRESENT PERMISSION SLIP.",
            "POUNCE":           "OFFICER-INVOLVED COLLISION! BZZT—!",
        },
        "plant": {
            "INITIAL":          "BEEP-BOOP! BOTANICAL ENTITY AT AIRLOCK. PRESENT PERMISSION SLIP.",
            "PENDING":          "SCANNING... COMBINE FORMAL PURPLE CRAYON + PAPER FOR PERMISSION SLIP.",
            "TRADE":            "BEEP! SLIP VERIFIED. MOVING ASIDE—AIRLOCK ACCESS GRANTED!",
            "SOLD_OUT":         "STERILE ZONE MAINTAINED.",
            "CONVINCE_SUCCESS": "BEEP! 'GREEN INITIATIVE' APPROVED BY SUSTAINABILITY BOARD. PROCEED.",
            "CONVINCE_FAIL":    "UNAUTHORIZED BOTANICALS. PRESENT PERMISSION SLIP.",
            "POUNCE":           "ROOT INTRUSION IN CHASSIS! BZZT—!",
        },
        "douchebag": {
            "INITIAL":          "BEEP-BOOP! UNIFORM VIOLATION NOTED. PRESENT PERMISSION SLIP FOR AIRLOCK ACCESS.",
            "PENDING":          "SCANNING... COMBINE FORMAL PURPLE CRAYON + PAPER FOR PERMISSION SLIP.",
            "TRADE":            "BEEP! SLIP VERIFIED. DO NOT LOITER IN THE AIRLOCK.",
            "SOLD_OUT":         "MOVE ALONG.",
            "CONVINCE_SUCCESS": "BZZT... SYSTEM MALFUNCTION... OPENING AIRLOCK...",
            "CONVINCE_FAIL":    "FOREIGN SUBSTANCE DETECTED. INCIDENT REPORTED TO SECURITY.",
            "POUNCE":           "AUDIO BUFFER OVERFLOW! TERMINATING—!",
        },
    }

    roomba = {
        "name": "Station Roomba",
        "species": "roomba",
        "mood": "stern",
        "rect": pygame.Rect(r1x, r1y, roomba_w, roomba_h),
        "alive": True,
        "state": "INITIAL",
        "req_item": "Filled-out ID",
        "unlocks_gate": r1_dir,
        "move_to_room": S(2),
        "move_to_pos": (r2x, r2y),
        "next_req_item": "Permission Slip",
        "next_unlocks_gate": r2_dir,
        "final_move_to_room": S(1),
        "final_move_to_pos": airlock_park_pos,
        "sheriff_bypassed": False,
        "next_dialogue": roomba_checkpoint_2_classes["standard"],
        "next_class_dialogue": roomba_checkpoint_2_classes,
        "shake_timer": 0,
        "fish_bowls": [],
        "dialogue": {
            "INITIAL":          "BZZT! UNAUTHORIZED PERSONNEL. PER CORPORATE DIRECTIVE 404, PRESENT A FILLED-OUT ID BADGE.",
            "PENDING":          "COMPLIANCE REQUIRED. COMBINE BLANK ID + PURPLE CRAYON IN FOLDER [R].",
            "TRADE":            "BEEP! CREDENTIALS LOGGED AND ARCHIVED. PROCEEDING TO AIRLOCK CHECKPOINT.",
            "SOLD_OUT":         "SANITIZATION PROTOCOL COMPLETE. HAVE A PRODUCTIVE SHIFT.",
            "CONVINCE_SUCCESS": "OVERRIDE ACCEPTED. FILING INCIDENT REPORT AS 'VERBAL AUTHORIZATION'. PROCEED.",
            "CONVINCE_FAIL":    "VIOLATION! ATTEMPTED SOCIAL ENGINEERING LOGGED WITH HR. PRESENT FILLED-OUT ID.",
            "POUNCE":           "CRITICAL HARDWARE DAMAGE! REPORTING TO CORPORATE—!",
        },
        "class_dialogue": {
            "standard": {
                "INITIAL":          "BZZT! UNAUTHORIZED PERSONNEL. PER CORPORATE DIRECTIVE 404, PRESENT A FILLED-OUT ID BADGE.",
                "PENDING":          "COMPLIANCE REQUIRED. COMBINE BLANK ID + PURPLE CRAYON IN FOLDER [R].",
                "TRADE":            "BEEP! CREDENTIALS LOGGED AND ARCHIVED. PROCEEDING TO AIRLOCK CHECKPOINT.",
                "SOLD_OUT":         "SANITIZATION PROTOCOL COMPLETE. HAVE A PRODUCTIVE SHIFT.",
                "CONVINCE_SUCCESS": "OVERRIDE ACCEPTED. FILING INCIDENT REPORT AS 'VERBAL AUTHORIZATION'. PROCEED.",
                "CONVINCE_FAIL":    "VIOLATION! ATTEMPTED SOCIAL ENGINEERING LOGGED WITH HR. PRESENT FILLED-OUT ID.",
                "POUNCE":           "CRITICAL HARDWARE DAMAGE! REPORTING TO CORPORATE—!",
            },
            "wizard": {
                "INITIAL":          "BZZT! POINTED HEADWEAR VIOLATES UNIFORM CODE. PRESENT FILLED-OUT ID BADGE IMMEDIATELY.",
                "PENDING":          "ARCANE CREDENTIALS ARE NOT RECOGNIZED BY HR. SUBMIT FILLED-OUT ID.",
                "TRADE":            "BEEP! ID VERIFIED. IGNORING NON-STANDARD ROBE ATTIRE.",
                "SOLD_OUT":         "CORRIDOR CLEAR. NO CASTING IN THE HALLWAY.",
                "CONVINCE_SUCCESS": "BEEP-BOOP... COGNITIVE INHIBITOR BYPASSED. GRANTING TEMPORARY CLEARANCE.",
                "CONVINCE_FAIL":    "MAGIC IS AGAINST COMPANY POLICY. REPORT TO DESK FOR BLANK ID.",
                "POUNCE":           "THERMAL OVERLOAD! SYSTEM SHUTDOWN—!",
            },
            "starburst": {
                "INITIAL":          "BZZT! EXCESSIVE SHEDDING HAZARD DETECTED. PRESENT FILLED-OUT ID BADGE.",
                "PENDING":          "BIOLOGICAL FLUFF OBSTRUCTING SENSORS. SUBMIT FILLED-OUT ID.",
                "TRADE":            "BEEP! ID ACCEPTED. DEPLOYING EXTRA LINT ROLLERS.",
                "SOLD_OUT":         "HALLWAY VACUUMED. PROCEED, FELINE UNIT.",
                "CONVINCE_SUCCESS": "BZZT... OBSTRUCTION BY CUTE UNIT... UNABLE TO ENFORCE POLICY. PASS.",
                "CONVINCE_FAIL":    "CUTENESS IS NOT AN APPROVED EXEMPTION FORM. PRESENT FILLED-OUT ID.",
                "POUNCE":           "SENSORS JAMMED BY FUR! BZZT—!",
            },
            "devil": {
                "INITIAL":          "BZZT! HOSTILE ENTITY DETECTED. PRESENT FILLED-OUT ID OR BE ESCORTED BY SECURITY.",
                "PENDING":          "INFRACTIONS ACCUMULATING. SUBMIT FILLED-OUT ID BADGE.",
                "TRADE":            "BEEP! PAPERWORK IN ORDER. CLEARANCE GRANTED.",
                "SOLD_OUT":         "COMPLIANCE VERIFIED.",
                "CONVINCE_SUCCESS": "BEEP! UPPER MANAGEMENT SIGNATURE DETECTED. AIRLOCK ACCESS GRANTED.",
                "CONVINCE_FAIL":    "UNAUTHORIZED CONTRACT REJECTED. PRESENT FILLED-OUT ID.",
                "POUNCE":           "HULL BREACH! MAYDAY—!",
            },
            "sheriff": {
                "INITIAL":          "BZZT! STATE YOUR JURISDICTION. PRESENT FILLED-OUT ID BADGE FOR STATION ENTRY.",
                "PENDING":          "AWAITING OFFICIAL DOCUMENTATION. SUBMIT FILLED-OUT ID.",
                "TRADE":            "BEEP! ID VERIFIED. MOVING TO AIRLOCK SECTOR.",
                "SOLD_OUT":         "SECTOR SECURED, OFFICER.",
                "CONVINCE_SUCCESS": "BEEP! SHERIFF AUTHORITY RECOGNIZED. PERMISSION SLIP WAIVED—PATH CLEARED!",
                "CONVINCE_FAIL":    "JURISDICTION UNVERIFIED. PRESENT FILLED-OUT ID.",
                "POUNCE":           "OFFICER-INVOLVED COLLISION! BZZT—!",
            },
            "plant": {
                "INITIAL":          "BZZT! ORGANIC MATTER DETECTED IN STERILE CORRIDOR. PRESENT FILLED-OUT ID.",
                "PENDING":          "PHOTOSYNTHESIS BREAKS ARE UNPAID. SUBMIT FILLED-OUT ID BADGE.",
                "TRADE":            "BEEP! CREDENTIALS VERIFIED. SWEEPING UP LEAVES.",
                "SOLD_OUT":         "STERILE ZONE MAINTAINED.",
                "CONVINCE_SUCCESS": "BEEP! 'GREEN INITIATIVE' APPROVED BY SUSTAINABILITY BOARD. PROCEED.",
                "CONVINCE_FAIL":    "UNAUTHORIZED BOTANICALS. PRESENT FILLED-OUT ID.",
                "POUNCE":           "ROOT INTRUSION IN CHASSIS! BZZT—!",
            },
            "douchebag": {
                "INITIAL":          "BZZT! DRESS CODE VIOLATION: BACKWARDS CAP. PRESENT FILLED-OUT ID BADGE.",
                "PENDING":          "DISRUPTIVE BEHAVIOR LOGGED. SUBMIT FILLED-OUT ID.",
                "TRADE":            "BEEP! ID VALID. DO NOT LOITER IN THE AIRLOCK.",
                "SOLD_OUT":         "MOVE ALONG.",
                "CONVINCE_SUCCESS": "BZZT... SYSTEM MALFUNCTION... OPENING GATE...",
                "CONVINCE_FAIL":    "FOREIGN SUBSTANCE DETECTED. INCIDENT REPORTED TO SECURITY.",
                "POUNCE":           "AUDIO BUFFER OVERFLOW! TERMINATING—!",
            },
        },
    }
    S(9).npcs.append(roomba)

    # Space Airlock exit
    exit_prop = {
        "kind": "airlock",
        "rect": pygame.Rect(mid_x - 46, mid_y - 46, 92, 92),
        "primed": False,
        "occupied": False,
        "shake_timer": 0,
    }
    S(1).props.append(exit_prop)

    return rooms, S(9), [sw2, sw4], exit_prop