import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;

const INK = 0xFFF4DC;
const INK_SHADE = 0x14101E;
const ROWS = 4;
const ROW_MS = 260;
const RIM = 18;
const RIM_GAP = 8;

// A few rows of text that fit the round screen, written once into a picture and then uncovered row by row. What doesn't
// fit waits for the next page, which starts with a new sentence if it can.
class Words {
    private var mPicture as Picture;
    private var mDc as Graphics.Dc;
    private var mWidth as Number;
    private var mTop as Number;
    private var mRow as Number;
    private var mFont as Graphics.FontDefinition;
    private var mRest as Array<String> = [] as Array<String>;
    private var mShown as Number = 0;
    private var mMs as Number = 0;
    private var mColour as Number = INK;

    // `top` is where its first row starts on the screen.
    function initialize(width as Number, top as Number, font as Graphics.FontDefinition) {
        mWidth = width;
        mTop = top;
        mFont = font;
        mRow = Graphics.getFontHeight(font) * 9 / 10;
        mPicture = newPicture(width, mRow * ROWS + 8);
        mDc = mPicture.getDc();
        clean(mDc);
    }

    function write(text as String, colour as Number) as Void {
        mColour = colour;
        mRest = split(text);
        turn();
    }

    private function split(text as String) as Array<String> {
        var out = [] as Array<String>;
        var left = text;
        while (left.length() > 0) {
            var at = left.find(" ");
            if (at == null) {
                out.add(left);
                break;
            }
            out.add(left.substring(0, at) as String);
            left = left.substring(at + 1, left.length()) as String;
        }
        return out;
    }

    // Shows the next page. False when there is none.
    function turn() as Boolean {
        if (mRest.size() == 0) { return false; }
        clean(mDc);
        mMs = 0;
        var count = lay(mRest.size(), false);
        if (count < mRest.size()) { count = stop(count); }
        lay(count, true);
        mRest = mRest.slice(count, null);
        return true;
    }

    // Fills the rows with as many of the first `most` words as fit, and says how many did.
    private function lay(most as Number, seen as Boolean) as Number {
        mShown = 0;
        var k = 0;
        var middle = mWidth / 2;
        while (mShown < ROWS && k < most) {
            var off = mTop + (mShown + 1) * mRow - middle;
            var room = 2 * Math.sqrt(middle * middle - off * off) - 2 * RIM;
            var row = mRest[k];
            k++;
            while (k < most && mDc.getTextWidthInPixels(row + " " + mRest[k], mFont) < room) {
                row += " " + mRest[k];
                k++;
            }
            if (seen) {
                var y = mShown * mRow;
                mDc.setColor(INK_SHADE, Graphics.COLOR_TRANSPARENT);
                mDc.drawText(middle + 2, y + 2, mFont, row, Graphics.TEXT_JUSTIFY_CENTER);
                mDc.setColor(mColour, Graphics.COLOR_TRANSPARENT);
                mDc.drawText(middle, y, mFont, row, Graphics.TEXT_JUSTIFY_CENTER);
            }
            mShown++;
        }
        return k;
    }

    // How many of the first `count` words to show, so that the page ends with a sentence, or else at a comma.
    private function stop(count as Number) as Number {
        for (var i = count; i > 0; i--) { if (ends(mRest[i - 1], ".?!")) { return i; } }
        for (var i = count; i > count / 2; i--) { if (ends(mRest[i - 1], ",:;")) { return i; } }
        return count;
    }

    private function ends(word as String, marks as String) as Boolean {
        var last = word.length() - 1;
        // What somebody else said ends inside its quotes.
        if (last > 0 && "'".equals(word.substring(last, last + 1))) { last--; }
        return marks.find(word.substring(last, last + 1) as String) != null;
    }

    // Whether the page stops in the middle of a sentence. `text` is all that was written.
    (:debug)
    function broken(text as String) as Boolean {
        var words = split(text);
        return mRest.size() > 0 && !ends(words[words.size() - mRest.size() - 1], ".?!");
    }

    (:debug)
    function rows() as Number {
        return mShown;
    }

    // True when all of the page is there.
    function whole() as Boolean {
        return mMs >= mShown * ROW_MS;
    }

    function hurry() as Void {
        mMs = mShown * ROW_MS;
    }

    function bottom() as Number {
        return mTop + mShown * mRow;
    }

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        mMs += ms;
        if (whole()) {
            dc.drawBitmap(0, mTop, mPicture);
            return;
        }
        var row = mMs / ROW_MS;
        if (row > 0) {
            dc.setClip(0, mTop, mWidth, row * mRow);
            dc.drawBitmap(0, mTop, mPicture);
        }
        dc.setClip(0, mTop + row * mRow, mWidth * (mMs % ROW_MS) / ROW_MS, mRow + 6);
        dc.drawBitmap(0, mTop, mPicture);
        dc.clearClip();
    }
}

// One short line that stays the same for many frames.
class Label {
    private var mText as String = "";
    private var mPicture as Picture;
    private var mDc as Graphics.Dc;
    private var mWidth as Number;
    private var mFont as Graphics.FontDefinition;
    private var mColour as Number;

    function initialize(width as Number, font as Graphics.FontDefinition, colour as Number) {
        mWidth = width;
        mFont = font;
        mColour = colour;
        mPicture = newPicture(width, Graphics.getFontHeight(font) + 2);
        mDc = mPicture.getDc();
        clean(mDc);
    }

    function draw(dc as Graphics.Dc, x as Number, y as Number, text as String) as Void {
        if (!mText.equals(text)) {
            mText = text;
            clean(mDc);
            var font = mDc.getTextWidthInPixels(text, mFont) > mWidth ? Graphics.FONT_XTINY : mFont;
            mDc.setColor(INK_SHADE, Graphics.COLOR_TRANSPARENT);
            mDc.drawText(mWidth / 2 + 2, 2, font, text, Graphics.TEXT_JUSTIFY_CENTER);
            mDc.setColor(mColour, Graphics.COLOR_TRANSPARENT);
            mDc.drawText(mWidth / 2, 0, font, text, Graphics.TEXT_JUSTIFY_CENTER);
        }
        dc.drawBitmap(x - mWidth / 2, y - mPicture.getHeight() / 2, mPicture);
    }
}

// A line that bends along the bottom of the round screen. Each letter is turned by itself, because mj draws
// drawRadialText as a straight line, and nobody could have seen how it looks.
class Rim {
    private var mText as String = "";
    private var mPicture as Picture;
    private var mDc as Graphics.Dc;
    private var mLetter as Picture;
    private var mWidth as Number;
    private var mFont as Graphics.FontDefinition = Graphics.FONT_XTINY;
    private var mHigh as Number;
    private var mMatrix as Graphics.AffineTransform = new Graphics.AffineTransform();

    function initialize(width as Number) {
        mWidth = width;
        mHigh = Graphics.getFontHeight(mFont);
        mPicture = newPicture(width, width * 3 / 10);
        mDc = mPicture.getDc();
        mLetter = newPicture(mHigh * 3 / 2, mHigh + 2);
    }

    function draw(dc as Graphics.Dc, text as String) as Void {
        var top = mWidth - mPicture.getHeight();
        if (!mText.equals(text)) {
            mText = text;
            clean(mDc);
            bend(text, top);
        }
        dc.drawBitmap(0, top, mPicture);
    }

    private function bend(text as String, top as Number) as Void {
        var letter = mLetter.getDc();
        var radius = mWidth / 2 - RIM_GAP;
        // The middle of the letters' height runs along this circle.
        var inner = radius - mHigh / 2.0;
        var letters = text.toCharArray();
        var wides = [] as Array<Number>;
        var all = 0;
        for (var i = 0; i < letters.size(); i++) {
            wides.add(letter.getTextWidthInPixels(letters[i].toString(), mFont));
            all += wides[i];
        }
        var look = {:transform => mMatrix, :filterMode => Graphics.FILTER_MODE_BILINEAR};
        var at = -all / 2.0;
        for (var i = 0; i < letters.size(); i++) {
            var way = (at + wides[i] / 2.0) / inner;
            at += wides[i];
            clean(letter);
            for (var k = 1; k >= 0; k--) {
                letter.setColor(k == 1 ? INK_SHADE : INK, Graphics.COLOR_TRANSPARENT);
                letter.drawText(4 + k * 2, k * 2, mFont, letters[i].toString(), Graphics.TEXT_JUSTIFY_LEFT);
            }
            var s = Math.sin(way).toFloat();
            var c = Math.cos(way).toFloat();
            var x = 4 + wides[i] / 2.0;
            var y = mHigh / 2.0;
            mMatrix.setMatrix([c, s, mWidth / 2 + s * inner - c * x - s * y, -s, c, mWidth / 2 - top + c * inner + s * x - c * y] as Six);
            mDc.drawBitmap2(0, 0, mLetter, look);
        }
    }
}
