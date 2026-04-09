"""
Generate the PiaGame track as an LDtk project file.

Track layout (LDtk Y-down coordinates, offset in Godot by Track.position.y = -8000):
  LDtk y=0-2000    -> Godot y=-8000 to -6000 -> Winter zone (finish)
  LDtk y=2000-4000  -> Godot y=-6000 to -4000 -> Desert zone
  LDtk y=4000-6000  -> Godot y=-4000 to -2000 -> Highway zone
  LDtk y=6000-8000  -> Godot y=-2000 to 0     -> Summer zone (start)

Player starts at Godot y=0 (LDtk bottom) and drives to Godot y=-8000 (LDtk top).
"""

import json
import uuid
import random

random.seed(42)  # Reproducible layout

# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────
LEVEL_W = 384
LEVEL_H = 8000
GRID = 16
COLS = LEVEL_W // GRID   # 24
ROWS = LEVEL_H // GRID   # 500

ROAD_CENTER_X = 192  # pixel center of the road

# Zone Y ranges in LDtk coordinates (y-down)
ZONES = {
    "Winter":  (0, 2000),
    "Desert":  (2000, 4000),
    "Highway": (4000, 6000),
    "Summer":  (6000, 8000),
}

# UID counter
_next_uid = 1
def uid():
    global _next_uid
    _next_uid += 1
    return _next_uid - 1

def iid():
    return str(uuid.uuid4())

# ──────────────────────────────────────────────
# Tileset definitions
# ──────────────────────────────────────────────
TILESETS = {}

def make_tileset(identifier, rel_path, px_wid, px_hei, tile_grid=16):
    ts_uid = uid()
    c_wid = px_wid // tile_grid
    c_hei = px_hei // tile_grid
    ts = {
        "__cWid": c_wid,
        "__cHei": c_hei,
        "identifier": identifier,
        "uid": ts_uid,
        "relPath": rel_path,
        "pxWid": px_wid,
        "pxHei": px_hei,
        "tileGridSize": tile_grid,
        "spacing": 0,
        "padding": 0,
        "tags": [],
        "tagsSourceEnumUid": None,
        "enumTags": [],
        "customData": [],
        "savedSelections": [],
        "cachedPixelData": None,
    }
    TILESETS[identifier] = ts
    return ts

# Road tilesets (64x64 images, split into 16px sub-tiles)
ts_summer_road = make_tileset("Summer_road",
    "../Mini Pixel Pack 2/Levels/Summer_road (64 x 64).png", 64, 64)
ts_highway_road = make_tileset("Highway_road",
    "../Mini Pixel Pack 2/Levels/Highway_road (96 x 64).png", 96, 64)
ts_desert_road = make_tileset("Desert_road",
    "../Mini Pixel Pack 2/Levels/Desert_road (64 x 64).png", 64, 64)
ts_winter_road = make_tileset("Winter_road",
    "../Mini Pixel Pack 2/Levels/Winter_road (64 x 64).png", 64, 64)

# Detail tilesets
ts_summer_details = make_tileset("Summer_details",
    "../Mini Pixel Pack 2/Levels/Summer_details (16 x 16).png", 64, 16)
ts_highway_water = make_tileset("Highway_water",
    "../Mini Pixel Pack 2/Levels/Highway_water_animation (16 x 16).png", 32, 16)
ts_desert_details = make_tileset("Desert_details",
    "../Mini Pixel Pack 2/Levels/Desert_details (16 x 16).png", 64, 16)
ts_winter_details = make_tileset("Winter_details",
    "../Mini Pixel Pack 2/Levels/Winter_details (16 x 16).png", 48, 16)

# Props
ts_props = make_tileset("Misc_props",
    "../Mini Pixel Pack 2/Props/Misc_props (16 x 16).png", 128, 16)
ts_markings = make_tileset("Road_markings",
    "../Mini Pixel Pack 2/Props/Road_markings (16 x 16).png", 64, 16)

# NPC cars (for obstacle visuals reference)
ts_npc_cars = make_tileset("NPC_cars",
    "../Mini Pixel Pack 2/Cars/NPC_cars (16 x 16).png", 64, 64)

# ──────────────────────────────────────────────
# Layer definitions
# ──────────────────────────────────────────────
LAYER_DEFS = []

def make_tile_layer(identifier, tileset_def, order):
    layer_uid = uid()
    layer = {
        "__type": "Tiles",
        "identifier": identifier,
        "type": "Tiles",
        "uid": layer_uid,
        "doc": None,
        "uiColor": None,
        "gridSize": GRID,
        "guideGridWid": 0,
        "guideGridHei": 0,
        "displayOpacity": 1,
        "inactiveOpacity": 0.6,
        "hideInList": False,
        "hideFieldsWhenInactive": False,
        "canSelectWhenInactive": True,
        "renderInWorldView": True,
        "pxOffsetX": 0,
        "pxOffsetY": 0,
        "parallaxFactorX": 0,
        "parallaxFactorY": 0,
        "parallaxScaling": True,
        "requiredTags": [],
        "excludedTags": [],
        "autoTilesetDefUid": None,
        "autoRuleGroups": [],
        "autoSourceLayerDefUid": None,
        "tilesetDefUid": tileset_def["uid"],
        "tilePivotX": 0,
        "tilePivotY": 0,
        "biomeFieldUid": None,
        "intGridValues": [],
        "intGridValuesGroups": [],
    }
    LAYER_DEFS.append(layer)
    return layer

def make_entity_layer(identifier):
    layer_uid = uid()
    layer = {
        "__type": "Entities",
        "identifier": identifier,
        "type": "Entities",
        "uid": layer_uid,
        "doc": None,
        "uiColor": None,
        "gridSize": GRID,
        "guideGridWid": 0,
        "guideGridHei": 0,
        "displayOpacity": 1,
        "inactiveOpacity": 0.6,
        "hideInList": False,
        "hideFieldsWhenInactive": False,
        "canSelectWhenInactive": True,
        "renderInWorldView": True,
        "pxOffsetX": 0,
        "pxOffsetY": 0,
        "parallaxFactorX": 0,
        "parallaxFactorY": 0,
        "parallaxScaling": True,
        "requiredTags": [],
        "excludedTags": [],
        "autoTilesetDefUid": None,
        "autoRuleGroups": [],
        "autoSourceLayerDefUid": None,
        "tilesetDefUid": None,
        "tilePivotX": 0,
        "tilePivotY": 0,
        "biomeFieldUid": None,
        "intGridValues": [],
        "intGridValuesGroups": [],
    }
    LAYER_DEFS.append(layer)
    return layer

# Create layers (order matters — first = top/front, last = bottom/back)
layer_obstacles = make_entity_layer("Obstacles")
layer_props = make_tile_layer("Props", ts_props, 1)
layer_markings = make_tile_layer("Markings", ts_markings, 2)

# Zone-specific road layers
layer_road_summer = make_tile_layer("Road_Summer", ts_summer_road, 3)
layer_road_highway = make_tile_layer("Road_Highway", ts_highway_road, 4)
layer_road_desert = make_tile_layer("Road_Desert", ts_desert_road, 5)
layer_road_winter = make_tile_layer("Road_Winter", ts_winter_road, 6)

# Zone-specific detail layers
layer_details_summer = make_tile_layer("Details_Summer", ts_summer_details, 7)
layer_details_highway = make_tile_layer("Details_Highway", ts_highway_water, 8)
layer_details_desert = make_tile_layer("Details_Desert", ts_desert_details, 9)
layer_details_winter = make_tile_layer("Details_Winter", ts_winter_details, 10)

# ──────────────────────────────────────────────
# Entity definitions
# ──────────────────────────────────────────────
entity_soft_uid = uid()
entity_hard_uid = uid()

ENTITY_DEFS = [
    {
        "identifier": "SoftObstacle",
        "uid": entity_soft_uid,
        "tags": ["obstacle"],
        "exportToToc": False,
        "allowOutOfBounds": False,
        "doc": "Slows player on hit (speed * 0.6)",
        "width": 16,
        "height": 16,
        "resizableX": False,
        "resizableY": False,
        "minWidth": None,
        "maxWidth": None,
        "minHeight": None,
        "maxHeight": None,
        "keepAspectRatio": False,
        "tileOpacity": 1,
        "fillOpacity": 0.3,
        "lineOpacity": 1,
        "hollow": False,
        "color": "#FFD700",
        "renderMode": "Rectangle",
        "showName": True,
        "tilesetId": None,
        "tileRenderMode": "FitInside",
        "tileRect": None,
        "nineSliceBorders": [],
        "maxCount": 0,
        "limitScope": "PerLevel",
        "limitBehavior": "MoveLastOne",
        "pivotX": 0.5,
        "pivotY": 0.5,
        "fieldDefs": [],
        "uiTileRect": None,
    },
    {
        "identifier": "HardObstacle",
        "uid": entity_hard_uid,
        "tags": ["obstacle"],
        "exportToToc": False,
        "allowOutOfBounds": False,
        "doc": "Destroys player on hit (game over)",
        "width": 16,
        "height": 16,
        "resizableX": False,
        "resizableY": False,
        "minWidth": None,
        "maxWidth": None,
        "minHeight": None,
        "maxHeight": None,
        "keepAspectRatio": False,
        "tileOpacity": 1,
        "fillOpacity": 0.3,
        "lineOpacity": 1,
        "hollow": False,
        "color": "#FF4444",
        "renderMode": "Rectangle",
        "showName": True,
        "tilesetId": None,
        "tileRenderMode": "FitInside",
        "tileRect": None,
        "nineSliceBorders": [],
        "maxCount": 0,
        "limitScope": "PerLevel",
        "limitBehavior": "MoveLastOne",
        "pivotX": 0.5,
        "pivotY": 0.5,
        "fieldDefs": [],
        "uiTileRect": None,
    },
]


# ──────────────────────────────────────────────
# Tile generation helpers
# ──────────────────────────────────────────────

def make_grid_tile(px_x, px_y, src_x, src_y, tileset):
    """Create a single grid tile entry."""
    c_wid = tileset["__cWid"]
    tile_id = (src_y // GRID) * c_wid + (src_x // GRID)
    coord_id = (px_y // GRID) * COLS + (px_x // GRID)
    return {
        "px": [px_x, px_y],
        "src": [src_x, src_y],
        "f": 0,
        "t": tile_id,
        "d": [coord_id],
        "a": 1.0,
    }


def generate_road_tiles(tileset, y_start, y_end, road_x):
    """
    Generate tiles for a road strip by tiling a road image vertically.
    road_x: left pixel edge of the road tile.
    The tileset image is split into 16px sub-tiles; we reconstruct the full image
    as a block and repeat it vertically.
    """
    tiles = []
    tile_w = tileset["pxWid"]   # 64 or 96
    tile_h = tileset["pxHei"]   # 64
    cols = tile_w // GRID
    rows = tile_h // GRID

    y = y_start
    while y < y_end:
        for row in range(rows):
            for col in range(cols):
                px_x = road_x + col * GRID
                px_y = y + row * GRID
                if px_y >= y_end:
                    break
                src_x = col * GRID
                src_y = row * GRID
                tiles.append(make_grid_tile(px_x, px_y, src_x, src_y, tileset))
        y += tile_h
    return tiles


def generate_detail_tiles(tileset, y_start, y_end, x_ranges, density=0.3):
    """
    Scatter detail tiles on the sides of the road.
    x_ranges: list of (x_start, x_end) pixel ranges to fill.
    density: probability of placing a tile at each grid cell.
    """
    tiles = []
    n_tiles = tileset["__cWid"] * tileset["__cHei"]

    for x_start, x_end in x_ranges:
        col_start = x_start // GRID
        col_end = x_end // GRID
        row_start = y_start // GRID
        row_end = y_end // GRID

        for row in range(row_start, row_end):
            for col in range(col_start, col_end):
                if random.random() < density:
                    # Pick a random tile from the tileset
                    t = random.randint(0, n_tiles - 1)
                    src_x = (t % tileset["__cWid"]) * GRID
                    src_y = (t // tileset["__cWid"]) * GRID
                    px_x = col * GRID
                    px_y = row * GRID
                    tiles.append(make_grid_tile(px_x, px_y, src_x, src_y, tileset))
    return tiles


def generate_road_markings(y_start, y_end, center_x):
    """Place dashed center line markings along the road."""
    tiles = []
    # Road_markings tileset: 4 tiles in a row
    # Tile 0: appears to be a white dash/line marking
    tileset = TILESETS["Road_markings"]

    y = y_start
    while y < y_end:
        # Place a marking every 48px (3 grid cells), skip every other for dashed effect
        if ((y - y_start) // GRID) % 6 < 3:  # 3 on, 3 off
            px_x = center_x - GRID // 2  # center the 16px tile
            # Use tile 0 (center line dash)
            tiles.append(make_grid_tile(px_x, y, 0, 0, tileset))
        y += GRID
    return tiles


def generate_obstacles(y_start, y_end, road_left, road_right, n_soft, n_hard, zone_name):
    """Generate obstacle entity instances within a zone."""
    entities = []
    zone_height = y_end - y_start

    # Distribute obstacles evenly through the zone with some randomness
    # Avoid first and last 200px of each zone for breathing room
    safe_margin = 200
    min_y = y_start + safe_margin
    max_y = y_end - safe_margin

    # Generate soft obstacles
    for i in range(n_soft):
        y = min_y + int((max_y - min_y) * (i + random.random()) / n_soft)
        # Place on or near the road
        x = random.randint(road_left, road_right - GRID)
        # Snap to grid
        x = (x // GRID) * GRID + GRID // 2
        y = (y // GRID) * GRID + GRID // 2

        entities.append({
            "__identifier": "SoftObstacle",
            "__grid": [x // GRID, y // GRID],
            "__pivot": [0.5, 0.5],
            "__tags": ["obstacle"],
            "__tile": None,
            "__smartColor": "#FFD700",
            "__worldX": x,
            "__worldY": y,
            "iid": iid(),
            "width": 16,
            "height": 16,
            "defUid": entity_soft_uid,
            "px": [x, y],
            "fieldInstances": [],
        })

    # Generate hard obstacles (NPC cars)
    for i in range(n_hard):
        y = min_y + int((max_y - min_y) * (i + random.random()) / n_hard)
        # Place ON the road
        x = random.randint(road_left + GRID, road_right - 2 * GRID)
        x = (x // GRID) * GRID + GRID // 2
        y = (y // GRID) * GRID + GRID // 2

        entities.append({
            "__identifier": "HardObstacle",
            "__grid": [x // GRID, y // GRID],
            "__pivot": [0.5, 0.5],
            "__tags": ["obstacle"],
            "__tile": None,
            "__smartColor": "#FF4444",
            "__worldX": x,
            "__worldY": y,
            "iid": iid(),
            "width": 16,
            "height": 16,
            "defUid": entity_hard_uid,
            "px": [x, y],
            "fieldInstances": [],
        })

    return entities


# ──────────────────────────────────────────────
# Generate all tile data
# ──────────────────────────────────────────────

def make_layer_instance(layer_def, tileset, grid_tiles=None, entity_instances=None):
    """Create a layer instance for the level."""
    is_entity = layer_def["type"] == "Entities"
    ts_uid = None if is_entity else tileset["uid"]
    ts_path = None if is_entity else tileset.get("relPath")

    return {
        "__identifier": layer_def["identifier"],
        "__type": layer_def["type"],
        "__cWid": COLS,
        "__cHei": ROWS,
        "__gridSize": GRID,
        "__opacity": 1,
        "__pxTotalOffsetX": 0,
        "__pxTotalOffsetY": 0,
        "__tilesetDefUid": ts_uid,
        "__tilesetRelPath": ts_path,
        "iid": iid(),
        "levelId": 0,
        "layerDefUid": layer_def["uid"],
        "pxOffsetX": 0,
        "pxOffsetY": 0,
        "visible": True,
        "optionalRules": [],
        "intGridCsv": [],
        "autoLayerTiles": [],
        "seed": random.randint(1000, 9999),
        "overrideTilesetUid": None,
        "gridTiles": grid_tiles or [],
        "entityInstances": entity_instances or [],
    }


# Zone parameters: (road_tileset, detail_tileset, road_left_x, road_width,
#                    detail_density, n_soft_obstacles, n_hard_obstacles)
ZONE_CONFIG = {
    "Winter": {
        "road_ts": ts_winter_road,
        "detail_ts": ts_winter_details,
        "road_x": ROAD_CENTER_X - 32,  # 160
        "road_w": 64,
        "detail_density": 0.35,
        "n_soft": 14,
        "n_hard": 10,
    },
    "Desert": {
        "road_ts": ts_desert_road,
        "detail_ts": ts_desert_details,
        "road_x": ROAD_CENTER_X - 32,  # 160
        "road_w": 64,
        "detail_density": 0.25,
        "n_soft": 10,
        "n_hard": 7,
    },
    "Highway": {
        "road_ts": ts_highway_road,
        "detail_ts": ts_highway_water,
        "road_x": ROAD_CENTER_X - 48,  # 144
        "road_w": 96,
        "detail_density": 0.4,
        "n_soft": 8,
        "n_hard": 6,
    },
    "Summer": {
        "road_ts": ts_summer_road,
        "detail_ts": ts_summer_details,
        "road_x": ROAD_CENTER_X - 32,  # 160
        "road_w": 64,
        "detail_density": 0.3,
        "n_soft": 6,
        "n_hard": 3,
    },
}

# Road layer mapping
ROAD_LAYER_MAP = {
    "Summer": layer_road_summer,
    "Highway": layer_road_highway,
    "Desert": layer_road_desert,
    "Winter": layer_road_winter,
}

DETAIL_LAYER_MAP = {
    "Summer": layer_details_summer,
    "Highway": layer_details_highway,
    "Desert": layer_details_desert,
    "Winter": layer_details_winter,
}

# Generate all layer data
all_road_tiles = {"Summer": [], "Highway": [], "Desert": [], "Winter": []}
all_detail_tiles = {"Summer": [], "Highway": [], "Desert": [], "Winter": []}
all_marking_tiles = []
all_prop_tiles = []
all_obstacles = []

for zone_name, (y_start, y_end) in ZONES.items():
    cfg = ZONE_CONFIG[zone_name]
    road_x = cfg["road_x"]
    road_w = cfg["road_w"]
    road_left = road_x
    road_right = road_x + road_w

    # Road tiles
    road_tiles = generate_road_tiles(cfg["road_ts"], y_start, y_end, road_x)
    all_road_tiles[zone_name] = road_tiles

    # Detail tiles on both sides
    left_range = (0, road_left)
    right_range = (road_right, LEVEL_W)
    detail_tiles = generate_detail_tiles(
        cfg["detail_ts"], y_start, y_end,
        [left_range, right_range],
        density=cfg["detail_density"]
    )
    all_detail_tiles[zone_name] = detail_tiles

    # Road markings (center line)
    markings = generate_road_markings(y_start, y_end, ROAD_CENTER_X)
    all_marking_tiles.extend(markings)

    # Scatter a few prop tiles near the road edges
    props_tileset = TILESETS["Misc_props"]
    for _ in range(8):
        y = random.randint(y_start + 100, y_end - 100)
        side = random.choice(["left", "right"])
        if side == "left":
            x = road_left - random.randint(1, 3) * GRID
        else:
            x = road_right + random.randint(0, 2) * GRID
        if 0 <= x < LEVEL_W:
            t = random.randint(0, 7)  # 8 prop tiles
            src_x = t * GRID
            all_prop_tiles.append(make_grid_tile(
                (x // GRID) * GRID, (y // GRID) * GRID,
                src_x, 0, props_tileset
            ))

    # Obstacles
    obstacles = generate_obstacles(
        y_start, y_end, road_left, road_right,
        cfg["n_soft"], cfg["n_hard"], zone_name
    )
    all_obstacles.extend(obstacles)


# ──────────────────────────────────────────────
# Assemble layer instances (order: front to back)
# ──────────────────────────────────────────────
layer_instances = []

# 1. Obstacles (entity layer, front)
layer_instances.append(make_layer_instance(
    layer_obstacles, ts_props,  # tileset doesn't matter for entity layers
    entity_instances=all_obstacles
))

# 2. Props
layer_instances.append(make_layer_instance(
    layer_props, ts_props, grid_tiles=all_prop_tiles
))

# 3. Road markings
layer_instances.append(make_layer_instance(
    layer_markings, ts_markings, grid_tiles=all_marking_tiles
))

# 4. Road layers (one per zone, only populated in its Y range)
for zone_name in ["Summer", "Highway", "Desert", "Winter"]:
    layer_instances.append(make_layer_instance(
        ROAD_LAYER_MAP[zone_name],
        ZONE_CONFIG[zone_name]["road_ts"],
        grid_tiles=all_road_tiles[zone_name]
    ))

# 5. Detail layers
for zone_name in ["Summer", "Highway", "Desert", "Winter"]:
    layer_instances.append(make_layer_instance(
        DETAIL_LAYER_MAP[zone_name],
        ZONE_CONFIG[zone_name]["detail_ts"],
        grid_tiles=all_detail_tiles[zone_name]
    ))


# ──────────────────────────────────────────────
# Assemble LDtk project JSON
# ──────────────────────────────────────────────

level_iid = iid()
project_iid = iid()

ldtk_project = {
    "__header__": {
        "fileType": "LDtk Project JSON",
        "app": "LDtk",
        "doc": "https://ldtk.io/json",
        "schema": "https://ldtk.io/files/JSON_SCHEMA.json",
        "appAuthor": "Sebastien 'deepnight' Benard",
        "appVersion": "1.5.3",
        "url": "https://ldtk.io",
    },
    "iid": project_iid,
    "jsonVersion": "1.5.3",
    "appBuildId": 0,
    "nextUid": _next_uid + 100,
    "identifierStyle": "Capitalize",
    "toc": [],
    "worldLayout": "Free",
    "worldGridWidth": LEVEL_W,
    "worldGridHeight": LEVEL_H,
    "defaultLevelWidth": LEVEL_W,
    "defaultLevelHeight": LEVEL_H,
    "defaultPivotX": 0,
    "defaultPivotY": 0,
    "defaultGridSize": GRID,
    "defaultEntityWidth": GRID,
    "defaultEntityHeight": GRID,
    "bgColor": "#263220",
    "defaultLevelBgColor": "#263220",
    "minifyJson": False,
    "externalLevels": False,
    "exportTiled": False,
    "simplifiedExport": False,
    "imageExportMode": "None",
    "exportLevelBg": True,
    "pngFilePattern": None,
    "backupOnSave": False,
    "backupLimit": 10,
    "backupRelPath": None,
    "levelNamePattern": "Level_%idx",
    "tutorialDesc": None,
    "customCommands": [],
    "flags": [],
    "defs": {
        "layers": LAYER_DEFS,
        "entities": ENTITY_DEFS,
        "tilesets": list(TILESETS.values()),
        "enums": [],
        "externalEnums": [],
        "levelFields": [],
    },
    "levels": [
        {
            "identifier": "Track",
            "iid": level_iid,
            "uid": uid(),
            "worldX": 0,
            "worldY": 0,
            "worldDepth": 0,
            "pxWid": LEVEL_W,
            "pxHei": LEVEL_H,
            "__bgColor": "#263220",
            "bgColor": None,
            "useAutoIdentifier": False,
            "bgRelPath": None,
            "bgPos": None,
            "bgPivotX": 0.5,
            "bgPivotY": 0.5,
            "__smartColor": "#ADADB5",
            "__bgPos": None,
            "externalRelPath": None,
            "fieldInstances": [],
            "layerInstances": layer_instances,
            "__neighbours": [],
        }
    ],
    "worlds": [],
}


# ──────────────────────────────────────────────
# Write to file
# ──────────────────────────────────────────────

output_path = "levels/track.ldtk"
with open(output_path, "w") as f:
    json.dump(ldtk_project, f, indent="\t")

# Stats
total_tiles = sum(len(v) for v in all_road_tiles.values())
total_tiles += sum(len(v) for v in all_detail_tiles.values())
total_tiles += len(all_marking_tiles) + len(all_prop_tiles)
total_obstacles = len(all_obstacles)

print(f"Generated {output_path}")
print(f"  Level: {LEVEL_W}x{LEVEL_H}px ({COLS}x{ROWS} grid)")
print(f"  Total tiles: {total_tiles}")
print(f"  Total obstacles: {total_obstacles}")
print(f"  Zones: Winter(0-2000) Desert(2000-4000) Highway(4000-6000) Summer(6000-8000)")
print(f"  Road center: x={ROAD_CENTER_X}")
for zone_name, (y_start, y_end) in ZONES.items():
    cfg = ZONE_CONFIG[zone_name]
    n_road = len(all_road_tiles[zone_name])
    n_detail = len(all_detail_tiles[zone_name])
    n_obs = cfg["n_soft"] + cfg["n_hard"]
    print(f"  {zone_name}: y={y_start}-{y_end}, road={n_road} tiles, details={n_detail}, obstacles={n_obs}")
