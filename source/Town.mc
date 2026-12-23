import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;

const CLOSEST = 0.3;
// Within this many metres a face is wanted at its full size.
const LARGE_REACH = 9.0;
// Full-size pictures wait until everything in view has a small one.
const LARGE_AFTER = 100.0;
const LARGE_BYTES = 400000;
// A bitmap of more pixels than this takes ten times as long to set up for a draw (Dc.bitmapSource).
const SMALL_PIXELS = 4096;
// Things with a smaller radius than this are left out while the camera is in them.
const IN_THE_WAY = 2.8;
// A post or a stone. Anything wider that is built stays, however near the camera is.
const POST_RADIUS = 1.8;
// Faces narrower than this are left out nearer than that.
const NARROW = 2.0;
// Metres to each side of the hero that nothing nearer than them by so much may cover, unless it is wide.
const HERO_CLEAR = 0.22;
const HERO_BEFORE = 0.35;
const BRUSH = 1.0;
// A slope with a corner nearer than this is cut where it leaves the screen.
const CUT_REACH = 2.0;
// A little beyond the edge of the screen, so that no gap shows there.
const CUT_SPARE = 0.98;
const NO_HEAD = -1;
const NOT_SEEN = 1000.0;
// The screen's half width over its focal length, and the same turned into what a thing's radius adds.
const VIEW_SLOPE = 0.73;
const LIST_SLOPE = 0.9;
// Metres of room round what is listed, for the steps until the next list.
const LIST_SPARE = 1.0;
// What is listed is a number: how far off, then which chunk, then which of its things. The last chunk is the actors'.
const SORT_BY = 4096;
const SORT_EACH = 64;
const ACTORS = 63;
// Places are kept in one number each: 11 bits east and 11 north of the chunk's middle, and the radius, in sixteenths of a metre.
const PLACE_UNIT = 16.0;
const PLACE_HALF = 64.0;
// Beyond this somebody is too small to make out.
const ACTOR_REACH = 45.0;
// How much of the pictures at half size is kept. The rest goes, what was seen longest ago first.
const SMALL_BYTES = 650000;
// What an entry of the draw list is. An actor is its own number.
const WALL = -2;
const SLOPE = -3;
const SHAPE = -4;
const SHAPE_KIND = 0;
const WALL_SIZE = 10;
const ALL_HOURS = 31;
const GLOW_FROM = 0.3;
// A group that is near stays so for this many metres more.
const GROUP_SLACK = 1.5;
// This much farther off its things are painted already, so that all of it is there when it changes.
const GROUP_AHEAD = 7.0;
const GROUP_FAR = 0;
const GROUP_COMING = 1;
const GROUP_NEAR = 2;
const STAND_IN_PIXELS = 9216;
const FOOT_AWAY = 20.0;
// Something round is left out beyond this many times its height: there it has some 20 pixels, or a lamp 16.
const SPECK = 16.0;
const SPECK_LAMP = 20.0;
// What stands higher than this is on top of something, and shows as long as that does.
const RAISED = 2.0;

// Metres to the right of the camera, ahead of it and below it.
typedef Corner as [Float, Float, Float];
typedef Spot as [Float, Float];
typedef Listed as Array<Float> or Array<Picture> or Picture or Number;

// A rectangle of the world, or something round that always shows its front.
class Face {
    var paint as Number;
    var columns as Number;
    var cell as Number;
    var high as Number;
    var light as Array<Number>;
    var whole as Boolean;
    var both as Boolean;
    // Its normal and how far along that it lies, then its top left corner, the way right and the way down. An upright
    // face has only two numbers for the way right, and its height.
    var shape as Array<Float>;
    // Two triangles for each column. The small ones cover all columns at once, at half the size.
    var small as Array<Picture> = [] as Array<Picture>;
    var smallStamp as Number = 0;
    var large as Array<Picture>?;
    var smallWide as Number;
    var smallHigh as Number;
    // Beyond this many metres it is left out, or if negative within them.
    var until as Number;
    var seen as Number = 0;
    var far as Float = 0.0;
    // The hours it is there, as bits, and the height and size of a lamp in it.
    var hours as Number = ALL_HOURS;
    // Its size in metres and how far its foot reaches forward, for something round.
    var metresWide as Float = 0.0;
    var metresHigh as Float = 0.0;
    var foot as Float = 0.0;
    // Its chunk was let go of.
    var gone as Boolean = false;
    // For something round: what the list that is being made shows of it, and its height.
    var shown as Picture?;
    var shownHigh as Number = 0;
    var glowHigh as Float = 0.0;
    var glowWide as Float = 0.0;

    function initialize(which as Number, across as Number, wide as Number, tall as Number, sides as Boolean, sheet as Array<Number>, where as Array<Float>, round as Boolean, limit as Number) {
        paint = which;
        columns = across;
        cell = wide;
        high = tall;
        both = sides;
        light = sheet;
        shape = where;
        whole = round;
        until = limit;
        smallWide = columns * cell / 2;
        smallHigh = high / 2;
        shrink(SMALL_PIXELS);
    }

    private function shrink(most as Number) as Void {
        if (smallWide * smallHigh <= most) { return; }
        var less = Math.sqrt(most.toFloat() / (smallWide * smallHigh));
        smallWide = (smallWide * less).toNumber();
        smallHigh = (smallHigh * less).toNumber();
    }

    // What takes the place of a group is always far off, and its picture may have more pixels.
    function standIn() as Void {
        smallWide = cell;
        smallHigh = high;
        shrink(STAND_IN_PIXELS);
    }

    function bytes() as Number {
        return (whole ? 2 : 4) * columns * cell * high;
    }

    function smallBytes() as Number {
        return (whole ? 2 : 4) * smallWide * smallHigh;
    }
}

class Town {
    var shapes as Array<Face> = [] as Array<Face>;
    var wanted as Face?;
    var wantedLarge as Boolean = false;
    // What moves, or comes and goes.
    var actors as Array<Actor> = [] as Array<Actor>;
    var bytes as Number = 0;
    // The camera is in a wall, so not even a wide one is drawn over the hero.
    var buried as Boolean = false;
    private var mShop as Shop;
    private var mChunks as Array<Chunk> = [] as Array<Chunk>;
    private var mSmalls as Array<Face> = [] as Array<Face>;
    private var mSmallBytes as Number = 0;
    // For each face: what it is, its numbers, its pictures and their width and height. For each shape: that it is one, its
    // numbers, its picture and the picture's height. Else an actor.
    private var mList as Array<Listed> = [] as Array<Listed>;
    private var mOrder as Array<Number> = [] as Array<Number>;
    private var mLead as Float = 0.0;
    private var mLarge as Array<Face> = [] as Array<Face>;
    private var mReach as Float = LARGE_REACH;
    private var mFrame as Number = 1;
    // Something on the list has got a picture, or a better one, since it was made.
    var fresh as Boolean = false;
    // What was sorted is gone, because a chunk was let go of. It can't be picked from until it is sorted again.
    var torn as Boolean = false;
    // Where the search for something unpainted goes on: which chunk, thing and face.
    private var mStale as Array<Number> = [0, 0, 0] as Array<Number>;
    // What is seen but not painted under this light, farthest first.
    private var mDull as Array<Face> = [] as Array<Face>;
    // Where each group is and how far it shows, and how near it is.
    private var mGroups as Array<Array<Numeric>>;
    private var mNear as Array<Number> = [] as Array<Number>;
    // Something of it isn't painted yet.
    private var mUnready as Array<Boolean> = [] as Array<Boolean>;
    private var mWantedFar as Float = NOT_SEEN;
    private var mWidth as Number;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    private var mLook as { :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };

    function initialize(width as Number, height as Number, shop as Shop, book as Dictionary) {
        mWidth = width;
        mShop = shop;
        mLook = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        mGroups = book["groups"] as Array<Array<Numeric>>;
        for (var i = 0; i < mGroups.size(); i++) {
            mNear.add(GROUP_FAR);
            mUnready.add(false);
        }
        var sprites = book["sprites"] as Array<Array<Number>>;
        for (var i = 0; i < sprites.size(); i++) {
            var p = sprites[i];
            var shape = new Face(p[0], 1, p[1], p[2], true, p.slice(5, 10), [] as Array<Float>, true, p[11]);
            shape.metresWide = p[3].toFloat();
            shape.metresHigh = p[4].toFloat();
            shape.foot = p[10].toFloat();
            shape.glowHigh = p[12].toFloat();
            shape.glowWide = p[13].toFloat();
            shape.hours = p[14];
            if (p[15] == 1) {
                shape.standIn();
            } else if (shape.metresWide < shape.metresHigh * 2) {
                // Low and wide, it would be part of the horizon.
                var speck = shape.metresHigh * (shape.glowWide > 0 ? SPECK_LAMP : SPECK);
                if (shape.until > speck) { shape.until = speck.toNumber(); }
            }
            shapes.add(shape);
        }
    }

    function add(chunk as Chunk) as Void {
        mChunks.add(chunk);
        mStale = [0, 0, 0] as Array<Number>;
    }

    // Lets go of a chunk. The list of what is seen may still have some of it until it is made again.
    function drop(chunk as Chunk) as Void {
        mChunks.remove(chunk);
        mStale = [0, 0, 0] as Array<Number>;
        mOrder = [] as Array<Number>;
        torn = true;
        for (var i = 0; i < chunk.things.size(); i++) {
            var own = chunk.things[i];
            for (var k = 0; k < own.size(); k++) {
                var face = own[k];
                face.gone = true;
                if (face.large != null) {
                    bytes -= face.bytes();
                    mLarge.remove(face);
                }
                if (face.small.size() > 0) { fold(face); }
                if (wanted == face) { wanted = null; }
            }
        }
    }

    // How many people, shapes, walls and slopes were on the last list.
    function seen() as String {
        var many = [0, 0, 0, 0] as Array<Number>;
        var i = 0;
        while (i < mList.size()) {
            var kind = mList[i] as Number;
            var which = kind >= 0 ? 0 : kind == SHAPE ? 1 : kind == WALL ? 2 : 3;
            many[which] += 1;
            i += kind >= 0 ? 1 : kind == SHAPE ? 4 : 5;
        }
        return many[0] + "/" + many[1] + "/" + many[2] + "/" + many[3];
    }

    // How many faces there are to paint.
    function count() as Number {
        var out = shapes.size();
        for (var c = 0; c < mChunks.size(); c++) {
            var things = mChunks[c].things;
            for (var i = 0; i < things.size(); i++) { out += things[i].size(); }
        }
        return out;
    }

    // Takes a face's pictures at half size.
    function hold(face as Face, pieces as Array<Picture>) as Void {
        if (face.gone) { return; }
        if (face.small.size() == 0) {
            mSmalls.add(face);
            mSmallBytes += face.smallBytes();
        }
        face.small = pieces;
        face.smallStamp = mShop.stamp;
        if (face.seen == mFrame) { fresh = true; }
        while (mSmallBytes > SMALL_BYTES) {
            var worst = mSmalls[0];
            for (var i = 1; i < mSmalls.size(); i++) { if (mSmalls[i].seen < worst.seen) { worst = mSmalls[i]; } }
            if (worst.seen >= mFrame - 1) { return; }
            fold(worst);
        }
    }

    private function fold(face as Face) as Void {
        face.small = [] as Array<Picture>;
        face.smallStamp = 0;
        mSmallBytes -= face.smallBytes();
        mSmalls.remove(face);
    }

    // Takes a face's full-size pictures, and lets go of others' when they get too many.
    function keep(face as Face, pieces as Array<Picture>) as Void {
        if (face.gone) { return; }
        if (face.large == null) {
            bytes += face.bytes();
            mLarge.add(face);
        }
        face.large = pieces;
        fresh = true;
        while (bytes > LARGE_BYTES) {
            var worst = mLarge[0];
            var most = -1.0;
            for (var i = 0; i < mLarge.size(); i++) {
                var one = mLarge[i];
                var far = one.far + (one.seen < mFrame - 1 ? NOT_SEEN + mFrame - one.seen : 0);
                if (far > most) {
                    most = far;
                    worst = one;
                }
            }
            worst.large = null;
            bytes -= worst.bytes();
            mLarge.remove(worst);
            if (most < NOT_SEEN) { mReach = most * 0.95; }
        }
    }

    // Something that isn't painted yet, or still has an earlier hour's light.
    function stale() as Face? {
        for (var i = 0; i < shapes.size(); i++) { if (shapes[i].smallStamp != mShop.stamp) { return shapes[i]; } }
        // What there is no room for waits until it is seen.
        if (mSmallBytes > SMALL_BYTES * 3 / 4) { return null; }
        for (; mStale[0] < mChunks.size(); mStale[0]++) {
            var things = mChunks[mStale[0]].things;
            for (; mStale[1] < things.size(); mStale[1]++) {
                var own = things[mStale[1]];
                for (; mStale[2] < own.size(); mStale[2]++) { if (own[mStale[2]].smallStamp != mShop.stamp) { return own[mStale[2]]; } }
                mStale[2] = 0;
            }
            mStale[1] = 0;
        }
        return null;
    }

    function dull() as Face? {
        while (mDull.size() > 0) {
            var face = mDull[mDull.size() - 1];
            if (face.smallStamp != mShop.stamp && !face.gone) { return face; }
            mDull = mDull.slice(0, mDull.size() - 1);
        }
        return null;
    }

    // The hour changed, so no picture is right any more.
    function fade() as Void {
        mStale = [0, 0, 0] as Array<Number>;
        mDull = [] as Array<Face>;
        for (var i = 0; i < mLarge.size(); i++) { mLarge[i].large = null; }
        mLarge = [];
        bytes = 0;
    }

    private function want(face as Face, large as Boolean, far as Float) as Void {
        if (far < mWantedFar) {
            mWantedFar = far;
            wanted = face;
            wantedLarge = large;
        }
    }

    // Lists what the camera sees, farthest first. Little of that changes from one frame to the next.
    // It looks a little to the side the camera turns to, by `lead`.
    function list(eye as Eye, lead as Float) as Void {
        sort(eye, lead);
        pick(eye);
    }

    // The first half of listing, a frame before the second so that neither frame is a long one.
    function sort(eye as Eye, lead as Float) as Void {
        mLead = lead;
        torn = false;
        var s = Math.sin(eye.heading + lead).toFloat();
        var c = Math.cos(eye.heading + lead).toFloat();
        // Until the next list the view turns on, so a fast turn needs to see farther round.
        var slope = LIST_SLOPE + lead.abs();
        var order = [] as Array<Number>;
        for (var k = 0; k < mChunks.size(); k++) {
            var chunk = mChunks[k];
            var dx = chunk.x - eye.x;
            var dy = chunk.y - eye.y;
            var ahead = dx * s + dy * c + chunk.reach;
            if (ahead < 0) { continue; }
            var aside = (dx * c - dy * s).abs();
            if (aside > ahead * slope + chunk.reach) { continue; }
            var west = (PLACE_HALF - dx) * PLACE_UNIT;
            var south = (PLACE_HALF - dy) * PLACE_UNIT;
            var places = chunk.places;
            var count = places.size();
            for (var i = 0; i < count; i++) {
                var place = places[i];
                var radius = place >> 22;
                dx = (place & 2047) - west;
                dy = (place >> 11 & 2047) - south;
                ahead = dx * s + dy * c + radius;
                if (ahead < 0) { continue; }
                aside = dx * c - dy * s;
                var edge = ahead * slope + radius;
                if (aside > edge || aside < -edge) { continue; }
                order.add(Math.sqrt(dx * dx + dy * dy).toNumber() * SORT_BY + k * SORT_EACH + i);
            }
        }
        for (var i = 0; i < actors.size(); i++) {
            var dx = actors[i].x - eye.x;
            var dy = actors[i].y - eye.y;
            var ahead = dx * s + dy * c + 1;
            var aside = (dx * c - dy * s).abs();
            if (ahead < 0 || ahead > ACTOR_REACH || aside > ahead * slope + 1) { continue; }
            order.add((Math.sqrt(dx * dx + dy * dy) * PLACE_UNIT).toNumber() * SORT_BY + ACTORS * SORT_EACH + i);
        }
        order.sort(null);
        mOrder = order;
    }

    // The second half: the faces of what was sorted.
    function pick(eye as Eye) as Void {
        mFrame++;
        fresh = false;
        mWantedFar = NOT_SEEN;
        wanted = null;
        if (mReach < LARGE_REACH) { mReach += 0.06; }
        var s = Math.sin(eye.heading + mLead).toFloat();
        var c = Math.cos(eye.heading + mLead).toFloat();
        var slope = LIST_SLOPE + mLead.abs();
        var x = eye.x;
        var y = eye.y;
        var z = eye.z;
        var chunks = mChunks;
        for (var i = 0; i < mGroups.size(); i++) {
            var group = mGroups[i];
            var dx = group[0] - x;
            var dy = group[1] - y;
            var far = Math.sqrt(dx * dx + dy * dy) - group[2];
            if (far > (mNear[i] == GROUP_NEAR ? GROUP_SLACK : 0)) {
                mNear[i] = far < GROUP_AHEAD ? GROUP_COMING : GROUP_FAR;
            } else if (mNear[i] == GROUP_COMING && !mUnready[i]) {
                mNear[i] = GROUP_NEAR;
            } else if (mNear[i] == GROUP_FAR) {
                mNear[i] = GROUP_COMING;
            }
            mUnready[i] = false;
        }
        mDull = [] as Array<Face>;
        var hour = 1 << mShop.hour;
        var order = mOrder;
        var out = [] as Array<Listed>;
        for (var k = order.size() - 1; k >= 0; k--) {
            var i = order[k] % SORT_EACH;
            var far = order[k] / SORT_BY / PLACE_UNIT;
            var which = order[k] / SORT_EACH % SORT_EACH;
            if (which == ACTORS) {
                out.add(i);
                continue;
            }
            var chunk = chunks[which];
            var group = chunk.groups[i];
            if (group < 0 && mNear[-group - 1] == GROUP_NEAR) { continue; }
            if (group > 0 && mNear[group - 1] != GROUP_NEAR) {
                if (mNear[group - 1] == GROUP_COMING && i < chunk.things.size() && !ready(chunk.things[i], far)) { mUnready[group - 1] = true; }
                continue;
            }
            var places = chunk.places;
            var things = chunk.things.size();
            if (far < IN_THE_WAY) {
                var radius = (places[i] >> 22) / PLACE_UNIT;
                // The camera is inside it, or brushes past it.
                if (radius < (i < things ? POST_RADIUS : IN_THE_WAY) && far < (i < things ? radius : radius * 0.6) + CLOSEST) { continue; }
            }
            if (i < things) {
                var own = chunk.things[i];
                far -= (places[i] >> 22) / PLACE_UNIT;
                var head = chunk.heads[i];
                var reach = far;
                if (head != NO_HEAD) {
                    var place = places[head];
                    var dx = (place & 2047) / PLACE_UNIT - PLACE_HALF + chunk.x - x;
                    var dy = (place >> 11 & 2047) / PLACE_UNIT - PLACE_HALF + chunk.y - y;
                    reach = Math.sqrt(dx * dx + dy * dy).toFloat() - (place >> 22) / PLACE_UNIT;
                }
                for (var f = 0; f < own.size(); f++) {
                    var face = own[f];
                    var g = face.shape;
                    var until = face.until;
                    if (until < 0 ? reach <= -until : reach > until) { continue; }
                    if (g[0] * x + g[1] * y + g[2] * z < g[3] && !face.both) { continue; }
                    if (g.size() != WALL_SIZE) {
                        show(out, SLOPE, g, pictures(face, far));
                        continue;
                    }
                    var px = g[4] - x;
                    var py = g[5] - y;
                    var ahead = px * s + py * c + LIST_SPARE;
                    var aside = px * c - py * s;
                    px = g[7];
                    py = g[8];
                    var last = ahead + px * s + py * c;
                    if (ahead < 0 && last < 0) { continue; }
                    if (ahead > 0 && last > 0) {
                        var asideLast = aside + px * c - py * s;
                        var edge = ahead * slope + LIST_SPARE;
                        var edgeLast = last * slope + LIST_SPARE;
                        if ((aside > edge && asideLast > edgeLast) || (aside < -edge && asideLast < -edgeLast)) { continue; }
                    }
                    show(out, WALL, g, pictures(face, far));
                }
            } else {
                var stand = chunk.standing[i - things];
                var shape = shapes[stand[SHAPE_KIND].toNumber()];
                if ((far > shape.until && stand[6] < RAISED) || shape.hours & hour == 0) { continue; }
                // Many stand about of the same shape, and near ones want better pictures.
                if (shape.seen != mFrame || far < LARGE_REACH) {
                    var some = pictures(shape, far);
                    shape.shown = some.size() == 0 ? null : some[0];
                    shape.shownHigh = some.size() == 0 ? 0 : some[0].getHeight();
                }
                var picture = shape.shown;
                if (picture != null) { out.addAll([SHAPE, stand, picture, shape.shownHigh] as Array<Listed>); }
            }
        }
        mList = out;
    }

    // Whether all of a thing's faces have a picture. Asks for those that haven't.
    private function ready(faces as Array<Face>, far as Float) as Boolean {
        var all = true;
        for (var i = 0; i < faces.size(); i++) {
            faces[i].seen = mFrame;
            if (faces[i].small.size() == 0) {
                want(faces[i], false, far);
                mDull.add(faces[i]);
                all = false;
            }
        }
        return all;
    }

    private function show(out as Array<Listed>, kind as Number, numbers as Array<Float>, pieces as Array<Picture>) as Void {
        // It isn't painted yet.
        if (pieces.size() == 0) { return; }
        out.addAll([kind, numbers, pieces, pieces[0].getWidth(), pieces[0].getHeight()] as Array<Listed>);
    }

    // What stands between the camera and this hero is left out.
    function draw(dc as Graphics.Dc, eye as Eye, fx as Fx, hero as Figure?) as Void {
        var x = eye.x;
        var y = eye.y;
        var z = eye.z;
        var s = eye.sin;
        var c = eye.cos;
        var horizon = eye.horizon;
        var width = mWidth;
        var middle = width / 2;
        var matrix = mMatrix;
        var look = mLook;
        var list = mList;
        var cast = actors;
        var burning = mShop.lamps > GLOW_FROM;
        // How far off the hero is, less a little, and where on the screen they begin and end.
        var clear = 0.0;
        var clearLeft = 0.0;
        var clearRight = 0.0;
        if (hero != null) {
            var ahead = (hero.x - x) * s + (hero.y - y) * c;
            var aside = (hero.x - x) * c - (hero.y - y) * s;
            clear = ahead - HERO_BEFORE;
            clearLeft = middle + (aside - HERO_CLEAR) * FOCAL / ahead;
            clearRight = middle + (aside + HERO_CLEAR) * FOCAL / ahead;
        }
        var count = list.size();
        var i = 0;
        while (i < count) {
            var kind = list[i] as Number;
            if (kind >= 0) {
                i++;
                // One can have left since the list was made.
                if (kind < cast.size()) {
                    var one = cast[kind];
                    var ahead = (one.x - x) * s + (one.y - y) * c;
                    if (ahead < clear) {
                        var across = middle + ((one.x - x) * c - (one.y - y) * s) * FOCAL / ahead;
                        var half = 0.3 * FOCAL / ahead;
                        if (across + half > clearLeft && across - half < clearRight) { continue; }
                    }
                    one.draw(dc, eye, middle, fx);
                }
                continue;
            }
            var g = list[i + 1] as Array<Float>;
            if (kind == SHAPE) {
                var dx = g[1] - x;
                var dy = g[2] - y;
                var ahead = dx * s + dy * c;
                i += 4;
                if (ahead < 0.6) { continue; }
                var metre = FOCAL / ahead;
                var across = middle + (dx * c - dy * s) * metre;
                var half = g[3] * metre / 2;
                var left = across - half;
                if (left > width || across < -half) { continue; }
                if (ahead < clear && half < NARROW / 2 * metre && across + half > clearLeft && left < clearRight) { continue; }
                var high = list[i - 1] as Number;
                var above = z - g[6];
                var foot = horizon + above * metre;
                var tall = g[4] * metre;
                var scale = tall / high;
                var down = scale;
                // Farther off, that its foot reaches forward is less than a pixel.
                if (ahead < FOOT_AWAY) {
                    var reach = g[5];
                    if (reach > 0 && ahead > reach + 1) { down = (horizon + above * FOCAL / (ahead - reach) - foot + tall) / high; }
                }
                // Its second number stays 0: what is upright stays upright.
                matrix.setMatrix([scale, 0.0, left, 0.0, down, foot - tall]);
                dc.drawBitmap2(0, 0, list[i - 2] as Picture, look);
                if (burning) {
                    var shape = shapes[g[SHAPE_KIND].toNumber()];
                    if (shape.glowWide > 0) { fx.glow(dc, across, horizon + (above - shape.glowHigh) * metre, shape.glowWide * metre); }
                }
                continue;
            }
            var pieces = list[i + 2] as Array<Picture>;
            var wide = list[i + 3] as Number;
            var high = list[i + 4] as Number;
            i += 5;
            if (kind == SLOPE) {
                if (clear > 0) {
                    // Its middle and half of its longer diagonal stand for it.
                    var dx = g[4] + (g[7] + g[10]) / 2 - x;
                    var dy = g[5] + (g[8] + g[11]) / 2 - y;
                    var ahead = dx * s + dy * c;
                    if (ahead < clear && ahead > CLOSEST) {
                        var half = Math.sqrt(g[7] * g[7] + g[8] * g[8] + g[10] * g[10] + g[11] * g[11]) / 2;
                        var across = middle + (dx * c - dy * s) * FOCAL / ahead;
                        half = half * FOCAL / ahead;
                        if ((buried || half * ahead < NARROW / 2 * FOCAL) && across + half > clearLeft && across - half < clearRight) { continue; }
                    }
                }
                drawSlope(dc, g, pieces, wide, high, x, y, z, s, c, horizon, width);
                continue;
            }
            var px = g[4] - x;
            var py = g[5] - y;
            var ahead = px * s + py * c;
            var aside = px * c - py * s;
            px = g[7];
            py = g[8];
            var aheadRight = px * s + py * c;
            var asideRight = px * c - py * s;
            var last = ahead + aheadRight;
            if (ahead < BRUSH || last < BRUSH) {
                if (ahead < CLOSEST && last < CLOSEST) { continue; }
                // A post this near would fill the screen.
                if (aheadRight * aheadRight + asideRight * asideRight < NARROW * NARROW) { continue; }
            } else if ((aside > ahead * VIEW_SLOPE && aside + asideRight > last * VIEW_SLOPE) || (aside < -ahead * VIEW_SLOPE && aside + asideRight < -last * VIEW_SLOPE)) {
                continue;
            }
            if (ahead < clear && last < clear && covers(aside, ahead, aside + asideRight, last, clearLeft, clearRight)) { continue; }
            var drop = z - g[6];
            var tall = g[9];
            var columns = pieces.size() / 2;
            aheadRight /= columns;
            asideRight /= columns;
            var x0 = 0.0;
            var y0 = 0.0;
            var y2 = 0.0;
            for (var k = 0; k <= columns; k++) {
                var a = ahead + aheadRight * k;
                var r = aside + asideRight * k;
                if (a < CLOSEST) {
                    // What is behind the camera is pulled along the wall to just in front of it.
                    r += (CLOSEST - a) / aheadRight * asideRight;
                    a = CLOSEST;
                }
                var metre = FOCAL / a;
                var x1 = middle + r * metre;
                var y1 = horizon + drop * metre;
                var y3 = y1 + tall * metre;
                if (k > 0 && (x0 > 0 || x1 > 0) && (x0 < width || x1 < width)) {
                    r = x1 - x0;
                    if (r > 0.3 || r < -0.3) {
                        r /= wide;
                        matrix.setMatrix([r, 0.0, x0, (y1 - y0) / wide, (y2 - y0) / high, y0]);
                        dc.drawBitmap2(0, 0, pieces[2 * k - 2], look);
                        matrix.setMatrix([r, 0.0, x0, (y3 - y2) / wide, (y3 - y1) / high, y1 + y2 - y3]);
                        dc.drawBitmap2(0, 0, pieces[2 * k - 1], look);
                    }
                }
                x0 = x1;
                y0 = y1;
                y2 = y3;
            }
        }
    }

    // Whether a narrow face with these ends lies over this part of the screen.
    private function covers(aside as Float, ahead as Float, asideLast as Float, aheadLast as Float, left as Float, right as Float) as Boolean {
        var wide = asideLast - aside;
        var deep = aheadLast - ahead;
        if (!buried && wide * wide + deep * deep >= NARROW * NARROW) { return false; }
        var x0 = mWidth / 2 + aside * FOCAL / (ahead < CLOSEST ? CLOSEST : ahead);
        var x1 = mWidth / 2 + asideLast * FOCAL / (aheadLast < CLOSEST ? CLOSEST : aheadLast);
        return (x0 > left || x1 > left) && (x0 < right || x1 < right);
    }

    private function pictures(face as Face, far as Float) as Array<Picture> {
        var large = face.large;
        face.seen = mFrame;
        face.far = far;
        if (large != null) { return large; }
        if (face.smallStamp != mShop.stamp) {
            want(face, false, far);
            mDull.add(face);
        } else if (far < mReach) {
            want(face, true, far + LARGE_AFTER);
        }
        return face.small;
    }

    // A roof, a counter or anything else that isn't upright.
    private function drawSlope(dc as Graphics.Dc, g as Array<Float>, pieces as Array<Picture>, wide as Number, high as Number, x as Float, y as Float, z as Float, s as Float, c as Float, horizon as Float, width as Number) as Void {
        var px = g[4] - x;
        var py = g[5] - y;
        var ahead = px * s + py * c;
        var aside = px * c - py * s;
        var drop = z - g[6];
        px = g[7];
        py = g[8];
        var aheadRight = px * s + py * c;
        var asideRight = px * c - py * s;
        var dropRight = -g[9];
        px = g[10];
        py = g[11];
        var aheadDown = px * s + py * c;
        var asideDown = px * c - py * s;
        var dropDown = -g[12];
        var last = ahead + aheadRight;
        var columns = pieces.size() / 2;
        var middle = width / 2;
        if (ahead < CUT_REACH || last < CUT_REACH || ahead + aheadDown < CUT_REACH || last + aheadDown < CUT_REACH) {
            if (ahead < CLOSEST && last < CLOSEST && ahead + aheadDown < CLOSEST && last + aheadDown < CLOSEST) { return; }
            if ((ahead < BRUSH || last < BRUSH || ahead + aheadDown < BRUSH || last + aheadDown < BRUSH)
                && aheadRight * aheadRight + asideRight * asideRight < NARROW * NARROW) { return; }
            if (outOfView(aside, ahead, asideRight, aheadRight, asideDown, aheadDown)) { return; }
            var cut = cutAt(g, x, y, z, s, c, horizon);
            if (cut < 0) { return; }
            var top = [aside, ahead, drop] as Corner;
            var foot = [aside + asideDown, ahead + aheadDown, drop + dropDown] as Corner;
            for (var k = 0; k < columns; k++) {
                var part = (k + 1).toFloat() / columns;
                var topRight = [aside + asideRight * part, ahead + aheadRight * part, drop + dropRight * part] as Corner;
                var footRight = [topRight[0] + asideDown, topRight[1] + aheadDown, topRight[2] + dropDown] as Corner;
                if (columns == 1 || !outOfView(top[0], top[1], asideRight / columns, aheadRight / columns, asideDown, aheadDown)) {
                    drawCut(dc, pieces[2 * k], [top, topRight, foot] as Array<Corner>, wide, high, cut, horizon);
                    drawCut(dc, pieces[2 * k + 1], [footRight, foot, topRight] as Array<Corner>, -wide, -high, cut, horizon);
                }
                top = topRight;
                foot = footRight;
            }
            return;
        }
        var matrix = mMatrix;
        var look = mLook;
        var x0 = 0.0;
        var y0 = 0.0;
        var x2 = 0.0;
        var y2 = 0.0;
        for (var k = 0; k <= columns; k++) {
            var part = k.toFloat() / columns;
            var a = ahead + aheadRight * part;
            var r = aside + asideRight * part;
            var h = drop + dropRight * part;
            var b = a + aheadDown;
            var metre = FOCAL / a;
            var x1 = middle + r * metre;
            var y1 = horizon + h * metre;
            metre = FOCAL / b;
            var x3 = middle + (r + asideDown) * metre;
            var y3 = horizon + (h + dropDown) * metre;
            if (k > 0 && !((x0 < 0 && x1 < 0 && x2 < 0 && x3 < 0) || (x0 > width && x1 > width && x2 > width && x3 > width))) {
                matrix.setMatrix([(x1 - x0) / wide, (x2 - x0) / high, x0, (y1 - y0) / wide, (y2 - y0) / high, y0]);
                dc.drawBitmap2(0, 0, pieces[2 * k - 2], look);
                matrix.setMatrix([(x3 - x2) / wide, (x3 - x1) / high, x1 + x2 - x3, (y3 - y2) / wide, (y3 - y1) / high, y1 + y2 - y3]);
                dc.drawBitmap2(0, 0, pieces[2 * k - 1], look);
            }
            x0 = x1;
            y0 = y1;
            x2 = x3;
            y2 = y3;
        }
    }

    // Whether a corner and what lies right of it and down from it are all beyond the same side of the view. This holds
    // behind the camera too.
    private function outOfView(aside as Float, ahead as Float, asideRight as Float, aheadRight as Float, asideDown as Float, aheadDown as Float) as Boolean {
        for (var side = -1; side <= 1; side += 2) {
            var out = side * aside - ahead * VIEW_SLOPE;
            var right = side * asideRight - aheadRight * VIEW_SLOPE;
            var down = side * asideDown - aheadDown * VIEW_SLOPE;
            if (right < 0) { out += right; }
            if (down < 0) { out += down; }
            if (out > 0) { return true; }
        }
        return false;
    }

    // How far ahead the nearest point of this slope's plane is that shows on the round screen. Negative if none does.
    private function cutAt(g as Array<Float>, x as Float, y as Float, z as Float, s as Float, c as Float, horizon as Float) as Float {
        var off = g[3] - g[0] * x - g[1] * y - g[2] * z;
        var side = off < 0 ? -1 : 1;
        var aside = g[0] * c - g[1] * s;
        var ahead = g[0] * s + g[1] * c;
        var middle = mWidth / 2;
        // One over the distance changes evenly across the screen, so it is greatest at the rim.
        var most = side * (ahead - g[2] * (middle - horizon) / FOCAL) + Math.sqrt(aside * aside + g[2] * g[2]) * middle / FOCAL;
        if (most <= 0) { return -1.0; }
        var cut = CUT_SPARE * off * side / most;
        return (cut < CLOSEST ? CLOSEST : cut).toFloat();
    }

    // Draws one triangle of a slope that reaches nearer than `cut`. Its first corner is the right-angled one, then the
    // one across and the one down.
    private function drawCut(dc as Graphics.Dc, picture as Picture, corners as Array<Corner>, wide as Number, high as Number, cut as Float, horizon as Float) as Void {
        var spots = [] as Array<Spot>;
        var seen = [] as Array<Number>;
        for (var i = 0; i < 3; i++) {
            var at = corners[i];
            if (at[1] < cut) {
                spots.add([0.0, 0.0] as Spot);
                continue;
            }
            seen.add(i);
            spots.add([mWidth / 2 + at[0] * FOCAL / at[1], horizon + at[2] * FOCAL / at[1]] as Spot);
        }
        if (seen.size() == 0) { return; }
        var first = seen[0];
        if (seen.size() == 2) {
            // What is left has four corners, one more than the picture. It lies there three times: right along each of the
            // two edges that leave the screen, over one that fills the gap between those two.
            var last = seen[1];
            var gone = 3 - first - last;
            var kept = spots[last];
            var one = beyond(corners[first], spots[first], corners[gone], cut);
            var other = beyond(corners[last], kept, corners[gone], cut);
            spots[gone] = one;
            spots[last] = other;
            lay(dc, picture, spots, wide, high);
            // The first corner's edge goes on top: what then shows inside the slope is the seam, not the slope's rim.
            spots[last] = kept;
            spots[gone] = other;
            lay(dc, picture, spots, wide, high);
            spots[gone] = one;
        } else if (seen.size() == 1) {
            for (var i = 0; i < 3; i++) {
                if (i != first) { spots[i] = beyond(corners[first], spots[first], corners[i], cut); }
            }
        }
        lay(dc, picture, spots, wide, high);
    }

    // Where an edge goes that leaves the screen: on in its own direction from the corner that shows, for as long as
    // puts the point at `cut` where it belongs. It never divides by the hidden corner's distance, which can be 0 or less.
    private function beyond(from as Corner, spot as Spot, to as Corner, cut as Float) as Spot {
        var metre = FOCAL / cut;
        var part = to[1] / from[1];
        return [spot[0] + (to[0] - from[0] * part) * metre, spot[1] + (to[2] - from[2] * part) * metre] as Spot;
    }

    // Shears a triangle's picture to these corners. The lower right one is measured from its own corner, backwards.
    private function lay(dc as Graphics.Dc, picture as Picture, spots as Array<Spot>, wide as Number, high as Number) as Void {
        var x = spots[0][0];
        var y = spots[0][1];
        var acrossX = spots[1][0] - x;
        var acrossY = spots[1][1] - y;
        var downX = spots[2][0] - x;
        var downY = spots[2][1] - y;
        var right = -x;
        if ((right >= 0 && acrossX <= right && downX <= right) || (y > mWidth && acrossY > mWidth - y && downY > mWidth - y)) { return; }
        right += mWidth;
        if (right <= 0 && acrossX >= right && downX >= right) { return; }
        mMatrix.setMatrix([acrossX / wide, downX / high, wide < 0 ? x + acrossX + downX : x, acrossY / wide, downY / high, wide < 0 ? y + acrossY + downY : y]);
        dc.drawBitmap2(0, 0, picture, mLook);
    }
}
