import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const PAN_MS = 14000.0;
const PAN_SCALE = 0.09;
const FADE_MS = 900;
// A new picture is alone for this long before its words come.
const ALONE_MS = 1300;
const PLATE_TOP = 0.64;
const COUNT_FROM = 10;
const COUNT_EACH_MS = 620;
const LID = 0x0B1026;

// Eyelids over the picture. `open` goes from 0 to 1.
function drawLids(dc as Graphics.Dc, open as Numeric) as Void {
    var wide = dc.getWidth();
    var middle = wide / 2;
    if (open >= 1) { return; }
    dc.setColor(LID, LID);
    if (open <= 0) {
        dc.clear();
        return;
    }
    // Two circles far larger than the screen, whose edges meet at its middle when shut.
    var far = wide * 2;
    var gap = open * middle * 1.35;
    dc.setAntiAlias(true);
    dc.fillCircle(middle, middle - gap - far, far);
    dc.fillCircle(middle, middle + gap + far, far);
    dc.setAntiAlias(false);
}

// Pictures with words under them, one after another.
class Plates {
    private var mPages as Array<Dictionary>;
    private var mAt as Number = -1;
    private var mLine as Number = 0;
    private var mPicture as WatchUi.BitmapResource?;
    private var mName as String = "";
    private var mWords as Words;
    private var mSpeaker as Label;
    private var mWho as String = "";
    private var mNames as Dictionary<String, String>;
    private var mWidth as Number;
    private var mMs as Number = 0;
    private var mClock as Number = 0;
    private var mSound as Sound;
    private var mSong as Song;
    private var mHum as Array<Number> = [] as Array<Number>;
    private var mHumMs as Number = 0;
    private var mCount as Number = -1;
    private var mCountMs as Number = 0;
    private var mOver as Boolean = false;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();
    private var mLook as { :transform as Graphics.AffineTransform, :filterMode as Graphics.FilterMode };

    function initialize(width as Number, pages as Array<Dictionary>, names as Dictionary<String, String>, song as Song, sound as Sound, from as Number) {
        mWidth = width;
        mAt = from < pages.size() ? from - 1 : -1;
        mPages = pages;
        mNames = names;
        mSong = song;
        mSound = sound;
        mWords = new Words(width, (width * PLATE_TOP).toNumber(), Graphics.FONT_XTINY);
        mSpeaker = new Label(width * 2 / 3, Graphics.FONT_XTINY, 0xFFD36B);
        mLook = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        page();
    }

    private function page() as Void {
        mAt++;
        if (mAt >= mPages.size()) {
            mOver = true;
            return;
        }
        var page = mPages[mAt];
        var name = page["picture"] as String;
        if (!name.equals(mName)) {
            mName = name;
            mPicture = null;
            mPicture = WatchUi.loadResource($.plate(name)) as WatchUi.BitmapResource;
            mMs = 0;
        }
        mHum = [] as Array<Number>;
        var lines = page["hum"] as Array<Number>;
        for (var i = 0; i < lines.size(); i++) {
            mHum.addAll(mSong[lines[i]]["notes"] as Array<Number>);
            mHum.add(-1);
        }
        mHumMs = -500;
        mLine = -1;
        line();
    }

    private function line() as Boolean {
        var lines = mPages[mAt]["say"] as Array<Array<String>>;
        mLine++;
        if (mLine >= lines.size()) { return false; }
        mWho = lines[mLine][0];
        mWords.write(lines[mLine][1], mWho.length() == 0 ? NARRATOR : INK);
        return true;
    }

    function at() as Number {
        return mAt;
    }

    // True when the last page has gone.
    function over() as Boolean {
        return mOver;
    }

    // Shut eyes, and nothing left to say.
    function counting() as Boolean {
        return mCount >= 0;
    }

    (:debug)
    function words() as Words {
        return mWords;
    }

    function press() as Void {
        if (mOver) { return; }
        if (mCount >= 0) {
            mCount = 0;
            mCountMs = COUNT_EACH_MS;
            return;
        }
        if (!mWords.whole()) {
            mMs = mMs < ALONE_MS ? ALONE_MS : mMs;
            mWords.hurry();
            return;
        }
        if (mWords.turn() || line()) { return; }
        if (mPages[mAt]["count"] as Boolean) {
            mCount = COUNT_FROM;
            mCountMs = 0;
            mSound.play(SOUND_TICK);
            return;
        }
        page();
    }

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        mMs += ms;
        mClock += ms;
        dc.setColor(0x080A14, 0x080A14);
        dc.clear();
        var picture = mPicture;
        if (picture != null) {
            var part = Math.sin(mMs / PAN_MS);
            var scale = 1.02 + PAN_SCALE * part * part;
            var x = (mWidth - picture.getWidth() * scale) * (0.5 + 0.4 * Math.sin(mMs / PAN_MS * 1.7));
            mMatrix.setMatrix([scale, 0.0, x, 0.0, scale, (mWidth - picture.getHeight() * scale) * 0.35] as Six);
            dc.drawBitmap2(0, 0, picture, mLook);
        }
        if (mMs < FADE_MS) {
            dc.setFill((255 - mMs * 255 / FADE_MS) << 24 | 0x080A14);
            dc.fillRectangle(0, 0, mWidth, mWidth);
        }
        if (mCount >= 0) {
            countDown(dc, ms);
            return;
        }
        $.drawSpeaker(dc, mSound.on);
        if (mOver || mMs < ALONE_MS) { return; }
        var top = (mWidth * (PLATE_TOP - 0.02)).toNumber();
        dc.setFill(0x60080A14);
        dc.fillRectangle(0, top - 26, mWidth, 13);
        dc.setFill(0x90080A14);
        dc.fillRectangle(0, top - 13, mWidth, 13);
        dc.setFill(0xC8080A14);
        dc.fillRectangle(0, top, mWidth, mWidth - top);
        var name = mNames[mWho];
        if (name != null) { mSpeaker.draw(dc, mWidth / 2, top - 8, name); }
        mWords.draw(dc, ms);
        if (mWords.whole()) { drawNext(dc, mWidth, mClock); }
        hum(ms);
    }

    private function hum(ms as Number) as Void {
        if (mHum.size() == 0) { return; }
        mHumMs += ms;
        if (mHumMs < NOTE_MS) { return; }
        mHumMs = 0;
        if (mHum[0] >= 0) { mSound.note(mHum[0]); }
        mHum = mHum.slice(1, null);
    }

    // Ten, nine, eight, with the eyes closing.
    private function countDown(dc as Graphics.Dc, ms as Number) as Void {
        mCountMs += ms;
        if (mCountMs >= COUNT_EACH_MS) {
            mCountMs = 0;
            mCount--;
            if (mCount > 0) { mSound.play(SOUND_TICK); }
            if (mCount <= 0) {
                if (mAt + 1 < mPages.size()) {
                    mCount = -1;
                    page();
                    return;
                }
                mCount = 0;
                mOver = true;
            }
        }
        var gone = (COUNT_FROM - mCount + mCountMs.toFloat() / COUNT_EACH_MS) / COUNT_FROM;
        drawLids(dc, mCount == 0 ? 0.0 : 1 - gone);
        if (mCount == 0) { return; }
        dc.setColor(0xFFE9A8, Graphics.COLOR_TRANSPARENT);
        dc.drawText(mWidth / 2, mWidth / 2, Graphics.FONT_NUMBER_HOT, mCount.toString(), Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
    }
}
