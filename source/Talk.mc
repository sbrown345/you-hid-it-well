import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

const PANEL_TOP = 0.61;
const FACE_LEFT = 0.115;
const FACE_TOP = 0.375;
const NARRATOR = 0xD8E4FF;
const PANEL = 0xC40C1020;
const PRESS_LEAST_MS = 180;
// Whoever presses on through what is said shouldn't press on through a choice, which waits for a pause this long.
const CHOOSE_LEAST_MS = 800;
// By then they have seen it.
const CHOOSE_MOST_MS = 2500;

// Something over the picture that takes every press until it is done.
class Panel {
    var clock as Number = 0;

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        clock += ms;
    }

    // A key, or -1 for a tap at x, y. True when the panel is finished with.
    function press(key as Number, x as Number, y as Number) as Boolean {
        return true;
    }

    // Asked in every frame, for a panel that ends by itself.
    function over() as Boolean {
        return false;
    }
}

function drawPanel(dc as Graphics.Dc, top as Number) as Void {
    var wide = dc.getWidth();
    dc.setFill(PANEL);
    dc.fillRectangle(0, top, wide, wide - top);
    dc.setFill(0xFFFFC94A);
    dc.fillRectangle(0, top, wide, 2);
}

// People saying things, one line at a time.
class Talk extends Panel {
    private var mLines as Array<Array<String>>;
    private var mNames as Dictionary<String, String>;
    private var mAt as Number = -1;
    private var mWords as Words;
    private var mName as Label;
    private var mFace as WatchUi.BitmapResource?;
    private var mWho as String = "";
    private var mWidth as Number;

    function initialize(width as Number, lines as Array<Array<String>>, names as Dictionary<String, String>) {
        Panel.initialize();
        mWidth = width;
        mLines = lines;
        mNames = names;
        mWords = new Words(width, (width * (PANEL_TOP + 0.02)).toNumber(), Graphics.FONT_XTINY);
        mName = new Label(width / 2, Graphics.FONT_XTINY, 0xFFD36B);
        next();
    }

    private function next() as Boolean {
        mAt++;
        if (mAt >= mLines.size()) { return false; }
        var line = mLines[mAt];
        if (!mWho.equals(line[0]) || mAt == 0) {
            mWho = line[0];
            mFace = mWho.length() == 0 ? null : WatchUi.loadResource($.portrait(mWho)) as WatchUi.BitmapResource;
        }
        mWords.write(line[1], mWho.length() == 0 ? NARRATOR : INK);
        return true;
    }

    (:debug)
    function words() as Words {
        return mWords;
    }

    function speaker() as String {
        return mWho;
    }

    function press(key as Number, x as Number, y as Number) as Boolean {
        if (!mWords.whole()) {
            mWords.hurry();
            return false;
        }
        return !mWords.turn() && !next();
    }

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        clock += ms;
        var top = (mWidth * PANEL_TOP).toNumber();
        drawPanel(dc, top);
        var face = mFace;
        if (face != null) {
            var x = (mWidth * FACE_LEFT).toNumber();
            var y = (mWidth * FACE_TOP).toNumber();
            var half = face.getWidth() / 2;
            dc.setAntiAlias(true);
            dc.setFill(0xFFFFC94A);
            dc.fillCircle(x + half, y + half, half + 3);
            dc.setAntiAlias(false);
            dc.drawBitmap(x, y, face);
            var name = mNames[mWho];
            if (name != null) { mName.draw(dc, x + 2 * half + mWidth / 4 - 14, top - 18, name); }
        }
        mWords.draw(dc, ms);
        if (mWords.whole()) { drawNext(dc, mWidth, clock); }
    }
}

function drawNext(dc as Graphics.Dc, width as Number, clock as Number) as Void {
    var y = width - 20 + clock / 300 % 2 * 3;
    dc.setFill(0xFFFFC94A);
    dc.fillPolygon([[width / 2 - 8, y - 6], [width / 2 + 8, y - 6], [width / 2, y + 4]] as Array<Graphics.Point2D>);
}

// Two or three things to say or do.
class Choose extends Panel {
    var picked as Number = 0;
    private var mTexts as Array<String>;
    private var mPauseMs as Number = 0;
    private var mWidth as Number;
    private var mRow as Number;
    private var mTop as Number;

    function initialize(width as Number, texts as Array<String>) {
        Panel.initialize();
        mWidth = width;
        mTexts = texts;
        mRow = (width * 0.125).toNumber();
        mTop = (width * (texts.size() == 2 ? 0.62 : 0.52)).toNumber();
    }

    function press(key as Number, x as Number, y as Number) as Boolean {
        var count = mTexts.size();
        if (mPauseMs < CHOOSE_LEAST_MS && clock < CHOOSE_MOST_MS) {
            mPauseMs = 0;
            return false;
        }
        if (key == WatchUi.KEY_UP || key == WatchUi.KEY_DOWN) {
            picked = (picked + (key == WatchUi.KEY_UP ? count - 1 : 1)) % count;
            return false;
        }
        if (key >= 0) { return true; }
        var row = (y - mTop) / mRow;
        if (y < mTop || row >= count) { return false; }
        picked = row;
        return true;
    }

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        clock += ms;
        mPauseMs += ms;
        drawPanel(dc, mTop - 14);
        for (var i = 0; i < mTexts.size(); i++) {
            var y = mTop + i * mRow;
            var half = (mWidth * 0.36).toNumber();
            var lit = i == picked;
            dc.setFill(lit ? 0xFFFFC94A : 0xFF2C3252);
            dc.fillRoundedRectangle(mWidth / 2 - half, y + 3, half * 2, mRow - 7, 16);
            dc.setColor(lit ? 0x241830 : 0xD8E4FF, Graphics.COLOR_TRANSPARENT);
            dc.drawText(mWidth / 2, y + mRow / 2 - 1, Graphics.FONT_XTINY, mTexts[i], Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
        }
    }
}
