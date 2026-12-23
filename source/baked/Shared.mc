// Written by art/bake.py.
import Toybox.Lang;

const FOCAL = 320.0;
const HORIZON = 190.0;
const LIGHT_COLUMNS = 2;
const LIGHT_SLOTS = 8;
const PAGE_WIDE = 192;
const PAGE_HIGH = 132;
const SKY_ROWS = 48;
const CHUNK_METRES = 20.0;
// Pixels to a metre of the floor's light, and of its maps.
const FLOOR_LIGHT = 6.4;
const FLOOR_FINE = 40.0;
const FLOOR_COARSE = 20.0;
const FLOOR_WHOLE = 3.2;
const TILE_METRES = 2.5;
const TILE_PIXELS = 100;
const TILES_ACROSS = 8;
const PIECE_METRES = 5.0;
const PIECE_PIXELS = 100;
const PIECES_ACROSS = 4;
const WHOLE_PIXELS = 64;
const SHEET_ACROSS = 2;
const PLAN_WIDE = 448;
const NEAR_ROWS = 240;
const FAR_ROWS = 208;
const PLAN_NEAREST = 0.9;
const PLAN_MIDDLE = 3.0;
const PLAN_FARTHEST = 17.0;
// The edges of the floor's strips, in camera heights from the camera.
const NEAR_STRIPS = [0.9, 1.0167, 1.1485, 1.2974, 1.4416, 1.5662, 1.6873, 1.8091, 1.9335, 2.0618, 2.1948, 2.3334, 2.4781, 2.6297, 2.7997, 3.0] as Array<Float>;
const FAR_STRIPS = [3.0, 3.2282, 3.4974, 3.8148, 4.1891, 4.6305, 5.1512, 5.7659, 6.4917, 7.3492, 8.3628, 9.5617, 10.98, 12.6588, 14.6463, 17.0] as Array<Float>;
// Pixels of the floor's buffer to a camera height, across and along.
const NEAR_SCALE = [100.7153, 114.2857] as Array<Float>;
const FAR_SCALE = [17.7733, 14.8571] as Array<Float>;
const GROUND_STEP = 0.25;
const GROUND_UNIT = 0.06;
const GROUND_ACROSS = 80;
const FAR_PIECES = 8;
const FAR_FOCAL = 213.904;
const FAR_WIDE = 1344;
const FAR_HIGH = 160;
const FAR_ABOVE = 144;
