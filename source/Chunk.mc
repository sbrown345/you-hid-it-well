import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

// A square of the world: what stands in it, and which paints its floor has.
class Chunk {
    // Its number in what art/sights.py bakes: 0 for the landmarks', else one more than its place in the world.
    var slot as Number;
    // Its middle, and how far from there anything in it reaches.
    var x as Float;
    var y as Float;
    var reach as Float;
    // The page of light that its floor is on, and where its corner is there.
    var light as Array<Number> = [] as Array<Number>;
    // The paints of its floor's pieces and tiles, -1 where there is none, and whether nothing shows through a tile.
    var floor as Array<Number> = [] as Array<Number>;
    var tiles as Array<Number> = [] as Array<Number>;
    var solid as ByteArray = []b;
    // Where each thing and then each sprite stands, packed by Town.
    var places as Array<Number> = [] as Array<Number>;
    var things as Array<Array<Face>> = [] as Array<Array<Face>>;
    // The same faces, one after another.
    var faces as Array<Face> = [] as Array<Face>;
    // The thing whose distance says which of this one's faces are left out. The parts of an arch change to its simple picture together.
    var heads as Array<Number> = [] as Array<Number>;
    // By place, as in places: the group it shows with while that is near, or if negative while it is far, or 0.
    var groups as Array<Number> = [] as Array<Number>;
    // What Town draws of each face, and then of each sprite.
    var entries as Array<Entry> = [] as Array<Entry>;
    // How much the fires that always burn light each entry (art/bake.py), or null where none do.
    var warm as ByteArray?;
    private var mThings as Array<Array>;
    private var mStanding as Array<Array<Numeric>>;
    private var mNext as Number = 0;

    function initialize(id as ResourceId, which as Number) {
        slot = which;
        var book = WatchUi.loadResource(id) as Dictionary;
        var at = book["at"] as Array<Numeric>;
        x = at[0].toFloat();
        y = at[1].toFloat();
        reach = at[2].toFloat();
        mThings = book["things"] as Array<Array>;
        mStanding = book["standing"] as Array<Array<Numeric>>;
        if (book.hasKey("warm")) { warm = bytesOf(book["warm"] as Array<Number>); }
        if (book.hasKey("light")) {
            light = book["light"] as Array<Number>;
            floor = book["floor"] as Array<Number>;
            tiles = book["tiles"] as Array<Number>;
            solid = bytesOf(book["solid"] as Array<Number>);
        }
    }

    // Sets up one more thing, or all the sprites at the end. False when there is no more to do.
    private function bytesOf(numbers as Array<Number>) as ByteArray {
        var out = new [numbers.size()]b;
        for (var i = 0; i < numbers.size(); i++) { out[i] = numbers[i]; }
        return out;
    }

    // `listed` says that what is seen of the world is baked.
    function grow(shapes as Array<Shape>, listed as Boolean) as Boolean {
        if (mNext > mThings.size()) { return false; }
        if (mNext == mThings.size()) {
            mNext++;
            for (var i = 0; i < mStanding.size(); i++) {
                var at = mStanding[i];
                var shape = shapes[at[0] as Number];
                var packed = (shape.foot * FOOT_UNIT + 0.5).toNumber() << 16 | ((at[4] + LIFT_LEAST) * LIFT_UNIT + 0.5).toNumber() << 21;
                var east = at[1].toFloat();
                var north = at[2].toFloat();
                var radius = (shape.metresWide * at[3] / 2).toFloat();
                entries.add([0, east, north, 0.0, null, shape.glowWide > 0 ? packed | GLOWS : packed, 0, (shape.metresHigh * at[3]).toFloat(), at[4] < RAISED ? 0 : 1, 0, 0, shape, at[5] as Number, east, north, radius, 0] as Entry);
                put(at[1], at[2], radius);
                groups.add(at[5] as Number);
            }
            var warm = self.warm;
            if (warm != null) { for (var i = 0; i < entries.size(); i++) { entries[i][ENTRY_WARM] = warm[i]; } }
            mThings = [];
            mStanding = [];
            mNext = 1;
            return false;
        }
        var thing = mThings[mNext];
        mNext++;
        put(thing[0] as Numeric, thing[1] as Numeric, thing[2] as Numeric);
        var own = [] as Array<Face>;
        var list = thing[3] as Array<Array<Number>>;
        for (var k = 0; k < list.size(); k++) {
            var f = list[k];
            var face = new Face(f[0], f[1], f[2], f[3], f[4] % 2 == 1, f.slice(5, 10), plane(f.slice(10, 19) as Array<Float>), false, f[19]);
            face.solid = f[4] >= 2;
            face.entry = entry(face, thing);
            if (listed && face.shape.size() == WALL_SIZE) { face.shape = NO_SHAPE; }
            entries.add(face.entry as Entry);
            own.add(face);
            faces.add(face);
        }
        things.add(own);
        heads.add(thing[4] as Number);
        groups.add(thing[5] as Number);
        return true;
    }

    private function entry(face as Face, thing as Array) as Entry {
        var g = face.shape;
        var out = [0, g[4], g[5], face.small, 0, 0, g[6], g[9], g[7], g[8], 0, face, thing[5] as Number, (thing[0] as Numeric).toFloat(), (thing[1] as Numeric).toFloat(), (thing[2] as Numeric).toFloat(), 0] as Entry;
        if (g.size() == WALL_SIZE) {
            out[ENTRY_KIND] = face.both ? WALL_BOTH : WALL;
        } else {
            // Its middle and half of its longer diagonal stand for it.
            out[ENTRY_KIND] = face.both ? SLOPE_BOTH : SLOPE;
            out[ENTRY_X] = g[4] + (g[7] + g[10]) / 2;
            out[ENTRY_Y] = g[5] + (g[8] + g[11]) / 2;
            out[ENTRY_TALL] = (Math.sqrt(g[7] * g[7] + g[8] * g[8] + g[10] * g[10] + g[11] * g[11]) / 2).toFloat();
        }
        return out;
    }

    private function put(east as Numeric, north as Numeric, radius as Numeric) as Void {
        places.add(((east - x + PLACE_HALF) * PLACE_UNIT).toNumber() | ((north - y + PLACE_HALF) * PLACE_UNIT).toNumber() << 11 | (radius * PLACE_UNIT + 1).toNumber() << 22);
    }

    private function plane(at as Array<Float>) as Array<Float> {
        var nx = at[5] * at[7] - at[4] * at[8];
        var ny = at[3] * at[8] - at[5] * at[6];
        var nz = at[4] * at[6] - at[3] * at[7];
        var long = Math.sqrt(nx * nx + ny * ny + nz * nz).toFloat();
        nx /= long;
        ny /= long;
        nz /= long;
        var out = [nx, ny, nz, nx * at[0] + ny * at[1] + nz * at[2], at[0], at[1], at[2], at[3], at[4]] as Array<Float>;
        if (at[5].abs() + at[6].abs() + at[7].abs() < 0.001) { return out.add(-at[8]); }
        return out.addAll([at[5], at[6], at[7], at[8]] as Array<Float>);
    }
}
