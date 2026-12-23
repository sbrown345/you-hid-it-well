import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.WatchUi;

const TALK_REACH = 1.9;
const HIDE_REACH = 1.9;
const HIDE_HIGH = 1.7;
const ECHO_REACH = 1.0;
const SHUT_MS = 350;
const PICK_MS = 1100;
const REPAINT_MS = 200;
const TOAST_MS = 4200;
const ASIDE = -0.7;
// A thing isn't gone round, only looked down on.
const ASIDE_THING = -0.01;
const LOOK_EVERY = 3;
const LEAVE_MS = 2500;
// Where the hero is gets saved after a moment's rest, when a slow frame isn't noticed, or after this long without one.
const REST_MS = 600;
const KEEP_MS = 20000;
const KEEP_MOVED = 0.8;
const CALL_MS = 5200;
const FIRE_HOT = 0.75;
const BOUNCE = 7.4;
const BOUNCE_MS = 1100;
const CAT_SPEED = 3.2;
const CAT_TROT = 2;
const CAT_SKY = 4;
const CAT_BESIDE = 1.15;
// In the Place Between: how many wrong places to look in before the cat goes to sit by a right one.
const MISSES = 3;
const SHEEP_WORDS = ["YAN!", "TAN!", "TETHERA!", "METHERA!", "PIMP!", "SETHERA!", "LETHERA!", "HOVERA!", "DOVERA!", "DICK!"] as Array<String>;

typedef Lines as Array<Array<String>>;

// Somebody in a life, who is in another place at each hour.
class Person {
    var spot as Number;
    var figure as Figure;
    var at as Array<Array<Numeric>?>;
    var name as String;
    var here as Boolean = false;

    function initialize(which as Number, one as Figure, places as Array<Array<Numeric>?>, called as String) {
        spot = which;
        figure = one;
        at = places;
        name = called;
    }
}

// One life: a world, the people in it, and what is found out there.
class Play {
    var world as World;
    var walk as Walk?;
    // How the life went: 0 while it goes on.
    var ending as Number = 0;
    var loaded as Float = 0.0;
    private var mStory as Story;
    private var mSound as Sound;
    private var mSong as Song;
    private var mLife as Dictionary;
    private var mIndex as Number;
    private var mId as String;
    private var mNames as Dictionary<String, String>;
    private var mFx as Fx;
    private var mCast as Cast;
    private var mPeople as Array<Person> = [] as Array<Person>;
    private var mPlaces as Array<Array>;
    private var mCat as Figure?;
    private var mCatTo as Array<Float> = [0.0, 0.0] as Array<Float>;
    private var mCatPose as Number = 0;
    private var mAnimals as Array<Figure> = [] as Array<Figure>;
    private var mEchoes as Array<Spinner?> = [] as Array<Spinner?>;
    private var mWidth as Number;
    private var mGoal as Rim;
    // What there is to do, until something new is known.
    private var mAim as String?;
    private var mToast as Words;
    private var mToastMs as Number = 0;
    private var mPanel as Panel?;
    // What still has to happen of what the player set off, first to last.
    private var mSteps as Array<Array> = [] as Array<Array>;
    private var mChoices as Array<Dictionary> = [] as Array<Dictionary>;
    // What is known once any of them is made.
    private var mChoiceGives as Array<String> = [] as Array<String>;
    private var mNear as Number = -1;
    private var mNearLabel as String = "";
    private var mLeaving as Number = 0;
    private var mClock as Number = 0;
    private var mHopped as Number = 0;
    private var mMisses as Number = 0;
    private var mTurn as Number = 0;
    private var mKeptMs as Number = 0;

    // The curtain: how shut the eyes are, and the hour they will open on.
    private var mShut as Float = 1.0;
    private var mClosing as Boolean = false;
    private var mPicking as Number = -1;
    private var mPickMs as Number = 0;
    private var mPainted as Boolean = true;
    private var mHourLabel as Label;

    private var mCount as Count?;
    private var mDawn as Dawn?;
    private var mLamps as Array<Lamp> = [] as Array<Lamp>;

    function initialize(width as Number, height as Number, story as Story, index as Number, life as Dictionary, song as Song, names as Dictionary<String, String>, sound as Sound) {
        mWidth = width;
        mStory = story;
        mIndex = index;
        mLife = life;
        mId = life["id"] as String;
        mSong = song;
        mNames = names;
        mSound = sound;
        mPlaces = life["places"] as Array<Array>;
        world = new World(mId, width, height, story.hour);
        var from = standing();
        world.face(from[0], from[1], from[2]);
        mFx = new Fx(mId, width, world.shop);
        mCast = new Cast(mId, world.shop);
        mGoal = new Rim(width);
        mHourLabel = new Label(width * 4 / 5, Graphics.FONT_SMALL, 0xFFE9A8);
        mToast = new Words(width, (width * 0.66).toNumber(), Graphics.FONT_XTINY);
    }

    // Paints the world a bit at a time. True when it is ready to be walked in.
    function load(ms as Number) as Boolean {
        if (walk != null) { return true; }
        loaded = world.load(ms);
        if (loaded < 1.0) { return false; }
        fill();
        return true;
    }

    // Where the hero is to begin with: east, north and the way they look.
    private function standing() as Array<Float> {
        var place = mStory.place;
        if (place != null && world.ground(place[0], place[1]) < OUTSIDE) { return place; }
        var start = mLife["start"] as Array<Numeric>;
        return [start[0].toFloat(), start[1].toFloat(), Math.toRadians(start[2]).toFloat()] as Array<Float>;
    }

    private function fill() as Void {
        var start = mLife["start"] as Array<Numeric>;
        var from = standing();
        var hero = new Figure(mCast, mLife["hero"] as String, from[0], from[1], 0);
        hero.facing = from[2];
        var actors = world.town.actors;
        actors.add(hero);
        var people = mLife["people"] as Array<Dictionary>;
        for (var i = 0; i < people.size(); i++) {
            var one = people[i];
            var person = new Person(i, new Figure(mCast, one["model"] as String, 0, 0, 0), one["at"] as Array<Array<Numeric>?>, one["name"] as String);
            mPeople.add(person);
            person.figure.breathes = true;
            if ("cat".equals(one["model"] as String)) { mCat = person.figure; }
        }
        if (mCat == null) { mCat = new Figure(mCast, "cat", start[0], start[1], 0); }
        var animals = mLife["animals"] as Array<Array>;
        for (var i = 0; i < animals.size(); i++) {
            var a = animals[i];
            var one = new Figure(mCast, a[0] as String, a[1] as Numeric, a[2] as Numeric, 0);
            one.facing = within((i * 2.4).toFloat());
            one.shadow = 0.36;
            mAnimals.add(one);
        }
        var echoes = mLife["echoes"] as Array<Array>;
        for (var i = 0; i < echoes.size(); i++) {
            var e = echoes[i];
            if (mStory.knows(mId, "echo" + i)) {
                mEchoes.add(null);
                continue;
            }
            var one = new Spinner(mCast, "echo", e[0] as Numeric, e[1] as Numeric, e[2] as Numeric);
            one.glow = 0.9;
            one.glowHigh = 0.25;
            mEchoes.add(one);
        }
        if (mIndex == BETWEEN) {
            for (var i = 0; i < mPeople.size(); i++) {
                var at = mPeople[i].at[0];
                if (at != null && mPeople[i].figure.model.name.equals("teague")) { mLamps = lampsRound(mCast, at[0].toFloat(), at[1].toFloat()); }
            }
        }
        walk = new Walk(world, hero, mFx);
        (mCat as Figure).shadow = 0.2;
        gather();
        if (world.shop.hour == LAST_HOUR && mId.equals("between") == false) { begin(); }
    }

    // Saves all that is needed to go on from here.
    function keep() as Void {
        var w = walk;
        if (w == null) { return; }
        mKeptMs = 0;
        var hour = world.shop.hour;
        if (mIndex == BETWEEN) {
            // The sun comes up again for whoever leaves in the middle of it.
            mStory.hour = mStory.knows(mId, "morning") ? hour : 0;
        } else {
            mStory.hour = hour;
        }
        mStory.place = mIndex != BETWEEN && hour == LAST_HOUR ? null : [w.hero.x, w.hero.y, w.hero.facing] as Array<Float>;
        mStory.save();
    }

    private function keepNow(w as Walk, ms as Number) as Void {
        mKeptMs += ms;
        if (mCount != null || (w.idleMs < REST_MS && mKeptMs < KEEP_MS)) { return; }
        var kept = mStory.place;
        if (kept != null && (kept[0] - w.hero.x).abs() + (kept[1] - w.hero.y).abs() < KEEP_MOVED) { return; }
        keep();
    }

    // Puts everybody where they are at this hour.
    private function gather() as Void {
        var hour = world.shop.hour;
        var actors = [(walk as Walk).hero] as Array<Actor>;
        for (var i = 0; i < mPeople.size(); i++) {
            var person = mPeople[i];
            var at = person.at[mIndex == BETWEEN ? 0 : hour];
            person.here = at != null;
            if (at == null) { continue; }
            var f = person.figure;
            f.x = at[0].toFloat();
            f.y = at[1].toFloat();
            f.z = world.ground(f.x, f.y);
            if (f.z >= OUTSIDE) { f.z = 0.0; }
            f.under = f.z;
            f.facing = Math.toRadians(at[2]).toFloat();
            f.clock = i * 700;
            actors.add(f);
        }
        actors.addAll(mAnimals as Array<Actor>);
        actors.addAll(mLamps as Array<Actor>);
        for (var i = 0; i < mEchoes.size(); i++) {
            var one = mEchoes[i];
            if (one != null) { actors.add(one); }
        }
        if (mIndex != BETWEEN) { actors.add(mCat as Figure); }
        world.town.actors = actors;
        hint();
        var cat = mCat as Figure;
        if (mIndex != BETWEEN) { seat(cat, mCatTo[0], mCatTo[1]); }
    }

    private function seat(cat as Figure, x as Float, y as Float) as Void {
        cat.x = x;
        cat.y = y;
        cat.z = world.ground(x, y);
        if (cat.z >= OUTSIDE) { cat.z = 0.0; }
        cat.under = cat.z;
    }

    // Where a spot is just now, and who or what it is. Null if nobody is there.
    private function spotAt(spot as Number) as Array<Float>? {
        if (spot < mPeople.size()) {
            var person = mPeople[spot];
            return person.here ? [person.figure.x, person.figure.y, TALK_REACH] as Array<Float> : null;
        }
        var place = mPlaces[spot - mPeople.size()];
        return [(place[1] as Numeric).toFloat(), (place[2] as Numeric).toFloat(), (place[3] as Numeric).toFloat()] as Array<Float>;
    }

    private function knowsAll(facts as Array<String>) as Boolean {
        for (var i = 0; i < facts.size(); i++) { if (!mStory.knows(mId, facts[i])) { return false; } }
        return true;
    }

    private function fits(beat as Dictionary) as Boolean {
        var without = beat["without"] as Array<String>;
        for (var i = 0; i < without.size(); i++) { if (mStory.knows(mId, without[i])) { return false; } }
        return knowsAll(beat["needs"] as Array<String>);
    }

    // The first beat of a spot that fits is the one that happens.
    private function happens(spot as Number) as Dictionary? {
        var beats = mLife["beats"] as Array<Dictionary>;
        var hour = 1 << world.shop.hour;
        for (var i = 0; i < beats.size(); i++) {
            var beat = beats[i];
            if (beat["at"] == spot && ((beat["hours"] as Number) & hour) != 0 && fits(beat)) { return beat; }
        }
        return null;
    }

    // Sends the cat to sit by what comes next. If that is at another hour, the cat looks at the sky.
    private function hint() as Void {
        mAim = null;
        var start = mLife["start"] as Array<Numeric>;
        mCatTo = [start[0].toFloat() + 1.4, start[1].toFloat() + 2.6] as Array<Float>;
        mCatPose = CAT_SKY;
        if (mIndex == BETWEEN) {
            mCatTo = [0.0, -2.4] as Array<Float>;
            mCatPose = 0;
        }
        var way = mLife["way"] as Array<Array>;
        for (var i = 0; i < way.size(); i++) {
            var fact = way[i][2] as String;
            if (mStory.knows(mId, fact)) { continue; }
            if (mIndex == BETWEEN) {
                var tucked = i > 0 && i < 4;
                if (!tucked || mMisses < MISSES) { return; }
                var beats = mLife["beats"] as Array<Dictionary>;
                for (var b = 0; b < beats.size(); b++) {
                    if ((beats[b]["gives"] as Array<String>).indexOf(fact) >= 0 && fits(beats[b])) { beside(beats[b]["at"] as Number); }
                }
                return;
            }
            if ((way[i][1] as Number) & 1 << world.shop.hour == 0) { return; }
            beside(way[i][0] as Number);
            return;
        }
    }

    private function beside(spot as Number) as Void {
        var at = spotAt(spot);
        if (at == null) { return; }
        // On the side towards the middle of the world, where one comes from.
        var far = Math.sqrt(at[0] * at[0] + at[1] * at[1]) + 0.01;
        var way = Math.atan2(-at[0], -at[1]) + 0.7;
        var step = far < 2.5 ? 2.6 : CAT_BESIDE;
        mCatTo = [(at[0] + Math.sin(way) * step).toFloat(), (at[1] + Math.cos(way) * step).toFloat()] as Array<Float>;
        mCatPose = 0;
    }

    private function goal() as String {
        var kept = mAim;
        if (kept != null) { return kept; }
        var goals = mLife["goals"] as Array<Dictionary>;
        var out = "";
        for (var i = 0; i < goals.size(); i++) { if (knowsAll(goals[i]["needs"] as Array<String>)) { out = goals[i]["text"] as String; } }
        mAim = out;
        return out;
    }

    function ready() as Boolean {
        var last = mLife["last"] as Dictionary?;
        return last != null && mStory.knows(mId, last["ready"] as String);
    }

    // ---- What the player does

    function key(key as Number) as Void {
        var w = walk;
        if (w == null) { return; }
        if (mPicking >= 0) {
            pickHour(key == WatchUi.KEY_UP ? -1 : key == WatchUi.KEY_DOWN ? 1 : 0);
            return;
        }
        if (mShut > 0) { return; }
        if (mPanel != null) {
            tell(key, 0, 0);
            return;
        }
        if (mDawn != null) {
            (mDawn as Dawn).press();
            return;
        }
        if (key == WatchUi.KEY_ENTER) {
            act();
        } else if (key == WatchUi.KEY_UP) {
            w.pressPush(1);
        } else if (key == WatchUi.KEY_DOWN) {
            w.pressPush(-1);
        }
    }

    function release() as Void {
        var w = walk;
        if (w != null) { w.releasePush(); }
    }

    function panel() as Panel? {
        return mPanel;
    }

    function dawning() as Boolean {
        return mDawn != null;
    }

    // Whether taps go to something over the picture instead of to the walk.
    function covered() as Boolean {
        return mPanel != null || mPicking >= 0 || mShut > 0 || mDawn != null;
    }

    function tap(x as Number, y as Number) as Void {
        if (mPicking >= 0) {
            pickHour(1);
        } else if (mPanel != null) {
            tell(-1, x, y);
        } else if (mDawn != null) {
            (mDawn as Dawn).press();
        }
    }

    // One press of whatever is over the picture.
    private function tell(key as Number, x as Number, y as Number) as Void {
        var panel = mPanel as Panel;
        if (panel.clock < PRESS_LEAST_MS) { return; }
        if (panel.press(key, x, y)) { close(panel); }
    }

    private function close(panel as Panel) as Void {
        mPanel = null;
        if (panel instanceof Choose) { chosen(mChoices[panel.picked]); }
        next();
    }

    function act() as Void {
        var w = walk as Walk;
        if (w.held) { return; }
        look(w);
        if (!inReach(w)) {
            w.leap();
            return;
        }
        if (mCount != null) {
            hide(mNear);
            return;
        }
        meet(mNear);
    }

    // In the air START flaps, except by a hiding place that is up there too.
    private function inReach(w as Walk) as Boolean {
        if (mNear < 0) { return false; }
        return !w.up || (mCount != null && (((mLife["last"] as Dictionary)["hides"] as Array<Array>)[mNear][4] as Numeric) > HIDE_HIGH);
    }

    // The sky was tapped: the eyes close, and open at another hour.
    function sky() as Void {
        var w = walk;
        if (w == null || mShut > 0 || mCount != null || mIndex == BETWEEN || mPanel != null) { return; }
        w.stop();
        mClosing = true;
        mShut = 0.01;
        mPicking = after(world.shop.hour, 1);
        mPickMs = 0;
        mSound.play(SOUND_HOUR);
    }

    private function after(hour as Number, way as Number) as Number {
        var many = ready() ? HOURS : HOURS - 1;
        return (hour + way + many) % many;
    }

    private function pickHour(way as Number) as Void {
        if (mClosing) { return; }
        if (way == 0) {
            mPickMs = PICK_MS;
            return;
        }
        mPicking = after(mPicking, way);
        mPickMs = 0;
        mSound.play(SOUND_TICK);
    }

    // True for a second press soon after the first.
    function askToLeave() as Boolean {
        var w = walk;
        if (mLeaving > 0 || w == null) { return true; }
        w.stop();
        keep();
        mLeaving = LEAVE_MS;
        return false;
    }

    // ---- What happens then

    private function meet(spot as Number) as Void {
        var w = walk as Walk;
        if (spot == mPeople.size() + mPlaces.size()) {
            askCat();
            return;
        }
        var beat = happens(spot);
        if (beat == null) { return; }
        if (spot < mPeople.size()) {
            var figure = mPeople[spot].figure;
            figure.lookAt(w.hero.x, w.hero.y);
            w.aside = ASIDE;
        } else {
            w.aside = ASIDE_THING;
        }
        var to = spotAt(spot) as Array<Float>;
        w.hero.lookAt(to[0], to[1]);
        if (mIndex == BETWEEN && spot >= mPeople.size() && mStory.knows(mId, "asked") && (beat["gives"] as Array).size() == 0) {
            mMisses++;
            if (mMisses == MISSES) { hint(); }
        }
        mSteps = [[:say, beat["say"]]] as Array<Array>;
        var act = beat["act"] as String?;
        if (act != null) {
            mSteps.add([act.equals("learn") ? :learn : act.equals("song") ? :song : :countUp]);
            mSteps.add([:say, beat["then"]]);
        }
        var choose = beat["choose"];
        // Leaving in the middle of a choice must not count as having made it.
        mSteps.add(choose == null ? [:give, beat["gives"]] : [:choose, choose, beat["gives"]]);
        start();
    }

    private function askCat() as Void {
        mSound.play(SOUND_CAT);
        var cat = mCat as Figure;
        var w = walk as Walk;
        w.hero.lookAt(cat.x, cat.y);
        mSteps = [[:say, [["cat", "Mrow."], ["", mCatPose == CAT_SKY ? "The cat is looking at the sky, as if it's the wrong time." : "The cat has sat down here on purpose, and looks at you until you notice."]]]] as Array<Array>;
        start();
    }

    private function start() as Void {
        var w = walk as Walk;
        w.stop();
        w.held = true;
        next();
    }

    private function chosen(choice as Dictionary) as Void {
        var steps = [] as Array<Array>;
        if (choice["tune"] as Boolean) { steps.add([:recall]); }
        steps.add([:say, choice["say"]]);
        steps.add([:give, ([] as Array<String>).addAll(mChoiceGives).addAll(choice["gives"] as Array<String>)]);
        var ends = choice["ends"] as String;
        if (ends.length() > 0) { steps.add([:end, ends.equals("keep") ? STAGE_KEEP : STAGE_GIVE]); }
        mSteps = steps.addAll(mSteps);
    }

    private function next() as Void {
        while (mSteps.size() > 0) {
            var step = mSteps[0];
            mSteps = mSteps.slice(1, null);
            var what = step[0];
            if (what == :say) {
                if ((step[1] as Lines).size() == 0) { continue; }
                mPanel = new Talk(mWidth, step[1] as Lines, mNames);
                return;
            } else if (what == :learn) {
                mPanel = new Tune(mWidth, mSong, [mIndex] as Array<Number>, false, mSound);
                return;
            } else if (what == :recall) {
                mPanel = new Tune(mWidth, mSong, [mIndex] as Array<Number>, true, mSound);
                return;
            } else if (what == :song) {
                mPanel = new Tune(mWidth, mSong, [0, 1, 2] as Array<Number>, true, mSound);
                return;
            } else if (what == :countUp) {
                mDawn = new Dawn(mWidth, world, mLamps, mSound);
                return;
            } else if (what == :choose) {
                mChoices = step[1] as Array<Dictionary>;
                mChoiceGives = step[2] as Array<String>;
                var texts = [] as Array<String>;
                for (var i = 0; i < mChoices.size(); i++) { texts.add(mChoices[i]["text"] as String); }
                mPanel = new Choose(mWidth, texts);
                return;
            } else if (what == :give) {
                give(step[1] as Array<String>);
            } else if (what == :count) {
                begin();
            } else if (what == :end) {
                ending = step[1] as Number;
            }
        }
        var w = walk as Walk;
        w.held = false;
        w.aside = 0.0;
    }

    private function give(facts as Array<String>) as Void {
        var fresh = false;
        for (var i = 0; i < facts.size(); i++) { if (!mStory.knows(mId, facts[i])) { fresh = true; } }
        if (!fresh) { return; }
        mStory.learn(mId, facts);
        keep();
        mSound.play(SOUND_LEARN);
        buzz(40, 60);
        mFx.celebrate();
        mMisses = 0;
        hint();
    }

    function toast(text as String, colour as Number) as Void {
        mToast.write(text, colour);
        mToastMs = TOAST_MS;
    }

    // ---- The last hour

    private function begin() as Void {
        var count = new Count(mLife["last"] as Dictionary, mCast, world, mFx, mSound, mStory.knows(mId, "cure"));
        mCount = count;
        mCall = "HIDE IT";
        world.town.actors.addAll(count.actors());
        toast("Hide " + ((mLife["last"] as Dictionary)["thing"] as String) + ". Anywhere you like. Remember where.", NARRATOR);
    }

    private function hide(which as Number) as Void {
        var count = mCount as Count;
        var last = mLife["last"] as Dictionary;
        var spot = (last["hides"] as Array<Array>)[which];
        var w = walk as Walk;
        w.stop();
        if (w.up) { w.perch((spot[2] as Numeric).toFloat(), (spot[3] as Numeric).toFloat()); }
        w.hero.pose = POSE_KNEEL;
        for (var i = 0; i < 3; i++) { mStory.forget(mId, "hid:" + ((last["hides"] as Array<Array>)[i][0] as String)); }
        count.stop();
        mSteps = [[:say, [[mLife["hero"], spot[5]]]], [:give, ["hid:" + spot[0]]], [:end, -1]] as Array<Array>;
        start();
    }

    // ---- Every frame

    function advance(ms as Number) as Void {
        var w = walk as Walk;
        mClock += ms;
        mLeaving -= mLeaving > ms ? ms : mLeaving;
        mToastMs -= mToastMs > ms ? ms : mToastMs;
        mFx.advance(ms);
        world.floor.advance(ms);
        w.advance(ms);
        people(ms, w.hero);
        cat(ms);
        for (var i = 0; i < mEchoes.size(); i++) {
            var one = mEchoes[i];
            if (one == null) { continue; }
            one.advance(ms);
            if (one.near(w.hero.x, w.hero.y) < ECHO_REACH && (one.z - w.hero.z - 0.4).abs() < 1.1) { remember(i, one); }
        }
        if (w.landed > 1) { land(w); }
        var count = mCount;
        if (count != null) {
            count.advance(ms, w);
            world.floor.flood = mId.equals("school") ? count.gone() : 0.0;
            var said = count.said();
            if (said != null) { mCall = said; }
            if (count.failed() && !w.held) {
                mCount = null;
                again();
            }
        }
        mTurn = (mTurn + 1) % LOOK_EVERY;
        if (mTurn == 0) { look(w); }
        keepNow(w, ms);
        var panel = mPanel;
        if (panel != null && panel.over()) { close(panel); }
        var dawn = mDawn;
        if (dawn != null) {
            dawn.advance(ms);
            if (dawn.over()) {
                mDawn = null;
                next();
            }
        }
    }

    private function people(ms as Number, hero as Figure) as Void {
        var talking = mPanel instanceof Talk ? (mPanel as Talk).speaker() : "";
        for (var i = 0; i < mPeople.size(); i++) {
            var person = mPeople[i];
            if (!person.here || person.figure == mCat) { continue; }
            var f = person.figure;
            f.advance(ms);
            f.pose = f.model.name.equals(talking) ? (f.clock / 450 % 3 == 0 ? 1 : 2) : f.clock / 1300 % 4 == 0 ? 1 : 0;
        }
        for (var i = 0; i < mAnimals.size(); i++) {
            var a = mAnimals[i];
            a.advance(ms);
            a.pose = (a.clock / 1400 + i) % 4 == 0 ? 1 : 0;
            if (a.squash > 0) {
                a.squash = a.squash > ms / 600.0 ? (a.squash - ms / 600.0).toFloat() : 0.0;
                a.pose = 2;
            }
        }
    }

    // The cat trots to where it is going, over whatever is in the way.
    private function cat(ms as Number) as Void {
        var cat = mCat as Figure;
        var hero = (walk as Walk).hero;
        cat.advance(ms);
        var dx = mCatTo[0] - cat.x;
        var dy = mCatTo[1] - cat.y;
        var far = Math.sqrt(dx * dx + dy * dy);
        if (far < 0.12) {
            cat.pose = mCatPose == CAT_SKY && cat.clock / 2600 % 3 != 0 ? CAT_SKY : cat.clock / 700 % 5 == 0 ? 1 : 0;
            if (cat.near(hero.x, hero.y) < 4) { cat.lookAt(hero.x, hero.y); }
            return;
        }
        var step = CAT_SPEED * ms / 1000;
        if (step > far) { step = far; }
        cat.facing = Math.atan2(dx, dy).toFloat();
        cat.pose = CAT_TROT + cat.clock / 130 % 2;
        cat.x = (cat.x + dx / far * step).toFloat();
        cat.y = (cat.y + dy / far * step).toFloat();
        var floor = world.ground(cat.x, cat.y);
        if (floor >= OUTSIDE) { floor = 0.0; }
        cat.z += ((floor - cat.z) * (ms < 90 ? ms / 90.0 : 1.0)).toFloat();
        cat.under = floor;
    }

    private function remember(which as Number, one as Spinner) as Void {
        mEchoes[which] = null;
        world.town.actors.remove(one);
        mStory.learn(mId, ["echo" + which] as Array<String>);
        keep();
        mSound.play(SOUND_ECHO);
        buzz(30, 60);
        toast((mLife["echoes"] as Array<Array>)[which][3] as String, 0xBFEFFF);
    }

    // Down on somebody woolly?
    private function land(w as Walk) as Void {
        for (var i = 0; i < mAnimals.size(); i++) {
            var a = mAnimals[i];
            if (a.near(w.hero.x, w.hero.y) > 0.8) { continue; }
            a.squash = 0.45;
            w.bounce(BOUNCE, BOUNCE_MS);
            buzz(70, 60);
            var sheep = a.model.name.equals("sheep");
            mSound.play(sheep ? SOUND_SHEEP : SOUND_GOOSE);
            if (sheep) {
                toast(SHEEP_WORDS[mHopped % SHEEP_WORDS.size()], 0xFFE9A8);
                mHopped++;
            }
            return;
        }
        if (w.landed > 7) { mFx.shake = 5.0; }
    }

    // Finds what is in reach.
    private function look(w as Walk) as Void {
        mNear = -1;
        var x = w.hero.x;
        var y = w.hero.y;
        var best = 99.0;
        if (mCount != null) {
            var hides = (mLife["last"] as Dictionary)["hides"] as Array<Array>;
            for (var i = 0; i < hides.size(); i++) {
                var dx = (hides[i][2] as Numeric) - x;
                var dy = (hides[i][3] as Numeric) - y;
                var far = Math.sqrt(dx * dx + dy * dy);
                if (far < best && far < reachOf(hides[i]) && ((hides[i][4] as Numeric) - w.hero.z).abs() < HIDE_HIGH) {
                    best = far;
                    mNear = i;
                    mNearLabel = hides[i][1] as String;
                }
            }
            return;
        }
        if (w.hero.z > 1.6) { return; }
        var spots = mPeople.size() + mPlaces.size();
        for (var i = 0; i < spots; i++) {
            var at = spotAt(i);
            if (at == null) { continue; }
            var far = Math.sqrt((at[0] - x) * (at[0] - x) + (at[1] - y) * (at[1] - y));
            if (far < best && far < at[2]) {
                best = far;
                mNear = i;
                mNearLabel = i < mPeople.size() ? mPeople[i].name : mPlaces[i - mPeople.size()][0] as String;
            }
        }
        var cat = mCat as Figure;
        if (mNear < 0 && mIndex != BETWEEN && cat.near(x, y) < 1.2) {
            mNear = spots;
            mNearLabel = "The cat";
        }
    }

    // A thing in the middle of something solid can only be reached from farther off.
    private function reachOf(hide as Array) as Float {
        var x = (hide[2] as Numeric).toFloat();
        var y = (hide[3] as Numeric).toFloat();
        return (hide[4] as Numeric) == 0 && world.ground(x, y) > STEP_UP ? HIDE_REACH + 1.0 : HIDE_REACH;
    }

    // He got to one, and nothing was hidden.
    private function again() as Void {
        mToastMs = 0;
        mShut = 0.01;
        mClosing = true;
        mPicking = LAST_HOUR;
        mPickMs = PICK_MS;
        mAgain = true;
    }

    private var mAgain as Boolean = false;
    private var mCall as String = "";

    // ---- Drawing

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        var w = walk as Walk;
        var opening = mShut > 0 && !mClosing && mPicking < 0 && mPainted;
        // A long frame before the eyes open would skip the opening.
        if (opening) { mShut -= (ms > 60 ? 60 : ms).toFloat() / SHUT_MS; }
        if (mShut < 0) { mShut = 0.0; }
        if (mShut < 1) { w.draw(dc); }
        if (mShut > 0) {
            if (opening) {
                drawLids(dc, 1 - mShut);
            } else {
                lids(dc, ms);
            }
            if (mShut >= 1) { return; }
        }
        var count = mCount;
        var dawn = mDawn;
        if (dawn != null) { dawn.draw(dc); }
        var panel = mPanel;
        if (panel != null) {
            panel.draw(dc, ms);
        } else if (mToastMs > 0) {
            mToast.draw(dc, ms);
        } else if (dawn == null && mShut == 0) {
            if (inReach(w) && mLeaving == 0) { button(dc, mWidth - 66); }
            if (mLeaving == 0) { mGoal.draw(dc, inReach(w) ? mNearLabel : count == null ? goal() : mCall); }
        }
        if (count != null && panel == null) { count.draw(dc, w.eye, mWidth); }
        if (mLeaving > 0 && mShut == 0) { mGoal.draw(dc, "SAVED. AGAIN TO LEAVE"); }
    }

    private function button(dc as Graphics.Dc, y as Number) as Void {
        dc.setAntiAlias(true);
        dc.setFill(0xFFFFC94A);
        dc.fillCircle(mWidth / 2, y, 9 + mClock / 400 % 2);
        dc.setFill(0xFF241830);
        dc.fillCircle(mWidth / 2, y, 4);
        dc.setAntiAlias(false);
    }

    private function lids(dc as Graphics.Dc, ms as Number) as Void {
        if (mClosing) {
            mShut += ms.toFloat() / SHUT_MS;
            if (mShut >= 1) {
                mShut = 1.0;
                mClosing = false;
            }
            drawLids(dc, 1 - mShut);
            return;
        }
        drawLids(dc, 0);
        if (mAgain) {
            mHourLabel.draw(dc, mWidth / 2, mWidth / 2, "THAT ISN'T HOW IT HAPPENED");
        } else {
            mHourLabel.draw(dc, mWidth / 2, mWidth / 2, (mLife["hours"] as Array<String>)[mPicking >= 0 ? mPicking : world.shop.hour]);
            sundial(dc);
        }
        if (mPicking >= 0) {
            mPickMs += ms;
            if (mPickMs < PICK_MS) { return; }
            var hour = mPicking;
            mPicking = -1;
            if (hour != world.shop.hour) {
                world.shop.turnTo(hour);
                mPainted = false;
            }
            mStory.hour = hour;
            mCount = null;
            world.floor.flood = 0.0;
            mFx.shake = 0.0;
            if (hour == LAST_HOUR) {
                var start = mLife["start"] as Array<Numeric>;
                var hero = (walk as Walk).hero;
                hero.x = start[0].toFloat();
                hero.y = start[1].toFloat();
                hero.facing = Math.toRadians(start[2]).toFloat();
                (walk as Walk).settle();
                gather();
                begin();
            } else {
                gather();
                keep();
            }
            return;
        }
        mPainted = !(walk as Walk).repaint(REPAINT_MS);
        if (mPainted) { mAgain = false; }
    }

    // The hours as lamps on an arc, with the one that is chosen lit.
    private function sundial(dc as Graphics.Dc) as Void {
        var hour = mPicking >= 0 ? mPicking : world.shop.hour;
        var many = ready() ? HOURS : HOURS - 1;
        dc.setAntiAlias(true);
        for (var i = 0; i < many; i++) {
            var a = -0.9 + 1.8 * i / (many - 1);
            var x = mWidth / 2 + Math.sin(a) * mWidth * 0.34;
            var y = mWidth * 0.62 - Math.cos(a) * mWidth * 0.34;
            dc.setFill(i == hour ? (i == LAST_HOUR ? 0xFFFF7A3C : 0xFFFFE9A8) : 0xFF39446E);
            dc.fillCircle(x, y, i == hour ? 11 : 6);
        }
        dc.setAntiAlias(false);
    }
}
