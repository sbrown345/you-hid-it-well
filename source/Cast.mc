import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const VIEWS = 8;
const PALETTE = 256;
// Bytes of painted figures to keep. The one that was drawn longest ago goes first.
const CAST_BYTES = 320000;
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
        var light = book["light"] as Dictionary<String, String>;
        mLight = unpack((light.hasKey(world) ? light[world] : light["all"]) as String);
        numbers = Graphics.createBufferedBitmap({:width => wide, :height => high, :palette => plain}).get() as Picture;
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

class Cast {
    private var mWorld as String;
    private var mShop as Shop;
    private var mPlain as Array<Number> = new Array<Number>[PALETTE];
    private var mModels as Dictionary<String, Model> = {} as Dictionary<String, Model>;
    private var mPictures as Dictionary<String, Picture> = {} as Dictionary<String, Picture>;
    private var mUsed as Array<String> = [] as Array<String>;
    private var mBytes as Number = 0;
    private var mStamp as Number = 0;

    function initialize(world as String, shop as Shop) {
        mWorld = world;
        mShop = shop;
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

    // One picture of a model under the light of the hour.
    function picture(model as Model, which as Number) as Picture {
        if (mStamp != mShop.stamp) {
            mStamp = mShop.stamp;
            mPictures = {} as Dictionary<String, Picture>;
            mUsed = [];
            mBytes = 0;
        }
        var key = model.name + which;
        var out = mPictures[key];
        if (out != null) {
            if (!key.equals(mUsed[mUsed.size() - 1] as String)) {
                mUsed.remove(key);
                mUsed.add(key);
            }
            return out;
        }
        // The numbers only match while the buffer has the files' own palette.
        model.numbers.setPalette(mPlain);
        model.numbers.getDc().drawBitmap(0, -(which % CAST_SHEET) * model.high, WatchUi.loadResource(model.ids[which / CAST_SHEET]) as WatchUi.BitmapResource);
        model.numbers.setPalette(model.table(mShop.hour));
        out = newPicture(model.wide, model.high);
        var dc = out.getDc();
        clean(dc);
        dc.drawBitmap(0, 0, model.numbers);
        mPictures[key] = out;
        mUsed.add(key);
        mBytes += 2 * model.wide * model.high;
        while (mBytes > CAST_BYTES) {
            var oldest = mPictures[mUsed[0]] as Picture;
            mBytes -= 2 * oldest.getWidth() * oldest.getHeight();
            mPictures.remove(mUsed[0]);
            mUsed = mUsed.slice(1, null);
        }
        return out;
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
        return Math.sqrt((x - toX) * (x - toX) + (y - toY) * (y - toY)).toFloat();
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
    protected var mLook as Look;

    function initialize(cast as Cast, name as String, atX as Numeric, atY as Numeric, atZ as Numeric) {
        Actor.initialize(atX, atY, atZ);
        mCast = cast;
        model = cast.model(name);
        under = z;
        mLook = {:transform => mMatrix, :tintColor => 0xFFFFFF, :filterMode => Graphics.FILTER_MODE_BILINEAR};
    }

    function lookAt(toX as Float, toY as Float) as Void {
        facing = Math.atan2(toX - x, toY - y).toFloat();
    }

    function paint(dc as Graphics.Dc, eye as Eye, fx as Fx, across as Float, metre as Float, ahead as Float) as Void {
        if (shadow > 0) {
            var wide = shadow - (z - under) * 0.03;
            if (wide > 0.05) {
                dc.setFill(0x60101828);
                dc.fillEllipse(across, eye.horizon + (eye.z - under) * metre, wide * metre, wide * metre * (eye.z - under).abs() / ahead);
            }
        }
        // From the side the camera is on, not from where it looks: a figure near the edge of the screen would turn along.
        var turn = Math.round((facing - Math.atan2(x - eye.x, y - eye.y)) / FULL_TURN * VIEWS).toNumber() % VIEWS;
        if (turn < 0) { turn += VIEWS; }
        var mirrored = turn > VIEWS / 2;
        if (mirrored) { turn = VIEWS - turn; }
        show(dc, turn * model.poses + pose, mirrored, across, eye.horizon + (eye.z - z) * metre, metre / FOCAL * FIGURE_AWAY * size);
        if (breathes && ahead < BREATH_AWAY && turn > 0) { fx.breath(dc, across + (mirrored ? -0.14 : 0.14) * metre, eye.horizon + (eye.z - z - MOUTH) * metre, metre, clock); }
    }

    // Draws a picture with its foot at this place on the screen.
    protected function show(dc as Graphics.Dc, which as Number, mirrored as Boolean, across as Float, foot as Float, scale as Float) as Void {
        var wide = scale * (1 + squash);
        var tall = scale * (1 - squash);
        mMatrix.setMatrix([mirrored ? -wide : wide, 0.0, across + (mirrored ? wide : -wide) * model.middle, 0.0, tall, foot - model.foot * tall] as Six);
        dc.drawBitmap2(0, 0, mCast.picture(model, which), mLook);
    }
}

// Something that turns or burns through its pictures, the same from every side.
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
