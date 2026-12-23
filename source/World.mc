import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.StringUtil;
import Toybox.WatchUi;

typedef Picture as Graphics.BufferedBitmap;
typedef Six as [Float, Float, Float, Float, Float, Float];
typedef Look as { :transform as Graphics.AffineTransform, :tintColor as Graphics.ColorType, :filterMode as Graphics.FilterMode };

const FULL_TURN = 6.2831855;
const HALF_TURN = 3.1415927;
const HOURS = 5;
const LAST_HOUR = 4;
const EYE_ABOVE = 2.1;

function newPicture(width as Number, height as Number) as Picture {
    return Graphics.createBufferedBitmap({:width => width, :height => height, :alphaBlending => Graphics.ALPHA_BLENDING_PARTIAL}).get() as Picture;
}

function clean(dc as Graphics.Dc) as Void {
    dc.setColor(Graphics.COLOR_TRANSPARENT, Graphics.COLOR_TRANSPARENT);
    dc.clear();
}

function unpack(text as String) as ByteArray {
    return StringUtil.convertEncodedString(text, {
        :fromRepresentation => StringUtil.REPRESENTATION_STRING_BASE64,
        :toRepresentation => StringUtil.REPRESENTATION_BYTE_ARRAY
    }) as ByteArray;
}

function within(angle as Numeric) as Float {
    while (angle > HALF_TURN) { angle -= FULL_TURN; }
    while (angle < -HALF_TURN) { angle += FULL_TURN; }
    return angle.toFloat();
}

// As much graphics memory as a world ever takes.
const ROOM_SIDE = 800;
const ROOM_PICTURES = 5;

// Throws when there isn't room for all of a world. In a pool that is nearly full a bitmap can fail to decode after
// onUpdate, and then nothing can catch it (seen in Garmin's simulator).
function checkRoom() as Void {
    var all = [] as Array<Picture>;
    for (var i = 0; i < ROOM_PICTURES; i++) { all.add(newPicture(ROOM_SIDE, ROOM_SIDE)); }
}

// Higher than anyone can fly, so that nobody leaves the map.
const OUTSIDE = 15.0;

class World {
    var name as String;
    var shop as Shop;
    var floor as Floor;
    var sky as Sky;
    var town as Town;
    var width as Number;
    var height as Number;
    private var mGround as ByteArray;
    private var mRoomy as ByteArray;

    function initialize(which as String, wide as Number, tall as Number, hour as Number) {
        name = which;
        width = wide;
        height = tall;
        var kit = $.worldKit(which);
        var book = WatchUi.loadResource(kit[0] as ResourceId) as Dictionary;
        mGround = unpack(book["ground"] as String);
        mRoomy = unpack(book["roomy"] as String);
        shop = new Shop(book, kit[1] as Array<ResourceId>, kit[2] as Array<ResourceId>, hour);
        floor = new Floor(wide, tall, shop, book, $.under(which), $.softOf(which));
        sky = new Sky(wide, tall, shop);
        town = new Town(wide, tall, shop, book);
        shop.stock(floor, sky, town);
    }

    function ground(x as Float, y as Float) as Float {
        return look(mGround, x, y, OUTSIDE);
    }

    // How high the camera has to be here, with some room around it.
    function roomy(x as Float, y as Float) as Float {
        return look(mRoomy, x, y, 0.0);
    }

    private function look(map as ByteArray, x as Float, y as Float, beyond as Float) as Float {
        var i = ((x + FLOOR_HALF) / GROUND_STEP).toNumber();
        var j = ((FLOOR_HALF - y) / GROUND_STEP).toNumber();
        if (i < 0 || j < 0 || i >= GROUND_ACROSS || j >= GROUND_ACROSS) { return beyond; }
        return map[j * GROUND_ACROSS + i] * GROUND_UNIT;
    }
}

class Eye {
    var x as Float = 0.0;
    var y as Float = 0.0;
    var z as Float = EYE_ABOVE;
    var heading as Float = 0.0;
    var sin as Float = 0.0;
    var cos as Float = 1.0;
    var horizon as Float = HORIZON;

    function turn(way as Float) as Void {
        heading = way;
        sin = Math.sin(way).toFloat();
        cos = Math.cos(way).toFloat();
    }
}
