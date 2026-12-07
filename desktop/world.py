"""Procedural, streamed voxel terrain for the NusCraft 7 Python desktop build.

World coordinates preserve the legacy project's nominal million-block bounds.
Only nearby 16x16 chunks are generated and kept in memory.
"""
from __future__ import annotations

import math
import sqlite3
from pathlib import Path
from ursina import Entity, Mesh, color

WORLD_SIZE = 1_000_000
WORLD_HALF = WORLD_SIZE // 2
WORLD_HEIGHT = 64
CHUNK_SIZE = 16
VIEW_DISTANCE = 1

PALETTE = {
    "bedrock": color.rgb(38, 43, 49), "grass": color.rgb(105, 169, 79),
    "dirt": color.rgb(139, 99, 65), "stone": color.rgb(132, 143, 151),
    "wood": color.rgb(143, 91, 52), "leaves": color.rgb(57, 125, 73),
    "coal_ore": color.rgb(66, 72, 78), "iron_ore": color.rgb(177, 139, 111),
    "gold_ore": color.rgb(222, 179, 65), "diamond_ore": color.rgb(67, 207, 204),
    "sand": color.rgb(218, 198, 139), "brick": color.rgb(169, 95, 76),
    "furnace": color.rgb(68, 74, 80), "torch": color.rgb(255, 164, 47),
}

# Each face is four local vertices, ordered counter-clockwise from outside.
FACES = (
    ((0, 1, 0), ((0,1,0),(1,1,0),(1,1,1),(0,1,1))),
    ((0,-1,0), ((0,0,1),(1,0,1),(1,0,0),(0,0,0))),
    ((1,0,0), ((1,0,0),(1,0,1),(1,1,1),(1,1,0))),
    ((-1,0,0), ((0,0,1),(0,0,0),(0,1,0),(0,1,1))),
    ((0,0,1), ((1,0,1),(0,0,1),(0,1,1),(1,1,1))),
    ((0,0,-1), ((0,0,0),(1,0,0),(1,1,0),(0,1,0))),
)


def _hash(x: int, y: int = 0, z: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + z * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    n ^= n >> 16
    return (n & 0xffffffff) / 4294967295


def _smooth(t: float) -> float:
    return t * t * (3 - 2 * t)


def _noise(x: float, z: float, scale: float) -> float:
    ax, az = math.floor(x / scale), math.floor(z / scale)
    u, v = _smooth(x / scale - ax), _smooth(z / scale - az)
    a = _hash(ax, 0, az) * (1-u) + _hash(ax+1, 0, az) * u
    b = _hash(ax, 0, az+1) * (1-u) + _hash(ax+1, 0, az+1) * u
    return a * (1-v) + b * v


def terrain_height(x: int, z: int) -> int:
    return max(8, min(48, int(20 + _noise(x, z, 180)*17 + _noise(x, z, 47)*7)))


def _tree_block(x: int, y: int, z: int) -> str | None:
    for bx in range(x-2,x+3):
        for bz in range(z-2,z+3):
            if _hash(bx,777,bz) < .994:
                continue
            base = terrain_height(bx,bz)
            dx,dz = abs(x-bx),abs(z-bz)
            if x == bx and z == bz and base < y <= base+4:
                return "wood"
            for dy in range(3,7):
                if y == base+dy and dx+dz+(1 if dy == 6 else 0) < 5:
                    return "leaves"
    return None


def terrain_block(x: int, y: int, z: int) -> str | None:
    if abs(x) >= WORLD_HALF or abs(z) >= WORLD_HALF or y < 0 or y >= WORLD_HEIGHT:
        return None
    if y == 0:
        return "bedrock"
    top = terrain_height(x, z)
    if y > top:
        return None
    cave_a = _noise(x + y*1.7, z - y*.9, 21)
    cave_b = _noise(x - y*.8, z + y*1.3, 13)
    if 2 < y < top-2 and cave_a > .64 and cave_b > .48:
        return None
    if y == top:
        return "grass"
    if y >= top-3:
        return "dirt"
    r = _hash(x, y, z)
    if y < 18 and r > .997:
        return "diamond_ore"
    if y < 28 and r > .991:
        return "gold_ore"
    if y < 42 and r > .974:
        return "iron_ore"
    if r > .955:
        return "coal_ore"
    return "stone"


class VoxelWorld:
    def __init__(self, save_path: Path, world_slot: str = "world-1"):
        self.save_path = Path(save_path)
        self.world_slot = world_slot
        self.save_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.save_path))
        self.db.execute("""CREATE TABLE IF NOT EXISTS block_edits (
            world TEXT NOT NULL, x INTEGER NOT NULL, y INTEGER NOT NULL,
            z INTEGER NOT NULL, block TEXT, PRIMARY KEY(world,x,y,z))""")
        self.db.commit()
        self.edits = {(x,y,z): block for x,y,z,block in self.db.execute(
            "SELECT x,y,z,block FROM block_edits WHERE world=?", (world_slot,))}
        self.chunks: dict[tuple[int,int], Entity] = {}
        self.solid: dict[tuple[int,int,int], str] = {}

    def block_at(self, x: int, y: int, z: int) -> str | None:
        key = (x,y,z)
        if key in self.edits:
            return self.edits[key]
        block = terrain_block(x,y,z)
        if block is not None:
            return block
        # Trees only occupy a narrow band above the local surface. Avoid the
        # expensive 5x5 tree-origin scan for underground and high-sky cells.
        if 0 <= y < WORLD_HEIGHT:
            top = terrain_height(x, z)
            if top < y <= top + 6:
                return _tree_block(x,y,z)
        return None

    def set_block(self, x: int, y: int, z: int, block: str | None) -> None:
        if y <= 0 or y >= WORLD_HEIGHT or abs(x) >= WORLD_HALF or abs(z) >= WORLD_HALF:
            return
        self.edits[(x,y,z)] = block
        self.db.execute("INSERT OR REPLACE INTO block_edits(world,x,y,z,block) VALUES(?,?,?,?,?)",
                        (self.world_slot,x,y,z,block))
        self.db.commit()
        cx, cz = math.floor(x/CHUNK_SIZE), math.floor(z/CHUNK_SIZE)
        affected = {(cx,cz)}
        if x % CHUNK_SIZE == 0: affected.add((cx-1,cz))
        if x % CHUNK_SIZE == CHUNK_SIZE-1: affected.add((cx+1,cz))
        if z % CHUNK_SIZE == 0: affected.add((cx,cz-1))
        if z % CHUNK_SIZE == CHUNK_SIZE-1: affected.add((cx,cz+1))
        for chunk in affected:
            if chunk == (cx,cz) or chunk in self.chunks:
                self.rebuild_chunk(*chunk)

    def _chunk_mesh(self, cx: int, cz: int) -> Entity:
        vertices, triangles, colors = [], [], []
        blocks: dict[tuple[int,int,int], str] = {}
        x0, z0 = cx*CHUNK_SIZE, cz*CHUNK_SIZE
        for x in range(x0, x0+CHUNK_SIZE):
            for z in range(z0, z0+CHUNK_SIZE):
                # Nothing can exist above the surface except a short tree canopy.
                # Skip the empty upper atmosphere instead of querying all 64 cells.
                top = terrain_height(x, z)
                for y in range(min(WORLD_HEIGHT, top + 7)):
                    block = self.block_at(x,y,z)
                    if block:
                        blocks[(x,y,z)] = block
        for (x,y,z), block in blocks.items():
            tint = PALETTE.get(block, PALETTE["stone"])
            for normal, corners in FACES:
                nx,ny,nz = normal
                neighbour = (x+nx,y+ny,z+nz)
                # Cross-chunk neighbour queries use the same deterministic world/edit data.
                if blocks.get(neighbour) or self.block_at(*neighbour):
                    continue
                start = len(vertices)
                vertices.extend((x+vx, y+vy, z+vz) for vx,vy,vz in corners)
                triangles.extend(((start,start+2,start+1),(start,start+3,start+2)))
                colors.extend((tint,tint,tint,tint))
        if not vertices:
            empty = Entity(enabled=False, name=f"chunk-{cx}-{cz}")
            empty.blocks = {}
            return empty
        mesh = Mesh(vertices=vertices, triangles=triangles, colors=colors,
                    mode="triangle", static=True)
        mesh.generate_normals(smooth=False)
        entity = Entity(model=mesh, collider="mesh", name=f"chunk-{cx}-{cz}")
        entity.blocks = blocks
        self.solid.update(blocks)
        return entity

    def rebuild_chunk(self, cx: int, cz: int) -> None:
        key = (cx,cz)
        old = self.chunks.pop(key, None)
        if old:
            for pos in old.blocks:
                self.solid.pop(pos, None)
            old.disable()
            del old
        self.chunks[key] = self._chunk_mesh(cx,cz)

    def update_around(self, x: float, z: float) -> None:
        cx, cz = math.floor(x/CHUNK_SIZE), math.floor(z/CHUNK_SIZE)
        wanted = {(cx+dx,cz+dz) for dx in range(-VIEW_DISTANCE,VIEW_DISTANCE+1)
                  for dz in range(-VIEW_DISTANCE,VIEW_DISTANCE+1)}
        for key in list(self.chunks):
            if key not in wanted:
                old = self.chunks.pop(key)
                for pos in old.blocks:
                    self.solid.pop(pos, None)
                old.disable()
                del old
        for key in wanted:
            if key not in self.chunks:
                self.rebuild_chunk(*key)

    def recover_player_if_embedded(self, player) -> bool:
        """Last-resort anti-clip guard; normal mesh collision remains primary."""
        px, pz = math.floor(player.x), math.floor(player.z)
        start_y = min(WORLD_HEIGHT - 1, math.floor(player.y + 0.1))
        # If the player's feet have entered a solid column, climb to the top
        # of its contiguous blocks instead of leaving the player underground.
        if self.block_at(px, start_y, pz) is not None:
            top_y = start_y
            while top_y + 1 < WORLD_HEIGHT and self.block_at(px, top_y + 1, pz) is not None:
                top_y += 1
            player.y = top_y + 1.06
            if hasattr(player, "velocity"):
                player.velocity.y = 0
            return True
        for y in range(start_y - 1, -1, -1):
            if self.block_at(px, y, pz) is not None:
                block_top = y + 1.0
                if player.y < block_top - 0.02:
                    player.y = block_top + 0.06
                    if hasattr(player, "velocity"):
                        player.velocity.y = 0
                    return True
                return False
        if player.y < -2:
            player.y = terrain_height(px, pz) + 2.0
            if hasattr(player, "velocity"):
                player.velocity.y = 0
            return True
        return False

    def close(self) -> None:
        for entity in self.chunks.values():
            entity.disable()
        self.chunks.clear()
        self.solid.clear()
        self.db.commit()
        self.db.close()
