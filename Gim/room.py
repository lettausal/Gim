import pygame

def _tint_gate_surface(surface, color_name):
    tints = {
        "red":    (255, 115, 115),
        "blue":   (115, 180, 255),
        "yellow": (255, 235, 115),
    }
    if color_name not in tints:
        return surface
    tinted = surface.copy()
    tinted.fill(tints[color_name], special_flags=pygame.BLEND_MULT)
    return tinted

class Room:
    def __init__(self, slot_id, name, theme="ocean"):
        self.slot_id = slot_id
        self.name = name
        self.theme = theme
        self.use_terrarium_floor = False
        self.exits = {}
        self.gates = {}
        self.npcs = []
        self.props = []

    @staticmethod
    def connect(room_a, dir_a, room_b, dir_b, gate=None):
        room_a.exits[dir_a] = room_b
        room_b.exits[dir_b] = room_a
        if gate:
            room_a.gates[dir_a] = gate
            room_b.gates[dir_b] = gate

    def _can_pass_gate(self, direction, player_color):
        gate = self.gates.get(direction)
        if not gate or gate.get("open"):
            return True
        if gate.get("type") == "color" and player_color == gate.get("color"):
            return True
        return False

    def handle_boundaries(self, player_rect, cell_rect, player_color="default"):
        cx, cy, cw, ch = cell_rect
        wall_t = int(ch * 0.10)
        mid_x, mid_y = cx + cw // 2, cy + ch // 2
        door_half = 56
        margin = 10

        # North boundary
        if player_rect.top < cy + wall_t:
            in_door = abs(player_rect.centerx - mid_x) <= door_half
            if "north" in self.exits and in_door and self._can_pass_gate("north", player_color):
                if player_rect.top <= cy + 4:
                    next_r = self.exits["north"]
                    new_x = max(cx + wall_t + margin, min(cx + cw - wall_t - player_rect.width - margin, player_rect.x))
                    new_y = cy + ch - wall_t - player_rect.height - margin
                    return next_r, (new_x, new_y)
            else:
                player_rect.top = cy + wall_t

        # South boundary
        if player_rect.bottom > cy + ch - wall_t:
            in_door = abs(player_rect.centerx - mid_x) <= door_half
            if "south" in self.exits and in_door and self._can_pass_gate("south", player_color):
                if player_rect.bottom >= cy + ch - 4:
                    next_r = self.exits["south"]
                    new_x = max(cx + wall_t + margin, min(cx + cw - wall_t - player_rect.width - margin, player_rect.x))
                    new_y = cy + wall_t + margin
                    return next_r, (new_x, new_y)
            else:
                player_rect.bottom = cy + ch - wall_t

        # West boundary
        if player_rect.left < cx + wall_t:
            in_door = abs(player_rect.centery - mid_y) <= door_half
            if "west" in self.exits and in_door and self._can_pass_gate("west", player_color):
                if player_rect.left <= cx + 4:
                    next_r = self.exits["west"]
                    new_x = cx + cw - wall_t - player_rect.width - margin
                    new_y = max(cy + wall_t + margin, min(cy + ch - wall_t - player_rect.height - margin, player_rect.y))
                    return next_r, (new_x, new_y)
            else:
                player_rect.left = cx + wall_t

        # East boundary
        if player_rect.right > cx + cw - wall_t:
            in_door = abs(player_rect.centery - mid_y) <= door_half
            if "east" in self.exits and in_door and self._can_pass_gate("east", player_color):
                if player_rect.right >= cx + cw - 4:
                    next_r = self.exits["east"]
                    new_x = cx + wall_t + margin
                    new_y = max(cy + wall_t + margin, min(cy + ch - wall_t - player_rect.height - margin, player_rect.y))
                    return next_r, (new_x, new_y)
            else:
                player_rect.right = cx + cw - wall_t

        return None, None

    def draw(self, screen, cell_rect, art, player_color="default"):
        cx, cy, cw, ch = cell_rect
        wall_t = int(ch * 0.10)

        # 1. Floor
        floor_src = art.get("terrarium_floor") if (self.use_terrarium_floor and art.get("terrarium_floor")) else art.get("floor")
        if floor_src:
            screen.blit(pygame.transform.scale(floor_src, (cw, ch)), (cx, cy))
        else:
            pygame.draw.rect(screen, (60, 56, 72), cell_rect)

        # 2. Walls
        def _blit_wall(key, size, pos, rotate_deg=0):
            img = art.get(key)
            if img:
                surf = pygame.transform.scale(img, size)
                if rotate_deg:
                    surf = pygame.transform.rotate(surf, rotate_deg)
                screen.blit(surf, pos)
            else:
                w_rect = pygame.Rect(pos[0], pos[1], size[1] if rotate_deg else size[0], size[0] if rotate_deg else size[1])
                pygame.draw.rect(screen, (92, 54, 38), w_rect)

        _blit_wall("ns_gap" if "north" in self.exits else "wall_full", (cw, wall_t), (cx, cy))
        _blit_wall("ns_gap" if "south" in self.exits else "wall_full", (cw, wall_t), (cx, cy + ch - wall_t))
        _blit_wall("ew_gap" if "west" in self.exits else "ew_full", (ch, wall_t), (cx, cy), rotate_deg=90)
        _blit_wall("ew_gap" if "east" in self.exits else "ew_full", (ch, wall_t), (cx + cw - wall_t, cy), rotate_deg=-90)

        # 3. Gates (Color gates remain visible even when Gim matches their color so Gim walks right through)
        mid_x, mid_y = cx + cw // 2, cy + ch // 2

        for direction, gate in self.gates.items():
            if gate.get("open"):
                continue

            if gate["type"] == "color":
                base_gate = art.get("color_gate")
                if base_gate:
                    colored = _tint_gate_surface(base_gate, gate["color"])
                    if direction in ("north", "south"):
                        g_surf = pygame.transform.scale(colored, (96, 42))
                        gx = mid_x - 48
                        gy = cy + 6 if direction == "north" else cy + ch - 48
                    else:
                        rot = 90 if direction == "west" else -90
                        g_surf = pygame.transform.rotate(pygame.transform.scale(colored, (96, 42)), rot)
                        gx = cx + 6 if direction == "west" else cx + cw - 48
                        gy = mid_y - 48
                    screen.blit(g_surf, (gx, gy))

            elif gate["type"] == "key":
                door_img = art.get("door")
                if door_img:
                    if direction in ("north", "south"):
                        d_surf = pygame.transform.scale(door_img, (88, 56))
                        dx = mid_x - 44
                        dy = cy + 2 if direction == "north" else cy + ch - 58
                    else:
                        rot = 90 if direction == "west" else -90
                        d_surf = pygame.transform.rotate(pygame.transform.scale(door_img, (88, 56)), rot)
                        dx = cx + 2 if direction == "west" else cx + cw - 58
                        dy = mid_y - 44
                    screen.blit(d_surf, (dx, dy))

            elif gate["type"] == "roomba":
                bar_col = (235, 75, 75)
                bar_positions = {
                    "north": pygame.Rect(mid_x - 42, cy + 12, 84, 12),
                    "south": pygame.Rect(mid_x - 42, cy + ch - 24, 84, 12),
                    "west":  pygame.Rect(cx + 12, mid_y - 42, 12, 84),
                    "east":  pygame.Rect(cx + cw - 24, mid_y - 42, 12, 84),
                }
                pygame.draw.rect(screen, bar_col, bar_positions[direction], border_radius=6)