import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const HALVES = 2;

class Sky {
    private var mShop as Shop;
    private var mHalves as Array<Picture> = [] as Array<Picture>;
    private var mDcs as Array<Graphics.Dc> = [] as Array<Graphics.Dc>;
    private var mStamps as Array<Number> = new Array<Number>[FAR_PIECES];
    private var mStamp as Number = 0;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    private var mLook as { :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };
    private var mWidth as Number;
    private var mAway as Float;

    function initialize(width as Number, height as Number, shop as Shop, away as Float) {
        mAway = away;
        mShop = shop;
        mWidth = width;
        for (var i = 0; i < HALVES; i++) {
            var half = newPicture(FAR_WIDE / HALVES, FAR_HIGH);
            mHalves.add(half);
            mDcs.add(half.getDc());
        }
        for (var i = 0; i < FAR_PIECES; i++) { mStamps[i] = 0; }
        mLook = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
    }

    function hang(piece as Number) as Void {
        var each = FAR_PIECES / HALVES;
        var wide = FAR_WIDE / FAR_PIECES;
        var x = piece % each * wide;
        var dc = mDcs[piece / each];
        dc.setClip(x, 0, wide, FAR_HIGH);
        mShop.paintFar(dc, x, piece);
        dc.clearClip();
        mStamps[piece] = mShop.stamp;
    }

    function rehang() as Boolean {
        if (mStamp == mShop.stamp) { return false; }
        for (var k = 0; k < FAR_PIECES; k++) {
            if (mStamps[k] != mShop.stamp) {
                hang(k);
                return true;
            }
        }
        mStamp = mShop.stamp;
        return false;
    }

    function draw(dc as Graphics.Dc, eye as Eye) as Void {
        // A step to the side moves what is far off by an angle.
        var way = eye.heading - (eye.x * eye.cos - eye.y * eye.sin) / mAway;
        var scale = FOCAL / FAR_FOCAL;
        var half = FAR_WIDE / HALVES * scale;
        var left = mWidth / 2 - way * FOCAL;
        var round = half * HALVES;
        left = (left - Math.floor(left / round) * round).toFloat();
        var top = eye.horizon - FAR_ABOVE * scale + eye.z * FOCAL / mAway;
        for (var k = -HALVES; k < HALVES; k++) {
            var x = left + k * half;
            if (x >= mWidth || x + half <= 0) { continue; }
            mMatrix.setMatrix([scale, 0.0, x, 0.0, scale, top]);
            dc.drawBitmap2(0, 0, mHalves[(k + HALVES) % HALVES], mLook);
        }
    }
}
