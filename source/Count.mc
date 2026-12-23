import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;

const FIRE_GROW_MS = 700.0;
const BURNER_SPEED = 1.5;
const BURNER_WALK = 3;
const BURNER_HOLD = 7;
const BURNER_STOP = 1.3;
const HOT_EVERY_MS = 700;
const NUMERAL_MS = 1500.0;
const NUMBERS = ["10", "9", "8", "7", "6", "5", "4", "3", "2", "1"] as Array<String>;

// Somebody counts down from ten, and lights a fire at most of the numbers.
class Count {
    private var mCalls as Array<String>;
    private var mFires as Array<Array<Numeric>>;
    private var mLit as Array<Spinner> = [] as Array<Spinner>;
    private var mTags as Array<Spinner> = [] as Array<Spinner>;
    private var mBurner as Figure;
    // The thing to be hidden, which goes round whoever has it.
    private var mThing as Spinner;
    private var mWorld as World;
    private var mFx as Fx;
    private var mSound as Sound;
    private var mCast as Cast;
    private var mAt as Number = -1;
    private var mMs as Number = CALL_MS - 2600;
    private var mSaid as String?;
    private var mHotMs as Number = 0;
    private var mStopped as Boolean = false;
    // What he says instead of the rest of the count, and at which number, if he was told what he needed to know.
    private var mMercy as Dictionary?;
    private var mSpared as Boolean = false;
    private var mNumeral as Picture?;
    private var mNumeralAt as Number = -1;

    function initialize(last as Dictionary, cast as Cast, world as World, fx as Fx, sound as Sound, spared as Boolean) {
        mCast = cast;
        mMercy = spared ? last["mercy"] as Dictionary? : null;
        mWorld = world;
        mFx = fx;
        mSound = sound;
        var burner = last["burner"] as Dictionary;
        var from = burner["from"] as Array<Numeric>;
        mCalls = burner["calls"] as Array<String>;
        mFires = last["fires"] as Array<Array<Numeric>>;
        mBurner = new Figure(cast, burner["model"] as String, from[0], from[1], 0);
        mBurner.facing = Math.toRadians(from[2]).toFloat();
        mThing = new Spinner(cast, (last["thing"] as String).substring("the ".length(), null) as String, 0, 0, 0);
        mThing.glow = 0.7;
        var hides = last["hides"] as Array<Array>;
        for (var i = 0; i < hides.size(); i++) {
            var x = (hides[i][2] as Numeric).toFloat();
            var y = (hides[i][3] as Numeric).toFloat();
            var z = (hides[i][4] as Numeric).toFloat();
            // Above whatever solid thing is there.
            var floor = world.ground(x, y);
            if (floor < OUTSIDE && z < floor) { z = floor; }
            var tag = new Spinner(cast, "tag", x, y, z + 1.0);
            tag.glow = 1.3;
            tag.size = 1.3;
            tag.bob = 0.14;
            mTags.add(tag);
        }
    }

    function actors() as Array<Actor> {
        var out = [mBurner, mThing] as Array<Actor>;
        out.addAll(mTags as Array<Actor>);
        return out;
    }

    // How much of the count has gone, from 0 to 1.
    function gone() as Float {
        return (mAt + 1).toFloat() / mCalls.size();
    }

    function stop() as Void {
        mStopped = true;
    }

    // What he just called, once.
    function said() as String? {
        var out = mSaid;
        mSaid = null;
        return out;
    }

    function failed() as Boolean {
        return !mStopped && mAt >= mCalls.size();
    }

    function advance(ms as Number, walk as Walk) as Void {
        for (var i = 0; i < mTags.size(); i++) { mTags[i].advance(ms); }
        for (var i = 0; i < mLit.size(); i++) {
            var fire = mLit[i];
            fire.advance(ms);
            var full = mFires[i][2].toFloat();
            if (fire.size < full) { fire.size = (fire.size + full * ms / FIRE_GROW_MS).toFloat(); }
        }
        var hero = walk.hero;
        mThing.advance(ms);
        mThing.x = (hero.x + Math.sin(mThing.clock / 500.0) * 0.6).toFloat();
        mThing.y = (hero.y + Math.cos(mThing.clock / 500.0) * 0.6).toFloat();
        mThing.z = (hero.z + (mStopped ? 0.1 : 0.75)).toFloat();
        mHotMs -= mHotMs > ms ? ms : mHotMs;
        for (var i = 0; i < mLit.size() && mHotMs == 0; i++) {
            if (hero.z < 1.2 && mLit[i].near(hero.x, hero.y) < FIRE_HOT * mFires[i][2]) {
                walk.knock(mLit[i].x, mLit[i].y);
                mHotMs = HOT_EVERY_MS;
                mFx.shake = 6.0;
                mSound.play(SOUND_FIRE);
                buzz(90, 140);
            }
        }
        go(ms);
        if (mStopped || mSpared) { return; }
        mMs += ms;
        if (mMs < CALL_MS) { return; }
        mMs = 0;
        mAt++;
        if (mAt >= mCalls.size()) { return; }
        var mercy = mMercy;
        if (mercy != null && mAt == mercy["at"] as Number) {
            mSpared = true;
            mBurner.pose = 0;
            mSaid = mercy["call"] as String;
            return;
        }
        mSaid = mCalls[mAt];
        mSound.play(SOUND_TICK);
        mFx.shake = 2.0 + mAt * 0.7;
        buzz(30 + mAt * 5, 50);
    }

    // He walks from one pile to the next with his torch, looking away from it as he lights it.
    private function go(ms as Number) as Void {
        var next = mLit.size();
        mBurner.advance(ms);
        if (mSpared) { return; }
        if (next >= mFires.size() || next >= mAt) {
            mBurner.pose = BURNER_HOLD;
            return;
        }
        var dx = mFires[next][0] - mBurner.x;
        var dy = mFires[next][1] - mBurner.y;
        var far = Math.sqrt(dx * dx + dy * dy).toFloat();
        mBurner.facing = Math.atan2(dx, dy).toFloat();
        if (far < BURNER_STOP) {
            light(next);
            return;
        }
        var step = BURNER_SPEED * ms / 1000 * (far > 5 ? 2 : 1);
        mBurner.x = (mBurner.x + dx / far * step).toFloat();
        mBurner.y = (mBurner.y + dy / far * step).toFloat();
        mBurner.pose = BURNER_WALK + mBurner.clock / 190 % 4;
    }

    private function light(which as Number) as Void {
        var at = mFires[which];
        var fire = new Spinner(mCast, "fire", at[0], at[1], 0);
        fire.size = 0.2;
        fire.bob = 0.0;
        fire.glow = (1.9 * at[2]).toFloat();
        fire.glowHigh = 0.6;
        fire.warm = true;
        mLit.add(fire);
        mWorld.town.actors.add(fire);
        mSound.play(SOUND_FIRE);
    }

    // The number hangs in the sky for a moment.
    function draw(dc as Graphics.Dc, eye as Eye, width as Number) as Void {
        if (mAt < 0 || mAt >= NUMBERS.size() || mMs > NUMERAL_MS || mStopped || mSpared) { return; }
        if (mNumeral == null || mNumeralAt != mAt) {
            mNumeralAt = mAt;
            var high = Graphics.getFontHeight(Graphics.FONT_NUMBER_THAI_HOT);
            var picture = newPicture(width / 2, high);
            var own = picture.getDc();
            own.setColor(0xB8481C, 0);
            own.clear();
            own.drawText(width / 4, 0, Graphics.FONT_NUMBER_THAI_HOT, NUMBERS[mAt], Graphics.TEXT_JUSTIFY_CENTER);
            mNumeral = picture;
        }
        var numeral = mNumeral as Picture;
        dc.setBlendMode(Graphics.BLEND_MODE_ADDITIVE);
        dc.drawBitmap(width / 4, (width * 0.27 - numeral.getHeight() / 2 - mMs / 60).toNumber(), numeral);
        dc.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
    }
}

const UP_WORDS = ["YAN", "TAN", "TETHERA", "METHERA", "PIMP", "SETHERA", "LETHERA", "HOVERA", "DOVERA", "DICK"] as Array<String>;
const RING_WIDE = 2.4;

// The lamps that he put out, in a half ring behind him as one comes to him.
function lampsRound(cast as Cast, x as Float, y as Float) as Array<Lamp> {
    var out = [] as Array<Lamp>;
    for (var i = 0; i < UP_WORDS.size(); i++) {
        var way = HALF_TURN + (i - 4.5) * 0.34;
        out.add(new Lamp(cast, x + Math.sin(way) * RING_WIDE, y + Math.cos(way) * RING_WIDE));
    }
    return out;
}

const DAWN_END_MS = 3000;

// Counting up: every press lights a lamp round Teague, and the night turns a little further to morning.
class Dawn {
    private var mLamps as Array<Lamp>;
    private var mWorld as World;
    private var mSound as Sound;
    private var mUp as Number = 0;
    private var mMs as Number = 0;
    private var mWord as Label;
    private var mHint as Label;
    private var mWidth as Number;

    function initialize(width as Number, world as World, lamps as Array<Lamp>, sound as Sound) {
        mWidth = width;
        mWorld = world;
        mSound = sound;
        mLamps = lamps;
        mWord = new Label(width * 4 / 5, Graphics.FONT_LARGE, 0xFFE9A8);
        mHint = new Label(width / 2, Graphics.FONT_XTINY, INK);
    }

    function press() as Void {
        if (mUp >= UP_WORDS.size() || mMs < 380) { return; }
        mLamps[mUp].lit = true;
        mUp++;
        mMs = 0;
        mSound.note(mUp % 3);
        buzz(20 + mUp * 6, 50);
        // The hours of the Place Between go from night to morning.
        if (mUp >= 4 && mUp % 3 == 1) { mWorld.shop.dawn(mUp / 3 + 1); }
    }

    function advance(ms as Number) as Void {
        mMs += ms;
        for (var i = 0; i < mLamps.size(); i++) { mLamps[i].advance(ms); }
    }

    function over() as Boolean {
        return mUp >= UP_WORDS.size() && mMs > DAWN_END_MS;
    }

    function draw(dc as Graphics.Dc) as Void {
        if (mUp > 0) { mWord.draw(dc, mWidth / 2, (mWidth * 0.2).toNumber(), UP_WORDS[mUp - 1]); }
        if (mUp < UP_WORDS.size()) { mHint.draw(dc, mWidth / 2, (mWidth * 0.9).toNumber(), mUp == 0 ? "COUNT UP" : "AND"); }
    }
}

class Lamp extends Spinner {
    var lit as Boolean = false;

    function initialize(cast as Cast, x as Numeric, y as Numeric) {
        Spinner.initialize(cast, "lamp", x, y, 0);
        bob = 0.0;
        glowHigh = 0.85;
    }

    function paint(dc as Graphics.Dc, eye as Eye, fx as Fx, across as Float, metre as Float, ahead as Float) as Void {
        show(dc, lit ? 1 : 0, false, across, eye.horizon + (eye.z - z) * metre, metre / FOCAL * FIGURE_AWAY * size);
        if (lit) { fx.shine(dc, across, eye.horizon + (eye.z - z - glowHigh) * metre, 1.5 * metre, true); }
    }
}
