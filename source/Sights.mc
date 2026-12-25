import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

// As in art/sights.py: metres to a cell, cells to a side of what is loaded at once, headings, and lists for each cell.
const SIGHT_METRES = 2.5;
const SIGHT_BLOCK = 2;
const SIGHT_WAYS = 16;
const SIGHT_LEVELS = 3;
// An eye above these uses the lists made from higher up.
const SIGHT_LOW_EYE = 2.45;
const SIGHT_MIDDLE_EYE = 5.6;
const SIGHTS_HELD = 3;
const SIGHT_AHEAD = 3.0;
const NO_SIGHT = -1;
// In cells, and in headings.
const SIGHT_SLACK = 0.09;

// Gives the resources for a row of blocks.
typedef SightRows as Method(row as Number) as Array<ResourceId?>;

// What is seen from every spot of a world, baked, farthest first. An entry has a bit for each heading, then which of its
// chunk's faces or sprites it is, which chunk, whether it is near, and whether it belongs to a group.
class Sights {
    private var mRows as SightRows;
    private var mHalf as Float;
    private var mAcross as Number;
    // The cell and heading that `spot` said last.
    private var mI as Number = 0;
    private var mJ as Number = 0;
    private var mWay as Number = 0;
    // The blocks that were used last come first.
    private var mKeys as Array<Number> = [] as Array<Number>;
    private var mBlocks as Array<Array<Array<Number>>> = [] as Array<Array<Array<Number>>>;

    function initialize(rows as SightRows, half as Float) {
        mRows = rows;
        mHalf = half;
        mAcross = Math.round(2 * half / SIGHT_METRES / SIGHT_BLOCK).toNumber();
    }

    // One number for the block, with the lists for each height apart.
    private function blockOf(i as Number, j as Number, level as Number) as Number {
        return (j * mAcross + i) * SIGHT_LEVELS + level;
    }

    private function level(eye as Eye) as Number {
        return eye.z <= SIGHT_LOW_EYE ? 0 : eye.z <= SIGHT_MIDDLE_EYE ? 1 : 2;
    }

    // One number for the cell, the height and the heading. While it stays the same, so does what is seen. It changes a
    // little beyond the edge, or whoever walks along one would get a new list in every frame.
    function spot(eye as Eye) as Number {
        var east = (eye.x + mHalf) / SIGHT_METRES;
        var south = (mHalf - eye.y) / SIGHT_METRES;
        var across = mAcross * SIGHT_BLOCK;
        if (east < 0 || south < 0 || east >= across || south >= across) { return NO_SIGHT; }
        var i = mI;
        var j = mJ;
        if (east < i - SIGHT_SLACK || south < j - SIGHT_SLACK || east > i + 1 + SIGHT_SLACK || south > j + 1 + SIGHT_SLACK) {
            i = east.toNumber();
            j = south.toNumber();
            mI = i;
            mJ = j;
        }
        var way = eye.heading * SIGHT_WAYS / FULL_TURN;
        var off = way - mWay;
        if (off > SIGHT_WAYS / 2) { off -= SIGHT_WAYS; } else if (off < -SIGHT_WAYS / 2) { off += SIGHT_WAYS; }
        if (off > 0.5 + SIGHT_SLACK || off < -0.5 - SIGHT_SLACK) { mWay = Math.round(way).toNumber(); }
        return ((j * across + i) * SIGHT_LEVELS + level(eye)) * SIGHT_WAYS + (mWay & (SIGHT_WAYS - 1));
    }

    function list(spot as Number) as Array<Number>? {
        var cell = spot / SIGHT_WAYS / SIGHT_LEVELS;
        var across = mAcross * SIGHT_BLOCK;
        var i = cell % across;
        var j = cell / across;
        var block = fetch(blockOf(i / SIGHT_BLOCK, j / SIGHT_BLOCK, spot / SIGHT_WAYS % SIGHT_LEVELS));
        return block == null ? null : block[j % SIGHT_BLOCK * SIGHT_BLOCK + i % SIGHT_BLOCK];
    }

    // Loads what is needed next if the eye goes on as it does, before it is needed.
    function prepare(eye as Eye) as Void {
        var i = ((eye.x + eye.sin * SIGHT_AHEAD + mHalf) / SIGHT_METRES / SIGHT_BLOCK).toNumber();
        var j = ((mHalf - eye.y - eye.cos * SIGHT_AHEAD) / SIGHT_METRES / SIGHT_BLOCK).toNumber();
        if (i >= 0 && j >= 0 && i < mAcross && j < mAcross) { fetch(blockOf(i, j, level(eye))); }
    }

    private function fetch(key as Number) as Array<Array<Number>>? {
        var at = mKeys.indexOf(key);
        if (at == 0) { return mBlocks[0]; }
        var block;
        if (at < 0) {
            var across = mAcross * SIGHT_LEVELS;
            var id = mRows.invoke(key / across)[key % across];
            if (id == null) { return null; }
            block = WatchUi.loadResource(id) as Array<Array<Number>>;
        } else {
            block = mBlocks[at];
            mKeys.remove(key);
            mBlocks.remove(block);
        }
        mKeys = ([key] as Array<Number>).addAll(mKeys.slice(0, SIGHTS_HELD - 1));
        mBlocks = ([block] as Array<Array<Array<Number>>>).addAll(mBlocks.slice(0, SIGHTS_HELD - 1));
        return block;
    }
}
