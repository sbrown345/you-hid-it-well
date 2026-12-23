import Toybox.Lang;
import Toybox.WatchUi;

const PILOT_MS = 260;

// Presses through whatever is being said or sung, for tools/play.ts: `set view.pilot true`.
(:debug)
class Pilot {
    private var mRested as Number = 0;

    function press(view as GameView, ms as Number) as Void {
        mRested += ms;
        if (!view.pilot || mRested < PILOT_MS) { return; }
        mRested = 0;
        var plates = view.plates;
        if (plates != null) {
            plates.press();
            return;
        }
        var play = view.play;
        if (play == null) { return; }
        var panel = play.panel();
        if (panel instanceof Tune) {
            play.key([WatchUi.KEY_DOWN, WatchUi.KEY_ENTER, WatchUi.KEY_UP][panel.wanted()] as Number);
        } else if (panel instanceof Choose) {
            panel.picked = view.choice;
            play.key(WatchUi.KEY_ENTER);
        } else if (panel != null || play.dawning()) {
            play.key(WatchUi.KEY_ENTER);
        }
    }
}

(:debug)
var gPilot as Pilot = new Pilot();

(:debug)
function fly(view as GameView, ms as Number) as Void {
    gPilot.press(view, ms);
}

(:release)
function fly(view as GameView, ms as Number) as Void {
}
