import Toybox.Attention;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;

const RUN_SPEED = 2.9;
// Who runs straight on for a while gets into a stride.
const STRIDE_SPEED = 4.8;
const STRIDE_MS = 2200;
const FLY_SPEED = 4.6;
const BACK_SPEED = 1.6;
// Radians a second, and how long a turn takes to get to that.
const STEER_RATE = 1.7;
const STEER_MS = 110.0;
// Pixels from the stick's middle that do nothing, and that do the most.
const STICK_LEAST = 20.0;
const STICK_FULL = 130.0;
const STICK_FORWARD = 60.0;
// A press shorter than this keeps the hero walking.
const TAP_MS = 300;
const STEPS_BACK_MS = 700;
const HELD_BACK_MS = 900;
const EASE_MS = 120.0;
const STEP_UP = 0.5;
// Where the hero can't go straight on, the way slips along what is there, at these angles, and the hero turns along it.
const SLIPS = [0.0, 0.6, 1.2, 1.6];
const SLIP_TURN = 1.3;
// How long the way round something stays the same way round.
const SLIP_MS = 600;
// No step is longer than this many metres, or it could go through a wall.
const LONGEST_STEP = 0.3;
const PERSON_WIDE = 0.55;
const PERSON_HIGH = 1.3;
const SLIP_LEAST = 0.35;

const LEAP = 6.2;
const FLAP = 4.4;
const GRAVITY = -15.0;
const GLIDE_GRAVITY = -5.0;
const GLIDE_FALL = -1.5;
const CEILING = 9.8;
const FALL_STEP = 0.03;

const HERO_AWAY = 3.7;
const EYE_CLOSEST = 1.35;
// Metres the camera sinks for each it comes nearer, so that the hero stays in the picture.
const EYE_SINK = 0.45;
const EYE_CLEAR = 0.5;
// Metres between the steps that are looked at behind the hero, how much each is higher than the last, how far over the
// steps the camera stays, and the most that it rises for them.
const STAIR_LOOK = 0.5;
const STAIR_LEAST = 0.12;
const STAIR_CLEAR = 0.1;
const STAIR_LIFT = 1.7;
const EYE_STEPS = [0.45, 0.65, 0.8, 1.0];
// At each of those, what is higher than this above the hero's feet hides them.
const EYE_LOW = [1.2, 1.45, 9.0, 9.0];
// How hard the camera swings round behind the hero.
const FOLLOW_RATE = 6.0;
const ASIDE_RATE = 2.2;
const TALK_DIP = 80;
const HORIZON_HIGH = 110.0;
const BOUNCE_VIEW = 0.25;
const WORK_MS = 5;
const HURRY_MS = 40;
// What is seen is listed again after this long if the camera has turned by so much, or a while later if it has moved or
// something was painted.
const LIST_TURNED_MS = 350;
const LIST_TURN = 0.15;
const LIST_MS = 650;
const LIST_METRES = 0.8;
const LIST_LAST_MS = 900;
// Where what is seen is baked it is listed again as soon as it changes, or this long after something was painted.
const LIST_FRESH_MS = 600;
const SIGHTS_EVERY = 5;
// Seconds ahead that the list of what is seen has to last.
const LIST_LEAD = 0.17;
// A group takes this many lists to change from its picture to itself.
const LISTS = 3;

const HERO_STEPS = 6;
const POSE_IDLE = 6;
const POSE_LEAP = 7;
const POSE_FLY = 8;
const POSE_KNEEL = 10;
const STEP_METRES = 0.36;
const KNOCK_SPEED = 5.0;

function buzz(strength as Number, ms as Number) as Void {
    if (Attention has :vibrate) { Attention.vibrate([new Attention.VibeProfile(strength, ms)] as Array<Attention.VibeProfile>); }
}

// The hero and the camera behind them.
class Walk {
    var world as World;
    var eye as Eye = new Eye();
    var hero as Figure;
    var up as Boolean = false;
    var flying as Boolean = false;
    // The hero stands still, whatever the keys and fingers do.
    var held as Boolean = false;
    var idleMs as Number = 0;
    // How long the hero has been trying to leave the world.
    var edgeMs as Number = 0;
    // The nearest person, who is walked round.
    var person as Figure?;
    private var mSlipSide as Number = 1;
    private var mSlipMs as Number = 0;
    private var mSlip as Float = 0.0;
    // On the way to somewhere else: not there until it is loaded.
    var carried as Boolean = false;
    private var mCarry as Number = 0;
    // How high the hero can fly.
    var ceiling as Float = CEILING;
    // Set for a moment by a landing: how fast it came down.
    var landed as Float = 0.0;
    // How far round the camera goes from behind the hero, to see a face.
    var aside as Float = 0.0;
    // How many pixels the camera looks lower, to lift the picture above a panel.
    private var mDip as Float = 0.0;
    private var mFx as Fx;
    // From -1 to 1: how far the finger is to the right, and forward.
    private var mStickTurn as Float = 0.0;
    private var mStickPush as Float = 0.0;
    // Forward or back while a key is down, and for how long it has been.
    private var mKeyPush as Number = 0;
    private var mKeyMs as Number = 0;
    private var mStepsBack as Number = 0;
    private var mGoing as Boolean = false;
    private var mSteer as Float = 0.0;
    private var mSpeed as Float = 0.0;
    private var mRunMs as Number = 0;
    private var mRise as Float = 0.0;
    private var mBack as Float = HERO_AWAY;
    private var mRoom as Float = HERO_AWAY;
    private var mHigh as Float = 0.0;
    // How much higher the camera is on the way down stairs, whose steps rise behind the hero.
    private var mLift as Float = 0.0;
    private var mLifts as Float = 0.0;
    private var mSpin as Float = 0.0;
    private var mTurn as Number = 0;
    // When and from where what is seen was listed last, and whether only the first half of that is done.
    private var mListMs as Number = 0;
    private var mListX as Float = 0.0;
    private var mListY as Float = 0.0;
    private var mListWay as Float = 0.0;
    private var mSorted as Boolean = false;
    private var mPiece as Number = 0;
    private var mBounce as Number = 0;
    private var mStride as Float = 0.0;
    private var mFoot as Number = 0;
    private var mKnockX as Float = 0.0;
    private var mKnockY as Float = 0.0;

    function initialize(place as World, figure as Figure, fx as Fx) {
        world = place;
        hero = figure;
        mFx = fx;
        hero.pose = POSE_IDLE;
        settle();
    }

    // Puts the hero somewhere else while nobody can see. It all happens in repaint, a bit at a time: to load what is
    // there at once is more code than the watch allows for one frame.
    function carry(x as Float, y as Float, way as Float) as Void {
        hero.x = x;
        hero.y = y;
        hero.facing = way;
        carried = true;
        mCarry = 0;
        mPiece = 0;
    }

    // The next bit of getting there.
    private function land(ms as Number) as Void {
        if (mCarry == 0 && world.gather(hero.x, hero.y, ms)) { return; }
        if (mCarry == 1) { stand(); }
        if (mCarry > 1 && mCarry <= 1 + LISTS) { world.town.list(eye, 0.0); }
        if (mCarry > 1 + LISTS) {
            see();
            carried = false;
        }
        mCarry++;
    }

    // Puts the camera behind the hero at once, after the hero was put somewhere.
    function settle() as Void {
        stand();
        for (var i = 0; i < LISTS; i++) { world.town.list(eye, 0.0); }
        see();
    }

    private function stand() as Void {
        world.arrive(hero.x, hero.y);
        hero.z = world.ground(hero.x, hero.y);
        if (hero.z >= OUTSIDE) { hero.z = 0.0; }
        mHigh = hero.z;
        up = false;
        flying = false;
        mRise = 0.0;
        stop();
        eye.turn(hero.facing);
        look(1000);
    }

    private function see() as Void {
        world.floor.look(eye);
        world.floor.follow(eye);
        world.floor.plan(eye);
    }

    function pressPush(way as Number) as Void {
        mKeyPush = way;
        mKeyMs = 0;
    }

    function releasePush() as Void {
        if (mKeyPush == 0) { return; }
        var tap = mKeyMs < TAP_MS;
        mStepsBack = tap && mKeyPush < 0 ? STEPS_BACK_MS : 0;
        mGoing = tap && mKeyPush > 0 && !mGoing;
        mKeyPush = 0;
    }

    // A finger this far to the right of and above the stick's middle. To the side it turns, above it walks, and between
    // them it does both.
    function hold(x as Numeric, y as Numeric) as Void {
        var aside = x.abs().toFloat();
        var turn = part((aside - STICK_LEAST) / (STICK_FULL - STICK_LEAST));
        mStickTurn = x < 0 ? -turn : turn;
        mStickPush = y > 0 ? part((y - aside / 2) / STICK_FORWARD) : -part((-y - aside / 2 - STICK_LEAST) / STICK_FORWARD);
    }

    private function part(of as Numeric) as Float {
        return of < 0 ? 0.0 : of > 1 ? 1.0 : of.toFloat();
    }

    function letGo() as Void {
        mStickTurn = 0.0;
        mStickPush = 0.0;
    }

    // Nothing says so when a key comes up while another app has the screen.
    function stop() as Void {
        letGo();
        mKeyPush = 0;
        mGoing = false;
        mStepsBack = 0;
        mSpeed = 0.0;
    }

    function leap() as Void {
        if (held) { return; }
        idleMs = 0;
        if (up) {
            flying = true;
            mRise = FLAP;
        } else {
            up = true;
            mRise = LEAP;
        }
    }

    // On top of something thin.
    function perch(x as Float, y as Float) as Void {
        hero.x = x;
        hero.y = y;
        hero.z = world.ground(x, y);
        up = false;
        flying = false;
        mRise = 0.0;
    }

    function moves() as Boolean {
        return mSpeed.abs() > 0.3;
    }

    // Off something springy.
    function bounce(speed as Float, ms as Number) as Void {
        up = true;
        flying = false;
        mRise = speed;
        mBounce = ms;
    }

    // Thrown away from a place, by a fire.
    function knock(fromX as Float, fromY as Float) as Void {
        var dx = hero.x - fromX;
        var dy = hero.y - fromY;
        var far = Math.sqrt(dx * dx + dy * dy) + 0.01;
        mKnockX = (dx / far * KNOCK_SPEED).toFloat();
        mKnockY = (dy / far * KNOCK_SPEED).toFloat();
        mGoing = false;
    }

    function advance(ms as Number) as Void {
        var t = ms / 1000.0;
        var push = 0.0;
        landed = 0.0;
        mKeyMs += ms;
        mStepsBack -= mStepsBack > ms ? ms : mStepsBack;
        // The watch doesn't say when a key comes up that opened a shortcut of its own.
        if (mKeyPush < 0 && mKeyMs > HELD_BACK_MS) { mKeyPush = 0; }
        if (!held) { push = mStickPush != 0 ? mStickPush : mKeyPush != 0 ? mKeyPush.toFloat() : mStepsBack > 0 ? -1.0 : mGoing ? 1.0 : 0.0; }
        mSteer = (mSteer + ((held ? 0.0 : mStickTurn) - mSteer) * (ms < STEER_MS ? ms / STEER_MS : 1.0)).toFloat();
        hero.facing = within(hero.facing + mSteer * STEER_RATE * t);
        idleMs = push != 0 || mStickTurn != 0 || up ? 0 : idleMs + ms;
        mRunMs = push > 0.9 && mSteer.abs() < 0.5 ? mRunMs + ms : 0;
        mSpeed += (push * (push < 0 ? BACK_SPEED : mRunMs > STRIDE_MS ? STRIDE_SPEED : up ? FLY_SPEED : RUN_SPEED) - mSpeed) * (ms < EASE_MS ? ms / EASE_MS : 1.0);
        mSpeed = mSpeed.toFloat();
        mBounce -= mBounce > ms ? ms : mBounce;
        mSlipMs -= mSlipMs > ms ? ms : mSlipMs;
        mSlip = 0.0;
        var far = mSpeed * t;
        var steps = (far.abs() / LONGEST_STEP).toNumber() + 1;
        var edge = false;
        for (var i = 0; i < steps; i++) { edge = go(hero.facing, (far / steps).toFloat()); }
        if (edge) {
            edgeMs += ms;
        } else if (push != 0) {
            edgeMs = 0;
        }
        if (push > 0 && mSteer.abs() < 0.2) { hero.facing = within(hero.facing + mSlip * SLIP_TURN * t); }
        if (mKnockX != 0 || mKnockY != 0) {
            go(Math.atan2(mKnockX, mKnockY).toFloat(), (Math.sqrt(mKnockX * mKnockX + mKnockY * mKnockY) * t).toFloat());
            var left = 1 - t * 5;
            mKnockX = (mKnockX * left).toFloat();
            mKnockY = (mKnockY * left).toFloat();
            if (mKnockX.abs() + mKnockY.abs() < 0.4) {
                mKnockX = 0.0;
                mKnockY = 0.0;
            }
        }
        fall(t);
        animate(ms);
        look(ms);
        world.stream(hero.x, hero.y);
        world.lights.lampX = hero.x;
        world.lights.lampY = hero.y;
        world.floor.look(eye);
        world.floor.follow(eye);
        mTurn++;
        mListMs += ms;
        var town = world.town;
        if (mTurn % SIGHTS_EVERY == 0) { town.prepare(eye); }
        if (town.knows(eye)) {
            if ((town.moved(eye) || town.torn || (town.fresh && mListMs > LIST_FRESH_MS)) && town.recall(eye)) {
                mListMs = 0;
                mSorted = false;
            } else if (mTurn % 2 == 0 || world.floor.behind()) {
                world.shop.work(WORK_MS);
            } else {
                // Who runs is on the next tile in half a second.
                world.floor.sharpen();
            }
        // What is seen is listed in two frames, and in others things are painted.
        } else if (mSorted && !town.torn) {
            mSorted = false;
            town.pick(eye);
        } else if (mSorted || (mListMs >= LIST_TURNED_MS && listsAgain())) {
            mListMs = 0;
            mListX = eye.x;
            mListY = eye.y;
            mListWay = eye.heading;
            mSorted = true;
            town.sort(eye, mSpin * LIST_LEAD);
        } else if (mTurn % 2 == 0 || world.floor.behind()) {
            world.shop.work(WORK_MS);
        }
        if (world.shop.hurried()) { world.shop.work(HURRY_MS); }
        world.floor.plan(eye);
    }

    // Whether enough has changed since what is seen was listed.
    private function listsAgain() as Boolean {
        if (mListMs < LIST_MS) { return within(eye.heading - mListWay).abs() > LIST_TURN; }
        return mListMs >= LIST_LAST_MS || world.town.fresh
            || (eye.x - mListX).abs() + (eye.y - mListY).abs() > LIST_METRES;
    }

    private function animate(ms as Number) as Void {
        hero.clock += ms;
        if (flying) {
            hero.pose = POSE_FLY + hero.clock / 170 % 2;
        } else if (up) {
            hero.pose = POSE_LEAP;
        } else if (mSpeed.abs() > 0.3) {
            mStride += mSpeed.abs() * ms / 1000 / STEP_METRES;
            if (mStride >= HERO_STEPS) { mStride -= HERO_STEPS; }
            hero.pose = mStride.toNumber() % HERO_STEPS;
            var foot = mStride.toNumber() / (HERO_STEPS / 2);
            if (foot != mFoot) {
                mFoot = foot;
                world.floor.tread(hero.x, hero.y, hero.facing, foot == 0 ? 0.1 : -0.1);
            }
        } else if (hero.pose != POSE_KNEEL) {
            hero.pose = POSE_IDLE;
        }
    }

    // True where the world ends in that direction.
    private function go(way as Float, far as Float) as Boolean {
        if (far.abs() < 0.002) { return false; }
        var edge = false;
        for (var i = 0; i < 2 * SLIPS.size() - 1; i++) {
            var side = i % 2 == 1 ? mSlipSide : -mSlipSide;
            var slip = SLIPS[(i + 1) / 2] * side;
            var to = way + slip;
            var part = Math.cos(slip);
            part = far * (part < SLIP_LEAST ? SLIP_LEAST : part);
            var x = (hero.x + Math.sin(to) * part).toFloat();
            var y = (hero.y + Math.cos(to) * part).toFloat();
            var ground = world.ground(x, y);
            if (i == 0) { edge = ground >= OUTSIDE; }
            if (ground <= hero.z + STEP_UP && !bumps(x, y)) {
                hero.x = x;
                hero.y = y;
                if (i > 0) {
                    mSlip = slip.toFloat();
                    mSlipSide = side;
                    mSlipMs = SLIP_MS;
                } else if (mSlipMs == 0) {
                    mSlipSide = 1;
                }
                return edge;
            }
        }
        mSpeed = 0.0;
        // Nowhere to go from here, so whoever pushes on turns until there is.
        mSlip = 1.6 * mSlipSide;
        mSlipMs = SLIP_MS;
        return edge;
    }

    // Whether this is a step nearer to somebody who is in the way.
    private function bumps(x as Float, y as Float) as Boolean {
        var by = person;
        if (by == null || hero.z - by.z > PERSON_HIGH) { return false; }
        var far = by.near(x, y);
        return far < PERSON_WIDE && far < by.near(hero.x, hero.y);
    }

    private function fall(t as Float) as Void {
        var floor = world.ground(hero.x, hero.y);
        hero.under = floor;
        if (!up && hero.z > floor + STEP_UP) { up = true; }
        if (!up) {
            hero.z += (floor - hero.z) * (t < 0.08 ? t / 0.08 : 1.0);
            return;
        }
        // In short steps, or a long frame would take back all that a flap gives.
        var steps = (t / FALL_STEP).toNumber() + 1;
        var part = t / steps;
        for (var i = 0; i < steps; i++) {
            mRise += (flying && mRise < 1 ? GLIDE_GRAVITY : GRAVITY) * part;
            if (flying && mRise < GLIDE_FALL) { mRise = GLIDE_FALL; }
            hero.z += mRise * part;
        }
        if (hero.z > ceiling) {
            hero.z = ceiling;
            if (mRise > 0) { mRise = 0.0; }
        }
        if (hero.z <= floor) {
            hero.z = floor;
            landed = mRise.abs();
            flying = false;
            up = false;
            mRise = 0.0;
        }
    }

    // The camera swings round behind the hero, and comes nearer where a wall is in its way.
    private function look(ms as Number) as Void {
        var off = within(hero.facing + aside - eye.heading);
        var pull = Math.sin(off) * (off.abs() > 2.6 ? 0.4 : 1.0);
        mSpin = (pull * (aside == 0 ? FOLLOW_RATE : ASIDE_RATE)).toFloat();
        eye.turn(within(eye.heading + mSpin * ms / 1000));
        var high = mBounce > 0 ? hero.z * BOUNCE_VIEW : hero.z;
        mHigh += (high - mHigh) * (ms < 180 ? ms / 180.0 : 1.0);
        var z = mHigh + EYE_ABOVE;
        if (world.stairs) {
            if (mTurn % 2 == 0) { mLifts = lifts(z - EYE_CLEAR); }
            mLift += ((mLifts - mLift) * (ms < 260 ? ms / 260.0 : 1.0)).toFloat();
            z += mLift;
        }
        if (mTurn % 2 == 0) { mRoom = room(z - EYE_CLEAR); }
        var room = mRoom;
        mBack += (room - mBack) * (room < mBack ? (ms < 60 ? ms / 60.0 : 1.0) : (ms < 400 ? ms / 400.0 : 1.0));
        eye.x = (hero.x - eye.sin * mBack).toFloat();
        eye.y = (hero.y - eye.cos * mBack).toFloat();
        eye.z = (z - (HERO_AWAY - mBack) * EYE_SINK).toFloat();
        mDip = (mDip + ((aside == 0 ? 0 : TALK_DIP) - mDip) * (ms < 220 ? ms / 220.0 : 1.0)).toFloat();
        var horizon = HORIZON - (mHigh > 0 ? mHigh : 0) * 16 - mDip;
        eye.horizon = Math.round(horizon < HORIZON_HIGH ? HORIZON_HIGH : horizon).toFloat() + mFx.jolt();
    }

    // How much higher than this the camera has to be over the steps behind the hero, or 0 where there are none.
    private function lifts(z as Float) as Float {
        var x = hero.x;
        var y = hero.y;
        var last = hero.z;
        if (up) { return 0.0; }
        for (var i = 1; i <= 2; i++) {
            var ground = world.ground(x - eye.sin * STAIR_LOOK * i, y - eye.cos * STAIR_LOOK * i);
            if (ground < last + STAIR_LEAST || ground > last + STEP_UP) { return 0.0; }
            last = ground;
        }
        var out = 0.0;
        for (var i = 1; i < EYE_STEPS.size(); i++) {
            var back = EYE_STEPS[i] * HERO_AWAY;
            var over = world.roomy(x - eye.sin * back, y - eye.cos * back) - z + STAIR_CLEAR;
            if (over > out) { out = over; }
        }
        return out > STAIR_LIFT ? STAIR_LIFT : out;
    }

    // How far behind the hero the camera can be at this height.
    private function room(z as Float) as Float {
        for (var i = 0; i < EYE_STEPS.size(); i++) {
            var back = EYE_STEPS[i] * HERO_AWAY;
            var low = mHigh + EYE_LOW[i] + mLift;
            if (world.roomy(hero.x - eye.sin * back, hero.y - eye.cos * back) > (low < z ? low : z)) {
                world.town.buried = i == 0 && world.roomy(hero.x - eye.sin * EYE_CLOSEST, hero.y - eye.cos * EYE_CLOSEST) > z; return i == 0 ? EYE_CLOSEST : EYE_STEPS[i - 1] * HERO_AWAY; }
        }
        world.town.buried = false;
        return HERO_AWAY;
    }

    // Repaints the floor, the sky and what the camera sees of the world, while nobody can see it. False when it is done.
    function repaint(ms as Number) as Boolean {
        if (carried) {
            land(ms);
            return true;
        }
        var until = System.getTimer() + ms;
        var town = world.town;
        var floor = world.floor;
        if (mPiece == 0) {
            if (world.gather(hero.x, hero.y, ms)) { return true; }
            floor.look(eye);
        }
        do {
            if (mPiece < floor.pieces()) {
                floor.lay(mPiece);
                mPiece++;
                if (mPiece == floor.pieces()) {
                    floor.forget();
                    floor.follow(eye);
                    town.list(eye, 0.0);
                }
                continue;
            }
            if (floor.sharpen() || world.sky.rehang()) { continue; }
            var face = town.dull();
            if (face == null) {
                mPiece = 0;
                town.list(eye, 0.0);
                floor.plan(eye);
                return false;
            }
            world.shop.sketch(face);
        } while (System.getTimer() < until);
        return true;
    }

    function draw(dc as Graphics.Dc) as Void {
        world.sky.draw(dc, eye);
        mFx.heavens(dc, eye);
        world.floor.draw(dc, eye);
        mFx.glitter(dc, eye);
        world.town.draw(dc, eye, mFx, aside == 0 ? hero : null);
        mFx.air(dc, eye);
    }
}
