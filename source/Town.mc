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
// What is listed is a number: how far off, then which chunk, then which of its things.
const SORT_BY = 4096;
const SORT_EACH = 64;
// Places are kept in one number each: 11 bits east and 11 north of the chunk's middle, and the radius, in sixteenths of a metre.
const PLACE_UNIT = 16.0;
const PLACE_HALF = 64.0;
// Beyond this somebody is too small to make out.
const ACTOR_REACH = 45.0;
// How much of the pictures at half size is kept. The rest goes, what was seen longest ago first.
const SMALL_BYTES = 950000;
// Every face and every sprite has one entry, and what is seen is a list of those. It says what it is: one of these, or for
// something round its picture's height and width in 8 bits each, how far its foot reaches forward in 5 and how high it
// stands in 9, and GLOWS.
const WALL = -2;
const SLOPE = -3;
// What art/sights.py lists may turn its back, and what has two sides mustn't be left out for that.
const WALL_BOTH = -4;
const SLOPE_BOTH = -5;
const FOOT_UNIT = 10.0;
const LIFT_UNIT = 32.0;
const LIFT_LEAST = 1.0;
const GLOWS = 0x40000000;
const ENTRY_KIND = 0;
const ENTRY_X = 1;
const ENTRY_Y = 2;
// Of a face its pictures, their width and height, the way right and its height, or for a slope half its longer diagonal.
const ENTRY_PIECES = 3;
const ENTRY_WIDE = 4;
const ENTRY_HIGH = 5;
const ENTRY_Z = 6;
const ENTRY_TALL = 7;
const ENTRY_RIGHT = 8;
const ENTRY_UP = 9;
// Of something round the metres to a pixel of its picture, that picture, what of its first number doesn't come from the
// picture, how tall it is, and whether it is RAISED.
const ENTRY_METRES = 3;
const ENTRY_PICTURE = 4;
const ENTRY_PACKED = 5;
const ENTRY_RAISED = 8;
// The light its small pictures were painted under, whose they are, its group, and the circle it stands in.
const ENTRY_STAMP = 10;
const ENTRY_FACE = 11;
const ENTRY_GROUP = 12;
const ENTRY_EAST = 13;
const ENTRY_NORTH = 14;
const ENTRY_RADIUS = 15;
// How much the fires round it light it, as Lights packs that.
const ENTRY_WARM = 16;
// Entries of art/sights.py.
const SIGHT_NEAR = 0x10000000;
const SIGHT_GROUPED = 0x20000000;
const SIGHT_SLOTS = 32;
// Who is about is asked again after so many frames, in which the camera can go so many metres and turn a little.
const ABOUT_EVERY = 3;
const ABOUT_SPARE = 2.5;
const ABOUT_SLOPE = 2.4;
// Somebody's half width in metres, and somebody's index in one number with how far off they are.
const ACTOR_HALF = 0.5;
const ACTOR_BITS = 6;
// Metres that a step may stick out above somebody's feet.
const STANDS_ON = 0.35;
// A list goes from far to near as seen from the middle of a cell, so its order can be this many metres out.
const OUT_OF_ORDER = 1.2;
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
const STAND_IN_WIDE = 10.0;
const STAND_IN_MOST = 32000;
const FOOT_AWAY = 20.0;
// Something round is left out beyond this many times its height: there it has some 20 pixels, or a lamp 16.
const SPECK = 16.0;
const SPECK_LAMP = 20.0;
// Farther off than this a fire's light on the ground is a line, and a lamp smaller than this has none.
const POOL_AWAY = 16.0;
const POOL_LEAST = 1.5;
// What stands higher than this is on top of something, and shows as long as that does.
const RAISED = 2.0;

// Metres to the right of the camera, ahead of it and below it.
typedef Corner as [Float, Float, Float];
typedef Spot as [Float, Float];
typedef Entry as Array<Array<Picture> or Picture or Numeric or Face or Null>;

// For all that have none, so nothing is ever added to these.
const NO_PICTURES = [] as Array<Picture>;
const NO_SHAPE = [] as Array<Float>;

// A rectangle of the world, or something round that always shows its front.
class Face {
    var paint as Number;
    var columns as Number;
    var cell as Number;
    var high as Number;
    // Where its light is: the page, and from the left and the top there, a byte each. Then how wide and high that is.
    // Hundreds of faces are held, and an array for each would take 50 bytes.
    var light as Number;
    var lightSize as Number;
    var whole as Boolean;
    var both as Boolean;
    // Its normal and how far along that it lies, then its top left corner, the way right and the way down. An upright
    // face has only two numbers for the way right, and its height.
    // Where the lists are baked an upright face has none: its entry says enough to draw it.
    var shape as Array<Float>;
    // Two triangles for each column. The small ones cover all columns at once, at half the size.
    var small as Array<Picture> = NO_PICTURES;
    var smallStamp as Number = 0;
    var large as Array<Picture>?;
    var smallWide as Number;
    var smallHigh as Number;
    // Beyond this many metres it is left out, or if negative within them.
    var until as Number;
    var seen as Number = 0;
    var far as Float = 0.0;
    // Nothing shows through it.
    var solid as Boolean = false;
    // What Town draws of it. Null for a shape, which has many.
    var entry as Entry?;
    // Its chunk was let go of.
    var gone as Boolean = false;

    function initialize(which as Number, across as Number, wide as Number, tall as Number, sides as Boolean, sheet as Array<Number>, where as Array<Float>, round as Boolean, limit as Number) {
        paint = which;
        columns = across;
        cell = wide;
        high = tall;
        both = sides;
        light = sheet[0] << 16 | sheet[1] << 8 | sheet[2];
        lightSize = sheet[3] << 8 | sheet[4];
        shape = where;
        whole = round;
        until = limit;
        smallWide = columns * cell / 2;
        smallHigh = high / 2;
        shrink(SMALL_PIXELS);
    }

    protected function shrink(most as Number) as Void {
        if (smallWide * smallHigh <= most) { return; }
        var less = Math.sqrt(most.toFloat() / (smallWide * smallHigh));
        smallWide = (smallWide * less).toNumber();
        smallHigh = (smallHigh * less).toNumber();
    }

    function bytes() as Number {
        return (whole ? 2 : 4) * columns * cell * high;
    }

    function smallBytes() as Number {
        return 2 * small.size() * smallWide * smallHigh;
    }
}

// Something round. All that look like it share its picture.
class Shape extends Face {
    // What Town draws of each of them.
    var entries as Array<Entry> = [] as Array<Entry>;
    // The hours it is there, as bits, and the height and size of a lamp in it.
    var hours as Number;
    var glowHigh as Float;
    var glowWide as Float;
    // Its size in metres and how far its foot reaches forward.
    var metresWide as Float;
    var metresHigh as Float;
    var foot as Float;
    // Right from one side only, so few such are in view at once and the rest needn't be painted.
    var oneSided as Boolean;

    // One of the world's book's `sprites` (art/bake.py).
    function initialize(p as Array<Number>) {
        Face.initialize(p[0], 1, p[1], p[2], true, p.slice(5, 10), NO_SHAPE, true, p[11]);
        metresWide = p[3].toFloat();
        metresHigh = p[4].toFloat();
        foot = p[10].toFloat();
        glowHigh = p[12].toFloat();
        glowWide = p[13].toFloat();
        hours = p[14];
        oneSided = p.size() > 16;
        if (p[15] == 1) {
            standIn();
        } else if (metresWide < metresHigh * 2) {
            // Low and wide, it would be part of the horizon.
            var speck = metresHigh * (glowWide > 0 ? SPECK_LAMP : SPECK);
            if (until > speck) { until = speck.toNumber(); }
        }
    }

    // What takes the place of a group is always far off, and its picture may have more pixels.
    private function standIn() as Void {
        smallWide = cell;
        smallHigh = high;
        shrink(metresWide > STAND_IN_WIDE ? STAND_IN_MOST : STAND_IN_PIXELS);
    }
}

class Town {
    var lights as Lights;
    var shapes as Array<Shape> = [] as Array<Shape>;
    var wanted as Face?;
    var wantedLarge as Boolean = false;
    // What moves, or comes and goes.
    var actors as Array<Actor> = [] as Array<Actor>;
    var bytes as Number = 0;
    // The camera is in a wall, so not even a wide one is drawn over the hero.
    var buried as Boolean = false;
    private var mShop as Shop;
    private var mChunks as Array<Chunk> = [] as Array<Chunk>;
    // Their entries by their slots, and what is seen from where, if that is baked.
    private var mTables as Array<Array<Entry>?> = new Array<Array<Entry>?>[SIGHT_SLOTS];
    private var mSights as Sights?;
    private var mSpot as Number = NO_SIGHT;
    private var mSmalls as Array<Face> = [] as Array<Face>;
    private var mSmallBytes as Number = 0;
    private var mList as Array<Entry> = [] as Array<Entry>;
    private var mOrder as Array<Number> = [] as Array<Number>;
    private var mLead as Float = 0.0;
    private var mLarge as Array<Face> = [] as Array<Face>;
    private var mReach as Float = LARGE_REACH;
    private var mFrame as Number = 1;
    // Something is there now that belongs on the list.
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
    // A group is near enough to show itself, but doesn't yet.
    private var mArriving as Boolean = false;
    private var mWantedFar as Float = NOT_SEEN;
    private var mWidth as Number;
    private var mMatrix as Graphics.AffineTransform;
    private var mLook as Look;

    function initialize(width as Number, shop as Shop, book as Dictionary, sights as Sights?, fires as Lights) {
        mSights = sights;
        lights = fires;
        mMatrix = fires.matrix;
        mWidth = width;
        mShop = shop;
        mLook = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        mGroups = book["groups"] as Array<Array<Numeric>>;
        for (var i = 0; i < mGroups.size(); i++) {
            var ahead = mGroups[i][2] + GROUP_AHEAD;
            mGroups[i].add(ahead * ahead);
            mNear.add(GROUP_FAR);
            mUnready.add(false);
        }
        var sprites = book["sprites"] as Array<Array<Number>>;
        for (var i = 0; i < sprites.size(); i++) {
            shapes.add(new Shape(sprites[i]));
        }
    }

    function add(chunk as Chunk) as Void {
        mChunks.add(chunk);
        mTables[chunk.slot % SIGHT_SLOTS] = chunk.entries;
        for (var i = chunk.faces.size(); i < chunk.entries.size(); i++) {
            var entry = chunk.entries[i];
            var shape = entry[ENTRY_FACE] as Shape;
            shape.entries.add(entry);
            wear(entry);
        }
        lights.meet(chunk);
        fresh = true;
        mStale = [0, 0, 0] as Array<Number>;
    }

    // A fire is lit, or all are out that were.
    function kindle(x as Numeric, y as Numeric, size as Numeric) as Void {
        lights.add(x, y, 1.0, size);
        relight();
    }

    private function relight() as Void {
        for (var i = 0; i < mChunks.size(); i++) { lights.visit(mChunks[i]); }
    }

    // Lets go of everything, or the faces and their entries would hold on to each other and all their pictures.
    function close() as Void {
        while (mChunks.size() > 0) { drop(mChunks[0]); }
    }

    // Lets go of a chunk. The list of what is seen may still have some of it until it is made again.
    function drop(chunk as Chunk) as Void {
        mChunks.remove(chunk);
        lights.leave(chunk);
        mTables[chunk.slot % SIGHT_SLOTS] = null;
        mStale = [0, 0, 0] as Array<Number>;
        mOrder = [] as Array<Number>;
        torn = true;
        for (var i = chunk.faces.size(); i < chunk.entries.size(); i++) {
            var shape = chunk.entries[i][ENTRY_FACE] as Shape;
            shape.entries.remove(chunk.entries[i]);
        }
        for (var i = 0; i < chunk.things.size(); i++) {
            var own = chunk.things[i];
            for (var k = 0; k < own.size(); k++) {
                var face = own[k];
                face.gone = true;
                if (face.large != null) {
                    face.large = null;
                    bytes -= face.bytes();
                    mLarge.remove(face);
                }
                if (face.small.size() > 0) {
                    fold(face);
                } else {
                    dress(face);
                }
                if (wanted == face) { wanted = null; }
                // They hold each other, so neither would ever be freed.
                face.entry = null;
            }
        }
    }

    // How many shapes, walls and slopes were on the last list.
    function seen() as String {
        var many = [0, 0, 0] as Array<Number>;
        for (var i = 0; i < mList.size(); i++) {
            var kind = mList[i][ENTRY_KIND] as Number;
            var which = kind >= 0 ? 0 : kind == WALL || kind == WALL_BOTH ? 1 : 2;
            many[which] += 1;
        }
        return many[0] + "/" + many[1] + "/" + many[2];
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

    // Puts a face's best pictures in its entry, or a shape's in the entries of all that look like it.
    private function dress(face as Face) as Void {
        var entry = face.entry;
        if (entry != null) {
            var pieces = face.large;
            if (pieces == null) { pieces = face.small; }
            entry[ENTRY_PIECES] = pieces;
            entry[ENTRY_STAMP] = face.smallStamp;
            if (pieces.size() > 0) {
                entry[ENTRY_WIDE] = pieces[0].getWidth();
                entry[ENTRY_HIGH] = pieces[0].getHeight();
            }
            return;
        }
        if (!(face instanceof Shape)) { return; }
        for (var i = 0; i < face.entries.size(); i++) { wear(face.entries[i]); }
    }

    private function wear(entry as Entry) as Void {
        var shape = entry[ENTRY_FACE] as Shape;
        var pieces = shape.large;
        if (pieces == null) { pieces = shape.small; }
        entry[ENTRY_STAMP] = shape.smallStamp;
        if (pieces.size() == 0 || shape.hours & (1 << mShop.hour) == 0) {
            entry[ENTRY_PICTURE] = null;
            return;
        }
        var picture = pieces[0];
        var high = picture.getHeight();
        entry[ENTRY_KIND] = (entry[ENTRY_PACKED] as Number) | high | (picture.getWidth() << 8);
        entry[ENTRY_METRES] = (entry[ENTRY_TALL] as Float) / high;
        entry[ENTRY_PICTURE] = picture;
    }

    // Takes a face's pictures at half size.
    function hold(face as Face, pieces as Array<Picture>) as Void {
        if (face.gone) { return; }
        if (face.small.size() == 0) { mSmalls.add(face); }
        mSmallBytes -= face.smallBytes();
        face.small = pieces;
        mSmallBytes += face.smallBytes();
        face.smallStamp = mShop.stamp;
        dress(face);
        if (mSmallBytes <= SMALL_BYTES) { return; }
        for (var i = 0; i < mList.size(); i++) {
            var listed = mList[i][ENTRY_FACE] as Face;
            listed.seen = mFrame;
        }
        while (mSmallBytes > SMALL_BYTES) {
            var worst = mSmalls[0];
            for (var i = 1; i < mSmalls.size(); i++) { if (mSmalls[i].seen < worst.seen) { worst = mSmalls[i]; } }
            if (worst.seen == mFrame) { return; }
            fold(worst);
        }
    }

    private function fold(face as Face) as Void {
        mSmallBytes -= face.smallBytes();
        face.small = NO_PICTURES;
        face.smallStamp = 0;
        mSmalls.remove(face);
        dress(face);
    }

    // Takes a face's full-size pictures, and lets go of others' when they get too many.
    function keep(face as Face, pieces as Array<Picture>) as Void {
        if (face.gone) { return; }
        if (face.large == null) {
            bytes += face.bytes();
            mLarge.add(face);
        }
        face.large = pieces;
        dress(face);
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
            dress(worst);
            bytes -= worst.bytes();
            mLarge.remove(worst);
            if (most < NOT_SEEN) { mReach = most * 0.95; }
        }
    }

    // Something that isn't painted yet, or still has an earlier hour's light.
    // Of what there is no room for, or what isn't in view as the eyes open, it says nothing.
    function stale(opening as Boolean) as Face? {
        var stamp = mShop.stamp;
        for (var i = 0; i < shapes.size(); i++) { if (shapes[i].smallStamp != stamp && !shapes[i].oneSided) { return shapes[i]; } }
        if (mSmallBytes > (opening && listed() ? SMALL_BYTES / 2 : SMALL_BYTES * 3 / 4)) { return null; }
        for (; mStale[0] < mChunks.size(); mStale[0]++) {
            var things = mChunks[mStale[0]].things;
            for (; mStale[1] < things.size(); mStale[1]++) {
                var own = things[mStale[1]];
                for (; mStale[2] < own.size(); mStale[2]++) { if (own[mStale[2]].smallStamp != mShop.stamp) { return own[mStale[2]]; } }
                mStale[2] = 0;
            }
            mStale[1] = 0;
        }
        for (var i = 0; i < shapes.size(); i++) { if (shapes[i].smallStamp != stamp) { return shapes[i]; } }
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
        if (lights.quench()) { relight(); }
        for (var i = 0; i < mLarge.size(); i++) {
            mLarge[i].large = null;
            dress(mLarge[i]);
        }
        mLarge = [];
        bytes = 0;
        for (var i = 0; i < shapes.size(); i++) { if (shapes[i].hours != ALL_HOURS) { dress(shapes[i]); } }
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
        if (recall(eye)) { return; }
        sort(eye, lead);
        pick(eye);
    }

    // Whether what is seen of this world is baked at all, and then whether it is from here.
    function listed() as Boolean {
        return mSights != null;
    }

    function knows(eye as Eye) as Boolean {
        var sights = mSights;
        return sights != null && sights.spot(eye) != NO_SIGHT;
    }

    // Whether the camera sees something else than when that was listed last.
    function moved(eye as Eye) as Boolean {
        return (mSights as Sights).spot(eye) != mSpot;
    }

    function prepare(eye as Eye) as Void {
        var sights = mSights;
        if (sights != null) { sights.prepare(eye); }
    }

    // Lists what art/sights.py found is seen from here. False when it doesn't say.
    function recall(eye as Eye) as Boolean {
        var sights = mSights;
        if (sights == null) { return false; }
        var spot = sights.spot(eye);
        var row = spot == NO_SIGHT ? null : sights.list(spot);
        mSpot = spot;
        if (row == null) { return false; }
        begin(eye);
        torn = false;
        var bit = 1 << (spot % SIGHT_WAYS);
        var stamp = mShop.stamp;
        var out = [] as Array<Entry>;
        var tables = mTables;
        var count = row.size();
        for (var n = 0; n < count; n++) {
            var sight = row[n];
            if (sight & bit == 0) { continue; }
            var table = tables[sight >> 23 & 31];
            if (table == null) { continue; }
            var entry = table[sight >> 16 & 127];
            if (sight >= SIGHT_NEAR) {
                if (!near(entry, sight, eye)) { continue; }
            } else if (entry[ENTRY_STAMP] != stamp) {
                // Nothing is as far off as this. It only keeps the order.
                want(entry[ENTRY_FACE] as Face, false, LARGE_REACH + count - n);
                mDull.add(entry[ENTRY_FACE] as Face);
            }
            out.add(entry);
        }
        mList = out;
        fresh = mArriving;
        return true;
    }

    // Whether something shows that is near or belongs to a group. Asks for the pictures it lacks.
    private function near(entry as Entry, sight as Number, eye as Eye) as Boolean {
        var face = entry[ENTRY_FACE] as Face;
        var dx = (entry[ENTRY_EAST] as Float) - eye.x;
        var dy = (entry[ENTRY_NORTH] as Float) - eye.y;
        var far = Math.sqrt(dx * dx + dy * dy).toFloat();
        if (sight >= SIGHT_GROUPED) {
            var group = entry[ENTRY_GROUP] as Number;
            if (group < 0 && mNear[-group - 1] == GROUP_NEAR) { return false; }
            if (group > 0 && mNear[group - 1] != GROUP_NEAR) {
                if (mNear[group - 1] == GROUP_COMING) {
                    // Or the pictures of a group that is coming would push each other out for ever.
                    face.seen = mFrame;
                    if (face.small.size() == 0) {
                        want(face, false, far);
                        mDull.add(face);
                        mUnready[group - 1] = true;
                    }
                }
                return false;
            }
        }
        var radius = entry[ENTRY_RADIUS] as Float;
        // The camera is inside it, or brushes past it.
        if (face.whole) {
            if (radius < IN_THE_WAY && far < radius * 0.6 + CLOSEST) { return false; }
        } else {
            if (radius < POST_RADIUS && far < radius + CLOSEST) { return false; }
            far -= radius;
        }
        pictures(face, far);
        return true;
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
        order.sort(null);
        mOrder = order;
    }

    // Starts a new list: which groups are near, and nothing wanted yet.
    private function begin(eye as Eye) as Void {
        mFrame++;
        fresh = false;
        mWantedFar = NOT_SEEN;
        wanted = null;
        if (mReach < LARGE_REACH) { mReach += 0.06; }
        mDull = [] as Array<Face>;
        mArriving = false;
        for (var i = 0; i < mGroups.size(); i++) {
            var group = mGroups[i];
            var dx = group[0] - eye.x;
            var dy = group[1] - eye.y;
            var far = dx * dx + dy * dy;
            if (far >= group[3]) {
                mNear[i] = GROUP_FAR;
                mUnready[i] = false;
                continue;
            }
            far = Math.sqrt(far) - group[2];
            if (far > (mNear[i] == GROUP_NEAR ? GROUP_SLACK : 0)) {
                mNear[i] = GROUP_COMING;
            } else if (mNear[i] == GROUP_COMING && !mUnready[i]) {
                mNear[i] = GROUP_NEAR;
            } else if (mNear[i] != GROUP_NEAR) {
                mNear[i] = GROUP_COMING;
                mArriving = true;
            }
            mUnready[i] = false;
        }
    }

    // The second half: the faces of what was sorted.
    function pick(eye as Eye) as Void {
        begin(eye);
        var s = Math.sin(eye.heading + mLead).toFloat();
        var c = Math.cos(eye.heading + mLead).toFloat();
        var slope = LIST_SLOPE + mLead.abs();
        var x = eye.x;
        var y = eye.y;
        var z = eye.z;
        var chunks = mChunks;
        var order = mOrder;
        var out = [] as Array<Entry>;
        for (var k = order.size() - 1; k >= 0; k--) {
            var i = order[k] % SORT_EACH;
            var far = order[k] / SORT_BY / PLACE_UNIT;
            var which = order[k] / SORT_EACH % SORT_EACH;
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
                    if (!face.both && g.size() > 0 && g[0] * x + g[1] * y + g[2] * z < g[3]) { continue; }
                    if (g.size() != WALL_SIZE) {
                        pictures(face, far);
                        out.add(face.entry as Entry);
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
                    pictures(face, far);
                    out.add(face.entry as Entry);
                }
            } else {
                var entry = chunk.entries[chunk.faces.size() + i - things];
                var shape = entry[ENTRY_FACE] as Shape;
                if (far > shape.until && entry[ENTRY_RAISED] == 0) { continue; }
                // Many stand about of the same shape, and near ones want better pictures.
                if (shape.seen != mFrame || far < LARGE_REACH) { pictures(shape, far); }
                out.add(entry);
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

    // Who the camera sees, nearest first: a number each that ends in which of the actors it is and then where on mCast their
    // place on the screen is. That is how far ahead they are, how far to the right and half their width.
    private var mSeen as Array<Number> = [] as Array<Number>;
    private var mCast as Array<Float> = [] as Array<Float>;
    // How far off the farthest is who isn't drawn yet, or -1.
    private var mWaits as Float = -1.0;

    // Those who may be in view for the next few frames, by their places in `actors`.
    private var mAbout as Array<Number> = [] as Array<Number>;
    private var mAboutOf as Array<Actor>?;
    private var mAboutMany as Number = 0;
    private var mAboutIn as Number = 0;

    private function lookAbout(x as Float, y as Float, s as Float, c as Float) as Void {
        var cast = actors;
        mAboutIn = ABOUT_EVERY;
        mAboutOf = cast;
        mAboutMany = cast.size();
        var out = [] as Array<Number>;
        for (var i = mAboutMany - 1; i >= 0; i--) {
            var one = cast[i];
            var dx = one.x - x;
            var dy = one.y - y;
            var ahead = dx * s + dy * c + ABOUT_SPARE;
            if (ahead < 0 || ahead > ACTOR_REACH + 2 * ABOUT_SPARE) { continue; }
            var aside = dx * c - dy * s;
            var edge = ahead * ABOUT_SLOPE + ABOUT_SPARE;
            if (aside < edge && aside > -edge) { out.add(i); }
        }
        mAbout = out;
    }

    private function muster(x as Float, y as Float, s as Float, c as Float, clear as Float, clearLeft as Float, clearRight as Float) as Void {
        var cast = actors;
        mAboutIn--;
        if (mAboutIn < 0 || mAboutOf != cast || mAboutMany != cast.size()) { lookAbout(x, y, s, c); }
        var about = mAbout;
        var middle = mWidth / 2;
        var order = [] as Array<Number>;
        var places = [] as Array<Float>;
        for (var k = about.size() - 1; k >= 0; k--) {
            var i = about[k];
            var one = cast[i];
            var dx = one.x - x;
            var dy = one.y - y;
            var ahead = dx * s + dy * c;
            if (ahead < 0.6 || ahead > ACTOR_REACH) { continue; }
            var aside = dx * c - dy * s;
            var edge = ahead * VIEW_SLOPE + 1;
            if (aside > edge || aside < -edge) { continue; }
            var metre = FOCAL / ahead;
            aside = middle + aside * metre;
            metre *= ACTOR_HALF;
            if (ahead < clear && aside + metre > clearLeft && aside - metre < clearRight) { continue; }
            order.add(((ahead * PLACE_UNIT * PLACE_UNIT).toNumber() << ACTOR_BITS | i) << ACTOR_BITS | order.size());
            places.addAll([ahead, aside, metre] as Array<Float>);
        }
        order.sort(null);
        mSeen = order;
        mCast = places;
        mWaits = order.size() == 0 ? -1.0 : places[(order[order.size() - 1] & ((1 << ACTOR_BITS) - 1)) * 3];
    }

    // Draws who is behind something, before it covers them. It goes from one end to the other, and `from` is the first who
    // isn't drawn yet. Returns the next who isn't.
    private function pass(dc as Graphics.Dc, eye as Eye, fx as Fx, from as Number, ahead as Float, aside as Float, last as Float, asideLast as Float) as Number {
        var cast = mCast;
        var seen = mSeen;
        var count = seen.size();
        var middle = mWidth / 2;
        var next = from;
        for (var i = from; i < count; i++) {
            var at = (seen[count - 1 - i] & ((1 << ACTOR_BITS) - 1)) * 3;
            var far = cast[at];
            if (far < ahead && far < last) { break; }
            // Something much farther off may still come, but not something this much.
            if (far > ahead + OUT_OF_ORDER && far > last + OUT_OF_ORDER) {
                next = i + 1;
                continue;
            }
            var across = cast[at + 1];
            var half = cast[at + 2];
            var left = middle + aside * FOCAL / (ahead < CLOSEST ? CLOSEST : ahead);
            var right = middle + asideLast * FOCAL / (last < CLOSEST ? CLOSEST : last);
            if ((left > across + half && right > across + half) || (left < across - half && right < across - half)) { continue; }
            if (far < ahead || far < last) {
                // Which side of the line between its ends they are on, against the camera's.
                var wide = asideLast - aside;
                var deep = last - ahead;
                var side = (across - middle) * far / FOCAL - aside;
                if ((wide * (far - ahead) - deep * side) * (deep * aside - wide * ahead) > 0) { continue; }
            }
            next = i + 1;
        }
        if (next > from) {
            people(dc, eye, fx, from, next);
            mWaits = next < count ? cast[(seen[count - 1 - next] & ((1 << ACTOR_BITS) - 1)) * 3] : -1.0;
        }
        return next;
    }

    // Paints somebody once more, if they were among the first so many.
    private function again(dc as Graphics.Dc, eye as Eye, fx as Fx, who as Actor, many as Number) as Void {
        var last = mSeen.size() - 1;
        for (var i = 0; i < many; i++) {
            if (actors[mSeen[last - i] >> ACTOR_BITS & ((1 << ACTOR_BITS) - 1)] == who) { people(dc, eye, fx, i, i + 1); }
        }
    }

    private function people(dc as Graphics.Dc, eye as Eye, fx as Fx, from as Number, to as Number) as Void {
        var seen = mSeen;
        var last = seen.size() - 1;
        var cast = mCast;
        for (var i = from; i < to; i++) {
            var who = seen[last - i];
            var at = (who & ((1 << ACTOR_BITS) - 1)) * 3;
            var ahead = cast[at];
            actors[who >> ACTOR_BITS & ((1 << ACTOR_BITS) - 1)].paint(dc, eye, fx, cast[at + 1], FOCAL / ahead, ahead);
        }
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
        var look;
        var list = mList;
        var burning = mShop.lamps > GLOW_FROM;
        // How far off the hero is, less a little, and where on the screen they begin and end.
        var clear = 0.0;
        var clearLeft = 0.0;
        var clearRight = 0.0;
        var lit = lights.on;
        var looks = lights.looks;
        // For whatever no fire lights.
        var usual = lit ? looks[0] : mLook;
        var flicker = lights.flicker;
        // The lamp that the hero carries, by how far ahead and to the right it is.
        var lamp = lit && lights.carried && hero != null ? 1 / (LAMP_REACH * LAMP_REACH) : 0.0;
        var lampAhead = 0.0;
        var lampAside = 0.0;
        if (hero != null) {
            var ahead = (hero.x - x) * s + (hero.y - y) * c;
            var aside = (hero.x - x) * c - (hero.y - y) * s;
            clear = ahead - HERO_BEFORE;
            lampAhead = ahead;
            lampAside = aside;
            clearLeft = middle + (aside - HERO_CLEAR) * FOCAL / ahead;
            clearRight = middle + (aside + HERO_CLEAR) * FOCAL / ahead;
        }
        muster(x, y, s, c, clear, clearLeft, clearRight);
        var met = 0;
        var crowd = mSeen.size();
        var waits = mWaits;
        var count = list.size();
        for (var i = 0; i < count; i++) {
            var entry = list[i];
            var kind = entry[ENTRY_KIND] as Number;
            if (kind >= 0) {
                var dx = (entry[ENTRY_X] as Float) - x;
                var dy = (entry[ENTRY_Y] as Float) - y;
                var ahead = dx * s + dy * c;
                if (ahead < 0.6) { continue; }
                var metre = FOCAL / ahead;
                var aside = dx * c - dy * s;
                var across = middle + aside * metre;
                var scale = (entry[ENTRY_METRES] as Float) * metre;
                var half = (kind >> 8 & 255) * scale / 2;
                var left = across - half;
                if (left > width || across < -half) { continue; }
                var picture = entry[ENTRY_PICTURE] as Picture?;
                if (picture == null || (ahead < clear && half < NARROW / 2 * metre && across + half > clearLeft && left < clearRight)) { continue; }
                if (ahead < waits) {
                    half /= metre;
                    met = pass(dc, eye, fx, met, ahead, aside - half, ahead, aside + half);
                    waits = mWaits;
                }
                var above = z + LIFT_LEAST - (kind >> 21 & 511) / LIFT_UNIT;
                var foot = horizon + above * metre;
                var high = kind & 255;
                var down = scale;
                // Farther off, that its foot reaches forward is less than a pixel.
                if (ahead < FOOT_AWAY) {
                    var reach = (kind >> 16 & 31) / FOOT_UNIT;
                    if (reach > 0 && ahead > reach + 1) { down += (horizon + above * FOCAL / (ahead - reach) - foot) / high; }
                }
                var fire = lit ? entry[ENTRY_WARM] as Number : 0;
                look = usual;
                if (fire >= FLICKERS || (lamp > 0 && ahead < LAMP_ENDS)) {
                    var warm = fire < FLICKERS ? 0.0 : flicker[fire & (FLICKERS - 1)] * (fire >> FLICKER_BITS);
                    if (lamp > 0 && ahead < LAMP_ENDS) {
                        var off = ahead - lampAhead;
                        var off2 = aside - lampAside;
                        off = 1 - (off * off + off2 * off2) * lamp;
                        if (off > 0) { warm += off * LAMP_WARMTH; }
                    }
                    look = looks[warm > WARMTHS ? WARMTHS : warm.toNumber()];
                }
                matrix.setToScale(scale, down);
                dc.drawBitmap2(left, foot - scale * high, picture, look);
                if (burning && kind >= GLOWS) {
                    var shape = entry[ENTRY_FACE] as Shape;
                    if (lit && ahead < POOL_AWAY && shape.glowWide > POOL_LEAST) { fx.pool(dc, across, foot, shape.glowWide * 2.2 * metre * flicker[(entry[ENTRY_WARM] as Number) & (FLICKERS - 1)]); }
                    fx.glow(dc, across, foot - shape.glowHigh * metre, shape.glowWide * metre * (lit ? flicker[(entry[ENTRY_WARM] as Number) & (FLICKERS - 1)] : 1));
                }
                continue;
            }
            var px = (entry[ENTRY_X] as Float) - x;
            var py = (entry[ENTRY_Y] as Float) - y;
            var ahead = px * s + py * c;
            var aside = px * c - py * s;
            if (kind == SLOPE || kind == SLOPE_BOTH) {
                var g = (entry[ENTRY_FACE] as Face).shape;
                if (kind == SLOPE && g[0] * x + g[1] * y + g[2] * z < g[3]) { continue; }
                // The hero stands on its front, as the camera does, so it can't hide them.
                var on = hero != null && g[0] * hero.x + g[1] * hero.y + g[2] * (hero.z + STANDS_ON) >= g[3];
                if (!on && ahead < waits) {
                    var half = entry[ENTRY_TALL] as Float;
                    met = pass(dc, eye, fx, met, ahead, aside - half, ahead, aside + half);
                    waits = mWaits;
                }
                if (!on && ahead < clear && ahead > CLOSEST) {
                    var half = (entry[ENTRY_TALL] as Float) * FOCAL / ahead;
                    var across = middle + aside * FOCAL / ahead;
                    if ((buried || half * ahead < NARROW / 2 * FOCAL) && across + half > clearLeft && across - half < clearRight) { continue; }
                }
                var pieces = entry[ENTRY_PIECES] as Array<Picture>;
                if (pieces.size() == 0) { continue; }
                var fire = lit ? entry[ENTRY_WARM] as Number : 0;
                look = usual;
                if (fire >= FLICKERS || (lamp > 0 && ahead < LAMP_ENDS)) {
                    var warm = fire < FLICKERS ? 0.0 : flicker[fire & (FLICKERS - 1)] * (fire >> FLICKER_BITS);
                    if (lamp > 0 && ahead < LAMP_ENDS) {
                        var off = ahead - lampAhead;
                        var off2 = aside - lampAside;
                        off = 1 - (off * off + off2 * off2) * lamp;
                        if (off > 0) { warm += off * LAMP_WARMTH; }
                    }
                    look = looks[warm > WARMTHS ? WARMTHS : warm.toNumber()];
                }
                drawSlope(dc, look, on, g, pieces, entry[ENTRY_WIDE] as Number, entry[ENTRY_HIGH] as Number, x, y, z, s, c, horizon, width);
                // Whatever was nearer than the hero and listed before this has had them painted already.
                if (on && met > 0) { again(dc, eye, fx, hero as Actor, met); }
                continue;
            }
            px = entry[ENTRY_RIGHT] as Float;
            py = entry[ENTRY_UP] as Float;
            var aheadRight = px * s + py * c;
            var asideRight = px * c - py * s;
            var last = ahead + aheadRight;
            if (kind == WALL && asideRight * ahead <= aside * aheadRight) { continue; }
            if (ahead < BRUSH || last < BRUSH) {
                if (ahead < CLOSEST && last < CLOSEST) { continue; }
                // A post this near would fill the screen.
                if (aheadRight * aheadRight + asideRight * asideRight < NARROW * NARROW) { continue; }
            } else if ((aside > ahead * VIEW_SLOPE && aside + asideRight > last * VIEW_SLOPE) || (aside < -ahead * VIEW_SLOPE && aside + asideRight < -last * VIEW_SLOPE)) {
                continue;
            }
            if (ahead < clear && last < clear && covers(aside, ahead, aside + asideRight, last, clearLeft, clearRight)) { continue; }
            if (ahead < waits || last < waits) {
                met = pass(dc, eye, fx, met, ahead, aside, last, aside + asideRight);
                waits = mWaits;
            }
            var drop = z - (entry[ENTRY_Z] as Float);
            var tall = entry[ENTRY_TALL] as Float;
            var pieces = entry[ENTRY_PIECES] as Array<Picture>;
            var columns = pieces.size() / 2;
            var wide = entry[ENTRY_WIDE] as Number;
            var high = entry[ENTRY_HIGH] as Number;
            // It isn't painted yet.
            if (columns == 0) { continue; }
            var fire = lit ? entry[ENTRY_WARM] as Number : 0;
            look = usual;
            if (fire >= FLICKERS || (lamp > 0 && ahead + aheadRight / 2 < LAMP_ENDS)) {
                var warm = fire < FLICKERS ? 0.0 : flicker[fire & (FLICKERS - 1)] * (fire >> FLICKER_BITS);
                if (lamp > 0 && ahead + aheadRight / 2 < LAMP_ENDS) {
                    var off = ahead + aheadRight / 2 - lampAhead;
                    var off2 = aside + asideRight / 2 - lampAside;
                    off = 1 - (off * off + off2 * off2) * lamp;
                    if (off > 0) { warm += off * LAMP_WARMTH; }
                }
                look = looks[warm > WARMTHS ? WARMTHS : warm.toNumber()];
            }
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
        people(dc, eye, fx, met, crowd);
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

    // A roof, a counter or anything else that isn't upright. Somebody may be `on` it.
    private function drawSlope(dc as Graphics.Dc, look as Look, on as Boolean, g as Array<Float>, pieces as Array<Picture>, wide as Number, high as Number, x as Float, y as Float, z as Float, s as Float, c as Float, horizon as Float, width as Number) as Void {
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
            if (!on && (ahead < BRUSH || last < BRUSH || ahead + aheadDown < BRUSH || last + aheadDown < BRUSH)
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
                    drawCut(dc, look, pieces[2 * k], [top, topRight, foot] as Array<Corner>, wide, high, cut, horizon);
                    drawCut(dc, look, pieces[2 * k + 1], [footRight, foot, topRight] as Array<Corner>, -wide, -high, cut, horizon);
                }
                top = topRight;
                foot = footRight;
            }
            return;
        }
        var matrix = mMatrix;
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
    private function drawCut(dc as Graphics.Dc, look as Look, picture as Picture, corners as Array<Corner>, wide as Number, high as Number, cut as Float, horizon as Float) as Void {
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
            lay(dc, look, picture, spots, wide, high);
            // The first corner's edge goes on top: what then shows inside the slope is the seam, not the slope's rim.
            spots[last] = kept;
            spots[gone] = other;
            lay(dc, look, picture, spots, wide, high);
            spots[gone] = one;
        } else if (seen.size() == 1) {
            for (var i = 0; i < 3; i++) {
                if (i != first) { spots[i] = beyond(corners[first], spots[first], corners[i], cut); }
            }
        }
        lay(dc, look, picture, spots, wide, high);
    }

    // Where an edge goes that leaves the screen: on in its own direction from the corner that shows, for as long as
    // puts the point at `cut` where it belongs. It never divides by the hidden corner's distance, which can be 0 or less.
    private function beyond(from as Corner, spot as Spot, to as Corner, cut as Float) as Spot {
        var metre = FOCAL / cut;
        var part = to[1] / from[1];
        return [spot[0] + (to[0] - from[0] * part) * metre, spot[1] + (to[2] - from[2] * part) * metre] as Spot;
    }

    // Shears a triangle's picture to these corners. The lower right one is measured from its own corner, backwards.
    private function lay(dc as Graphics.Dc, look as Look, picture as Picture, spots as Array<Spot>, wide as Number, high as Number) as Void {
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
        dc.drawBitmap2(0, 0, picture, look);
    }
}
