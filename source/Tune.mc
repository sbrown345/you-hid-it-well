import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const NOTE_MS = 520;
const NOTE_LIT_MS = 420;
const TUNE_LEAD_MS = 700;
const TRIES = 2;
// How long a whole line shows before the next one.
const LINE_MS = 1300;
const NOTE_COLOURS = [0x4CC4E8, 0xFFC94A, 0xFF7E8E];
const NOTE_GLOWS = [0x1A5A78, 0x7A5A18, 0x7A2C38];

typedef Song as Array<Dictionary<String, Array<Number> or Array<String> or String>>;

// Three notes on three buttons: low on DOWN, middle on START, high on UP. A line is sung first and then played back,
// unless it has to come from memory.
class Tune extends Panel {
    private var mSong as Song;
    private var mLines as Array<Number>;
    private var mAt as Number = 0;
    private var mMemory as Boolean;
    private var mSound as Sound;
    private var mNotes as Array<Number> = [] as Array<Number>;
    private var mParts as Array<String> = [] as Array<String>;
    private var mPlaying as Boolean = false;
    private var mStep as Number = 0;
    private var mMs as Number = 0;
    private var mLit as Number = -1;
    private var mLitMs as Number = 0;
    private var mMisses as Number = 0;
    private var mRings as Array<Array<Number>> = [] as Array<Array<Number>>;
    private var mGlows as Array<Picture> = [] as Array<Picture>;
    private var mText as Label;
    private var mHint as Label;
    private var mWidth as Number;
    private var mDone as Boolean = false;

    function initialize(width as Number, song as Song, lines as Array<Number>, memory as Boolean, sound as Sound) {
        Panel.initialize();
        mWidth = width;
        mSong = song;
        mLines = lines;
        mMemory = memory;
        mSound = sound;
        mText = new Label(width * 4 / 5, Graphics.FONT_SMALL, INK);
        mHint = new Label(width * 3 / 4, Graphics.FONT_XTINY, NARRATOR);
        for (var i = 0; i < 3; i++) {
            var glow = newPicture(150, 150);
            var dc = glow.getDc();
            dc.setColor(0, 0);
            dc.clear();
            for (var k = 1; k <= 20; k++) {
                var c = NOTE_GLOWS[i];
                dc.setColor((c >> 16) * k / 20 << 16 | (c >> 8 & 255) * k / 20 << 8 | (c & 255) * k / 20, Graphics.COLOR_TRANSPARENT);
                dc.fillCircle(75, 75, 75 - k * 3);
            }
            mGlows.add(glow);
        }
        line();
    }

    private function line() as Void {
        var line = mSong[mLines[mAt]];
        mNotes = line["notes"] as Array<Number>;
        mParts = line["parts"] as Array<String>;
        mMisses = 0;
        listen(!mMemory);
    }

    // Sings the line, or waits for it.
    private function listen(sing as Boolean) as Void {
        mPlaying = sing;
        mStep = 0;
        mMs = -TUNE_LEAD_MS;
    }

    private function ring(note as Number) as Void {
        mLit = note;
        mLitMs = 0;
        mRings.add([note, 0] as Array<Number>);
        mSound.note(note);
    }

    // The note that comes next.
    function wanted() as Number {
        return mNotes[mStep < mNotes.size() ? mStep : 0];
    }

    function press(key as Number, x as Number, y as Number) as Boolean {
        if (mPlaying || mDone || mStep == mNotes.size()) { return false; }
        var note = key == WatchUi.KEY_UP ? 2 : key == WatchUi.KEY_ENTER ? 1 : key == WatchUi.KEY_DOWN ? 0 : -1;
        if (key < 0) {
            for (var i = 0; i < 3; i++) {
                if ((y - noteY(i)).abs() < mWidth * 0.1 && (x - mWidth / 2).abs() < mWidth * 0.3) { note = i; }
            }
        }
        if (note < 0) { return false; }
        ring(note);
        if (note != mNotes[mStep]) {
            buzz(60, 90);
            mMisses++;
            listen(mMisses >= TRIES || !mMemory);
            return false;
        }
        buzz(25, 30);
        mStep++;
        if (mStep == mNotes.size()) {
            if (mAt + 1 == mLines.size()) {
                mAt++;
                mDone = true;
            }
        }
        return false;
    }

    function over() as Boolean {
        return mDone && mLitMs > 1100;
    }

    private function noteY(note as Number) as Number {
        return (mWidth * (0.70 - note * 0.2)).toNumber();
    }

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        clock += ms;
        mLitMs += ms;
        if (!mPlaying && !mDone && mStep == mNotes.size() && mLitMs > LINE_MS) {
            mAt++;
            line();
        }
        if (mPlaying) {
            mMs += ms;
            if (mMs >= NOTE_MS || (mMs >= 0 && mStep == 0)) {
                mMs = 0;
                if (mStep == mNotes.size()) {
                    listen(false);
                } else {
                    ring(mNotes[mStep]);
                    mStep++;
                }
            }
        }
        var middle = mWidth / 2;
        dc.setFill(0xB0080A18);
        dc.fillRectangle(0, 0, mWidth, mWidth);
        dc.setAntiAlias(true);
        for (var i = mRings.size() - 1; i >= 0; i--) {
            var r = mRings[i];
            r[1] += ms;
            if (r[1] > 900) {
                mRings.remove(r);
                continue;
            }
            dc.setPenWidth(5 - r[1] / 220);
            dc.setStroke((255 - r[1] * 255 / 900) << 24 | NOTE_COLOURS[r[0]]);
            dc.drawCircle(middle, noteY(r[0]), 34 + r[1] / 5);
        }
        for (var i = 0; i < 3; i++) {
            var y = noteY(i);
            var lit = i == mLit && mLitMs < NOTE_LIT_MS;
            if (lit) {
                dc.setBlendMode(Graphics.BLEND_MODE_ADDITIVE);
                dc.drawBitmap(middle - 75, y - 75, mGlows[i]);
                dc.setBlendMode(Graphics.BLEND_MODE_DEFAULT);
            }
            var size = lit ? 40 : 32;
            dc.setFill(0xFF000000 | NOTE_COLOURS[i]);
            dc.fillCircle(middle, y, size);
            dc.setFill(lit ? 0xFFFFFFFF : 0xFF141828);
            dc.fillCircle(middle, y, size - 6);
            dc.setColor(lit ? 0x141828 : NOTE_COLOURS[i], Graphics.COLOR_TRANSPARENT);
            arrow(dc, i, middle, y);
        }
        dc.setAntiAlias(false);
        var sung = "";
        var count = mPlaying || mStep > 0 ? mStep : 0;
        for (var i = 0; i < count; i++) { sung += mParts[i]; if (gap(i)) { sung += " "; } }
        mText.draw(dc, middle, (mWidth * 0.155).toNumber(), sung);
        mHint.draw(dc, middle, (mWidth * 0.86).toNumber(), mDone || (!mPlaying && mStep == mNotes.size()) ? "" : mPlaying ? "LISTEN" : mMemory && mStep == 0 && mMisses == 0 ? "FROM MEMORY" : "NOW YOU");
    }

    // Whether a word ends with this syllable: the line's words say so.
    private function gap(part as Number) as Boolean {
        var words = (mSong[mLines[mAt < mLines.size() ? mAt : mAt - 1]]["words"] as String).toUpper();
        var at = 0;
        for (var i = 0; i <= part; i++) {
            at += mParts[i].length();
            if (at < words.length() && " ".equals(words.substring(at, at + 1))) {
                at++;
                if (i == part) { return true; }
            }
        }
        return false;
    }

    private function arrow(dc as Graphics.Dc, note as Number, x as Number, y as Number) as Void {
        if (note == 1) {
            dc.fillCircle(x, y, 8);
            return;
        }
        var s = note == 2 ? -1 : 1;
        dc.fillPolygon([[x - 11, y - 5 * s], [x + 11, y - 5 * s], [x, y + 9 * s]] as Array<Graphics.Point2D>);
    }
}
