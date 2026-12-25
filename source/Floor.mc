import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

const PATCH_TILES = 5;
const PATCH_AHEAD = 4.0;
// Above this the camera sees more floor than the fine patch covers.
const PATCH_HIGHEST = 2.5;
// From a tile's middle to its corner.
const TILE_REACH = 1.8;
const NOTHING = -1;
const UNKNOWN = -2;
// The middle map is this many pieces across, and lies a little ahead of the camera.
const WINDOW = 7;
const WINDOW_AHEAD = 6.0;
// It moves on when the camera is this far off its middle, in pieces.
const WINDOW_SLACK = 0.7;
// Metres beyond the edge of the view in which a part of a map is laid all the same.
const PART_SPARE = 0.3;
const PLAN_HIGH = NEAR_ROWS + FAR_ROWS;

// Three maps, one inside another: a coarse one of the whole world, one of 35 metres round the camera, and a much finer
// patch of what is close by. The last two wrap round: a piece that comes in takes the place of one that went out, and
// nothing is moved. Copying a map onto itself with a clear() between left it empty on the watch (firmware 8.26).
class Floor {
    private var mShop as Shop;
    private var mLights as Lights;
    private var mWorld as World?;
    // For each chunk its paint in the coarse map and where its light is, or null.
    private var mOverview as Array<Array<Number>?>;
    private var mAcross as Number;
    private var mHalf as Float;
    private var mWhole as Picture;
    private var mWholeDc as Graphics.Dc;
    // The first piece of the middle map from the west and the north, and which piece each part of it holds under which
    // light: 0 while there is nothing yet.
    private var mPieceWest as Number = 0;
    private var mPieceNorth as Number = 0;
    private var mPieces as Array<Number> = new Array<Number>[WINDOW * WINDOW];
    private var mPieceStamps as Array<Number> = new Array<Number>[WINDOW * WINDOW];
    private var mBehind as Number = 0;
    private var mUnder as Under?;
    // The colour of a footprint, or 0 where the ground is hard.
    private var mSoft as Number;
    // How far the sea has come over the floor, from 0 to 1.
    var flood as Float = 0.0;
    private var mMap as Picture;
    private var mMapDc as Graphics.Dc;
    private var mPatch as Picture;
    private var mPatchDc as Graphics.Dc;
    // Which tile each part of the patch holds, and the light it was painted under, 0 while it is a coarse stand-in. The
    // tile in column i and row j of the world is always in column i and row j of the patch, less a whole number of patches.
    private var mHeld as Array<Number> = [] as Array<Number>;
    private var mHeldStamps as Array<Number> = [] as Array<Number>;
    // The paint of each, or NOTHING where the middle map has to do, or UNKNOWN while its chunk isn't loaded.
    private var mHeldPaints as Array<Number> = [] as Array<Number>;
    private var mWest as Number = NOTHING;
    private var mNorth as Number = NOTHING;
    private var mSharp as Boolean = false;
    // The middles of the patch's tiles that something shows through.
    private var mOpen as Array<Array<Float>> = [] as Array<Array<Float>>;

    private var mPlan as Picture;
    private var mPlanDc as Graphics.Dc;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    private var mLook as { :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };
    private var mSlice as { :bitmapX as Number, :bitmapY as Number, :bitmapWidth as Number, :bitmapHeight as Number, :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };
    private var mStrips as Array<{ :bitmapX as Number, :bitmapY as Number, :bitmapWidth as Number, :bitmapHeight as Number, :transform as Graphics.AffineTransform, :tintColor as Graphics.ColorType, :filterMode as Graphics.FilterMode }>;
    private var mStripNumbers as Array<Six> = [] as Array<Six>;
    private var mHorizon as Float = -1.0;
    // How far below the horizon each strip begins, and how many of them begin on the screen: the nearest often don't.
    private var mStripTops as Array<Float> = [] as Array<Float>;
    private var mStripsSeen as Number = 0;
    private var mFarTint as Number = 0xFFFFFF;
    private var mNearTint as Number = 0xFFFFFF;
    private var mWidth as Number;
    private var mHeight as Number;

    function initialize(width as Number, height as Number, shop as Shop, lights as Lights, book as Dictionary, under as Under?, soft as Number, across as Number) {
        mShop = shop;
        mLights = lights;
        mOverview = book["overview"] as Array<Array<Number>?>;
        mAcross = across;
        mHalf = across * CHUNK_METRES / 2;
        mUnder = under;
        mSoft = soft;
        mWidth = width;
        mHeight = height;
        mWhole = newPicture(across * WHOLE_PIXELS, across * WHOLE_PIXELS);
        mWholeDc = mWhole.getDc();
        mMap = newPicture(WINDOW * PIECE_PIXELS, WINDOW * PIECE_PIXELS);
        mMapDc = mMap.getDc();
        clean(mWholeDc);
        clean(mMapDc);
        for (var i = 0; i < WINDOW * WINDOW; i++) {
            mPieces[i] = NOTHING;
            mPieceStamps[i] = 0;
        }
        mPatch = newPicture(TILE_PIXELS * PATCH_TILES, TILE_PIXELS * PATCH_TILES);
        mPatchDc = mPatch.getDc();
        mPlan = newPicture(PLAN_WIDE, PLAN_HIGH);
        mPlanDc = mPlan.getDc();
        mLook = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        mSlice = {:bitmapX => 0, :bitmapY => 0, :bitmapWidth => 1, :bitmapHeight => 1, :transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        mStrips = [];
        strip(FAR_STRIPS, PLAN_FARTHEST, FAR_SCALE, NEAR_ROWS);
        strip(NEAR_STRIPS, PLAN_MIDDLE, NEAR_SCALE, 0);
    }

    private function strip(edges as Array<Float>, last as Float, scale as Array<Float>, top as Number) as Void {
        for (var k = edges.size() - 1; k > 0; k--) {
            var far = FOCAL / edges[k];
            var near = FOCAL / edges[k - 1];
            var rowFar = top + (last - edges[k]) * scale[1];
            var rowNear = top + (last - edges[k - 1]) * scale[1];
            var across = (far + near) / 2 / scale[0];
            var down = (near - far) / (rowNear - rowFar);
            mStripTops.add(far);
            mStripNumbers.add([across, 0.0, mWidth / 2 - PLAN_WIDE / 2 * across, 0.0, down, far - down * rowFar] as Six);
            var first = Math.floor(rowFar).toNumber();
            mStrips.add({:bitmapX => 0, :bitmapY => first, :bitmapWidth => PLAN_WIDE, :bitmapHeight => Math.ceil(rowNear).toNumber() - first, :transform => new Graphics.AffineTransform(), :filterMode => Graphics.FILTER_MODE_BILINEAR});
        }
    }

    // How far down what lies under it is, in metres.
    function sink(deep as Float) as Void {
        var under = mUnder;
        if (under != null) { under.deep = deep; }
    }

    function advance(ms as Number) as Void {
        var under = mUnder;
        if (under != null) { under.advance(ms); }
    }

    // Whose floor it is, or null to let go of it.
    function stand(world as World?) as Void {
        mWorld = world;
    }

    function pieces() as Number {
        return WINDOW * WINDOW + mOverview.size();
    }

    // Paints one part of the middle map, or after those one chunk of the coarse one.
    function lay(k as Number) as Void {
        if (k < WINDOW * WINDOW) {
            layPiece(k);
            return;
        }
        k -= WINDOW * WINDOW;
        var one = mOverview[k];
        if (one == null || one[0] < 0) { return; }
        tile(mWholeDc, k % mAcross * WHOLE_PIXELS, k / mAcross * WHOLE_PIXELS, WHOLE_PIXELS, one.slice(1, null), 0, 0, 1, one[0], !mShop.holes);
    }

    private function layPiece(slot as Number) as Void {
        var key = mPieces[slot];
        var world = mWorld;
        if (key == NOTHING || world == null) { return; }
        var i = key % (mAcross * PIECES_ACROSS);
        var j = key / (mAcross * PIECES_ACROSS);
        var chunk = world.chunk(i / PIECES_ACROSS, j / PIECES_ACROSS);
        // One that isn't loaded yet is waited for.
        if (chunk == null && world.exists(i / PIECES_ACROSS, j / PIECES_ACROSS)) { return; }
        if (mPieceStamps[slot] == 0) { mBehind--; }
        mPieceStamps[slot] = mShop.stamp;
        if (chunk == null) { return; }
        var a = i % PIECES_ACROSS;
        var b = j % PIECES_ACROSS;
        var which = chunk.floor[b * PIECES_ACROSS + a];
        if (which < 0) { return; }
        tile(mMapDc, slot % WINDOW * PIECE_PIXELS, slot / WINDOW * PIECE_PIXELS, PIECE_PIXELS, chunk.light, a, b, PIECES_ACROSS, which, whole(chunk, a, b));
        enlargeAll(i, j);
    }

    // Moves the middle map along with the camera. What comes in is clear until it is painted, and the coarse map shows there.
    function look(eye as Eye) as Void {
        var last = mAcross * PIECES_ACROSS - WINDOW;
        var west = moved(mPieceWest, (eye.x + eye.sin * WINDOW_AHEAD + mHalf) / PIECE_METRES - WINDOW / 2.0, last);
        var north = moved(mPieceNorth, (mHalf - eye.y - eye.cos * WINDOW_AHEAD) / PIECE_METRES - WINDOW / 2.0, last);
        if (west == mPieceWest && north == mPieceNorth && mPieces[0] != NOTHING) { return; }
        mPieceWest = west;
        mPieceNorth = north;
        mBehind = 0;
        for (var j = north; j < north + WINDOW; j++) {
            for (var i = west; i < west + WINDOW; i++) {
                var slot = j % WINDOW * WINDOW + i % WINDOW;
                var key = j * mAcross * PIECES_ACROSS + i;
                if (mPieces[slot] != key) {
                    mPieces[slot] = key;
                    mPieceStamps[slot] = 0;
                    mMapDc.setClip(i % WINDOW * PIECE_PIXELS, j % WINDOW * PIECE_PIXELS, PIECE_PIXELS, PIECE_PIXELS);
                    clean(mMapDc);
                }
                if (mPieceStamps[slot] == 0) { mBehind++; }
            }
        }
        mMapDc.clearClip();
    }

    private function moved(from as Number, to as Float, last as Number) as Number {
        if ((to - from).abs() < WINDOW_SLACK && mPieces[0] != NOTHING) { return from; }
        var out = Math.round(to).toNumber();
        return out < 0 ? 0 : out > last ? last : out;
    }

    // Pieces have come into view that aren't painted yet.
    function behind() as Boolean {
        return mBehind > 0;
    }

    // Paints the nearest piece of the middle map that is missing. False when none is, or when it can't be painted yet.
    function relay() as Boolean {
        if (mBehind <= 0) { return false; }
        var best = NOTHING;
        var least = 9.0e9;
        var wide = mAcross * PIECES_ACROSS;
        for (var slot = 0; slot < WINDOW * WINDOW; slot++) {
            if (mPieceStamps[slot] != 0) { continue; }
            var dx = mPieces[slot] % wide - mPieceWest - WINDOW / 2;
            var dy = mPieces[slot] / wide - mPieceNorth - WINDOW / 2;
            var far = dx * dx + dy * dy;
            if (far < least) {
                least = far;
                best = slot;
            }
        }
        if (best == NOTHING) { return false; }
        layPiece(best);
        return mPieceStamps[best] != 0;
    }

    // Whether nothing shows through a piece of the middle map.
    private function whole(chunk as Chunk, i as Number, j as Number) as Boolean {
        if (!mShop.holes) { return true; }
        var each = TILES_ACROSS / PIECES_ACROSS;
        for (var b = j * each; b < (j + 1) * each; b++) {
            for (var a = i * each; a < (i + 1) * each; a++) { if (chunk.solid[b * TILES_ACROSS + a] == 0) { return false; } }
        }
        return true;
    }

    // Paints a square that is part of a chunk's floor: the one in column i and row j of `across`.
    private function tile(dc as Graphics.Dc, x as Number, y as Number, side as Number, light as Array<Number>, i as Number, j as Number, across as Number, which as Number, solid as Boolean) as Void {
        var part = CHUNK_METRES * FLOOR_LIGHT / across;
        var scale = side / part;
        var left = light[1] + i * part;
        var top = light[2] + j * part;
        var fromX = left.toNumber() - 1;
        var fromY = top.toNumber() - 1;
        var wide = part.toNumber() + 3;
        dc.setClip(x, y, side, side);
        if (!solid) {
            mShop.paintHoled(dc, x, y, side, i % SHEET_ACROSS * side, j % SHEET_ACROSS * side, which, [light[0], fromX, fromY, wide, wide] as Array<Number>, (fromX - left) * scale, (fromY - top) * scale, scale);
        } else {
            mShop.light(dc, light[0], fromX, fromY, wide, wide, x - (left - fromX) * scale, y - (top - fromY) * scale, scale, scale);
            mShop.paint(dc, x - i % SHEET_ACROSS * side, y - j % SHEET_ACROSS * side, which);
        }
        dc.clearClip();
    }

    // The chunk a tile is in, by the tile's column and row in the world.
    private function chunkOf(i as Number, j as Number) as Chunk? {
        var world = mWorld;
        return world == null ? null : world.chunk(i / TILES_ACROSS, j / TILES_ACROSS);
    }

    // Moves the fine patch to what the camera looks at. New tiles start as an enlargement of the map.
    function follow(eye as Eye) as Void {
        var west = Math.round((eye.x + eye.sin * PATCH_AHEAD + mHalf) / TILE_METRES - PATCH_TILES / 2.0).toNumber();
        var north = Math.round((mHalf - eye.y - eye.cos * PATCH_AHEAD) / TILE_METRES - PATCH_TILES / 2.0).toNumber();
        var all = mAcross * TILES_ACROSS;
        west = west < 0 ? 0 : west > all - PATCH_TILES ? all - PATCH_TILES : west;
        north = north < 0 ? 0 : north > all - PATCH_TILES ? all - PATCH_TILES : north;
        if (west == mWest && north == mNorth) { return; }
        var anew = mWest == NOTHING;
        mWest = west;
        mNorth = north;
        mSharp = false;
        mOpen = [] as Array<Array<Float>>;
        if (mHeld.size() == 0) {
            mHeld = new Array<Number>[PATCH_TILES * PATCH_TILES];
            mHeldStamps = new Array<Number>[PATCH_TILES * PATCH_TILES];
            mHeldPaints = new Array<Number>[PATCH_TILES * PATCH_TILES];
        }
        for (var j = north; j < north + PATCH_TILES; j++) {
            for (var i = west; i < west + PATCH_TILES; i++) {
                var chunk = chunkOf(i, j);
                if (chunk == null || chunk.solid[j % TILES_ACROSS * TILES_ACROSS + i % TILES_ACROSS] == 0) {
                    mOpen.add([(i + 0.5) * TILE_METRES - mHalf, mHalf - (j + 0.5) * TILE_METRES] as Array<Float>);
                }
                var slot = j % PATCH_TILES * PATCH_TILES + i % PATCH_TILES;
                var key = j * all + i;
                if (!anew && mHeld[slot] == key) { continue; }
                mHeld[slot] = key;
                mHeldStamps[slot] = 0;
                mHeldPaints[slot] = paintOf(chunk, i, j);
                enlarge(i, j);
            }
        }
    }

    // Whether anything can be seen through the patch from here.
    private function gaps(eye as Eye) as Boolean {
        if (eye.z >= PATCH_HIGHEST) { return true; }
        var s = eye.sin;
        var c = eye.cos;
        var last = PLAN_MIDDLE * eye.z + TILE_REACH;
        var side = PLAN_WIDE / 2 / NEAR_SCALE[0] * eye.z + TILE_REACH;
        for (var i = 0; i < mOpen.size(); i++) {
            var dx = mOpen[i][0] - eye.x;
            var dy = mOpen[i][1] - eye.y;
            var ahead = dx * s + dy * c;
            if (ahead > last || ahead < -TILE_REACH) { continue; }
            var aside = dx * c - dy * s;
            if (aside < side && aside > -side) { return true; }
        }
        return false;
    }

    // Puts the middle map's picture of a tile on the patch, until the tile is painted, or for good if it has no paint.
    // While there is nothing on that map either, the coarse one has to do.
    private function enlarge(i as Number, j as Number) as Void {
        var dc = mPatchDc;
        var x = i % PATCH_TILES * TILE_PIXELS;
        var y = j % PATCH_TILES * TILE_PIXELS;
        var each = TILES_ACROSS / PIECES_ACROSS;
        var bare = mPieceStamps[j / each % WINDOW * WINDOW + i / each % WINDOW] == 0;
        var fine = bare ? FLOOR_WHOLE : FLOOR_COARSE;
        var scale = FLOOR_FINE / fine;
        var side = (TILE_METRES * fine).toNumber();
        var fromX = i * side;
        var fromY = j * side;
        if (!bare) {
            fromX %= WINDOW * PIECE_PIXELS;
            fromY %= WINDOW * PIECE_PIXELS;
        }
        mMatrix.setMatrix([scale, 0.0, x - fromX * scale, 0.0, scale, y - fromY * scale]);
        mSlice[:bitmapX] = fromX;
        mSlice[:bitmapY] = fromY;
        mSlice[:bitmapWidth] = side;
        mSlice[:bitmapHeight] = side;
        dc.setClip(x, y, TILE_PIXELS, TILE_PIXELS);
        if (mShop.holes) {
            var chunk = chunkOf(i, j);
            if (chunk == null || chunk.solid[j % TILES_ACROSS * TILES_ACROSS + i % TILES_ACROSS] == 0) { clean(dc); }
        }
        dc.drawBitmap2(0, 0, bare ? mWhole : mMap, mSlice);
        dc.clearClip();
    }

    // The same again for the tiles in a piece of the middle map that was painted just now.
    private function enlargeAll(i as Number, j as Number) as Void {
        if (mWest == NOTHING) { return; }
        var each = TILES_ACROSS / PIECES_ACROSS;
        for (var b = j * each; b < (j + 1) * each; b++) {
            for (var a = i * each; a < (i + 1) * each; a++) {
                if (a >= mWest && b >= mNorth && a < mWest + PATCH_TILES && b < mNorth + PATCH_TILES && mHeldStamps[b % PATCH_TILES * PATCH_TILES + a % PATCH_TILES] == 0) { enlarge(a, b); }
            }
        }
    }

    // A footprint, where the ground is soft. It lasts until its tile is painted again, and on the coarse map until the
    // hour changes.
    function tread(x as Float, y as Float, way as Float, aside as Float) as Void {
        var soft = mSoft;
        if (soft == 0) { return; }
        x += Math.cos(way) * aside;
        y -= Math.sin(way) * aside;
        var east = x + mHalf;
        var south = mHalf - y;
        var round = PATCH_TILES * TILE_METRES;
        print(mPatchDc, (east - Math.floor(east / round) * round) * FLOOR_FINE, (south - Math.floor(south / round) * round) * FLOOR_FINE, way, 4, soft);
        round = WINDOW * PIECE_METRES;
        print(mMapDc, (east - Math.floor(east / round) * round) * FLOOR_COARSE, (south - Math.floor(south / round) * round) * FLOOR_COARSE, way, 2, soft);
    }

    // Two overlapping dots: a heel and a sole.
    private function print(dc as Graphics.Dc, x as Numeric, y as Numeric, way as Float, size as Number, colour as Number) as Void {
        dc.setFill(colour);
        dc.fillCircle(x, y, size);
        dc.fillCircle(x + Math.sin(way) * size * 1.3, y - Math.cos(way) * size * 1.3, size);
    }

    // Paints the tile of the patch that most needs it. False when all are sharp.
    function sharpen() as Boolean {
        if (mSharp || mWest == NOTHING) { return false; }
        var stamp = mShop.stamp;
        var stamps = mHeldStamps;
        var paints = mHeldPaints;
        var best = NOTHING;
        var least = 9.0e9;
        var waits = false;
        var all = mAcross * TILES_ACROSS;
        for (var slot = 0; slot < PATCH_TILES * PATCH_TILES; slot++) {
            if (stamps[slot] == stamp || paints[slot] == NOTHING) { continue; }
            var key = mHeld[slot];
            if (paints[slot] == UNKNOWN) {
                paints[slot] = paintOf(chunkOf(key % all, key / all), key % all, key / all);
                if (paints[slot] < 0) {
                    waits = waits || paints[slot] == UNKNOWN;
                    continue;
                }
            }
            var dx = key % all - mWest - PATCH_TILES / 2;
            var dy = key / all - mNorth - PATCH_TILES / 2;
            var far = dx * dx + dy * dy + (stamps[slot] == 0 ? 0 : 20);
            if (far < least) {
                least = far;
                best = slot;
            }
        }
        if (best == NOTHING) {
            mSharp = !waits;
            return false;
        }
        var key = mHeld[best];
        var i = key % all;
        var j = key / all;
        var chunk = chunkOf(i, j) as Chunk;
        tile(mPatchDc, best % PATCH_TILES * TILE_PIXELS, best / PATCH_TILES * TILE_PIXELS, TILE_PIXELS, chunk.light, i % TILES_ACROSS, j % TILES_ACROSS, TILES_ACROSS, paints[best],
            !mShop.holes || chunk.solid[j % TILES_ACROSS * TILES_ACROSS + i % TILES_ACROSS] != 0);
        mHeldStamps[best] = stamp;
        return true;
    }

    private function paintOf(chunk as Chunk?, i as Number, j as Number) as Number {
        return chunk == null ? UNKNOWN : chunk.tiles[j % TILES_ACROSS * TILES_ACROSS + i % TILES_ACROSS];
    }

    // Forgets the patch, because the map it was made from has been painted again.
    function forget() as Void {
        mWest = NOTHING;
    }

    function plan(eye as Eye) as Void {
        var plan = mPlanDc;
        var under = mUnder;
        if (under == null || under.dry(eye)) {
            plan.setColor(mShop.border, mShop.border);
            plan.fillRectangle(0, 0, PLAN_WIDE, PLAN_HIGH);
        } else {
            if (gaps(eye)) { beneath(plan, under, eye, NEAR_SCALE, PLAN_MIDDLE * NEAR_SCALE[1], PLAN_NEAREST, PLAN_MIDDLE, 0, NEAR_ROWS); }
            beneath(plan, under, eye, FAR_SCALE, NEAR_ROWS + PLAN_FARTHEST * FAR_SCALE[1], PLAN_MIDDLE, PLAN_FARTHEST, NEAR_ROWS, FAR_ROWS);
        }
        if (eye.z < PATCH_HIGHEST) {
            plan.setClip(0, 0, PLAN_WIDE, NEAR_ROWS);
            wrapped(plan, eye, NEAR_SCALE, PLAN_MIDDLE * NEAR_SCALE[1], PLAN_NEAREST, PLAN_MIDDLE, mPatch, PATCH_TILES, TILE_METRES, TILE_PIXELS, FLOOR_FINE, mWest, mNorth);
            if (flood > 0 && under != null) { under.wash(plan, eye, mShop.hour, flood); }
        } else {
            plan.setClip(0, 0, PLAN_WIDE, NEAR_ROWS);
            maps(plan, eye, NEAR_SCALE, PLAN_MIDDLE * NEAR_SCALE[1], PLAN_NEAREST, PLAN_MIDDLE);
        }
        var lights = mLights;
        // Up on something, the lamp in the hero's hand doesn't light the ground.
        var pool = lights.carried && eye.z < PATCH_HIGHEST;
        if (pool) { lights.pool(plan, ((PLAN_MIDDLE - ((lights.lampX - eye.x) * eye.sin + (lights.lampY - eye.y) * eye.cos) / eye.z) * NEAR_SCALE[1]).toFloat()); }
        dim(lights.plain, pool ? 0xFFFFFF : lights.plain);
        plan.setClip(0, NEAR_ROWS, PLAN_WIDE, FAR_ROWS);
        maps(plan, eye, FAR_SCALE, NEAR_ROWS + PLAN_FARTHEST * FAR_SCALE[1], PLAN_MIDDLE, PLAN_FARTHEST);
        plan.clearClip();
    }

    // Tints the far strips and the near ones.
    private function dim(far as Number, near as Number) as Void {
        if (far == mFarTint && near == mNearTint) { return; }
        mFarTint = far;
        mNearTint = near;
        for (var k = 0; k < mStrips.size(); k++) { mStrips[k][:tintColor] = k < FAR_STRIPS.size() - 1 ? far : near; }
    }

    // The water and the land that lie under the maps, in some rows of the plan.
    private function beneath(plan as Graphics.Dc, under as Under, eye as Eye, scale as Array<Float>, zero as Float, nearest as Float, farthest as Float, top as Number, rows as Number) as Void {
        var land = under.land(eye, scale, zero, top, top + rows);
        plan.setClip(0, top, PLAN_WIDE, rows);
        if (land == null) {
            plan.setColor(mShop.border, mShop.border);
            plan.fillRectangle(0, top, PLAN_WIDE, rows);
            return;
        }
        under.draw(plan, eye, mShop.hour, scale, zero, nearest, farthest);
        plan.setColor(mShop.border, mShop.border);
        if (land.size() > 2) { plan.fillPolygon(land); }
    }

    // The coarse map, and the middle one over it.
    private function maps(plan as Graphics.Dc, eye as Eye, scale as Array<Float>, zero as Float, nearest as Float, farthest as Float) as Void {
        var across = scale[0] / eye.z;
        var along = scale[1] / eye.z;
        var s = eye.sin;
        var c = eye.cos;
        var dx = -mHalf - eye.x;
        var dy = mHalf - eye.y;
        mMatrix.setMatrix([
            c * across / FLOOR_WHOLE, s * across / FLOOR_WHOLE, PLAN_WIDE / 2 + (dx * c - dy * s) * across,
            -s * along / FLOOR_WHOLE, c * along / FLOOR_WHOLE, zero - (dx * s + dy * c) * along
        ]);
        plan.drawBitmap2(0, 0, mWhole, mLook);
        wrapped(plan, eye, scale, zero, nearest, farthest, mMap, WINDOW, PIECE_METRES, PIECE_PIXELS, FLOOR_COARSE, mPieceWest, mPieceNorth);
    }

    // A map that wraps round, in those of the four parts this cuts it into that the camera sees. It is `many` squares across, and firstWest and
    // firstNorth are the first one that it holds.
    private function wrapped(plan as Graphics.Dc, eye as Eye, scale as Array<Float>, zero as Float, nearest as Float, farthest as Float, map as Picture, many as Number, metres as Float, pixels as Number, fine as Float, firstWest as Number, firstNorth as Number) as Void {
        var round = many * metres;
        var cutX = firstWest % many;
        var cutY = firstNorth % many;
        var s = eye.sin;
        var c = eye.cos;
        // How the sides of the view lean from north to east.
        var rightX = c - VIEW_SLOPE * s;
        var rightY = s + VIEW_SLOPE * c;
        var leftX = c + VIEW_SLOPE * s;
        var leftY = s - VIEW_SLOPE * c;
        var eyeX = eye.x;
        var eyeY = eye.y;
        var eyeZ = eye.z;
        nearest *= eyeZ;
        farthest *= eyeZ;
        var across = scale[0] / eyeZ;
        var along = scale[1] / eyeZ;
        var ax = c * across / fine;
        var bx = s * across / fine;
        var ay = -s * along / fine;
        var by = c * along / fine;
        var half = mHalf;
        var slice = mSlice;
        for (var part = 0; part < 4; part++) {
            var right = part % 2;
            var low = part / 2;
            var wide = right == 0 ? many - cutX : cutX;
            var high = low == 0 ? many - cutY : cutY;
            if (wide == 0 || high == 0) { continue; }
            var west = (firstWest / many + right) * round - half;
            var north = half - (firstNorth / many + low) * round;
            // Its middle from the camera, and half of its size.
            var halfX = wide * metres / 2;
            var halfY = high * metres / 2;
            var x = west + (right == 0 ? cutX : 0) * metres + halfX - eyeX;
            var y = north - (low == 0 ? cutY : 0) * metres - halfY - eyeY;
            var ahead = x * s + y * c;
            var deep = halfX * s.abs() + halfY * c.abs();
            if (ahead + deep < nearest || ahead - deep > farthest
                || x * rightX - y * rightY - halfX * rightX.abs() - halfY * rightY.abs() > PART_SPARE
                || y * leftY - x * leftX - halfX * leftX.abs() - halfY * leftY.abs() > PART_SPARE) { continue; }
            // The matrix lays the whole map, with its corner at west and north.
            west -= eyeX;
            north -= eyeY;
            mMatrix.setMatrix([ax, bx, PLAN_WIDE / 2 + (west * c - north * s) * across, ay, by, zero - (west * s + north * c) * along]);
            slice[:bitmapX] = (right == 0 ? cutX : 0) * pixels;
            slice[:bitmapY] = (low == 0 ? cutY : 0) * pixels;
            slice[:bitmapWidth] = wide * pixels;
            slice[:bitmapHeight] = high * pixels;
            plan.drawBitmap2(0, 0, map, slice);
        }
    }

    function draw(dc as Graphics.Dc, eye as Eye) as Void {
        var strips = mStrips;
        var horizon = eye.horizon;
        if (horizon != mHorizon) {
            mHorizon = horizon;
            mStripsSeen = 0;
            for (var k = 0; k < strips.size() && mStripTops[k] + horizon < mHeight; k++) {
                mStripsSeen++;
                var six = mStripNumbers[k];
                (strips[k][:transform] as Graphics.AffineTransform).setMatrix([six[0], 0.0, six[2], 0.0, six[4], six[5] + horizon]);
            }
        }
        var plan = mPlan;
        var count = mStripsSeen;
        for (var k = 0; k < count; k++) { dc.drawBitmap2(0, 0, plan, strips[k]); }
    }
}
