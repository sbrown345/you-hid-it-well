import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const VIEWS = 8;
const PALETTE = 256;
// Bytes of painted figures to keep. The one that was drawn longest ago goes first.
const CAST_BYTES = 320000;
// Drawn at less than this part of their own size, figures have pictures of half the size, which take a quarter of the room.
const HALF_BELOW = 0.5;
// The side of a square that any model's picture fits in.
const CAST_SIDE = 132;
// Farther off than this a shadow is a line of a pixel or two.
const SHADOW_AWAY = 16.0;
// The distance at which a figure's picture is drawn at its own size.
const FIGURE_AWAY = 3.7;
const SMOKE_AWAY = 13;
const BREATH_AWAY = 6;
const MOUTH = 1.0;

// A model's pictures hold numbers of paints, and a table for each hour says how the light colours each paint.
class Model {
    var name as String;
    var ids as Array<ResourceId>;
    var wide as Number;
    var high as Number;
    var foot as Number;
    var middle as Number;
    var poses as Number;
    var numbers as Picture;
    // The part of its box that each picture fills: its left, its top and its rows (art/bake_cast.py).
    var cuts as Array<Number>;
    // Its painted pictures: all at full size, then all at half size.
    var held as Array<Painted?>;
    private var mLight as ByteArray;
    private var mTable as Array<Number>?;
    private var mTableHour as Number = -1;

    function initialize(which as String, world as String, plain as Array<Number>) {
        name = which;
        var kit = $.castKit(which);
        var book = WatchUi.loadResource(kit[0] as ResourceId) as Dictionary;
        ids = kit[1] as Array<ResourceId>;
        var box = book["box"] as Array<Number>;
        wide = box[0];
        high = box[1];
        foot = box[2];
        middle = box[3];
        poses = book["poses"] as Number;
        cuts = book["cuts"] as Array<Number>;
        var light = book["light"] as Dictionary<String, String>;
        mLight = unpack((light.hasKey(world) ? light[world] : light["all"]) as String);
        numbers = Graphics.createBufferedBitmap({:width => wide, :height => high, :palette => plain}).get() as Picture;
        held = new Array<Painted?>[2 * ids.size() * CAST_SHEET];
    }

    function table(hour as Number) as Array<Number> {
        var out = mTable;
        if (out == null || hour != mTableHour) {
            out = new Array<Number>[PALETTE];
            var at = (mLight.size() > PALETTE * 3 ? hour : 0) * PALETTE * 3;
            for (var i = 0; i < PALETTE; i++) { out[i] = mLight[at + i * 3] << 16 | mLight[at + i * 3 + 1] << 8 | mLight[at + i * 3 + 2]; }
            out[0] = Graphics.COLOR_TRANSPARENT;
            mTable = out;
            mTableHour = hour;
        }
        return out;
    }
}

// One picture of a model under the light of the hour. It only names the model, which holds it: two that hold each other
// are never freed.
class Painted {
    var picture as Picture;
    var model as String;
    var at as Number;
    var used as Number = 0;

    function initialize(out as Picture, whose as String, which as Number) {
        picture = out;
        model = whose;
        at = which;
    }

    function bytes() as Number {
        return 2 * picture.getWidth() * picture.getHeight();
    }
}

class Cast {
    private var mWorld as String;
    private var mShop as Shop;
    private var mPlain as Array<Number> = new Array<Number>[PALETTE];
    private var mModels as Dictionary<String, Model> = {} as Dictionary<String, Model>;
    private var mPainted as Array<Painted> = [] as Array<Painted>;
    private var mUses as Number = 0;
    private var mWhole as Picture?;
    private var mHalve as { :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };
    private var mBytes as Number = 0;
    private var mStamp as Number = 0;

    function initialize(world as String, shop as Shop) {
        mWorld = world;
        mShop = shop;
        var matrix = new Graphics.AffineTransform();
        matrix.setMatrix([0.5, 0.0, 0.0, 0.0, 0.5, 0.0]);
        mHalve = {:transform => matrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        // The colours that stand for the numbers in the pictures' files (art/bake_cast.py).
        for (var i = 0; i < PALETTE; i++) { mPlain[i] = i >> 5 << 21 | (i >> 2 & 7) << 13 | (i & 3) << 6; }
    }

    function model(name as String) as Model {
        var out = mModels[name];
        if (out == null) {
            out = new Model(name, mWorld, mPlain);
            mModels[name] = out;
        }
        return out;
    }

    // A model's picture, at half its size if it is to be `small`.
    function picture(model as Model, which as Number, small as Boolean) as Picture {
        if (mStamp != mShop.stamp) {
            mStamp = mShop.stamp;
            while (mPainted.size() > 0) { drop(mPainted[mPainted.size() - 1]); }
        }
        mUses++;
        var at = small ? which + model.held.size() / 2 : which;
        var one = model.held[at];
        if (one == null) {
            one = new Painted(paint(model, which, small), model.name, at);
            one.used = mUses;
            model.held[at] = one;
            mPainted.add(one);
            mBytes += one.bytes();
            while (mBytes > CAST_BYTES) {
                var oldest = mPainted[0];
                for (var i = 1; i < mPainted.size(); i++) { if (mPainted[i].used < oldest.used) { oldest = mPainted[i]; } }
                drop(oldest);
            }
        }
        one.used = mUses;
        return one.picture;
    }

    private function drop(one as Painted) as Void {
        mBytes -= one.bytes();
        var whose = mModels[one.model] as Model;
        whose.held[one.at] = null;
        mPainted.remove(one);
    }

    private function paint(model as Model, which as Number, small as Boolean) as Picture {
        // The numbers only match while the buffer has the files' own palette.
        model.numbers.setPalette(mPlain);
        var cut = model.cuts[which];
        var left = cut >> 16;
        var top = cut >> 8 & 255;
        var above = 0;
        for (var i = which - which % CAST_SHEET; i < which; i++) { above += model.cuts[i] & 255; }
        var numbersDc = model.numbers.getDc();
        numbersDc.setColor(mPlain[0], mPlain[0]);
        numbersDc.clear();
        numbersDc.setClip(left, top, model.wide - left, cut & 255);
        numbersDc.drawBitmap(left, top - above, WatchUi.loadResource(model.ids[which / CAST_SHEET]) as WatchUi.BitmapResource);
        numbersDc.clearClip();
        model.numbers.setPalette(model.table(mShop.hour));
        if (!small) {
            var out = newPicture(model.wide, model.high);
            var dc = out.getDc();
            clean(dc);
            dc.drawBitmap(0, 0, model.numbers);
            return out;
        }
        // drawBitmap2 takes no picture with a palette, so it goes by way of one without.
        var whole = mWhole;
        if (whole == null) {
            whole = newPicture(CAST_SIDE, CAST_SIDE);
            mWhole = whole;
        }
        clean(whole.getDc());
        whole.getDc().drawBitmap(0, 0, model.numbers);
        var half = newPicture((model.wide + 1) / 2, (model.high + 1) / 2);
        var dc = half.getDc();
        clean(dc);
        dc.drawBitmap2(0, 0, whole, mHalve);
        return half;
    }
}

// Something that the world draws in its turn among the walls, and that can move.
class Actor {
    var x as Float = 0.0;
    var y as Float = 0.0;
    var z as Float = 0.0;
    var clock as Number = 0;

    function initialize(atX as Numeric, atY as Numeric, atZ as Numeric) {
        x = atX.toFloat();
        y = atY.toFloat();
        z = atZ.toFloat();
    }

    function advance(ms as Number) as Void {
        clock += ms;
    }

    function near(toX as Float, toY as Float) as Float {
        toX -= x;
        toY -= y;
        return Math.sqrt(toX * toX + toY * toY).toFloat();
    }

    function draw(dc as Graphics.Dc, eye as Eye, middle as Number, fx as Fx) as Void {
        var dx = x - eye.x;
        var dy = y - eye.y;
        var ahead = dx * eye.sin + dy * eye.cos;
        if (ahead < 0.6) { return; }
        var metre = FOCAL / ahead;
        paint(dc, eye, fx, middle + (dx * eye.cos - dy * eye.sin) * metre, metre, ahead);
    }

    // `across` is where it is on the screen and `metre` how many pixels a metre has there.
    function paint(dc as Graphics.Dc, eye as Eye, fx as Fx, across as Float, metre as Float, ahead as Float) as Void {
    }
}

// Anybody, or anything, that is drawn from its model.
class Figure extends Actor {
    var model as Model;
    var facing as Float = 0.0;
    var pose as Number = 0;
    // The floor under it, for its shadow.
    var under as Float = 0.0;
    var shadow as Float = 0.32;
    var size as Float = 1.0;
    // How much it is squashed just now, as when somebody lands on it.
    var squash as Float = 0.0;
    var breathes as Boolean = false;
    protected var mCast as Cast;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    protected var mLook as { :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };

    function initialize(cast as Cast, name as String, atX as Numeric, atY as Numeric, atZ as Numeric) {
        Actor.initialize(atX, atY, atZ);
        mCast = cast;
        model = cast.model(name);
        under = z;
        mLook = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
    }

    function lookAt(toX as Float, toY as Float) as Void {
        facing = Math.atan2(toX - x, toY - y).toFloat();
    }

    function paint(dc as Graphics.Dc, eye as Eye, fx as Fx, across as Float, metre as Float, ahead as Float) as Void {
        var horizon = eye.horizon;
        var above = eye.z - z;
        if (shadow > 0 && ahead < SHADOW_AWAY) {
            var wide = shadow - (z - under) * 0.03;
            if (wide > 0.05) {
                wide *= metre;
                var down = eye.z - under;
                dc.setFill(0x60101828);
                dc.fillEllipse(across, horizon + down * metre, wide, wide * down.abs() / ahead);
            }
        }
        // From the side the camera is on, not from where it looks: a figure near the edge of the screen would turn along.
        var turn = Math.round((facing - Math.atan2(x - eye.x, y - eye.y)) / FULL_TURN * VIEWS).toNumber() % VIEWS;
        if (turn < 0) { turn += VIEWS; }
        var mirrored = turn > VIEWS / 2;
        if (mirrored) { turn = VIEWS - turn; }
        show(dc, turn * model.poses + pose, mirrored, across, horizon + above * metre, metre / FOCAL * FIGURE_AWAY * size);
        if (breathes && ahead < BREATH_AWAY && turn > 0) { fx.breath(dc, across + (mirrored ? -0.14 : 0.14) * metre, horizon + (above - MOUTH) * metre, metre, clock); }
    }

    // Draws a picture with its foot at this place on the screen.
    protected function show(dc as Graphics.Dc, which as Number, mirrored as Boolean, across as Float, foot as Float, scale as Float) as Void {
        var one = model;
        var middle = one.middle;
        var low = one.foot;
        var small = scale < HALF_BELOW;
        if (small) {
            scale *= 2;
            middle /= 2.0;
            low /= 2.0;
        }
        var wide = scale;
        if (squash != 0) {
            wide *= 1 + squash;
            scale *= 1 - squash;
        }
        if (mirrored) { wide = -wide; }
        mMatrix.setMatrix([wide, 0.0, across - wide * middle, 0.0, scale, foot - low * scale] as Six);
        dc.drawBitmap2(0, 0, mCast.picture(one, which, small), mLook);
    }
}

// Something that turns or burns through its pictures, the same from every side. Fx keeps the time for all of them, and the
// clock only says how far each is ahead of the others.
class Spinner extends Figure {
    var every as Number = 90;
    var bob as Float = 0.08;
    var glow as Float = 0.0;
    var glowHigh as Float = 0.3;
    var warm as Boolean = false;

    function initialize(cast as Cast, name as String, atX as Numeric, atY as Numeric, atZ as Numeric) {
        Figure.initialize(cast, name, atX, atY, atZ);
        shadow = 0.0;
        clock = (x * 371 + y * 913).toNumber().abs() % 5000;
    }

    function paint(dc as Graphics.Dc, eye as Eye, fx as Fx, across as Float, metre as Float, ahead as Float) as Void {
        var clock = self.clock + fx.clock;
        var up = z + (bob > 0 ? Math.sin(clock / 300.0) * bob : 0.0);
        var foot = (eye.horizon + (eye.z - up) * metre).toFloat();
        if (warm) { fx.pool(dc, across, eye.horizon + (eye.z - z) * metre, glow * 1.4 * metre); }
        show(dc, clock / every % model.poses, false, across, foot, (metre / FOCAL * FIGURE_AWAY * size).toFloat());
        if (warm && ahead < SMOKE_AWAY) { fx.smoke(dc, across, foot - glowHigh * 2 * metre, metre * size, clock); }
        if (glow > 0) {
            var flicker = warm ? 1 + Math.sin(clock / 47.0) * 0.08 + Math.sin(clock / 83.0) * 0.08 : 1.0;
            fx.shine(dc, across, foot - glowHigh * metre, glow * metre * flicker, warm);
        }
    }
}
