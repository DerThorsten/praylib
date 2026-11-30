"""raylib [textures] example - fog of war

Ported from raylib/examples/textures/textures_fog_of_war.c (original by Ramon Santamaria, zlib license).
"""
import numpy as np

import praylib as pr

MAP_TILE_SIZE = 32  # Tiles size 32x32 pixels
PLAYER_SIZE = 16  # Player size
PLAYER_TILE_VISIBILITY = 2  # Player can see 2 tiles around its position

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - fog of war")

# Map data: tile ids (type of tile to draw) and fog state (0: fog, 1: visible, 2: half-fog)
TILES_X, TILES_Y = 25, 15

# Load map tiles (generating 2 random tile ids for testing)
# NOTE: Map tile ids should be probably loaded from an external map file
tile_ids = np.random.randint(0, 2, size=(TILES_Y, TILES_X))
tile_fog = np.zeros((TILES_Y, TILES_X), dtype=np.uint8)

# Player position on the screen (pixel coordinates, not tile coordinates)
player_position = pr.Vector2(180, 130)
player_tile_x = 0
player_tile_y = 0

# Render texture to render fog of war
# NOTE: To get an automatic smooth-fog effect we use a render texture to render fog
# at a smaller size (one pixel per tile) and scale it on drawing with bilinear filtering
fog_of_war = pr.load_render_texture(TILES_X, TILES_Y)
pr.set_texture_filter(fog_of_war.texture, pr.TEXTURE_FILTER_BILINEAR)
pr.set_texture_wrap(fog_of_war.texture, pr.TEXTURE_WRAP_CLAMP)

pr.set_target_fps(60)


def frame(dt):
    global player_tile_x, player_tile_y

    # Move player around
    if pr.is_key_down(pr.KEY_RIGHT):
        player_position.x += 5
    if pr.is_key_down(pr.KEY_LEFT):
        player_position.x -= 5
    if pr.is_key_down(pr.KEY_DOWN):
        player_position.y += 5
    if pr.is_key_down(pr.KEY_UP):
        player_position.y -= 5

    # Check player position to avoid moving outside tilemap limits
    player_position.x = min(max(player_position.x, 0), TILES_X * MAP_TILE_SIZE - PLAYER_SIZE)
    player_position.y = min(max(player_position.y, 0), TILES_Y * MAP_TILE_SIZE - PLAYER_SIZE)

    # Previous visited tiles are set to partial fog
    tile_fog[tile_fog == 1] = 2

    # Get current tile position from player pixel position
    player_tile_x = int((player_position.x + MAP_TILE_SIZE / 2) / MAP_TILE_SIZE)
    player_tile_y = int((player_position.y + MAP_TILE_SIZE / 2) / MAP_TILE_SIZE)

    # Check visibility and update fog (numpy slicing clips to the tilemap limits)
    tile_fog[max(player_tile_y - PLAYER_TILE_VISIBILITY, 0):player_tile_y + PLAYER_TILE_VISIBILITY,
             max(player_tile_x - PLAYER_TILE_VISIBILITY, 0):player_tile_x + PLAYER_TILE_VISIBILITY] = 1

    # Draw fog of war to a small render texture for automatic smoothing on scaling
    pr.begin_texture_mode(fog_of_war)
    pr.clear_background(pr.BLANK)
    for y in range(TILES_Y):
        for x in range(TILES_X):
            if tile_fog[y, x] == 0:
                pr.draw_rectangle(x, y, 1, 1, pr.BLACK)
            elif tile_fog[y, x] == 2:
                pr.draw_rectangle(x, y, 1, 1, pr.fade(pr.BLACK, 0.8))
    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for y in range(TILES_Y):
        for x in range(TILES_X):
            # Draw tiles from id (and tile borders)
            pr.draw_rectangle(x * MAP_TILE_SIZE, y * MAP_TILE_SIZE, MAP_TILE_SIZE, MAP_TILE_SIZE,
                              pr.BLUE if tile_ids[y, x] == 0 else pr.fade(pr.BLUE, 0.9))
            pr.draw_rectangle_lines(x * MAP_TILE_SIZE, y * MAP_TILE_SIZE, MAP_TILE_SIZE, MAP_TILE_SIZE,
                                    pr.fade(pr.DARKBLUE, 0.5))

    # Draw player
    pr.draw_rectangle_v(player_position, (PLAYER_SIZE, PLAYER_SIZE), pr.RED)

    # Draw fog of war (scaled to full map, bilinear filtering)
    tex = fog_of_war.texture
    pr.draw_texture_pro(tex, (0, 0, tex.width, -tex.height),
                        (0, 0, TILES_X * MAP_TILE_SIZE, TILES_Y * MAP_TILE_SIZE), (0, 0), 0, pr.WHITE)

    # Draw player current tile
    pr.draw_text(f"Current tile: [{player_tile_x},{player_tile_y}]", 10, 10, 20, pr.RAYWHITE)
    pr.draw_text("ARROW KEYS to move", 10, SCREEN_HEIGHT - 25, 20, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
