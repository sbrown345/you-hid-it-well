import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;

// How many tints there are between a thing that no fire lights and one right beside a fire.
const WARMTHS = 24;
// The fires flicker in this many ways, and take turns at them.
const FLICKERS = 8;
const FLICKER_BITS = 3;
// Metres within which a fire of size 1 lights things, and how many entries are looked at in each frame.
const FIRE_REACH = 7.0;
const LIT_EACH = 3;
// What is left of each of a thing's own colours right beside a fire.
const FIRELIGHT = [1.0, 0.86, 0.62] as Array<Float>;
// Metres round the hero that their lamp lights.
const LAMP_REACH = 3.4;
// Out of WARMTHS.
const LAMP_WARMTH = 20.0;
const LAMP_RINGS = 26;
// Rows more than the near part of the plan has, to shift it by as the camera comes nearer to the hero.
const LAMP_SPARE = 60;
// No wall is lit by it whose middle is farther ahead than this.
const LAMP_ENDS = 8.0;
const NIGHT_HOUR = 3;

// Firelight on walls, on things and on people. A tint can only darken, so at the hours when fires burn all the light is
// baked brighter than it is, by the hour's `gain` (art/worlds), and everything is drawn with a tint that takes it back.
// Whatever is near a fire keeps more of it, and more of its red.
class Lights {
    // Whether this hour has a gain.
    var on as Boolean = false;
    // The hero carries a lamp.
    var carried as Boolean = false;
    var lampX as Float = 0.0;
    var lampY as Float = 0.0;
    // The tint of what no fire lights.
    var plain as Number = 0xFFFFFF;
    var looks as Array<Look> = [] as Array<Look>;
    var tints as Array<Number> = [] as Array<Number>;
    // How strong each way to flicker is just now.
    var flicker as Array<Float> = new Array<Float>[FLICKERS];
    private var mStamp as Number = 0;
    private var mShop as Shop;
    // Town's, for the looks to share.
    var matrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    // Those that are always there, which come first.
    private var mFixed as Number = 0;
    // Each is x, y, z and size.
    private var mFires as Array<Array<Float>> = [] as Array<Array<Float>>;
    // Chunks to look at again, and how far that has got in the first of them, with the fires near it.
    private var mWaiting as Array<Chunk> = [] as Array<Chunk>;
    private var mNext as Number = 0;
    private var mNearFires as Array<Number> = [] as Array<Number>;
    private var mGlow as Picture?;

    function initialize(shop as Shop, fires as Array<Array<Float>>?) {
        mShop = shop;
        if (fires != null) { mFires = fires; }
        mFixed = mFires.size();
        for (var i = 0; i < FLICKERS; i++) { flicker[i] = 1.0; }
    }

    // Puts out all that were lit since. False when none were.
    function quench() as Boolean {
        if (mFires.size() == mFixed) { return false; }
        mFires = mFires.slice(0, mFixed);
        return true;
    }

    function add(x as Numeric, y as Numeric, z as Numeric, size as Numeric) as Void {
        mFires.add([x.toFloat(), y.toFloat(), z.toFloat(), size.toFloat()] as Array<Float>);
    }

    // A chunk is here. It knows what the fires do that always burn.
    function meet(chunk as Chunk) as Void {
        if (mFires.size() > mFixed) { visit(chunk); }
    }

    // Looks at a chunk's things again, a few in every frame.
    function visit(chunk as Chunk) as Void {
        mWaiting.remove(chunk);
        mWaiting.add(chunk);
        mNext = 0;
    }

    function leave(chunk as Chunk) as Void {
        mWaiting.remove(chunk);
        mNext = 0;
    }

    function advance(clock as Number) as Void {
        if (mStamp != mShop.stamp) { turn(); }
        if (!on) { return; }
        for (var i = 0; i < FLICKERS; i++) {
            flicker[i] = (0.8 + Math.sin(clock / (61.0 + i * 7) + i) * 0.1 + Math.sin(clock / (149.0 - i * 9) + i * 2) * 0.14).toFloat();
        }
        if (mWaiting.size() > 0) { spread(mWaiting[0]); }
    }

    // Takes on the tints of a new hour.
    private function turn() as Void {
        mStamp = mShop.stamp;
        var gain = mShop.gain;
        on = gain[1] > 1;
        carried = on && mShop.hour == NIGHT_HOUR;
        if (!carried) { mGlow = null; }
        looks = [] as Array<Look>;
        tints = [] as Array<Number>;
        for (var i = 0; i <= WARMTHS; i++) {
            var part = i.toFloat() / WARMTHS;
            var colour = 0;
            for (var k = 0; k < 3; k++) { colour = colour << 8 | (255 * (1.0 / gain[k] + (FIRELIGHT[k] - 1.0 / gain[k]) * part)).toNumber(); }
            tints.add(colour);
            looks.add({:transform => matrix, :tintColor => colour, :filterMode => Graphics.FILTER_MODE_BILINEAR} as Look);
        }
        plain = tints[0];
    }

    private function spread(chunk as Chunk) as Void {
        if (mNext == 0) {
            mNearFires = [] as Array<Number>;
            for (var i = mFixed; i < mFires.size(); i++) {
                var fire = mFires[i];
                var dx = fire[0] - chunk.x;
                var dy = fire[1] - chunk.y;
                var reach = chunk.reach + FIRE_REACH * fire[3];
                if (dx * dx + dy * dy < reach * reach) { mNearFires.add(i); }
            }
        }
        var entries = chunk.entries;
        var last = mNext + LIT_EACH;
        if (last > entries.size()) { last = entries.size(); }
        var always = chunk.warm;
        for (var i = mNext; i < last; i++) {
            var warm = always == null ? 0 : always[i];
            var added = mNearFires.size() == 0 ? 0 : warmth(entries[i]);
            entries[i][ENTRY_WARM] = added > warm ? added : warm;
        }
        mNext = last;
        if (last == entries.size()) {
            mWaiting.remove(chunk);
            mNext = 0;
        }
    }

    // How much the fires light an entry of Town's.
    private function warmth(entry as Entry) as Number {
        var x = entry[ENTRY_X] as Float;
        var y = entry[ENTRY_Y] as Float;
        var tall = entry[ENTRY_TALL] as Float;
        var kind = entry[ENTRY_KIND] as Number;
        if (kind >= 0) { return near(mNearFires, x, y, ((entry[ENTRY_PACKED] as Number) >> 21 & 511) / LIFT_UNIT - LIFT_LEAST + tall / 2, null); }
        if (kind != WALL && kind != WALL_BOTH) { return near(mNearFires, x, y, (entry[ENTRY_Z] as Float), null); }
        return near(mNearFires, x, y, (entry[ENTRY_Z] as Float) - tall / 2, [entry[ENTRY_RIGHT], entry[ENTRY_UP], tall / 2, kind == WALL ? 1.0 : 0.0] as Array<Float>);
    }

    // The same for a place, or a wall that goes on from there. Its last three numbers are the metres above and below its
    // middle that it reaches, and whether only its front counts.
    private function near(fires as Array<Number>, x as Float, y as Float, z as Float, wall as Array<Float>?) as Number {
        var most = 0.0;
        var which = 0;
        for (var k = 0; k < fires.size(); k++) {
            var i = fires[k];
            var fire = mFires[i];
            var dx = fire[0] - x;
            var dy = fire[1] - y;
            var dz = (fire[2] - z).abs();
            if (wall != null) {
                var right = wall[0];
                var up = wall[1];
                if (wall[3] > 0 && right * dy - up * dx > 0) { continue; }
                var part = (dx * right + dy * up) / (right * right + up * up);
                part = part < 0 ? 0.0 : part > 1 ? 1.0 : part;
                dx -= right * part;
                dy -= up * part;
                dz = dz > wall[2] ? dz - wall[2] : 0.0;
            }
            var strength = 1 - Math.sqrt(dx * dx + dy * dy + dz * dz) / (FIRE_REACH * fire[3]);
            if (strength > most) {
                most = strength;
                which = i;
            }
        }
        return (most * most * 1.25 * WARMTHS).toNumber() << FLICKER_BITS | which % FLICKERS;
    }

    // How much the fires light somebody.
    function around(x as Float, y as Float, z as Float) as Number {
        var some = [] as Array<Number>;
        for (var i = 0; i < mFires.size(); i++) {
            var fire = mFires[i];
            var dx = fire[0] - x;
            if (dx.abs() > FIRE_REACH * fire[3]) { continue; }
            some.add(i);
        }
        return near(some, x, y, z, null);
    }

    // What `around` said, and so many metres from the hero's lamp, as an index into the tints at this moment.
    function now(warm as Number, off as Float) as Number {
        var out = (flicker[warm & (FLICKERS - 1)] * (warm >> FLICKER_BITS)).toNumber();
        if (off < LAMP_REACH) { out += (LAMP_WARMTH * (1 - off * off / (LAMP_REACH * LAMP_REACH))).toNumber(); }
        return out > WARMTHS ? WARMTHS : out;
    }

    // Dims the near half of the plan of the floor, but for a pool of light round somebody so many rows down it.
    function pool(plan as Graphics.Dc, row as Float) as Void {
        var glow = mGlow;
        if (glow == null) {
            glow = newPicture(PLAN_WIDE, NEAR_ROWS + LAMP_SPARE);
            mGlow = glow;
            var dc = glow.getDc();
            var gain = mShop.gain;
            for (var i = 0; i <= LAMP_RINGS; i++) {
                var part = i.toFloat() / LAMP_RINGS;
                var level = part * part * (3 - 2 * part);
                var colour = 0;
                for (var k = 0; k < 3; k++) { colour = colour << 8 | (255 * (1.0 / gain[k] + (FIRELIGHT[k] - 1.0 / gain[k]) * level)).toNumber(); }
                dc.setColor(colour, colour);
                if (i == 0) {
                    dc.clear();
                } else {
                    dc.fillEllipse(PLAN_WIDE / 2, (NEAR_ROWS + LAMP_SPARE) / 2, LAMP_REACH / EYE_ABOVE * NEAR_SCALE[0] * (1 - part) + 1, LAMP_REACH / EYE_ABOVE * NEAR_SCALE[1] * (1 - part) + 1);
                }
            }
        }
        var down = (row - (NEAR_ROWS + LAMP_SPARE) / 2).toNumber();
        plan.setBlendMode(Graphics.BLEND_MODE_MULTIPLY);
        plan.drawBitmap(0, down > 0 ? 0 : down < -LAMP_SPARE ? -LAMP_SPARE : down, glow);
        plan.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
    }
}

// A clay lamp that the hero carries beside them.
class HandLamp extends Actor {
    private var mOf as Figure;

    function initialize(of as Figure) {
        Actor.initialize(of.x, of.y, of.z);
        mOf = of;
    }

    function follow() as Void {
        var s = Math.sin(mOf.facing);
        var c = Math.cos(mOf.facing);
        x = (mOf.x + c * 0.34 + s * 0.16).toFloat();
        y = (mOf.y - s * 0.34 + c * 0.16).toFloat();
        z = mOf.z + 0.62;
    }

    function paint(dc as Graphics.Dc, eye as Eye, fx as Fx, across as Float, metre as Float, ahead as Float) as Void {
        var foot = eye.horizon + (eye.z - z) * metre;
        var sway = Math.sin(fx.clock / 90.0) * 0.015 * metre;
        var tall = metre * (0.1 + Math.sin(fx.clock / 67.0) * 0.015);
        dc.setAntiAlias(true);
        dc.setFill(0xFF8A4A2C);
        dc.fillEllipse(across, foot, 0.12 * metre, 0.055 * metre);
        dc.setFill(0xFFD08A50);
        dc.fillEllipse(across, foot - 0.025 * metre, 0.1 * metre, 0.03 * metre);
        dc.setFill(0xFFFF9A2C);
        dc.fillEllipse(across + sway, foot - tall, 0.045 * metre, tall);
        dc.setFill(0xFFFFF0B0);
        dc.fillEllipse(across + sway / 2, foot - tall * 0.75, 0.024 * metre, tall * 0.6);
        dc.setAntiAlias(false);
        fx.shine(dc, across, foot - tall, 0.9 * metre, true);
    }
}
