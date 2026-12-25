import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.WatchUi;

const FLOORS_HELD = 2;
const TEMP_SIDE = 200;
// The part of a seam, at each end, over which its two triangles come to overlap in full.
const SEAM_END = 0.04;
const PLAIN_GAIN = [1.0, 1.0, 1.0] as Array<Numeric>;

// Paints things: their own colours times the light of the hour, a little in every frame.
class Shop {
    // Goes up when the light changes. What was painted under an older one is stale.
    var stamp as Number = 0;
    var hour as Number;
    // The light on something out in the open, the floor's colour beyond its map, and how bright the lamps burn.
    var tint as Number = 0;
    var border as Number = 0;
    var lamps as Float = 0.0;
    // How much brighter this hour's light is baked than it is. See Lights.
    var gain as Array<Numeric> = PLAIN_GAIN;
    // What each level of a colour is times that.
    var bright as ByteArray = new [768]b;
    var paints as Array<ResourceId>;
    // The floor has holes in it, with something else to see through them.
    var holes as Boolean;
    private var mBook as Dictionary;
    private var mFloor as Floor?;
    private var mSky as Sky?;
    private var mTown as Town?;
    // Some of the hour's pages of light, which one each slot holds, and when each was last wanted.
    private var mSheet as Picture = newPicture(PAGE_WIDE * LIGHT_COLUMNS, PAGE_HIGH * LIGHT_SLOTS / LIGHT_COLUMNS);
    private var mPages as Array<Number> = new Array<Number>[LIGHT_SLOTS];
    private var mWanted as Array<Number> = new Array<Number>[LIGHT_SLOTS];
    private var mWants as Number = 0;
    private var mPageCount as Number;
    private var mSheetDc as Graphics.Dc = mSheet.getDc();
    private var mTemp as Picture = newPicture(TEMP_SIDE, TEMP_SIDE);
    private var mTempDc as Graphics.Dc = mTemp.getDc();
    private var mLit as Picture = newPicture(TEMP_SIDE, TEMP_SIDE);
    private var mLitDc as Graphics.Dc = mLit.getDc();
    private var mPlain as Picture = newPicture(TEMP_SIDE, TEMP_SIDE);
    private var mPlainDc as Graphics.Dc = mPlain.getDc();
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    private var mSlice as { :bitmapX as Number, :bitmapY as Number, :bitmapWidth as Number, :bitmapHeight as Number, :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };
    private var mWhole as { :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };
    private var mLights as Array<ResourceId>;
    private var mFarFirst as Number;
    private var mFarLight as Array<Array<Number>>;
    private var mSkyAt as Array<Number>;
    private var mTurn as Boolean = false;
    // The next piece of the floor's map to lay again under a light that changes while everybody watches.
    private var mRelay as Number = 99999;

    private var mFloorHeld as Array<Number> = [-1, -1] as Array<Number>;
    private var mFloors as Array<WatchUi.BitmapResource?> = new Array<WatchUi.BitmapResource?>[FLOORS_HELD];
    private var mFloorTurn as Number = 0;

    private var mFace as Face?;
    private var mLarge as Boolean = false;
    private var mPart as Number = 0;
    private var mPieces as Array<Picture> = [] as Array<Picture>;
    // A picture that is painted where it stays.
    private var mOut as Picture?;
    private var mOutDc as Graphics.Dc?;

    function initialize(book as Dictionary, pictures as Array<ResourceId>, sheets as Array<ResourceId>, start as Number) {
        hour = start;
        mBook = book;
        paints = pictures;
        mLights = sheets;
        mPageCount = sheets.size() / HOURS;
        holes = book["holes"] as Boolean;
        mFarFirst = book["far"] as Number;
        mFarLight = book["farLight"] as Array<Array<Number>>;
        mSkyAt = book["sky"] as Array<Number>;
        mSlice = {:bitmapX => 0, :bitmapY => 0, :bitmapWidth => 1, :bitmapHeight => 1, :transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        mWhole = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        shine();
    }

    function stock(floor as Floor, sky as Sky, town as Town) as Void {
        mFloor = floor;
        mSky = sky;
        mTown = town;
    }

    // Floor, sky and town hold on to the shop. Unless it lets go of them, all their pictures outlive the last use of them.
    function close() as Void {
        mFloor = null;
        mSky = null;
        mTown = null;
    }

    function turnTo(next as Number) as Void {
        hour = next;
        shine();
        (mTown as Town).fade();
        mFace = null;
        mOut = null;
    }

    // Another hour without shutting the eyes: the light spreads as each thing is painted again.
    function dawn(next as Number) as Void {
        turnTo(next);
        mRelay = 0;
    }

    // The light changes while everybody watches.
    function hurried() as Boolean {
        return mRelay < (mFloor as Floor).pieces();
    }

    private function shine() as Void {
        for (var i = 0; i < LIGHT_SLOTS; i++) {
            mPages[i] = -1;
            mWanted[i] = 0;
        }
        tint = (mBook["tint"] as Array<Number>)[hour];
        border = (mBook["border"] as Array<Number>)[hour];
        lamps = (mBook["lamps"] as Array<Numeric>)[hour].toFloat();
        gain = mBook.hasKey("gain") ? (mBook["gain"] as Array<Array<Numeric>>)[hour] : PLAIN_GAIN;
        for (var i = 0; i < bright.size(); i++) {
            var level = ((i & 255) * gain[i >> 8]).toNumber();
            bright[i] = level > 255 ? 255 : level;
        }
        stamp++;
    }

    // The slot that holds a page of light, after taking the page in if need be.
    private function slot(page as Number) as Number {
        mWants++;
        var oldest = 0;
        for (var i = 0; i < LIGHT_SLOTS; i++) {
            if (mPages[i] == page) {
                mWanted[i] = mWants;
                return i;
            }
            if (mWanted[i] < mWanted[oldest]) { oldest = i; }
        }
        mPages[oldest] = page;
        mWanted[oldest] = mWants;
        mSheetDc.drawBitmap(oldest % LIGHT_COLUMNS * PAGE_WIDE, oldest / LIGHT_COLUMNS * PAGE_HIGH, WatchUi.loadResource(mLights[hour * mPageCount + page]) as WatchUi.BitmapResource);
        return oldest;
    }

    // Lays the part of a page of light at x, y on dc, `scale` times as large, from left and top on.
    function light(dc as Graphics.Dc, page as Number, x as Number, y as Number, wide as Number, high as Number, left as Float, top as Float, across as Float, down as Float) as Void {
        var at = slot(page);
        x += at % LIGHT_COLUMNS * PAGE_WIDE;
        y += at / LIGHT_COLUMNS * PAGE_HIGH;
        mMatrix.setMatrix([across, 0.0, left - x * across, 0.0, down, top - y * down]);
        mSlice[:bitmapX] = x;
        mSlice[:bitmapY] = y;
        mSlice[:bitmapWidth] = wide;
        mSlice[:bitmapHeight] = high;
        dc.drawBitmap2(0, 0, mSheet, mSlice);
    }

    // The last pictures of floor stay held, because the next square is mostly in the same one.
    private function floorPaint(which as Number) as WatchUi.BitmapResource {
        for (var i = 0; i < FLOORS_HELD; i++) { if (mFloorHeld[i] == which) { return mFloors[i] as WatchUi.BitmapResource; } }
        mFloorTurn = (mFloorTurn + 1) % FLOORS_HELD;
        var out = WatchUi.loadResource(paints[which]) as WatchUi.BitmapResource;
        mFloorHeld[mFloorTurn] = which;
        mFloors[mFloorTurn] = out;
        return out;
    }

    // A square of floor, on a dc clipped to it. x and y are where its picture's corner goes.
    function paint(dc as Graphics.Dc, x as Number, y as Number, which as Number) as Void {
        dc.setBlendMode(Graphics.BLEND_MODE_MULTIPLY);
        dc.drawBitmap(x, y, floorPaint(which));
        dc.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
    }

    // Paints something with holes in it, under the light laid on mLit. The holes stay clear because the watch multiplies
    // alpha too. Garmin's simulator fills them with the light (WATCH-PERF.md, blend modes).
    private function paintCut(dc as Graphics.Dc, x as Number, y as Number, picture as WatchUi.BitmapResource) as Void {
        clean(dc);
        dc.drawBitmap(x, y, picture);
        dc.setBlendMode(Graphics.BLEND_MODE_MULTIPLY);
        dc.drawBitmap(0, 0, mLit);
        dc.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
    }

    // A square of floor with holes in it, on a dc clipped to that square. It lies this far into its picture.
    function paintHoled(dc as Graphics.Dc, x as Number, y as Number, side as Number, inX as Number, inY as Number, which as Number, sheet as Array<Number>, left as Float, top as Float, scale as Float) as Void {
        light(mLitDc, sheet[0], sheet[1], sheet[2], sheet[3], sheet[4], left, top, scale, scale);
        mTempDc.setClip(0, 0, side, side);
        paintCut(mTempDc, -inX, -inY, floorPaint(which));
        mTempDc.clearClip();
        clean(dc);
        dc.drawBitmap(x, y, mTemp);
    }

    // A strip of the distance before the sky, on a dc clipped to it.
    function paintFar(dc as Graphics.Dc, x as Number, piece as Number) as Void {
        // One column of light more on each side.
        var l = mFarLight[piece];
        var scale = (FAR_WIDE / FAR_PIECES).toFloat() / (l[3] - 2);
        light(mLitDc, l[0], l[1], l[2], l[3], l[4], -scale, 0.0, scale, FAR_HIGH.toFloat() / l[4]);
        paintCut(mTempDc, 0, 0, WatchUi.loadResource(paints[mFarFirst + piece]) as WatchUi.BitmapResource);
        light(dc, mSkyAt[0], mSkyAt[1], mSkyAt[2], 4, SKY_ROWS, 0.0, 0.0, FAR_WIDE / 4.0, (FAR_ABOVE + 2.0) / (SKY_ROWS - 1));
        dc.drawBitmap(x, 0, mTemp);
    }

    function sketch(face as Face) as Void {
        begin(face, false);
        while (mFace != null) { carryOn(); }
    }

    function work(ms as Number) as Void {
        var until = System.getTimer() + ms;
        var town = mTown as Town;
        var floor = mFloor as Floor;
        do {
            if (mFace != null) {
                carryOn();
                continue;
            }
            if (hurried()) {
                // The sky changes first, then what is near, and the far floor last.
                if ((mSky as Sky).rehang() || floor.sharpen()) { continue; }
                var next = town.dull();
                if (next != null) {
                    begin(next, false);
                } else {
                    floor.lay(mRelay);
                    mRelay++;
                }
                continue;
            }
            mTurn = !mTurn;
            if (mTurn && (mSky as Sky).rehang()) { continue; }
            if (mTurn && (floor.sharpen() || floor.relay())) { continue; }
            var face = town.dull();
            if (face != null) {
                begin(face, false);
            } else if (town.wanted != null) {
                begin(town.wanted as Face, town.wantedLarge);
                town.wanted = null;
            } else if (!floor.sharpen() && !floor.relay()) {
                face = town.stale(false);
                if (face == null) { return; }
                begin(face, false);
            }
        } while (System.getTimer() < until);
    }

    private function begin(face as Face, large as Boolean) as Void {
        mFace = face;
        mLarge = large;
        mPart = 0;
        mPieces = [] as Array<Picture>;
        // Of a single picture at its full size nothing else is needed.
        var direct = large && face.whole;
        var wide = face.columns * face.cell;
        var at = face.light;
        var across = face.lightSize >> 8;
        var down = face.lightSize & 255;
        if (direct) {
            mOut = newPicture(wide, face.high);
            mOutDc = (mOut as Picture).getDc();
        }
        var dc = direct ? mOutDc as Graphics.Dc : mTempDc;
        var picture = WatchUi.loadResource(paints[face.paint]) as WatchUi.BitmapResource;
        if (!direct) { dc.setClip(0, 0, wide, face.high); }
        light(face.solid ? dc : mLitDc, at >> 16, at >> 8 & 255, at & 255, across, down, 0.0, 0.0, wide.toFloat() / across, face.high.toFloat() / down);
        if (face.solid) {
            dc.setBlendMode(Graphics.BLEND_MODE_MULTIPLY);
            dc.drawBitmap(0, 0, picture);
            dc.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
        } else {
            paintCut(dc, 0, 0, picture);
        }
        if (!direct) { dc.clearClip(); }
        if (!large) { mMatrix.setMatrix([face.smallWide.toFloat() / wide, 0.0, 0.0, 0.0, face.smallHigh.toFloat() / face.high, 0.0]); }
        if (!large && !face.whole) {
            // A texture repeats past its end, so what lies there has to be clear too.
            mPlainDc.setClip(0, 0, face.smallWide + 2, face.smallHigh + 2);
            clean(mPlainDc);
            mPlainDc.clearClip();
            mPlainDc.drawBitmap2(0, 0, mTemp, mWhole);
        }
    }

    private function carryOn() as Void {
        var face = mFace as Face;
        var columns = mLarge ? face.columns : 1;
        var wide = mLarge ? face.cell : face.smallWide;
        var high = mLarge ? face.high : face.smallHigh;
        var single = face.whole;
        var pieces = single ? 1 : columns * 2;
        var out = mOut;
        if (out == null) {
            out = newPicture(wide, high);
            var dc = out.getDc();
            if (!single || !face.solid) { clean(dc); }
            if (single) { dc.drawBitmap2(0, 0, mTemp, mWhole); }
        }
        mOut = null;
        if (!single) {
            var dc = out.getDc();
            if (mLarge && mPart % 2 == 0) {
                clean(mPlainDc);
                mPlainDc.drawBitmap(-mPart / 2 * wide, 0, mTemp);
            }
            // The two overlap a little, but not at the ends of the seam: seen from near by, that would stick out of the
            // face. Both reach every side, because a texture starts where the polygon does.
            var inWide = wide * SEAM_END;
            var inHigh = high * SEAM_END;
            var overWide = inWide + 1 + wide / 50.0;
            var overHigh = inHigh + 1 + high / 50.0;
            dc.setFill(new Graphics.BitmapTexture({:bitmap => mPlain}));
            dc.fillPolygon((mPart % 2 == 0
                ? [[0, 0], [wide, 0], [wide - inWide, overHigh], [overWide, high - inHigh], [0, high]]
                : [[wide, high], [0, high], [inWide, high - overHigh], [wide - overWide, inHigh], [wide, 0]]) as Array<Graphics.Point2D>);
        }
        mPieces.add(out);
        mPart++;
        if (mPart < pieces) { return; }
        if (mLarge) {
            (mTown as Town).keep(face, mPieces);
        } else {
            (mTown as Town).hold(face, mPieces);
        }
        mFace = null;
    }
}
