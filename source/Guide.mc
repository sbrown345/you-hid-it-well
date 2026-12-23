import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;

const CAT_SPEED = 3.2;
const CAT_RUN = 5.6;
const CAT_TROT = 2;
const CAT_SKY = 4;
// The cat waits when the hero is this far behind it, and goes on when they are this near.
const CAT_WAITS = 7.5;
const CAT_GOES_ON = 4.5;
// Beyond this it turns up at the hero's heel again, from behind the camera.
const CAT_LOST = 16.0;
const CAT_HEEL = 5.0;
// Between these it goes along with a hero who has nowhere to go at this hour.
const CAT_FOLLOWS = 5.0;
const CAT_BY = 2.0;
const NEAR_ENOUGH = 0.12;
// The mark on the screen's rim that points to the cat while it is out of the picture.
const MARK_FROM = 0.55;
const MARK_LAST = 2.3;
const MARK_IN = 20;
const MARK_SIDE = 40;

// The cat, which knows where to go next. In a world with ways it leads there along them, and looks round for the hero.
class Guide {
    var cat as Figure;
    // The places that the ways join, and by row from and column to the next one to go to.
    private var mPlaces as Array<Array<Numeric>> = [] as Array<Array<Numeric>>;
    private var mNext as Array<Array<Number>> = [] as Array<Array<Number>>;
    private var mTo as Array<Float> = [0.0, 0.0] as Array<Float>;
    private var mPose as Number = 0;
    private var mRoute as Array<Array<Numeric>> = [] as Array<Array<Numeric>>;
    private var mFollows as Boolean = false;
    private var mStill as Boolean = false;
    private var mWorld as World;
    private var mMark as Picture = newPicture(MARK_SIDE, MARK_SIDE);

    function initialize(figure as Figure, world as World, ways as Dictionary?) {
        cat = figure;
        mWorld = world;
        paintMark();
        if (ways != null) {
            mPlaces = ways["places"] as Array<Array<Numeric>>;
            mNext = ways["next"] as Array<Array<Number>>;
        }
    }

    // It is looking at the sky, because what comes next is at another hour.
    function wonders() as Boolean {
        return mPose == CAT_SKY;
    }

    // Nothing to show at this hour. It sits down here, or stays by the hero where the world is big.
    function idle(x as Float, y as Float) as Void {
        mTo = [x, y] as Array<Float>;
        mRoute = [];
        mPose = CAT_SKY;
        mFollows = mPlaces.size() > 0;
    }

    // It is to sit down here.
    function send(x as Float, y as Float) as Void {
        mTo = [x, y] as Array<Float>;
        mPose = 0;
        mFollows = false;
        mStill = false;
        plan();
    }

    // Which way one comes to a place from.
    function towards(x as Float, y as Float) as Float {
        if (mPlaces.size() == 0) { return Math.atan2(-x, -y).toFloat(); }
        var by = nearest(x, y);
        if (far(mPlaces[by], x, y) < 1.5) { by = mNext[by][0]; }
        return Math.atan2(mPlaces[by][0] - x, mPlaces[by][1] - y).toFloat();
    }

    // Puts it where it is wanted at once: by the hero, if there is a way to go.
    function seat(hero as Figure) as Void {
        if (mPlaces.size() > 0 && (mFollows || hero.near(mTo[0], mTo[1]) > CAT_WAITS)) {
            var way = hero.facing + 0.6;
            put((hero.x + Math.sin(way) * CAT_BY).toFloat(), (hero.y + Math.cos(way) * CAT_BY).toFloat());
            if (!mFollows) { plan(); }
            return;
        }
        mRoute = [];
        put(mTo[0], mTo[1]);
    }

    private function put(x as Float, y as Float) as Void {
        cat.x = x;
        cat.y = y;
        cat.z = mWorld.ground(x, y);
        if (cat.z >= OUTSIDE) { cat.z = 0.0; }
        cat.under = cat.z;
    }

    private function far(place as Array<Numeric>, x as Float, y as Float) as Float {
        var dx = place[0] - x;
        var dy = place[1] - y;
        return Math.sqrt(dx * dx + dy * dy).toFloat();
    }

    private function nearest(x as Float, y as Float) as Number {
        var best = 0;
        for (var i = 1; i < mPlaces.size(); i++) { if (far(mPlaces[i], x, y) < far(mPlaces[best], x, y)) { best = i; } }
        return best;
    }

    private function plan() as Void {
        mRoute = [];
        if (mPlaces.size() == 0 || cat.near(mTo[0], mTo[1]) < CAT_WAITS) { return; }
        var from = nearest(cat.x, cat.y);
        var last = nearest(mTo[0], mTo[1]);
        while (from != last) {
            mRoute.add(mPlaces[from]);
            from = mNext[from][last];
        }
        mRoute.add(mPlaces[last]);
        var many = mRoute.size();
        // The first and the last may be a step back.
        if (many > 2 && far(mRoute[many - 2], mTo[0], mTo[1]) < far(mRoute[many - 2], mRoute[many - 1][0].toFloat(), mRoute[many - 1][1].toFloat())) { mRoute = mRoute.slice(0, many - 1); }
        if (mRoute.size() > 1 && far(mRoute[1], cat.x, cat.y) < far(mRoute[1], mRoute[0][0].toFloat(), mRoute[0][1].toFloat())) { mRoute = mRoute.slice(1, null); }
    }

    function advance(ms as Number, hero as Figure) as Void {
        cat.advance(ms);
        var behind = cat.near(hero.x, hero.y);
        if (mFollows) {
            if (behind > CAT_LOST) { heel(hero); }
            if (behind > CAT_FOLLOWS) { mStill = false; }
            if (mStill || behind < CAT_BY) {
                mStill = true;
                sit(hero, behind);
            } else {
                go(hero.x, hero.y, CAT_RUN, ms);
            }
            return;
        }
        if (mPlaces.size() > 0 && behind > CAT_LOST && hero.near(mTo[0], mTo[1]) > CAT_LOST) {
            heel(hero);
            plan();
            mStill = false;
        }
        if (mRoute.size() == 0) {
            if (go(mTo[0], mTo[1], mPlaces.size() > 0 ? CAT_RUN : CAT_SPEED, ms)) { sit(hero, behind); }
            return;
        }
        if (behind > CAT_WAITS) { mStill = true; }
        if (behind < CAT_GOES_ON) { mStill = false; }
        if (mStill) {
            cat.pose = cat.clock / 700 % 5 == 0 ? 1 : 0;
            cat.lookAt(hero.x, hero.y);
        } else if (go(mRoute[0][0].toFloat(), mRoute[0][1].toFloat(), CAT_RUN, ms)) {
            mRoute = mRoute.slice(1, null);
        }
    }

    private function heel(hero as Figure) as Void {
        var x = (hero.x - Math.sin(hero.facing) * CAT_HEEL).toFloat();
        var y = (hero.y - Math.cos(hero.facing) * CAT_HEEL).toFloat();
        if (mWorld.ground(x, y) < OUTSIDE) { put(x, y); }
    }

    private function sit(hero as Figure, behind as Float) as Void {
        cat.pose = mPose == CAT_SKY && cat.clock / 2600 % 3 != 0 ? CAT_SKY : cat.clock / 700 % 5 == 0 ? 1 : 0;
        if (behind < 4) { cat.lookAt(hero.x, hero.y); }
    }

    // Trots there over whatever is in the way. True when it is there.
    private function go(x as Float, y as Float, speed as Float, ms as Number) as Boolean {
        var dx = x - cat.x;
        var dy = y - cat.y;
        var left = Math.sqrt(dx * dx + dy * dy);
        if (left < NEAR_ENOUGH) { return true; }
        var step = speed * ms / 1000;
        if (step > left) { step = left; }
        cat.facing = Math.atan2(dx, dy).toFloat();
        cat.pose = CAT_TROT + cat.clock / 130 % 2;
        cat.x = (cat.x + dx / left * step).toFloat();
        cat.y = (cat.y + dy / left * step).toFloat();
        var floor = mWorld.ground(cat.x, cat.y);
        if (floor >= OUTSIDE) { floor = 0.0; }
        cat.z += ((floor - cat.z) * (ms < 90 ? ms / 90.0 : 1.0)).toFloat();
        cat.under = floor;
        return false;
    }

    // A small cat's head on the rim, on the side that the cat is.
    function mark(dc as Graphics.Dc, eye as Eye, width as Number) as Void {
        var way = within((Math.atan2(cat.x - eye.x, cat.y - eye.y) - eye.heading).toFloat());
        if (way.abs() < MARK_FROM || mFollows) { return; }
        if (way.abs() > MARK_LAST) { way = way < 0 ? -MARK_LAST : MARK_LAST; }
        var out = width / 2 - MARK_IN;
        dc.drawBitmap(width / 2 + Math.sin(way) * out - MARK_SIDE / 2, width / 2 - Math.cos(way) * out - MARK_SIDE / 2, mMark);
    }

    private function paintMark() as Void {
        var dc = mMark.getDc();
        clean(dc);
        var x = MARK_SIDE / 2;
        var y = MARK_SIDE / 2;
        dc.setAntiAlias(true);
        for (var k = 0; k < 2; k++) {
            var r = 11 - 2 * k;
            dc.setFill(k == 0 ? 0xFF241830 : 0xFFFFC94A);
            for (var side = -1; side <= 1; side += 2) { dc.fillPolygon([[x + side * r * 0.95, y - r * 1.55], [x + side * r, y], [x + side * r * 0.1, y - r * 0.8]] as Array<[Numeric, Numeric]>); }
            dc.fillEllipse(x, y, r * 1.1, r * 0.95);
        }
        dc.setFill(0xFF241830);
        for (var side = -1; side <= 1; side += 2) { dc.fillEllipse(x + side * 4, y - 1, 1.5, 3); }
        dc.fillCircle(x, y + 4, 1.2);
        dc.setAntiAlias(false);
    }
}
