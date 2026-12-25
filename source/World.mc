import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.StringUtil;
import Toybox.System;
import Toybox.WatchUi;

typedef Picture as Graphics.BufferedBitmap;
typedef Six as [Float, Float, Float, Float, Float, Float];
typedef Look as { :transform as Graphics.AffineTransform, :tintColor as Graphics.ColorType, :filterMode as Graphics.FilterMode };

const FULL_TURN = 6.2831855;
const HALF_TURN = 3.1415927;
const HOURS = 5;
const LAST_HOUR = 4;
const EYE_ABOVE = 2.1;

function newPicture(width as Number, height as Number) as Picture {
    return Graphics.createBufferedBitmap({:width => width, :height => height, :alphaBlending => Graphics.ALPHA_BLENDING_PARTIAL}).get() as Picture;
}

function clean(dc as Graphics.Dc) as Void {
    dc.setColor(Graphics.COLOR_TRANSPARENT, Graphics.COLOR_TRANSPARENT);
    dc.clear();
}

function unpack(text as String) as ByteArray {
    return StringUtil.convertEncodedString(text, {
        :fromRepresentation => StringUtil.REPRESENTATION_STRING_BASE64,
        :toRepresentation => StringUtil.REPRESENTATION_BYTE_ARRAY
    }) as ByteArray;
}

function within(angle as Numeric) as Float {
    while (angle > HALF_TURN) { angle -= FULL_TURN; }
    while (angle < -HALF_TURN) { angle += FULL_TURN; }
    return angle.toFloat();
}

// As much graphics memory as a world ever takes.
const ROOM_SIDE = 800;
const ROOM_PICTURES = 5;

// Throws when there isn't room for all of a world. In a pool that is nearly full a bitmap can fail to decode after
// onUpdate, and then nothing can catch it (seen in Garmin's simulator).
function checkRoom() as Void {
    var all = [] as Array<Picture>;
    for (var i = 0; i < ROOM_PICTURES; i++) { all.add(newPicture(ROOM_SIDE, ROOM_SIDE)); }
}

// Higher than anyone can fly, so that nobody leaves the map.
const OUTSIDE = 15.0;

// Chunks nearer than this many metres are wanted, and those beyond the second are let go of.
const LOAD_REACH = 40.0;
const KEEP_REACH = 46.0;
const SCAN_CHUNKS = 3;
// Once all that is wanted is held, nothing changes until the hero has gone this far.
const SCAN_METRES = 1.5;
// What is wanted at once after a jump to another place.
const ARRIVE_REACH = 9.0;
// What is wanted before the eyes open. The rest comes while one looks round.
const OPEN_REACH = 26.0;
const GROUNDS_HELD = 6;
const SCAN_EVERY = 9;
const PART_OPENED = 0.15;

// The heights of a chunk, to stand at or for the camera.
class Heights {
    var key as Number;
    var map as ByteArray;

    function initialize(which as Number, id as ResourceId) {
        key = which;
        map = unpack((WatchUi.loadResource(id) as Dictionary<String, String>).values()[0] as String);
    }
}

// A world of any size. Of its chunks only those near the camera are held.
class World {
    var name as String;
    var shop as Shop;
    var floor as Floor;
    var sky as Sky;
    var town as Town;
    var lights as Lights;
    var stairs as Boolean;
    var width as Number;
    var height as Number;
    // Metres from the middle to each edge, and how many chunks lie side by side.
    var half as Float;
    var across as Number;
    private var mIds as Array<ResourceId?>;
    private var mChunks as Array<Chunk?>;
    private var mGrowing as Chunk?;
    private var mGroundIds as Array<ResourceId?>;
    // The heights that were used last come first.
    private var mGrounds as Array<Heights> = [] as Array<Heights>;
    // Those that were asked last: one to stand at and one for the camera.
    private var mLatest as Array<Heights?> = [null, null] as Array<Heights?>;
    private var mScan as Number = 0;
    private var mLoaded as Number = 0;
    // Where the hero was when there was nothing left to load.
    private var mDoneX as Float = NOT_SEEN;
    private var mDoneY as Float = NOT_SEEN;
    private var mEye as Eye = new Eye();

    function initialize(which as String, wide as Number, tall as Number, hour as Number) {
        name = which;
        stairs = $.hasStairs(which);
        width = wide;
        height = tall;
        var kit = $.worldKit(which);
        var book = WatchUi.loadResource(kit[0] as ResourceId) as Dictionary;
        half = (book["half"] as Numeric).toFloat();
        across = Math.round(2 * half / CHUNK_METRES).toNumber();
        mIds = kit[3] as Array<ResourceId?>;
        mGroundIds = kit[4] as Array<ResourceId?>;
        mChunks = new Array<Chunk?>[mIds.size()];
        shop = new Shop(book, kit[1] as Array<ResourceId>, kit[2] as Array<ResourceId>, hour);
        lights = new Lights(shop, book["fires"] as Array<Array<Float>>?);
        floor = new Floor(wide, tall, shop, lights, book, $.under(which), $.softOf(which), across);
        sky = new Sky(wide, tall, shop, (book["away"] as Numeric).toFloat());
        var sights = $.sightsOf(which);
        town = new Town(wide, shop, book, sights == null ? null : new Sights(sights, half), lights);
        shop.stock(floor, sky, town);
        floor.stand(self);
        // Landmarks are never let go of.
        grown(new Chunk(kit[5] as ResourceId, 0));
    }

    function close() as Void {
        floor.stand(null);
        town.close();
        shop.close();
    }

    private function grown(chunk as Chunk) as Void {
        while (chunk.grow(town.shapes, town.listed())) {}
        town.add(chunk);
    }

    // The chunk by column and row, if it is held.
    function chunk(i as Number, j as Number) as Chunk? {
        return i < 0 || j < 0 || i >= across || j >= across ? null : mChunks[j * across + i];
    }

    // Whether there is such a chunk, held or not.
    function exists(i as Number, j as Number) as Boolean {
        return i >= 0 && j >= 0 && i < across && j < across && mIds[j * across + i] != null;
    }

    // Takes one small step towards holding what is near. False when there is nothing to do.
    private function step(x as Float, y as Float, reach as Float) as Boolean {
        var growing = mGrowing;
        if (growing != null) {
            if (!growing.grow(town.shapes, town.listed())) {
                town.add(growing);
                mGrowing = null;
            }
            return true;
        }
        var i0 = ((x + half) / CHUNK_METRES).toNumber();
        var j0 = ((half - y) / CHUNK_METRES).toNumber();
        var best = -1;
        var least = reach;
        for (var j = j0 - SCAN_CHUNKS; j <= j0 + SCAN_CHUNKS; j++) {
            for (var i = i0 - SCAN_CHUNKS; i <= i0 + SCAN_CHUNKS; i++) {
                if (!exists(i, j) || mChunks[j * across + i] != null) { continue; }
                var far = farFrom(i, j, x, y);
                if (far < least) {
                    least = far;
                    best = j * across + i;
                }
            }
        }
        if (best >= 0) {
            var next = new Chunk(mIds[best] as ResourceId, best + 1);
            mChunks[best] = next;
            mGrowing = next;
            return true;
        }
        for (var k = 0; k < mChunks.size(); k++) {
            var one = mChunks[k];
            if (one != null && farFrom(k % across, k / across, x, y) > KEEP_REACH) {
                town.drop(one);
                mChunks[k] = null;
                return true;
            }
        }
        return false;
    }

    // Metres to the nearest side of a chunk, and 0 inside it.
    private function farFrom(i as Number, j as Number, x as Float, y as Float) as Float {
        var dx = (x + half - (i + 0.5) * CHUNK_METRES).abs() - CHUNK_METRES / 2;
        var dy = (half - y - (j + 0.5) * CHUNK_METRES).abs() - CHUNK_METRES / 2;
        if (dx < 0) { dx = 0.0; }
        if (dy < 0) { dy = 0.0; }
        return Math.sqrt(dx * dx + dy * dy).toFloat();
    }

    // Goes on loading while the hero walks.
    function stream(x as Float, y as Float) as Void {
        mScan++;
        if (mGrowing != null || (mScan % SCAN_EVERY == 0 && (x - mDoneX).abs() + (y - mDoneY).abs() > SCAN_METRES)) {
            if (!step(x, y, LOAD_REACH)) {
                mDoneX = x;
                mDoneY = y;
            }
        }
        if (mScan % SCAN_EVERY != 3) { return; }
        // The heights of the next chunk too, before anybody needs them. The camera comes after the hero.
        if (fetch(x, y, across * across)) { return; }
        for (var side = -1; side <= 1; side += 2) {
            if (fetch(x + side * ARRIVE_REACH, y, 0) || fetch(x, y + side * ARRIVE_REACH, 0)) { return; }
        }
    }

    // Holds at least what is close by, however long that takes.
    function arrive(x as Float, y as Float) as Void {
        while (step(x, y, ARRIVE_REACH)) {}
    }

    // The same for what is wanted to begin with, for about this long. False when it is done.
    function gather(x as Float, y as Float, ms as Number) as Boolean {
        var until = System.getTimer() + ms;
        do {
            if (!step(x, y, OPEN_REACH)) { return false; }
        } while (System.getTimer() < until);
        return true;
    }

    // Where the first look round will be from.
    function face(x as Float, y as Float, way as Float) as Void {
        mEye.x = x;
        mEye.y = y;
        mEye.turn(way);
    }

    // Opens the world a bit at a time, and says how much of it is there.
    function load(ms as Number) as Float {
        var until = System.getTimer() + ms;
        if (mLoaded == 0 && gather(mEye.x, mEye.y, ms)) { return PART_OPENED / 2; }
        if (mLoaded == 0) { floor.look(mEye); }
        var first = floor.pieces();
        // What the eyes open on comes before all else.
        if (mLoaded >= first + FAR_PIECES && town.knows(mEye)) { town.list(mEye, 0.0); }
        while (System.getTimer() < until) {
            var k = mLoaded;
            if (k < first) {
                floor.lay(k);
            } else if (k < first + FAR_PIECES) {
                sky.hang(k - first);
            } else {
                var next = town.dull();
                if (next == null) { next = town.stale(true); }
                if (next == null) { return 1.0; }
                shop.sketch(next);
            }
            mLoaded++;
        }
        var all = first + FAR_PIECES + town.count();
        var part = PART_OPENED + (1 - PART_OPENED) * mLoaded / all;
        return part > 0.99 ? 0.99 : part.toFloat();
    }

    function ground(x as Float, y as Float) as Float {
        return look(false, x, y, OUTSIDE);
    }

    // How high the camera has to be here, with some room around it.
    function roomy(x as Float, y as Float) as Float {
        return look(true, x, y, 0.0);
    }

    private function look(forCamera as Boolean, x as Float, y as Float, beyond as Float) as Float {
        var half = self.half;
        var east = x + half;
        var south = half - y;
        if (east < 0 || south < 0) { return beyond; }
        var i = (east / CHUNK_METRES).toNumber();
        var j = (south / CHUNK_METRES).toNumber();
        var across = self.across;
        if (i >= across || j >= across) { return beyond; }
        var key = j * across + i;
        var kind = forCamera ? 1 : 0;
        if (forCamera) { key += across * across; }
        var held = mLatest[kind];
        if (held == null || held.key != key) {
            held = heights(key);
            if (held == null) { return beyond; }
            mLatest[kind] = held;
        }
        var at = ((south - j * CHUNK_METRES) / GROUND_STEP).toNumber() * GROUND_ACROSS + ((east - i * CHUNK_METRES) / GROUND_STEP).toNumber();
        return held.map[at] * GROUND_UNIT;
    }

    private function heights(key as Number) as Heights? {
        var id = mGroundIds[key];
        if (id == null) { return null; }
        for (var k = 0; k < mGrounds.size(); k++) {
            var one = mGrounds[k];
            if (one.key != key) { continue; }
            for (var n = k; n > 0; n--) { mGrounds[n] = mGrounds[n - 1]; }
            mGrounds[0] = one;
            return one;
        }
        if (mGrounds.size() >= GROUNDS_HELD) {
            // What is in use stays, or it would be held as one more.
            var last = GROUNDS_HELD - 1;
            while (mLatest.indexOf(mGrounds[last]) >= 0) { last--; }
            mGrounds.remove(mGrounds[last]);
        }
        var fresh = new Heights(key, id);
        mGrounds = ([fresh] as Array<Heights>).addAll(mGrounds);
        return fresh;
    }

    // True when a chunk's heights had to be loaded for this place. Those for the camera come after all others.
    private function fetch(x as Float, y as Float, first as Number) as Boolean {
        var i = ((x + half) / CHUNK_METRES).toNumber();
        var j = ((half - y) / CHUNK_METRES).toNumber();
        if (!exists(i, j)) { return false; }
        var key = first + j * across + i;
        for (var k = 0; k < mGrounds.size(); k++) { if (mGrounds[k].key == key) { return false; } }
        heights(key);
        return true;
    }
}

class Eye {
    var x as Float = 0.0;
    var y as Float = 0.0;
    var z as Float = EYE_ABOVE;
    var heading as Float = 0.0;
    var sin as Float = 0.0;
    var cos as Float = 1.0;
    var horizon as Float = HORIZON;

    function turn(way as Float) as Void {
        heading = way;
        sin = Math.sin(way).toFloat();
        cos = Math.cos(way).toFloat();
    }
}
