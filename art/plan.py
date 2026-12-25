"""The numbers that the art scripts and the watch share, and what a world is made of. It runs with and without Blender.

Places are metres east and north of a world's middle, and up from its floor.
"""
import importlib
import math
import random
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
WORLDS = ("school", "vault", "house", "fell", "between")

FOCAL = 320
SCREEN = 466
HORIZON = 190
EYE, AHEAD = 2.1, 3.7
# Farther off than this, in metres, small parts are left out and an arch is a single picture.
SIMPLE = 10
# Pixels to a metre of texture at a metre from the nearest place the camera can stand, and the most and least of them.
FINE, FINEST, COARSEST = 130, 28, 11
# A world comes to the watch in square chunks of this many metres, and it holds only those near the camera.
CHUNK = 20.0
# Pixels to a metre of the floor's three maps, from the one round the camera to the one of the whole world, metres to a
# tile of the finest and to a piece of the middle one.
FLOOR_FINE, FLOOR_COARSE, FLOOR_WHOLE = 40, 20, 3.2
FLOOR_TILE, FLOOR_PIECE = 2.5, 5.0
# Metres of floor pictured beyond each side of a chunk, so that light runs on from one chunk to the next.
FLOOR_SPARE = 2.5

# The panorama of what is too far off to be a model. Column 0 is north and columns run clockwise.
FAR_AROUND = 1344
FAR_FOCAL = FAR_AROUND / (2 * math.pi)
FAR_ABOVE, FAR_BELOW = 144, 16
FAR_AWAY = 70.0

# The floor is first drawn into a buffer as if seen from above, turned with the camera, then stretched on to the
# screen in strips. Distances along it are in camera heights, so they hold at any height.
PLAN_WIDE, NEAR_ROWS, FAR_ROWS = 448, 240, 208
PLAN_NEAREST, PLAN_MIDDLE, PLAN_FARTHEST = 0.9, 3.0, 17.0

# Where what stands in for others is pictured, in metres east.
STUDIO = 400.0

LIGHTS = ("morning", "evening", "sky", "lamps")


def turned(x, y, turn):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, p[2])


class Thing:
    """Something solid that the watch sorts by distance. Its faces are rectangles, seen from in front with the first
    corner at the top left. `paint` names a face's picture: things of one kind share it."""

    def __init__(self, name, kind, x, y, turn=0, head=""):
        self.name, self.kind, self.x, self.y, self.turn, self.head = name, kind, x, y, turn, head
        self.faces = []

    def face(self, name, corner, right, down, columns=1, reach=(0.4, 0.5), both=False, until=None):
        at = turned(0, 0, self.turn)
        o, u, v = turned(self.x, self.y, self.turn)(corner), at(right), at(down)
        self.faces.append(dict(name=f"{self.name.replace('/', '-')}-{name}", paint=f"{self.kind}-{name}", o=o, u=u, v=v, columns=columns, reach=reach, both=both, until=until))

    def box(self, w, d, h, columns=1, base=0.0, reach=(0.4, 0.5), top=False, sides=("front", "back", "east", "west"), until=None):
        every = dict(
            front=((-w / 2, -d / 2, base + h), (w, 0, 0)), back=((w / 2, d / 2, base + h), (-w, 0, 0)),
            east=((w / 2, -d / 2, base + h), (0, d, 0)), west=((-w / 2, d / 2, base + h), (0, -d, 0)))
        for name in sides:
            corner, right = every[name]
            self.face(name, corner, right, (0, 0, -h), columns, reach, until=until)
        if top:
            self.face("top", (-w / 2, d / 2, base + h), (w, 0, 0), (0, -d, 0), columns, reach, until=until)
        return self


class Piece:
    """A model that stands in a world. `kind` names its shape: two pieces of one kind look the same but for their light.

    A subclass gives `things()`, `model(kit)` in its own place, and `solids()`: boxes to bump into and to stand on, each
    x, y, turn, width, depth, height and, for a gable, how much it falls for each metre from the ridge."""

    kind = ""

    def __init__(self, x, y, turn=0):
        self.x, self.y, self.turn = x, y, turn
        self.name = ""

    def thing(self, part="", dx=0.0, dy=0.0, head=""):
        at = turned(self.x, self.y, self.turn)((dx, dy, 0))
        return Thing(f"{self.name}/{part}" if part else self.name, f"{self.kind}-{part}" if part else self.kind, at[0], at[1], self.turn, head)

    def things(self):
        return []

    def model(self, kit):
        pass

    def solids(self):
        return []

    def seed(self):
        return random.Random(self.kind)


@dataclass
class Sprite:
    """Something that looks the same from every side, so one picture that always faces the camera will do."""

    kind: str
    wide: float
    tall: float
    model: object
    # x, y, scale and height of the foot.
    at: list
    px: int = 40
    # How far its foot reaches forward from its middle, and the metres beyond which it is left out.
    foot: float = 0.0
    until: int = 99
    # Radius and height to bump into. A radius of 0 is walked through.
    solid: tuple = (0.0, 0.0)
    # Half the width and depth of the ground it covers. The floor's light is made up there, for none gets in under it and
    # one can come so near that the watch leaves the picture out.
    covers: tuple = ()
    # The height of a light in it and the light's size in metres. The watch adds a glow there while the lamps burn.
    glow: tuple = (0.0, 0.0)
    # The hours it is there, or all.
    hours: tuple = (0, 1, 2, 3, 4)
    # Or a picture of things that stand in the world: their names, the middle of them, and the side it is taken from, in
    # degrees from the south by way of the east. It stands in for them within so many degrees of that.
    of: tuple = ()
    around: tuple = (0.0, 0.0)
    view: float = 0.0
    within: float = 180.0


@dataclass
class Group:
    """Things near one spot that give way to a single picture of them all, beyond so many metres from there."""

    x: float
    y: float
    until: float
    # The kinds of pieces and sprites in it, and how far from the spot they can be.
    kinds: tuple
    radius: float
    # The sprite that takes their place, or one for each side. It has nowhere of its own to stand.
    stand_in: str | tuple

    def has(self, kind, x, y):
        return kind in self.kinds and math.dist((x, y), (self.x, self.y)) < self.radius


@dataclass
class World:
    name: str
    pieces: list
    sprites: list
    # The colours of each light, one dictionary for each hour: see worlds/school.py.
    hours: list
    # Blender code: what lies on the ground, what is far off, and extra paints and lamps.
    ground: object
    far: object
    lamps: list
    paints: dict = field(default_factory=dict)
    # Where the camera can be, as circles: x, y, radius.
    grounds: list = field(default_factory=list)
    # The same where the floor is also kept at its finest, if that isn't everywhere the camera can be.
    fine: list = field(default_factory=list)
    # High places that one can climb to, as x, y and the camera's height.
    lookouts: list = field(default_factory=list)
    # The suns of morning and evening, as directions to them.
    suns: dict = field(default_factory=lambda: dict(morning=(0.62, -0.68, 0.95), evening=(-0.92, -0.22, 0.42)))
    # True where nothing can be stood on, for floors with a sea or a sky under them.
    outside: object = None
    # A place in the chunk whose ground goes on beyond the map, or None for the first chunk.
    edge: tuple = None
    # Metres from the middle to each edge, in whole chunks.
    half: float = 20.0
    # How far off, in metres, the panorama seems to be when one walks.
    away: float = FAR_AWAY
    # Kinds of pieces that are seen from everywhere, so the watch always holds them.
    landmarks: tuple = ()
    groups: list = field(default_factory=list)

    def stands(self, sprite):
        """Where a sprite's models go. One that only takes the place of others is pictured well away from the world."""
        return sprite.at or [(STUDIO + 40 * self.sprites.index(sprite), 0)]

    def group(self, kind, x, y):
        """Which group something is in, counted from 1, or 0."""
        return next((n + 1 for n, g in enumerate(self.groups) if g.has(kind, x, y)), 0)

    def name_all(self):
        seen = {}
        for p in self.pieces:
            n = seen[p.kind] = seen.get(p.kind, -1) + 1
            p.name = f"{p.kind}@{n}"
        return self

    def things(self):
        return [t for p in self.pieces for t in p.things()]

    @property
    def across(self):
        return round(2 * self.half / CHUNK)

    def chunk(self, x, y):
        """The chunk a place is in, by column from the west and row from the north."""
        inside = lambda v: min(max(int(v // CHUNK), 0), self.across - 1)
        return inside(x + self.half), inside(self.half - y)

    def corner(self, i, j):
        """The north-west corner of a chunk."""
        return -self.half + i * CHUNK, self.half - j * CHUNK

    def lands(self):
        """The chunks that have any floor in them."""
        out = []
        for j in range(self.across):
            for i in range(self.across):
                x, y = self.corner(i, j)
                spots = ((x + a / 2, y - b / 2) for a in range(-1, 42) for b in range(-1, 42))
                if not self.outside or any(not self.outside(*at) for at in spots):
                    out.append((i, j))
        return out


def load(name):
    return importlib.import_module(f"worlds.{name}").world().name_all()


def strips(near, far):
    """The strips' edges between two distances. One scale serves a whole strip, so at its ends what lies at the side of
    the round screen is out of place by some pixels: 5 near the camera, and up to 19 where the floor is small."""
    out = [near]
    while out[-1] < far:
        down = FOCAL / out[-1]
        y = min(HORIZON + down, SCREEN - 24)
        half = math.sqrt(max((SCREEN / 2) ** 2 - (y - SCREEN / 2) ** 2, 1))
        off = 5 if down > 107 else 7 + (120 - down) / 100 * 12
        out.append(out[-1] * (1 + min(2 * off / half, 0.2)))
    fit = math.log(far / near) / math.log(out[-1] / near)
    return [near * (n / near) ** fit for n in out]


def plan_scales():
    """Pixels to a camera height, across and along, in the near and the far half of the buffer."""
    across = lambda far: (PLAN_WIDE - 8) / (SCREEN / FOCAL * far)
    return [(across(PLAN_MIDDLE), NEAR_ROWS / (PLAN_MIDDLE - PLAN_NEAREST)), (across(PLAN_FARTHEST), FAR_ROWS / (PLAN_FARTHEST - PLAN_MIDDLE))]
