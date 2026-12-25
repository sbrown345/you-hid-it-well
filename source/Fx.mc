import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const GLOW_SIDES = [20, 32, 48, 72, 104, 150];
const FIRE_GLOW = 0xB04A12;
const POOL_FLAT = 0.3;
const FLAKES = 12;
const MOTES = 11;
const FLARE = [[0.45, 1, 0], [0.8, 0, 1], [1.25, 2, 0], [1.6, 1, 1], [2.1, 3, 0]] as Array<Array<Numeric>>;
const RAYS = 4;
const GLITTER = 9;
const SPARKS = 10;
const SPARKS_MS = 900.0;
const BOLT_EVERY_MS = 7000;
const BOLT_MS = 420;
const STAR_EVERY_MS = 9000;
const STAR_MS = 700;
const CURTAIN_WIDE = 480;
const CURTAIN_HIGH = 132;
const BREATH_MS = 3400;

// What drifts through the air at each hour of a world.
enum { AIR_NONE, AIR_MOTES, AIR_FIREFLIES, AIR_SNOW, AIR_SAND, AIR_EMBERS }

// The light that is added on top of the picture, and what drifts through the air.
class Fx {
    // How far the picture shakes, in pixels. It dies down by itself.
    var shake as Float = 0.0;
    var lights as Lights;
    private var mShop as Shop;
    private var mGlows as Array<Picture> = [] as Array<Picture>;
    private var mFires as Array<Picture> = [] as Array<Picture>;
    private var mPools as Array<Picture> = [] as Array<Picture>;
    private var mAirs as Array<Number>;
    private var mSuns as Array<Array<Numeric>?>;
    // Curtains of light on black, to be added to the sky. Null where there are none.
    private var mCurtains as WatchUi.BitmapResource?;
    // Milliseconds in this world.
    var clock as Number = 0;
    private var mWidth as Number;
    private var mWorld as String;
    private var mSparksMs as Number = 0;
    private var mSpark as Number = 0;

    function initialize(world as String, width as Number, shop as Shop, fires as Lights) {
        lights = fires;
        mShop = shop;
        mWorld = world;
        mWidth = width;
        var look = $.airOf(world);
        mAirs = look[0] as Array<Number>;
        mSuns = look[1] as Array<Array<Numeric>?>;
        if (look[3] as Boolean) { mCurtains = WatchUi.loadResource(Rez.Drawables.Aurora) as WatchUi.BitmapResource; }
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
        var sides = GLOW_SIDES;
        var last = sides.size() - 1;
        side *= 0.85;
        var i = 0;
        while (i < last && sides[i] < side) { i++; }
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
        clock += ms;
        lights.advance(clock);
        mSparksMs -= mSparksMs > ms ? ms : mSparksMs;
        shake -= shake * ms / 400;
        if (shake < 0.3) { shake = 0.0; }
    }

    // Moves the picture up or down for a shake.
    function jolt() as Float {
        return shake == 0 ? 0.0 : Math.round(Math.sin(clock / 23.0) * shake).toFloat();
    }

    // The sun or the moon, and an aurora: behind everything but the sky.
    function heavens(dc as Graphics.Dc, eye as Eye) as Void {
        if (mCurtains != null && mShop.hour >= 2) { aurora(dc, eye); }
        if (storm()) { bolt(dc, eye); }
        if (mShop.hour == 3 || (mShop.hour < 3 && mWorld.equals("between"))) { shootingStar(dc, eye); }
        var sun = mSuns[mShop.hour];
        if (sun == null) { return; }
        var x = mWidth / 2 + within(sun[0] - eye.heading) * FOCAL;
        var y = eye.horizon - sun[1];
        var big = GLOW_SIDES.size() - 1;
        if (x < -90 || x > mWidth + 90) { return; }
        if (mShop.hour == 1) { rays(dc, x, y); }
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

    private function storm() as Boolean {
        return mShop.hour == LAST_HOUR && mWorld.equals("school");
    }

    // How bright the sky is from lightning just now, from 0 to 1. It flickers twice.
    private function lightning() as Float {
        var at = clock % BOLT_EVERY_MS;
        if (!storm() || at >= BOLT_MS) { return 0.0; }
        return (at < 90 || (at > 170 && at < 260) ? 1.0 : 0.3) * (1 - at.toFloat() / BOLT_MS);
    }

    private function bolt(dc as Graphics.Dc, eye as Eye) as Void {
        var level = lightning();
        if (level == 0) { return; }
        var seed = clock / BOLT_EVERY_MS;
        dc.setFill((level * 150).toNumber() << 24 | 0xC8D8FF);
        dc.fillRectangle(0, 0, mWidth, eye.horizon);
        var x = mWidth / 2 + within(seed * 2.1 - eye.heading) * FOCAL;
        if (x < -40 || x > mWidth + 40) { x = mWidth / 2 + (seed % 5 - 2) * 70; }
        dc.setAntiAlias(true);
        dc.setStroke(0xFFFFFFFF);
        var y = -10.0;
        var step = (eye.horizon + 10) / 7;
        for (var i = 0; i < 7; i++) {
            var to = x + ((seed * 7 + i * 13) % 11 - 5) * 7;
            dc.setPenWidth(i < 3 ? 5 : 3);
            dc.drawLine(x, y, to, y + step);
            if (i == 3) { dc.drawLine(to, y + step, to + 34, y + step * 2.2); }
            x = to;
            y += step;
        }
        dc.setAntiAlias(false);
    }

    private function shootingStar(dc as Graphics.Dc, eye as Eye) as Void {
        var at = clock % STAR_EVERY_MS;
        if (at >= STAR_MS) { return; }
        var seed = clock / STAR_EVERY_MS;
        var part = at.toFloat() / STAR_MS;
        var x = (seed * 173) % mWidth + part * 170 - 60;
        var y = 24 + (seed * 37) % 50 + part * 60;
        dc.setAntiAlias(true);
        dc.setPenWidth(3);
        dc.setStroke((200 * (1 - part)).toNumber() << 24 | 0xDCE8FF);
        dc.drawLine(x, y, x + 46, y + 16);
        dc.setFill(0xFFFFFFFF);
        dc.fillCircle(x + 46, y + 16, 3);
        dc.setAntiAlias(false);
    }

    // Beams that turn slowly round a low sun.
    private function rays(dc as Graphics.Dc, x as Numeric, y as Numeric) as Void {
        dc.setFill(0x1CFFE8B0);
        dc.setAntiAlias(true);
        for (var i = 0; i < RAYS; i++) {
            var way = i * FULL_TURN / RAYS + clock / 16000.0;
            var s = Math.sin(way);
            var c = Math.cos(way);
            dc.fillPolygon([[x, y], [x + (s - c * 0.13) * 420, y + (c + s * 0.13) * 420], [x + (s + c * 0.13) * 420, y + (c - s * 0.13) * 420]] as Array<Graphics.Point2D>);
        }
        dc.setAntiAlias(false);
    }

    // Sunlight or moonlight on the sea's far edge: over the floor, and under whatever stands on it.
    function glitter(dc as Graphics.Dc, eye as Eye) as Void {
        var sun = mSuns[mShop.hour];
        if (sun == null || !mWorld.equals("school") || eye.z > PATCH_HIGHEST) { return; }
        var x = mWidth / 2 + within(sun[0] - eye.heading) * FOCAL;
        if (x < -60 || x > mWidth + 60) { return; }
        dc.setPenWidth(2);
        dc.setStroke(0xD0000000 | sun[2].toNumber());
        for (var i = 0; i < GLITTER; i++) {
            var wide = (5 + i * 2) * (1 + Math.sin(clock / 230.0 + i * 2.3)) / 2;
            var off = Math.sin(clock / 700.0 + i * 1.9) * (3 + i * 1.5);
            dc.drawLine(x + off - wide, eye.horizon + 4 + i * 3, x + off + wide, eye.horizon + 4 + i * 3);
        }
    }

    // What a lens makes of a sun, in a line through the middle of the picture. Over everything.
    private function flare(dc as Graphics.Dc, eye as Eye) as Void {
        var sun = mSuns[mShop.hour];
        if (sun == null || sun[3] != 1) { return; }
        var x = within(sun[0] - eye.heading) * FOCAL;
        if (x.abs() > mWidth / 2) { return; }
        var y = eye.horizon - sun[1] - mWidth / 2;
        for (var i = 0; i < FLARE.size(); i++) {
            var f = FLARE[i];
            add(dc, mWidth / 2 + x * (1 - f[0]), mWidth / 2 + y * (1 - f[0]), (f[2] == 1 ? mFires : mGlows)[f[1] as Number]);
        }
    }

    // Something was learned: sparks fly up round the hero.
    function celebrate() as Void {
        mSparksMs = SPARKS_MS.toNumber();
        mSpark = clock;
    }

    private function sparks(dc as Graphics.Dc) as Void {
        if (mSparksMs == 0) { return; }
        var part = 1 - mSparksMs / SPARKS_MS;
        dc.setFill((255 * (1 - part)).toNumber() << 24 | 0xFFE27A);
        for (var i = 0; i < SPARKS; i++) {
            var way = i * FULL_TURN / SPARKS + mSpark % 7;
            var far = 24 + part * (70 + i % 3 * 26);
            dc.fillCircle(mWidth / 2 + Math.sin(way) * far, mWidth * 0.62 - part * 90 + Math.cos(way) * far * 0.6, 5 - part * 3);
        }
    }

    // Breath in the cold, from a mouth at x and y.
    function breath(dc as Graphics.Dc, x as Numeric, y as Numeric, metre as Float, clock as Number) as Void {
        if (!mWorld.equals("fell")) { return; }
        var at = clock % BREATH_MS;
        if (at > 1100) { return; }
        var part = at / 1100.0;
        dc.setFill((110 * (1 - part)).toNumber() << 24 | 0xFFFFFF);
        dc.fillCircle(x + part * 0.16 * metre, y - part * 0.2 * metre, (0.04 + part * 0.09) * metre);
    }

    // Smoke off a fire.
    function smoke(dc as Graphics.Dc, x as Numeric, y as Numeric, metre as Float, clock as Number) as Void {
        for (var i = 0; i < 3; i++) {
            var part = (clock / 2400.0 + i / 3.0);
            part -= part.toNumber();
            dc.setFill((95 * (1 - part)).toNumber() << 24 | 0x2A2430);
            dc.fillCircle(x + Math.sin(clock / 900.0 + i * 2) * part * 0.35 * metre, y - part * 2.2 * metre, (0.18 + part * 0.42) * metre);
        }
    }

    // Two sheets of it that slide over each other.
    private function aurora(dc as Graphics.Dc, eye as Eye) as Void {
        var picture = mCurtains as WatchUi.BitmapResource;
        dc.setBlendMode(Graphics.BLEND_MODE_ADDITIVE);
        for (var i = 0; i < 2; i++) {
            var x = (-eye.heading * FOCAL + clock / (i == 0 ? 60.0 : -85.0) + i * 230).toNumber() % CURTAIN_WIDE;
            if (x > 0) { x -= CURTAIN_WIDE; }
            var y = eye.horizon - CURTAIN_HIGH - 34 - i * 26;
            dc.drawBitmap(x, y, picture);
            if (x + CURTAIN_WIDE < mWidth) { dc.drawBitmap(x + CURTAIN_WIDE, y, picture); }
        }
        dc.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
    }

    // What drifts by, in front of everything. These also fill up the GPU's list of things to draw, so that it starts on
    // what is in there while the app still works.
    function air(dc as Graphics.Dc, eye as Eye) as Void {
        flare(dc, eye);
        sparks(dc);
        var flash = lightning();
        if (flash > 0) {
            dc.setFill((flash * 70).toNumber() << 24 | 0xDCE8FF);
            dc.fillRectangle(0, eye.horizon, mWidth, mWidth);
        }
        var kind = mAirs[mShop.hour];
        if (kind == AIR_NONE) { return; }
        var clock = self.clock;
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
            for (var i = 0; i < MOTES; i++) {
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
// How many tiles lie side by side on the sheet for what is far off, and on that for what is near.
const FAR_REPEAT = 4;
const CLOSE_REPEAT = 2;
// Metres ahead, in tiles, beyond which the sea is its mean colour, and those from which the far sheet is used.
const FAR_TILES = 6.4;
const FAR_FROM = 1.3;
const WASH_TILES = 1.6;
// Metres beyond the edge of the view.
const SHEET_SPARE = 0.5;

// The sea or the stars, seen past the edge of the floor or through holes in it.
class Under {
    // The crests alone, once they wash over the floor.
    private var mTop as Picture?;
    private var mTopId as ResourceId;
    // Both layers, a few times across, so that one or two draws cover all that is seen of them.
    private var mClose as Picture;
    private var mFar as Picture;
    // Metres ahead, in tiles, beyond which there is only the mean colour.
    private var mLast as Float;
    private var mTints as Array<Number>;
    private var mFills as Array<Number>;
    // Metres that it lies below the floor, or 0 where there is nothing below it.
    var deep as Float;
    // Dry land goes on for ever to the east of this, or null where there is none.
    var bank as Float?;
    // Metres that a tile covers, and how fast each of the two layers drifts in metres a second.
    private var mTile as Float;
    private var mDrift as Array<Float>;
    private var mClock as Number = 0;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    private var mLook as Look;

    function initialize(skin as ResourceId, top as ResourceId, tile as Float, down as Float, drift as Array<Float>, tints as Array<Number>, fills as Array<Number>, last as Float) {
        mLast = last;
        mTile = tile;
        deep = down;
        mDrift = drift;
        mTints = tints;
        mFills = fills;
        mLook = {:transform => mMatrix, :tintColor => 0xFFFFFF, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        mTopId = top;
        var low = copied(skin);
        var high = copied(top);
        mClose = sheet(low, high, CLOSE_REPEAT);
        mFar = sheet(low, high, FAR_REPEAT);
    }

    private function sheet(low as Picture, high as Picture, repeat as Number) as Picture {
        var out = newPicture(FAR_SHEET, FAR_SHEET);
        var dc = out.getDc();
        var part = FAR_SHEET / repeat;
        for (var i = 0; i < repeat * repeat; i++) {
            dc.drawScaledBitmap(i % repeat * part, i / repeat * part, part, part, low);
            dc.drawScaledBitmap(i % repeat * part, i / repeat * part, part, part, high);
        }
        return out;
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
        var far = farthest * (eye.z + deep) > mTile * FAR_FROM;
        cover(dc, eye, far ? mFar : mClose, mTile, far ? FAR_REPEAT : CLOSE_REPEAT, scale, zero, nearest, farthest, 0, mLast);
    }

    // The part of the plan's rows from `top` to `bottom` that is dry land beyond the bank, or null if all of it is.
    // It is cut to those rows here, for a polygon costs the watch all of its area, seen or not.
    function land(eye as Eye, scale as Array<Float>, zero as Float, top as Number, bottom as Number) as Array<Graphics.Point2D>? {
        var out = [] as Array<Graphics.Point2D>;
        var from = bank;
        if (from == null) { return out; }
        var right = eye.cos * eye.z / scale[0];
        var up = eye.sin * eye.z / scale[1];
        var x = 0;
        var y = top;
        var cuts = 0;
        // Metres to the east of the bank.
        var dry = eye.x - from - right * (PLAN_WIDE / 2) + up * (zero - top);
        for (var i = 0; i < 4; i++) {
            var nextX = i < 2 ? PLAN_WIDE : 0;
            var nextY = i == 1 || i == 2 ? bottom : top;
            var next = dry + right * (nextX - x) - up * (nextY - y);
            if (dry >= 0) { out.add([x, y]); }
            if ((dry >= 0) != (next >= 0)) {
                var part = dry / (dry - next);
                cuts++;
                out.add([x + (nextX - x) * part, y + (nextY - y) * part]);
            }
            x = nextX;
            y = nextY;
            dry = next;
        }
        if (cuts == 0 && dry >= 0) { return null; }
        return out;
    }

    // No water can be seen from here.
    function dry(eye as Eye) as Boolean {
        if (deep <= 0) { return true; }
        var from = bank;
        return from != null && eye.x - from > PLAN_FARTHEST * eye.z;
    }

    // Water over the near floor, thicker and thinner as the waves come and go.
    function wash(dc as Graphics.Dc, eye as Eye, hour as Number, part as Float) as Void {
        var level = part * (0.75 + 0.25 * Math.sin(mClock / 1100.0));
        dc.setFill((level * 170).toNumber() << 24 | mFills[hour]);
        dc.fillRectangle(0, 0, PLAN_WIDE, NEAR_ROWS);
        mLook[:tintColor] = 0xFFFFFF;
        var top = mTop;
        if (top == null) {
            top = copied(mTopId);
            mTop = top;
        }
        cover(dc, eye, top, mTile * 0.6, 1, NEAR_SCALE, PLAN_MIDDLE * NEAR_SCALE[1], PLAN_NEAREST, PLAN_MIDDLE, 2, WASH_TILES);
    }

    // Lays sheets of `repeat` by `repeat` tiles over what the camera sees between two distances in camera heights. They
    // start at whichever tile is at the corner of that, so there are as few as can be: each costs most of a millisecond.
    private function cover(dc as Graphics.Dc, eye as Eye, sheet as Picture, tile as Float, repeat as Number, scale as Array<Float>, zero as Float, nearest as Float, farthest as Float, drift as Number, last as Float) as Void {
        var high = eye.z + deep;
        var across = scale[0] / high;
        var along = scale[1] / high;
        var s = eye.sin;
        var c = eye.cos;
        var whole = tile * repeat;
        var pixel = sheet.getWidth() / whole;
        var radius = whole * 0.71;
        var moveX = mClock / 1000.0 * mDrift[drift] - eye.x;
        var moveY = mClock / 1000.0 * mDrift[drift + 1] - eye.y;
        var close = nearest * high;
        var reach = farthest * high;
        if (reach > tile * last) { reach = tile * last; }
        if (reach <= close) { return; }
        // The corners of what is seen, from the camera.
        var closeSide = close * VIEW_SLOPE + SHEET_SPARE;
        var side = reach * VIEW_SLOPE + SHEET_SPARE;
        var sideX = side * c.abs();
        var sideY = side * s.abs();
        var closeX = closeSide * c.abs();
        var closeY = closeSide * s.abs();
        var west = least(reach * s - sideX, close * s - closeX);
        var east = -least(-reach * s - sideX, -close * s - closeX);
        var south = least(reach * c - sideY, close * c - closeY);
        var north = -least(-reach * c - sideY, -close * c - closeY);
        west = Math.floor((west - moveX) / tile) * tile + moveX;
        south = Math.floor((south - moveY) / tile) * tile + moveY;
        for (var y = south; y < north; y += whole) {
            for (var x = west; x < east; x += whole) {
                var midX = x + whole / 2;
                var midY = y + whole / 2;
                var ahead = midX * s + midY * c;
                var aside = midX * c - midY * s;
                if (ahead + radius < close || ahead - radius > reach || aside - radius > side || aside + radius < -side) { continue; }
                var top = y + whole;
                mMatrix.setMatrix([
                    c * across / pixel, s * across / pixel, PLAN_WIDE / 2 + (x * c - top * s) * across,
                    -s * along / pixel, c * along / pixel, zero - (x * s + top * c) * along
                ] as Six);
                dc.drawBitmap2(0, 0, sheet, mLook);
            }
        }
    }

    private function least(a as Float, b as Float) as Float {
        return a < b ? a : b;
    }
}
