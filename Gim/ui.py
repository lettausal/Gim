import pygame
import json
import os
import math

CREDITS_ENTRIES = [
    ("TITLE", "GIM.", "A Cozy Cat Adventure"),
    ("SPACER", "", ""),
    ("ROLE", "GAME DESIGN", ["Sal Lettau"]),
    ("ROLE", "STORY DESIGN", ["Fara Hulst", "Sal Lettau"]),
    ("ROLE", "PROGRAMMER", ["Sal Lettau"]),
    ("ROLE", "COMPOSITION", ["Sal Lettau"]),
    ("ROLE", "GRAPHIC DESIGN", [
        "Leigh Weeks",
        "Noah Shiloh Silbert",
        "Eddie Nickels",
        "Fara Hulst",
        "Acadia Dunn",
        "Sal Lettau",
    ]),
    ("ROLE", "INSPIRATION", ["The one and only Starburst"]),
    ("SPACER", "", ""),
    ("TITLE", "THANK YOU FOR PLAYING!", "Gim & Gom"),
]

def draw_star(screen, center, outer_r, state="empty", border_col=(92, 54, 38)):
    cx, cy = center
    inner_r = outer_r * 0.44
    pts = []
    for i in range(10):
        angle = -math.pi / 2 + i * (math.pi / 5)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))

    if state == "positive":
        fill_col = (255, 208, 72)
    elif state == "negative":
        fill_col = (32, 30, 36)
    else:
        fill_col = (242, 234, 218)

    pygame.draw.polygon(screen, fill_col, pts)
    pygame.draw.polygon(screen, border_col, pts, width=2)

def draw_star_row(screen, start_x, center_y, reputation, max_stars=4, radius=11, spacing=28):
    rep = max(-max_stars, min(max_stars, int(reputation)))
    for i in range(max_stars):
        if rep > 0 and i < rep:
            st = "positive"
        elif rep < 0 and i < abs(rep):
            st = "negative"
        else:
            st = "empty"
        draw_star(screen, (start_x + i * spacing, center_y), radius, state=st)

def draw_rounded_card(screen, rect, fill_col, border_col=(92, 54, 38), shadow_col=(48, 32, 28), radius=24, border_w=4):
    pygame.draw.rect(screen, shadow_col, rect.move(0, 7), border_radius=radius)
    pygame.draw.rect(screen, fill_col, rect, border_radius=radius)
    inner = pygame.Rect(rect.x + 8, rect.y + 6, rect.width - 16, 12)
    hi = tuple(min(255, c + 16) for c in fill_col)
    pygame.draw.rect(screen, hi, inner, border_radius=6)
    pygame.draw.rect(screen, border_col, rect, width=border_w, border_radius=radius)

def draw_chunky_button(screen, rect, label, font, hovered=False, disabled=False, base_col=(255, 168, 184), radius=22, focused=False):
    if disabled:
        fill = (210, 202, 195)
        border = (145, 135, 128)
        txt_col = (140, 132, 125)
        y_off = 0
        b_width = 4
    elif hovered or focused:
        fill = tuple(min(255, c + 18) for c in base_col)
        border = (45, 125, 215) if focused else (92, 54, 38)
        txt_col = (72, 38, 24)
        y_off = -2
        b_width = 5 if focused else 4
    else:
        fill = base_col
        border = (92, 54, 38)
        txt_col = (72, 38, 24)
        y_off = 0
        b_width = 4

    btn_rect = rect.move(0, y_off)
    pygame.draw.rect(screen, (65, 42, 34), rect.move(0, 6), border_radius=radius)
    pygame.draw.rect(screen, fill, btn_rect, border_radius=radius)

    if not disabled:
        gloss = pygame.Rect(btn_rect.x + 10, btn_rect.y + 6, btn_rect.width - 20, 10)
        hi = tuple(min(255, c + 24) for c in fill)
        pygame.draw.rect(screen, hi, gloss, border_radius=5)

    pygame.draw.rect(screen, border, btn_rect, width=b_width, border_radius=radius)
    txt = font.render(label, True, txt_col)
    screen.blit(txt, (btn_rect.centerx - txt.get_width() // 2, btn_rect.centery - txt.get_height() // 2))

def draw_corner_quest_banner(screen, small_font, quest_title, quest_step):
    w = 248
    h = 58
    rect = pygame.Rect(960 - w - 16, 46, w, h)
    draw_rounded_card(screen, rect, (255, 246, 228), radius=14, border_w=3)

    badge = pygame.Rect(rect.x + 10, rect.y + 7, 74, 18)
    pygame.draw.rect(screen, (255, 212, 118), badge, border_radius=6)
    b_txt = small_font.render("QUEST [Q]", True, (72, 38, 24))
    screen.blit(b_txt, (badge.centerx - b_txt.get_width() // 2, badge.centery - b_txt.get_height() // 2))

    t_txt = small_font.render(quest_title[:24], True, (150, 72, 38))
    screen.blit(t_txt, (badge.right + 8, rect.y + 7))

    s_txt = small_font.render(quest_step[:30], True, (65, 40, 22))
    screen.blit(s_txt, (rect.x + 12, rect.y + 30))

def draw_scrolling_credits_modal(screen, font, title_font, scroll_y):
    overlay = pygame.Surface((960, 720), pygame.SRCALPHA)
    overlay.fill((36, 24, 20, 185))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(175, 76, 610, 568)
    draw_rounded_card(screen, panel, (255, 246, 228), radius=28)

    hdr_box = pygame.Rect(panel.centerx - 130, panel.top + 16, 260, 44)
    pygame.draw.rect(screen, (255, 212, 118), hdr_box, border_radius=16)
    pygame.draw.rect(screen, (92, 54, 38), hdr_box, width=3, border_radius=16)
    hdr = title_font.render("CREDITS", True, (72, 38, 24))
    screen.blit(hdr, (hdr_box.centerx - hdr.get_width() // 2, hdr_box.centery - hdr.get_height() // 2))

    viewport = pygame.Rect(panel.left + 26, panel.top + 74, panel.width - 52, panel.height - 148)
    pygame.draw.rect(screen, (250, 236, 206), viewport, border_radius=18)
    pygame.draw.rect(screen, (92, 54, 38), viewport, width=2, border_radius=18)

    prev_clip = screen.get_clip()
    screen.set_clip(viewport)

    y = viewport.bottom - scroll_y
    start_y = y

    for kind, heading, payload in CREDITS_ENTRIES:
        if kind == "SPACER":
            y += 28
            continue

        if kind == "TITLE":
            t_surf = title_font.render(heading, True, (165, 78, 42))
            s_surf = font.render(payload, True, (72, 38, 24))
            if viewport.top - 50 <= y <= viewport.bottom + 50:
                screen.blit(t_surf, (viewport.centerx - t_surf.get_width() // 2, y))
            y += t_surf.get_height() + 6
            if viewport.top - 50 <= y <= viewport.bottom + 50:
                screen.blit(s_surf, (viewport.centerx - s_surf.get_width() // 2, y))
            y += s_surf.get_height() + 34

        elif kind == "ROLE":
            r_surf = font.render(heading, True, (165, 78, 42))
            if viewport.top - 40 <= y <= viewport.bottom + 40:
                screen.blit(r_surf, (viewport.centerx - r_surf.get_width() // 2, y))
            y += r_surf.get_height() + 6

            for person in payload:
                p_surf = font.render(person, True, (65, 40, 22))
                if viewport.top - 40 <= y <= viewport.bottom + 40:
                    screen.blit(p_surf, (viewport.centerx - p_surf.get_width() // 2, y))
                y += p_surf.get_height() + 6

            y += 22

    total_h = y - start_y
    screen.set_clip(prev_clip)

    close_btn = pygame.Rect(panel.centerx - 95, panel.bottom - 58, 190, 44)
    draw_chunky_button(
        screen,
        close_btn,
        "Back [ESC]",
        font,
        hovered=close_btn.collidepoint(pygame.mouse.get_pos()),
        base_col=(255, 178, 192),
        radius=18,
    )
    return close_btn, total_h + viewport.height

def draw_controls_modal(screen, font, title_font):
    overlay = pygame.Surface((960, 720), pygame.SRCALPHA)
    overlay.fill((45, 30, 25, 155))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(190, 95, 580, 530)
    draw_rounded_card(screen, panel, (255, 246, 228), radius=28)

    hdr_box = pygame.Rect(panel.centerx - 130, panel.top + 18, 260, 46)
    pygame.draw.rect(screen, (255, 212, 118), hdr_box, border_radius=16)
    pygame.draw.rect(screen, (92, 54, 38), hdr_box, width=3, border_radius=16)
    hdr = title_font.render("CONTROLS", True, (72, 38, 24))
    screen.blit(hdr, (hdr_box.centerx - hdr.get_width() // 2, hdr_box.centery - hdr.get_height() // 2))

    rows = [
        ("W / A / S / D",   "Move"),
        ("E",               "Interact"),
        ("R + Arrow Keys",  "Open folder / combine items"),
        ("Q",               "Open quest log"),
        ("C",               "Reset fur color back to white"),
        ("1-4 / Click",     "Select interaction action"),
        ("F11",             "Toggle fullscreen / windowed"),
        ("ESC",             "Pause menu / close open window"),
    ]
    y = panel.top + 80
    for key_lbl, desc in rows:
        badge = pygame.Rect(panel.left + 28, y - 4, 165, 30)
        pygame.draw.rect(screen, (176, 232, 204), badge, border_radius=12)
        pygame.draw.rect(screen, (92, 54, 38), badge, width=3, border_radius=12)
        kt = font.render(key_lbl, True, (55, 35, 24))
        screen.blit(kt, (badge.centerx - kt.get_width() // 2, badge.centery - kt.get_height() // 2))
        screen.blit(font.render(desc, True, (72, 42, 28)), (panel.left + 208, y + 1))
        y += 42

    close_btn = pygame.Rect(panel.centerx - 95, panel.bottom - 58, 190, 44)
    draw_chunky_button(screen, close_btn, "Back [ESC]", font, hovered=close_btn.collidepoint(pygame.mouse.get_pos()), base_col=(255, 178, 192), radius=18)
    return close_btn

def draw_volume_modal(screen, font, title_font, volume):
    overlay = pygame.Surface((960, 720), pygame.SRCALPHA)
    overlay.fill((45, 30, 25, 155))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(235, 210, 490, 300)
    draw_rounded_card(screen, panel, (255, 246, 228), radius=28)

    hdr_box = pygame.Rect(panel.centerx - 125, panel.top + 18, 250, 46)
    pygame.draw.rect(screen, (186, 224, 255), hdr_box, border_radius=16)
    pygame.draw.rect(screen, (92, 54, 38), hdr_box, width=3, border_radius=16)
    hdr = title_font.render("VOLUME", True, (72, 38, 24))
    screen.blit(hdr, (hdr_box.centerx - hdr.get_width() // 2, hdr_box.centery - hdr.get_height() // 2))

    pct_txt = font.render(f"Music Volume: {int(round(volume * 100))}%", True, (72, 42, 28))
    screen.blit(pct_txt, (panel.centerx - pct_txt.get_width() // 2, panel.top + 92))

    track_rect = pygame.Rect(panel.left + 55, panel.top + 142, panel.width - 110, 18)
    pygame.draw.rect(screen, (225, 212, 195), track_rect, border_radius=9)
    fill_w = int(track_rect.width * volume)
    if fill_w > 0:
        pygame.draw.rect(screen, (145, 226, 178), (track_rect.x, track_rect.y, fill_w, track_rect.height), border_radius=9)
    pygame.draw.rect(screen, (92, 54, 38), track_rect, width=3, border_radius=9)

    knob_x = track_rect.x + fill_w
    knob_rect = pygame.Rect(knob_x - 14, track_rect.centery - 14, 28, 28)
    pygame.draw.rect(screen, (255, 206, 102), knob_rect, border_radius=10)
    pygame.draw.rect(screen, (92, 54, 38), knob_rect, width=3, border_radius=10)

    close_btn = pygame.Rect(panel.centerx - 95, panel.bottom - 62, 190, 44)
    draw_chunky_button(screen, close_btn, "Done [ESC]", font, hovered=close_btn.collidepoint(pygame.mouse.get_pos()), base_col=(176, 232, 204), radius=18)
    return track_rect, close_btn

def draw_save_load_modal(screen, font, title_font, mode, slot_rect_fn, status_msg=""):
    overlay = pygame.Surface((960, 720), pygame.SRCALPHA)
    overlay.fill((45, 30, 25, 155))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(205, 140, 550, 440)
    draw_rounded_card(screen, panel, (255, 246, 228), radius=28)

    heading = "SAVE GAME" if mode == "SAVE" else "LOAD SAVE"
    hdr_box = pygame.Rect(panel.centerx - 135, panel.top + 18, 270, 46)
    pygame.draw.rect(screen, (255, 212, 118), hdr_box, border_radius=16)
    pygame.draw.rect(screen, (92, 54, 38), hdr_box, width=3, border_radius=16)
    hdr = title_font.render(heading, True, (72, 38, 24))
    screen.blit(hdr, (hdr_box.centerx - hdr.get_width() // 2, hdr_box.centery - hdr.get_height() // 2))

    mouse_pos = pygame.mouse.get_pos()
    slot_cols = [(255, 196, 208), (188, 228, 255), (186, 236, 204)]
    for slot_num in (1, 2, 3):
        r = slot_rect_fn(slot_num)
        path = f"save_slot_{slot_num}.json"
        has_save = False
        if os.path.exists(path):
            try:
                with open(path, "r") as f:
                    meta = json.load(f)
                stage_lbl = meta.get("stage", "ocean").replace("_", " ").title()
                info = f"Slot {slot_num}: {stage_lbl} - {meta.get('room_name', 'Saved')}"
                stars = meta.get("reputation", 0)
                has_save = True
            except Exception:
                info = f"Slot {slot_num}: Corrupted Save"
                stars = 0
        else:
            info = f"Slot {slot_num}: [ Empty Slot ]"
            stars = 0

        draw_chunky_button(screen, r, "" if has_save else info, font, hovered=r.collidepoint(mouse_pos), base_col=slot_cols[slot_num - 1], radius=18)
        if has_save:
            lbl = font.render(info, True, (72, 38, 24))
            screen.blit(lbl, (r.x + 20, r.centery - lbl.get_height() // 2))
            draw_star_row(screen, r.right - 105, r.centery, stars, max_stars=4, radius=8, spacing=20)

    if status_msg:
        msg_s = font.render(status_msg, True, (180, 65, 55))
        screen.blit(msg_s, (panel.centerx - msg_s.get_width() // 2, panel.bottom - 92))

    back_btn = pygame.Rect(panel.centerx - 95, panel.bottom - 58, 190, 44)
    draw_chunky_button(screen, back_btn, "Back [ESC]", font, hovered=back_btn.collidepoint(mouse_pos), base_col=(245, 226, 185), radius=18)
    return back_btn

def draw_quest_modal(screen, font, title_font, quests):
    overlay = pygame.Surface((960, 720), pygame.SRCALPHA)
    overlay.fill((45, 30, 25, 155))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(190, 120, 580, 480)
    draw_rounded_card(screen, panel, (255, 246, 228), radius=28)

    hdr_box = pygame.Rect(panel.centerx - 135, panel.top + 18, 270, 46)
    pygame.draw.rect(screen, (255, 212, 118), hdr_box, border_radius=16)
    pygame.draw.rect(screen, (92, 54, 38), hdr_box, width=3, border_radius=16)
    hdr = title_font.render("QUEST LOG", True, (72, 38, 24))
    screen.blit(hdr, (hdr_box.centerx - hdr.get_width() // 2, hdr_box.centery - hdr.get_height() // 2))

    if not quests:
        empty = font.render("No active quests yet. Talk to locals to see what they need!", True, (125, 95, 65))
        screen.blit(empty, (panel.centerx - empty.get_width() // 2, panel.centery - 10))
    else:
        y = panel.top + 88
        for q in quests[:6]:
            card = pygame.Rect(panel.left + 32, y, panel.width - 64, 54)
            done = q.get("done", False)
            bg = (214, 244, 218) if done else (255, 236, 196)
            pygame.draw.rect(screen, bg, card, border_radius=14)
            pygame.draw.rect(screen, (92, 54, 38), card, width=3, border_radius=14)
            tag = "[DONE]" if done else "[ACTIVE]"
            t_col = (42, 138, 82) if done else (180, 82, 42)
            screen.blit(font.render(f"{q['title']} - {q['desc']}", True, (65, 40, 22)), (card.x + 14, card.centery - 11))
            t_s = font.render(tag, True, t_col)
            screen.blit(t_s, (card.right - t_s.get_width() - 14, card.centery - 11))
            y += 64

    close_btn = pygame.Rect(panel.centerx - 95, panel.bottom - 58, 190, 44)
    draw_chunky_button(screen, close_btn, "Close [Q / ESC]", font, hovered=close_btn.collidepoint(pygame.mouse.get_pos()), base_col=(255, 178, 192), radius=18)
    return close_btn

class MainMenu:
    def __init__(self):
        self.subscreen = "MAIN"  # MAIN, LOAD, CONTROLS, VOLUME, CREDITS
        self.dragging_vol = False
        self.modal_msg = ""
        self.credits_scroll = 0.0

        self.buttons = {
            "NEW":        pygame.Rect(285, 272, 182, 98),
            "LOAD":       pygame.Rect(493, 272, 182, 98),
            "CONTROLS":   pygame.Rect(285, 384, 182, 98),
            "VOLUME":     pygame.Rect(493, 384, 182, 98),
            "CREDITS":    pygame.Rect(285, 496, 182, 54),
            "QUIT":       pygame.Rect(493, 496, 182, 54),
            "FULLSCREEN": pygame.Rect(285, 564, 390, 50),
        }

    def reset(self):
        self.subscreen = "MAIN"
        self.dragging_vol = False
        self.modal_msg = ""
        self.credits_scroll = 0.0

    def _slot_rect(self, slot_num):
        return pygame.Rect(240, 224 + (slot_num - 1) * 74, 480, 58)

    def handle_event(self, event, volume, is_fullscreen=False):
        if self.subscreen == "CONTROLS":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.subscreen = "MAIN"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                close_btn = pygame.Rect(480 - 95, 95 + 530 - 58, 190, 44)
                if close_btn.collidepoint(event.pos):
                    self.subscreen = "MAIN"
            return None, None, volume

        if self.subscreen == "CREDITS":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.subscreen = "MAIN"
            elif event.type == pygame.MOUSEWHEEL:
                self.credits_scroll = max(0.0, self.credits_scroll - event.y * 28.0)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                close_btn = pygame.Rect(480 - 95, 76 + 568 - 58, 190, 44)
                if close_btn.collidepoint(event.pos):
                    self.subscreen = "MAIN"
            return None, None, volume

        if self.subscreen == "VOLUME":
            track_rect = pygame.Rect(235 + 55, 210 + 142, 490 - 110, 18)
            close_btn = pygame.Rect(480 - 95, 210 + 300 - 62, 190, 44)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.subscreen = "MAIN"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if track_rect.inflate(16, 24).collidepoint(event.pos):
                    self.dragging_vol = True
                    volume = max(0.0, min(1.0, (event.pos[0] - track_rect.x) / track_rect.width))
                elif close_btn.collidepoint(event.pos):
                    self.subscreen = "MAIN"
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_vol = False
            elif event.type == pygame.MOUSEMOTION and self.dragging_vol:
                volume = max(0.0, min(1.0, (event.pos[0] - track_rect.x) / track_rect.width))
            return None, None, volume

        if self.subscreen == "LOAD":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.subscreen = "MAIN"
                self.modal_msg = ""
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                back_btn = pygame.Rect(480 - 95, 140 + 440 - 58, 190, 44)
                if back_btn.collidepoint(event.pos):
                    self.subscreen = "MAIN"
                    self.modal_msg = ""
                    return None, None, volume
                for slot_num in (1, 2, 3):
                    if self._slot_rect(slot_num).collidepoint(event.pos):
                        if os.path.exists(f"save_slot_{slot_num}.json"):
                            self.reset()
                            return "LOAD_SLOT", slot_num, volume
                        else:
                            self.modal_msg = f"Slot {slot_num} is empty!"
            return None, None, volume

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.buttons["NEW"].collidepoint(event.pos):
                self.reset()
                return "NEW_GAME", None, volume
            elif self.buttons["LOAD"].collidepoint(event.pos):
                self.modal_msg = ""
                self.subscreen = "LOAD"
            elif self.buttons["CONTROLS"].collidepoint(event.pos):
                self.subscreen = "CONTROLS"
            elif self.buttons["VOLUME"].collidepoint(event.pos):
                self.subscreen = "VOLUME"
            elif self.buttons["CREDITS"].collidepoint(event.pos):
                self.credits_scroll = 0.0
                self.subscreen = "CREDITS"
            elif self.buttons["QUIT"].collidepoint(event.pos):
                return "QUIT_GAME", None, volume
            elif self.buttons["FULLSCREEN"].collidepoint(event.pos):
                return "TOGGLE_FULLSCREEN", None, volume

        return None, None, volume

    def draw(self, screen, font, title_font, big_title_font, gim_preview, volume, time_ms, is_fullscreen=False):
        screen.fill((255, 241, 214))
        tile_cols = [(255, 232, 198), (255, 246, 228)]
        sq_size = 80
        drift = int((time_ms * 0.02) % sq_size)
        for gx in range(-sq_size + drift, 960 + sq_size, sq_size):
            for gy in range(-sq_size + drift, 720 + sq_size, sq_size):
                c = tile_cols[((gx // sq_size) + (gy // sq_size)) % 2]
                pygame.draw.rect(screen, c, (gx + 4, gy + 4, sq_size - 8, sq_size - 8), border_radius=18)

        deco_squares = [
            (pygame.Rect(42, 54, 110, 110),   (255, 186, 202)),
            (pygame.Rect(808, 64, 105, 105),  (178, 228, 255)),
            (pygame.Rect(48, 540, 116, 116),  (184, 236, 204)),
            (pygame.Rect(796, 535, 112, 112), (255, 216, 130)),
        ]
        for d_rect, d_col in deco_squares:
            draw_rounded_card(screen, d_rect, d_col, radius=26, border_w=4)

        title_card = pygame.Rect(265, 48, 430, 190)
        draw_rounded_card(screen, title_card, (255, 250, 240), radius=34, border_w=5)

        inner_ribbon = pygame.Rect(title_card.x + 18, title_card.y + 18, title_card.width - 36, title_card.height - 36)
        pygame.draw.rect(screen, (255, 222, 135), inner_ribbon, border_radius=24)
        pygame.draw.rect(screen, (92, 54, 38), inner_ribbon, width=3, border_radius=24)

        bob = int(math.sin(time_ms * 0.0045) * 6)
        if gim_preview:
            big_gim = pygame.transform.scale(gim_preview, (92, 92))
            screen.blit(big_gim, (inner_ribbon.left + 26, inner_ribbon.centery - 46 + bob))

        t_surf = big_title_font.render("GIM.", True, (72, 38, 24))
        screen.blit(t_surf, (inner_ribbon.centerx - t_surf.get_width() // 2 + 34, inner_ribbon.centery - t_surf.get_height() // 2))

        mouse_pos = pygame.mouse.get_pos()
        fs_label = "Display: Fullscreen [F11]" if is_fullscreen else "Display: Windowed [F11]"
        grid_items = [
            ("NEW",        "New Game",                          (166, 234, 194), 24),
            ("LOAD",       "Load Save",                         (176, 222, 255), 24),
            ("CONTROLS",   "Controls",                          (255, 216, 134), 24),
            ("VOLUME",     f"Volume {int(round(volume * 100))}%", (255, 184, 202), 24),
            ("CREDITS",    "Credits",                           (224, 198, 255), 18),
            ("QUIT",       "Quit Game",                         (255, 162, 174), 18),
            ("FULLSCREEN", fs_label,                            (196, 228, 255), 18),
        ]
        for key, text, col, rad in grid_items:
            r = self.buttons[key]
            draw_chunky_button(screen, r, text, font, hovered=r.collidepoint(mouse_pos), base_col=col, radius=rad)

        if self.subscreen == "CONTROLS":
            draw_controls_modal(screen, font, title_font)
        elif self.subscreen == "VOLUME":
            draw_volume_modal(screen, font, title_font, volume)
        elif self.subscreen == "LOAD":
            draw_save_load_modal(screen, font, title_font, "LOAD", self._slot_rect, self.modal_msg)
        elif self.subscreen == "CREDITS":
            self.credits_scroll += 0.95
            _, max_h = draw_scrolling_credits_modal(screen, font, title_font, self.credits_scroll)
            if self.credits_scroll > max_h:
                self.credits_scroll = 0.0

class PauseMenu:
    def __init__(self):
        self.subscreen = "MAIN"  # MAIN, SAVE, LOAD, CONTROLS, VOLUME
        self.dragging_vol = False
        self.feedback = ""
        self.modal_msg = ""

        cx = 480
        self.buttons = {
            "RESUME":     pygame.Rect(cx - 145, 182, 290, 36),
            "RESTART":    pygame.Rect(cx - 145, 225, 290, 36),
            "SAVE":       pygame.Rect(cx - 145, 268, 290, 36),
            "LOAD":       pygame.Rect(cx - 145, 311, 290, 36),
            "CONTROLS":   pygame.Rect(cx - 145, 354, 290, 36),
            "VOLUME":     pygame.Rect(cx - 145, 397, 290, 36),
            "FULLSCREEN": pygame.Rect(cx - 145, 440, 290, 36),
            "TITLE":      pygame.Rect(cx - 145, 483, 290, 36),
            "QUIT":       pygame.Rect(cx - 145, 526, 290, 36),
        }

    def reset(self):
        self.subscreen = "MAIN"
        self.dragging_vol = False
        self.feedback = ""
        self.modal_msg = ""

    def _slot_rect(self, slot_num):
        return pygame.Rect(240, 224 + (slot_num - 1) * 74, 480, 58)

    def handle_event(self, event, volume, is_fullscreen=False):
        if self.subscreen == "CONTROLS":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.subscreen = "MAIN"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                close_btn = pygame.Rect(480 - 95, 95 + 530 - 58, 190, 44)
                if close_btn.collidepoint(event.pos):
                    self.subscreen = "MAIN"
            return None, None, volume

        if self.subscreen == "VOLUME":
            track_rect = pygame.Rect(235 + 55, 210 + 142, 490 - 110, 18)
            close_btn = pygame.Rect(480 - 95, 210 + 300 - 62, 190, 44)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.subscreen = "MAIN"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if track_rect.inflate(16, 24).collidepoint(event.pos):
                    self.dragging_vol = True
                    volume = max(0.0, min(1.0, (event.pos[0] - track_rect.x) / track_rect.width))
                elif close_btn.collidepoint(event.pos):
                    self.subscreen = "MAIN"
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_vol = False
            elif event.type == pygame.MOUSEMOTION and self.dragging_vol:
                volume = max(0.0, min(1.0, (event.pos[0] - track_rect.x) / track_rect.width))
            return None, None, volume

        if self.subscreen in ("SAVE", "LOAD"):
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.subscreen = "MAIN"
                self.modal_msg = ""
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                back_btn = pygame.Rect(480 - 95, 140 + 440 - 58, 190, 44)
                if back_btn.collidepoint(event.pos):
                    self.subscreen = "MAIN"
                    self.modal_msg = ""
                    return None, None, volume
                for slot_num in (1, 2, 3):
                    if self._slot_rect(slot_num).collidepoint(event.pos):
                        if self.subscreen == "SAVE":
                            self.reset()
                            return "SAVE_SLOT", slot_num, volume
                        elif os.path.exists(f"save_slot_{slot_num}.json"):
                            self.reset()
                            return "LOAD_SLOT", slot_num, volume
                        else:
                            self.modal_msg = f"Slot {slot_num} is empty!"
            return None, None, volume

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.reset()
            return "RESUME", None, volume

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.buttons["RESUME"].collidepoint(event.pos):
                self.reset()
                return "RESUME", None, volume
            elif self.buttons["RESTART"].collidepoint(event.pos):
                self.reset()
                return "RESTART_LEVEL", None, volume
            elif self.buttons["SAVE"].collidepoint(event.pos):
                self.modal_msg = ""
                self.subscreen = "SAVE"
            elif self.buttons["LOAD"].collidepoint(event.pos):
                self.modal_msg = ""
                self.subscreen = "LOAD"
            elif self.buttons["CONTROLS"].collidepoint(event.pos):
                self.subscreen = "CONTROLS"
            elif self.buttons["VOLUME"].collidepoint(event.pos):
                self.subscreen = "VOLUME"
            elif self.buttons["FULLSCREEN"].collidepoint(event.pos):
                return "TOGGLE_FULLSCREEN", None, volume
            elif self.buttons["TITLE"].collidepoint(event.pos):
                self.reset()
                return "QUIT_TITLE", None, volume
            elif self.buttons["QUIT"].collidepoint(event.pos):
                return "QUIT_GAME", None, volume

        return None, None, volume

    def draw(self, screen, player, current_room, font, title_font, volume, is_fullscreen=False):
        dim = pygame.Surface((960, 720), pygame.SRCALPHA)
        dim.fill((45, 30, 25, 155))
        screen.blit(dim, (0, 0))

        panel = pygame.Rect(285, 72, 390, 576)
        draw_rounded_card(screen, panel, (255, 246, 228), radius=28)

        hdr = title_font.render("PAUSED", True, (72, 38, 24))
        screen.blit(hdr, (panel.centerx - hdr.get_width() // 2, panel.top + 12))

        room_name = current_room.name if current_room else "Adventure"
        room_lbl = font.render(room_name, True, (115, 72, 48))
        screen.blit(room_lbl, (panel.centerx - room_lbl.get_width() // 2, panel.top + 44))

        draw_star_row(screen, panel.centerx - 42, panel.top + 78, player["reputation"], max_stars=4, radius=10, spacing=28)

        mouse_pos = pygame.mouse.get_pos()
        fs_label = "Display: Fullscreen" if is_fullscreen else "Display: Windowed"
        labels = [
            ("RESUME",     "Resume Game",                        (166, 234, 194)),
            ("RESTART",    "Restart Level",                      (255, 206, 148)),
            ("SAVE",       "Save Game",                          (255, 218, 136)),
            ("LOAD",       "Load Save",                          (176, 222, 255)),
            ("CONTROLS",   "Controls",                           (255, 232, 168)),
            ("VOLUME",     f"Volume ({int(round(volume * 100))}%)", (224, 198, 255)),
            ("FULLSCREEN", fs_label,                             (196, 228, 255)),
            ("TITLE",      "Quit to Title",                      (255, 200, 164)),
            ("QUIT",       "Quit Game",                          (255, 162, 174)),
        ]
        for key, text, col in labels:
            r = self.buttons[key]
            draw_chunky_button(screen, r, text, font, hovered=r.collidepoint(mouse_pos), base_col=col, radius=15)

        if self.feedback:
            fb = font.render(self.feedback, True, (42, 138, 82))
            screen.blit(fb, (panel.centerx - fb.get_width() // 2, panel.bottom - 26))

        if self.subscreen == "CONTROLS":
            draw_controls_modal(screen, font, title_font)
        elif self.subscreen == "VOLUME":
            draw_volume_modal(screen, font, title_font, volume)
        elif self.subscreen in ("SAVE", "LOAD"):
            draw_save_load_modal(screen, font, title_font, self.subscreen, self._slot_rect, self.modal_msg)

class FolderInventory:
    MAX_ITEMS = 8
    KEY_ITEMS = {
        "Motivation", "Conch", "Charcuterie Board",
        "Cheese", "Crackers", "Fruit", "Ocean Key",
        "Sturdy Branch", "Stick Bundle", "Forest Key",
        "Special Grasses", "Green Wire Bundle", "Gom's Gift",
        "Formal Purple Crayon", "Filled-out ID",
        "Access Key", "Maintenance Key", "Utility Key", "Permission Slip",
    }

    RECIPES = {
        frozenset(("Green Crayon", "Paper")): "Motivation",
        frozenset(("Purple Crayon", "Blank ID")): "Filled-out ID",
        frozenset(("Purple Crayon", "Blank ID", "Paper")): "Filled-out ID",
        frozenset(("Purple Crayon", "Paper")): "Note Sheet",
        frozenset(("Note Sheet", "Blank ID")): "Filled-out ID",
        frozenset(("Formal Purple Crayon", "Paper")): "Permission Slip",
        frozenset(("Cheese", "Crackers", "Fruit")): "Charcuterie Board",
        frozenset(("Loose Wire", "Conch", "Special Grasses")): "Gom's Gift",
        frozenset(("Green Wire Bundle", "Conch", "Special Grasses")): "Gom's Gift",
    }

    def __init__(self):
        self.rect = pygame.Rect(180, 95, 600, 540)
        self.selected_idx = 0
        self.action_idx = 0  # 0 = Hold/Put Away, 1 = Combine, 2 = Discard
        self.combine_indices = []
        self.feedback = ""

    def _clamp_selection(self, player):
        if not player["items"]:
            self.selected_idx = 0
            self.combine_indices = []
        else:
            self.selected_idx = max(0, min(self.selected_idx, len(player["items"]) - 1))
            self.combine_indices = [i for i in self.combine_indices if 0 <= i < len(player["items"])]

    def _finish_craft(self, player, indices, result):
        for remove_idx in sorted(indices, reverse=True):
            removed = player["items"].pop(remove_idx)
            if player["active_item"] == removed:
                player["active_item"] = None
        player["items"].append(result)
        self.combine_indices = []
        self._clamp_selection(player)
        self.feedback = f"Combined into {result}!"
        return result

    def _toggle_combine_index(self, player, idx):
        if idx in self.combine_indices:
            self.combine_indices.remove(idx)
            self.feedback = "Removed from combine selection." if self.combine_indices else "Combine cancelled."
            return None

        if len(self.combine_indices) >= 3:
            self.combine_indices = []
            self.feedback = "Max 3 items per combine. Selection reset."
            return None

        self.combine_indices.append(idx)
        chosen_items = [player["items"][i] for i in self.combine_indices]

        if len(chosen_items) == 2:
            if all(item == "Big Stick" for item in chosen_items):
                self.feedback = "Selected 2 Big Sticks — pick a 3rd Big Stick!"
                return None
            res2 = self.RECIPES.get(frozenset(chosen_items))
            if res2:
                return self._finish_craft(player, self.combine_indices, res2)
            chosen_set = frozenset(chosen_items)
            has_3_item_potential = any(
                len(k) == 3 and chosen_set.issubset(k) for k in self.RECIPES
            )
            if has_3_item_potential:
                self.feedback = f"Selected {' + '.join(chosen_items)} — pick a 3rd item!"
                return None
            self.combine_indices = []
            self.feedback = f"Can't combine {' + '.join(chosen_items)}."
            return None

        if len(chosen_items) == 3:
            if all(item == "Big Stick" for item in chosen_items):
                return self._finish_craft(player, self.combine_indices, "Stick Bundle")
            res3 = self.RECIPES.get(frozenset(chosen_items))
            if res3:
                return self._finish_craft(player, self.combine_indices, res3)
            self.combine_indices = []
            self.feedback = f"Can't combine {' + '.join(chosen_items)}."
            return None

        self.feedback = f"Selected {chosen_items[0]} — pick next item to combine..."
        return None

    def _activate_selected(self, player, on_craft=None):
        if not player["items"]:
            return
        self._clamp_selection(player)
        item_name = player["items"][self.selected_idx]

        if self.action_idx == 0:
            self.combine_indices = []
            player["active_item"] = None if player["active_item"] == item_name else item_name
        elif self.action_idx == 1:
            crafted = self._toggle_combine_index(player, self.selected_idx)
            if crafted and on_craft:
                on_craft(crafted)
        elif self.action_idx == 2 and item_name not in self.KEY_ITEMS:
            self.combine_indices = []
            if player["active_item"] == item_name:
                player["active_item"] = None
            player["items"].pop(self.selected_idx)
            self._clamp_selection(player)

    def handle_event(self, event, player, on_craft=None):
        self._clamp_selection(player)

        if event.type == pygame.KEYDOWN:
            if player["items"]:
                if event.key == pygame.K_UP:
                    self.selected_idx = (self.selected_idx - 1) % len(player["items"])
                elif event.key == pygame.K_DOWN:
                    self.selected_idx = (self.selected_idx + 1) % len(player["items"])
                elif event.key == pygame.K_LEFT:
                    self.action_idx = (self.action_idx - 1) % 3
                elif event.key == pygame.K_RIGHT:
                    self.action_idx = (self.action_idx + 1) % 3
                elif event.key == pygame.K_c:
                    self.action_idx = 1
                    self._activate_selected(player, on_craft=on_craft)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                    self._activate_selected(player, on_craft=on_craft)
                elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                    self.action_idx = 2
                    self._activate_selected(player, on_craft=on_craft)
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for i, _ in enumerate(player["items"]):
                row_rect = self._get_row_rect(i)
                if row_rect.collidepoint(mx, my):
                    self.selected_idx = i
                    if self.combine_indices:
                        crafted = self._toggle_combine_index(player, i)
                        if crafted and on_craft:
                            on_craft(crafted)
                    return

            if player["items"]:
                hold_btn = pygame.Rect(self.rect.x + 36, self.rect.bottom - 65, 168, 42)
                comb_btn = pygame.Rect(self.rect.x + 216, self.rect.bottom - 65, 168, 42)
                trash_btn = pygame.Rect(self.rect.x + 396, self.rect.bottom - 65, 168, 42)

                if hold_btn.collidepoint(mx, my):
                    self.action_idx = 0
                    self._activate_selected(player, on_craft=on_craft)
                elif comb_btn.collidepoint(mx, my):
                    self.action_idx = 1
                    self._activate_selected(player, on_craft=on_craft)
                elif trash_btn.collidepoint(mx, my):
                    self.action_idx = 2
                    self._activate_selected(player, on_craft=on_craft)

    def _get_row_rect(self, index):
        return pygame.Rect(self.rect.x + 48, self.rect.y + 98 + index * 44, self.rect.width - 96, 36)

    def draw(self, screen, player, font, item_icons=None):
        item_icons = item_icons or {}
        self._clamp_selection(player)
        overlay = pygame.Surface((960, 720), pygame.SRCALPHA)
        overlay.fill((45, 30, 25, 155))
        screen.blit(overlay, (0, 0))

        tab = pygame.Rect(self.rect.x + 30, self.rect.y - 28, 210, 38)
        pygame.draw.rect(screen, (255, 212, 118), tab, border_radius=14)
        pygame.draw.rect(screen, (92, 54, 38), tab, width=3, border_radius=14)
        draw_rounded_card(screen, self.rect, (255, 242, 206), radius=26)
        screen.blit(font.render("GIM'S FOLDER", True, (72, 38, 24)), (tab.x + 20, tab.y + 6))

        draw_star_row(screen, self.rect.x + 62, self.rect.y + 34, player["reputation"], max_stars=4, radius=11, spacing=28)
        cap_col = (195, 65, 55) if len(player["items"]) >= self.MAX_ITEMS else (92, 54, 38)
        cap_lbl = font.render(f"{len(player['items'])} / {self.MAX_ITEMS}", True, cap_col)
        screen.blit(cap_lbl, (self.rect.right - cap_lbl.get_width() - 48, self.rect.y + 24))

        held = player["active_item"] if player["active_item"] else "Nothing"
        screen.blit(font.render(f"In Mouth: {held}", True, (45, 95, 145)), (self.rect.x + 48, self.rect.y + 62))

        if not player["items"]:
            empty_lbl = font.render("(Folder is empty)", True, (135, 105, 70))
            screen.blit(empty_lbl, (self.rect.centerx - empty_lbl.get_width() // 2, self.rect.y + 220))

        for i, item_name in enumerate(player["items"]):
            rr = self._get_row_rect(i)
            is_sel = (i == self.selected_idx)
            is_comb = (i in self.combine_indices)
            is_held = (player["active_item"] == item_name)
            bg = (225, 248, 232) if is_comb else ((255, 250, 232) if is_sel else (250, 232, 188))
            border = (42, 165, 95) if is_comb else ((45, 135, 220) if is_held else ((220, 95, 75) if is_sel else (92, 54, 38)))
            pygame.draw.rect(screen, bg, rr, border_radius=12)
            pygame.draw.rect(screen, border, rr, width=3, border_radius=12)

            icon = item_icons.get(item_name)
            text_x = rr.x + 16
            if icon:
                scaled_icon = pygame.transform.scale(icon, (26, 26))
                screen.blit(scaled_icon, (rr.x + 12, rr.centery - 13))
                text_x = rr.x + 46

            bullet = "▸ " if is_sel else ""
            lbl = font.render(f"{bullet}{item_name}", True, (65, 40, 22))
            screen.blit(lbl, (text_x, rr.centery - lbl.get_height() // 2))

            if is_comb:
                comb_num = self.combine_indices.index(i) + 1
                tag = font.render(f"[COMBINE {comb_num}]", True, (35, 135, 75))
                screen.blit(tag, (rr.right - tag.get_width() - 16, rr.centery - tag.get_height() // 2))
            elif is_held:
                tag = font.render("[HELD]", True, (35, 110, 190))
                screen.blit(tag, (rr.right - tag.get_width() - 16, rr.centery - tag.get_height() // 2))

        if self.feedback:
            fb = font.render(self.feedback, True, (150, 72, 38))
            screen.blit(fb, (self.rect.centerx - fb.get_width() // 2, self.rect.bottom - 96))

        if player["items"]:
            item_name = player["items"][self.selected_idx]
            hold_btn = pygame.Rect(self.rect.x + 36, self.rect.bottom - 65, 168, 42)
            comb_btn = pygame.Rect(self.rect.x + 216, self.rect.bottom - 65, 168, 42)
            trash_btn = pygame.Rect(self.rect.x + 396, self.rect.bottom - 65, 168, 42)
            mouse_pos = pygame.mouse.get_pos()

            hold_lbl = "Put Away" if player["active_item"] == item_name else "Hold"
            draw_chunky_button(
                screen, hold_btn, hold_lbl, font,
                hovered=hold_btn.collidepoint(mouse_pos),
                focused=(self.action_idx == 0),
                base_col=(176, 222, 255), radius=18
            )

            comb_lbl = "Unselect [C]" if self.selected_idx in self.combine_indices else "Combine [C]"
            draw_chunky_button(
                screen, comb_btn, comb_lbl, font,
                hovered=comb_btn.collidepoint(mouse_pos),
                focused=(self.action_idx == 1),
                base_col=(176, 238, 198), radius=18
            )

            is_key = item_name in self.KEY_ITEMS
            trash_lbl = "Keep" if is_key else "Discard"
            draw_chunky_button(
                screen, trash_btn, trash_lbl, font,
                hovered=trash_btn.collidepoint(mouse_pos),
                focused=(self.action_idx == 2),
                disabled=is_key,
                base_col=(255, 174, 184), radius=18
            )