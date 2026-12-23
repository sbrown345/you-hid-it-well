import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Test;
import Toybox.WatchUi;

// Fits on any page. Measuring only what is longer keeps a book within the code one callback may run.
(:debug)
const SHORT = 74;

(:debug)
function wordsAt(top as Float) as Words {
    var width = System.getDeviceSettings().screenWidth;
    return new Words(width, (width * top).toNumber(), Graphics.FONT_XTINY);
}

// Finds every line under a "say" that a page would break in the middle of a sentence.
(:debug)
function longLines(from as Object?, words as Words, out as Array<String>) as Void {
    if (from instanceof Dictionary) {
        var book = from as Dictionary;
        var keys = book.keys() as Array<Object>;
        for (var i = 0; i < keys.size(); i++) {
            var value = book[keys[i]] as Object?;
            if (!"say".equals(keys[i])) {
                longLines(value, words, out);
                continue;
            }
            var lines = value as Array<Array<String>>;
            for (var k = 0; k < lines.size(); k++) {
                var text = lines[k][1];
                if (text.length() < SHORT) { continue; }
                words.write(text, INK);
                do {
                    if (words.broken(text)) {
                        out.add(text);
                        break;
                    }
                } while (words.turn());
            }
        }
    } else if (from instanceof Array) {
        var all = from as Array;
        for (var i = 0; i < all.size(); i++) { longLines(all[i] as Object?, words, out); }
    }
}

(:debug)
function sentencesStayWhole(book as ResourceId, logger as Test.Logger) as Boolean {
    return allWhole(WatchUi.loadResource(book) as Object?, logger);
}

(:debug)
function allWhole(from as Object?, logger as Test.Logger) as Boolean {
    var out = [] as Array<String>;
    longLines(from, wordsAt(PLATE_TOP), out);
    for (var i = 0; i < out.size(); i++) { logger.error("broken: " + out[i]); }
    return out.size() == 0;
}

(:test)
function frameSentencesStayWhole(logger as Test.Logger) as Boolean { return sentencesStayWhole(Rez.JsonData.StoryFrame, logger); }

(:test)
function schoolSentencesStayWhole(logger as Test.Logger) as Boolean {
    var book = WatchUi.loadResource($.lifeBook("school")) as Dictionary;
    book.remove("beats");
    return allWhole(book, logger);
}

(:test)
function schoolBeatsStayWhole(logger as Test.Logger) as Boolean {
    return allWhole((WatchUi.loadResource($.lifeBook("school")) as Dictionary)["beats"] as Object?, logger);
}

(:test)
function houseSentencesStayWhole(logger as Test.Logger) as Boolean { return sentencesStayWhole($.lifeBook("house"), logger); }

(:test)
function fellSentencesStayWhole(logger as Test.Logger) as Boolean { return sentencesStayWhole($.lifeBook("fell"), logger); }

(:test)
function betweenSentencesStayWhole(logger as Test.Logger) as Boolean { return sentencesStayWhole($.lifeBook("between"), logger); }

// A toast has one page and nothing turns it.
(:test)
function memoriesFitOnePage(logger as Test.Logger) as Boolean {
    var lives = ["school", "house", "fell", "between"];
    var words = wordsAt(TOAST_TOP);
    var fits = true;
    for (var i = 0; i < lives.size(); i++) {
        var echoes = (WatchUi.loadResource($.lifeBook(lives[i])) as Dictionary)["echoes"] as Array<Array>;
        for (var k = 0; k < echoes.size(); k++) {
            var text = echoes[k][3] as String;
            words.write(text, INK);
            if (words.turn()) {
                logger.error("too long: " + text);
                fits = false;
            }
        }
    }
    return fits;
}
