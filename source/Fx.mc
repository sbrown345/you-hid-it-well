import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const GLOW_SIDES = [20, 32, 48, 72, 104, 150];
const FIRE_GLOW = 0xB04A12;
const POOL_FLAT = 0.3;
const FLAKES = 26;

// What drifts through the air at each hour of a world.
enum { AIR_NONE, AIR_MOTES, AIR_FIREFLIES, AIR_SNOW, AIR_SAND, AIR_EMBERS }

// The light that is added on top of the picture, and what drifts through the air.
class Fx {
    // How far the picture shakes, in pixels. It dies down by itself.
    var shake as Float = 0.0;
    private var mShop as Shop;
    private var mGlows as Array<Picture> = [] as Array<Picture>;
    private var mFires as Array<Picture> = [] as Array<Picture>;
    private var mPools as Array<Picture> = [] as Array<Picture>;
    private var mAirs as Array<Number>;
    private var mSuns as Array<Array<Numeric>?>;
    private var mAurora as Boolean;
    private var mClock as Number = 0;
    private var mWidth as Number;

    function initialize(world as String, width as Number, shop as Shop) {
        mShop = shop;
        mWidth = width;
        var look = $.airOf(world);
        mAirs = look[0] as Array<Number>;
        mSuns = look[1] as Array<Array<Numeric>?>;
        mAurora = look[3] as Boolean;
        for (var i = 0; i < GLOW_SIDES.size(); i++) {
            mGlows.add(orb(GLOW_SIDES[i], GLOW_SIDES[i], look[2] as Number));
            mFires.add(orb(GLOW_SIDES[i], GLOW_SIDES[i], FIRE_GLOW));
            mPools.add(orb(GLOW_SIDES[i] * 2, (GLOW_SIDES[i] * 2 * POOL_FLAT).toNumber(), FIRE_GLOW));
        }
    }

    // A soft spot on black, to be added to what is there. The watch's drawScaledBitmap ignores blend modes, so there is
    // one of each size.
    private function orb(wide as Number, high as Number, colour as Number) as Picture {
        var out = newPicture(wide, high);
        var dc = out.getDc();
        dc.setColor(0, 0);
        dc.clear();
        var steps = wide / 4 > 24 ? 24 : wide / 4;
        for (var i = 1; i <= steps; i++) {
            var part = i.toFloat() / steps;
            var level = part * part * part;
            var red = ((colour >> 16) * level).toNumber();
            var green = ((colour >> 8 & 255) * level).toNumber();
            var blue = ((colour & 255) * level).toNumber();
            dc.setColor(red << 16 | green << 8 | blue, Graphics.COLOR_TRANSPARENT);
            dc.fillEllipse(wide / 2, high / 2, wide / 2 * (1 - part) + 1, high / 2 * (1 - part) + 1);
        }
        return out;
    }

    function glow(dc as Graphics.Dc, x as Numeric, y as Numeric, side as Numeric) as Void {
        shine(dc, x, y, side, false);
    }

    function shine(dc as Graphics.Dc, x as Numeric, y as Numeric, side as Numeric, warm as Boolean) as Void {
        var picture = (warm ? mFires : mGlows)[fit(side)];
        add(dc, x, y, picture);
    }

    // Firelight on the ground.
    function pool(dc as Graphics.Dc, x as Numeric, y as Numeric, side as Numeric) as Void {
        add(dc, x, y, mPools[fit(side / 2)]);
    }

    private function fit(side as Numeric) as Number {
        var i = 0;
        while (i < GLOW_SIDES.size() - 1 && GLOW_SIDES[i] < side * 0.85) { i++; }
        return i;
    }

    private function add(dc as Graphics.Dc, x as Numeric, y as Numeric, picture as Picture) as Void {
        var wide = picture.getWidth() / 2;
        if (x < -wide || x > mWidth + wide) { return; }
        dc.setBlendMode(Graphics.BLEND_MODE_ADDITIVE);
        dc.drawBitmap(x - wide, y - picture.getHeight() / 2, picture);
        dc.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
    }

    function advance(ms as Number) as Void {
        mClock += ms;
        shake -= shake * ms / 400;
        if (shake < 0.3) { shake = 0.0; }
    }

    // Moves the picture up or down for a shake.
    function jolt() as Float {
        return shake == 0 ? 0.0 : Math.round(Math.sin(mClock / 23.0) * shake).toFloat();
    }

    // The sun or the moon, and an aurora: behind everything but the sky.
    function heavens(dc as Graphics.Dc, eye as Eye) as Void {
        if (mAurora && mShop.hour >= 2) { aurora(dc, eye); }
        var sun = mSuns[mShop.hour];
        if (sun == null) { return; }
        var x = mWidth / 2 + within(sun[0] - eye.heading) * FOCAL;
        var y = eye.horizon - sun[1];
        var big = GLOW_SIDES.size() - 1;
        if (x < -90 || x > mWidth + 90) { return; }
        add(dc, x, y, (sun[3] == 1 ? mFires : mGlows)[big]);
        add(dc, x, y, (sun[3] == 1 ? mFires : mGlows)[big - 1]);
        dc.setFill(0xFF000000 | sun[2].toNumber());
        dc.fillCircle(x, y, sun[4]);
        if (sun[5] == 1) {
            // A moon with a bite out of it.
            dc.setFill(0x30000000);
            dc.fillCircle(x + 5, y - 3, sun[4] * 0.8);
        }
    }

    private function aurora(dc as Graphics.Dc, eye as Eye) as Void {
        var t = mClock / 1400.0;
        for (var i = 0; i < 9; i++) {
            var way = -1.3 + i * 0.33;
            var x = mWidth / 2 + within(way - eye.heading) * FOCAL;
            if (x < -90 || x > mWidth + 90) { continue; }
            var lift = Math.sin(t + i * 0.8) * 16;
            var next = Math.sin(t + i * 0.8 + 0.8) * 16;
            var top = eye.horizon - 172 + lift;
            var low = eye.horizon - 62 + lift * 0.6;
            var high = i % 3 == 0 ? 0x28A060FF : 0x2050FFB0;
            dc.setFill(high);
            dc.fillPolygon([[x, top], [x + 106, top + next - lift], [x + 106, low + (next - lift) * 0.6], [x, low]] as Array<Graphics.Point2D>);
            dc.setFill(0x3050FFB0);
            dc.fillPolygon([[x, low - 46], [x + 106, low - 46 + next - lift], [x + 106, low + (next - lift) * 0.6], [x, low]] as Array<Graphics.Point2D>);
        }
    }

    // What drifts by, in front of everything. These also fill up the GPU's list of things to draw, so that it starts on
    // what is in there while the app still works.
    function air(dc as Graphics.Dc, eye as Eye) as Void {
        var kind = mAirs[mShop.hour];
        if (kind == AIR_NONE) { return; }
        var clock = mClock;
        var turn = eye.heading * FOCAL;
        var round = mWidth + 40;
        dc.setAntiAlias(true);
        if (kind == AIR_SNOW || kind == AIR_EMBERS) {
            dc.setFill(kind == AIR_SNOW ? 0xF0FFFFFF : 0xF0FF9A3C);
            for (var i = 0; i < FLAKES; i++) {
                var near = 1 + i % 3;
                var x = (i * 97 + Math.sin(clock / 900.0 + i) * 14 - turn * (0.6 + near * 0.2)).toNumber() % round;
                if (x < 0) { x += round; }
                var y = (i * 71 + clock * near / 22) % round;
                dc.fillCircle(x - 20, kind == AIR_SNOW ? y - 20 : round - y, near == 3 ? 4 : near);
            }
        } else if (kind == AIR_SAND) {
            dc.setPenWidth(2);
            dc.setStroke(0x70FFE2A8);
            for (var i = 0; i < 9; i++) {
                var x = (i * 131 + clock * (4 + i % 3) / 9 - turn).toNumber() % (round + 80);
                if (x < 0) { x += round + 80; }
                var y = eye.horizon + 20 + i * 47 % 220;
                dc.drawLine(x - 60, y, x - 20 + i % 3 * 12, y - 3);
            }
        } else {
            var night = kind == AIR_FIREFLIES;
            for (var i = 0; i < 15; i++) {
                var x = (i * 97 + clock * (1 + i % 3) / 90 - turn).toNumber() % round;
                if (x < 0) { x += round; }
                var y = 70 + (i * 53 + clock * (2 + i % 2) / 160) % 200;
                if (night) {
                    if ((clock / 260 + i) % 4 != 0) { add(dc, x, y, mGlows[0]); }
                } else {
                    dc.setFill(0xC0FFF6E0);
                    dc.fillCircle(x, y, 2);
                }
            }
        }
        dc.setAntiAlias(false);
    }
}

const FAR_SHEET = 384;
const FAR_REPEAT = 4;
const FAR_TILES = 1.6;
// Tiles ahead from which the far picture is used.
const FAR_FROM = 1.3;

// The sea or the stars, seen past the edge of the floor or through holes in it.
class Under {
    private var mSkin as Picture;
    private var mTop as Picture;
    // Both layers, FAR_REPEAT times across, for where many tiles would be seen at once.
    private var mFar as Picture;
    private var mTints as Array<Number>;
    private var mFills as Array<Number>;
    // Metres that a tile covers, how far down it lies, and how fast each of the two layers drifts in metres a second.
    private var mTile as Float;
    private var mDeep as Float;
    private var mDrift as Array<Float>;
    private var mClock as Number = 0;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    private var mLook as Look;

    function initialize(skin as ResourceId, top as ResourceId, tile as Float, deep as Float, drift as Array<Float>, tints as Array<Number>, fills as Array<Number>) {
        mSkin = copied(skin);
        mTop = copied(top);
        mFar = newPicture(FAR_SHEET, FAR_SHEET);
        mTile = tile;
        mDeep = deep;
        mDrift = drift;
        mTints = tints;
        mFills = fills;
        mLook = {:transform => mMatrix, :tintColor => 0xFFFFFF, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        var dc = mFar.getDc();
        var part = FAR_SHEET / FAR_REPEAT;
        for (var i = 0; i < FAR_REPEAT * FAR_REPEAT; i++) {
            dc.drawScaledBitmap(i % FAR_REPEAT * part, i / FAR_REPEAT * part, part, part, mSkin);
            dc.drawScaledBitmap(i % FAR_REPEAT * part, i / FAR_REPEAT * part, part, part, mTop);
        }
    }

    private function copied(id as ResourceId) as Picture {
        var from = WatchUi.loadResource(id) as WatchUi.BitmapResource;
        var out = newPicture(from.getWidth(), from.getHeight());
        clean(out.getDc());
        out.getDc().drawBitmap(0, 0, from);
        return out;
    }

    function advance(ms as Number) as Void {
        mClock += ms;
    }

    function draw(dc as Graphics.Dc, eye as Eye, hour as Number, scale as Array<Float>, zero as Float, nearest as Float, farthest as Float) as Void {
        dc.setColor(mFills[hour], mFills[hour]);
        dc.fillRectangle(0, 0, PLAN_WIDE, PLAN_HIGH);
        mLook[:tintColor] = mTints[hour];
        if (farthest * (eye.z + mDeep) > mTile * FAR_FROM) {
            cover(dc, eye, mFar, mTile * FAR_REPEAT, scale, zero, nearest, farthest, 0, 0.0);
        } else {
            cover(dc, eye, mSkin, mTile, scale, zero, nearest, farthest, 0, 0.0);
            cover(dc, eye, mTop, mTile, scale, zero, nearest, farthest, 2, 0.37);
        }
    }

    private function cover(dc as Graphics.Dc, eye as Eye, skin as Picture, tile as Float, scale as Array<Float>, zero as Float, nearest as Float, farthest as Float, drift as Number, off as Float) as Void {
        var high = eye.z + mDeep;
        var across = scale[0] / high;
        var along = scale[1] / high;
        var s = eye.sin;
        var c = eye.cos;
        var pixel = skin.getWidth() / tile;
        var half = tile / 2;
        var radius = tile * 0.72;
        var moveX = off * tile + mClock / 1000.0 * mDrift[drift];
        var moveY = off * tile + mClock / 1000.0 * mDrift[drift + 1];
        var reach = farthest * high;
        var close = nearest * high;
        var wide = (PLAN_WIDE / 2) / across;
        // Beyond this the sea is its mean colour.
        if (reach > tile * FAR_TILES) { reach = tile * FAR_TILES; }
        if (wide > reach) { wide = reach; }
        var middle = (reach + close) / 2;
        var i0 = Math.floor((eye.x + s * middle - moveX) / tile).toNumber();
        var j0 = Math.floor((eye.y + c * middle - moveY) / tile).toNumber();
        var many = Math.ceil((reach - close) / 2 / tile + 0.5).toNumber();
        var side = Math.ceil(wide / tile + 0.5).toNumber();
        if (side > many) { many = side; }
        for (var j = j0 - many; j <= j0 + many; j++) {
            for (var i = i0 - many; i <= i0 + many; i++) {
                var dx = i * tile + moveX - eye.x;
                var dy = (j + 1) * tile + moveY - eye.y;
                var midX = dx + half;
                var midY = dy - half;
                var ahead = midX * s + midY * c;
                var aside = midX * c - midY * s;
                if (ahead + radius < close || ahead - radius > reach || aside - radius > wide || aside + radius < -wide) { continue; }
                mMatrix.setMatrix([
                    c * across / pixel, s * across / pixel, PLAN_WIDE / 2 + (dx * c - dy * s) * across,
                    -s * along / pixel, c * along / pixel, zero - (dx * s + dy * c) * along
                ] as Six);
                dc.drawBitmap2(0, 0, skin, mLook);
            }
        }
    }
}
