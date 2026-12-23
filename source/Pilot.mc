import Toybox.Lang;
import Toybox.Math;
import Toybox.WatchUi;

const PILOT_MS = 260;
// Somebody who reads everything once: this long for each row of words, and to see what the picture shows.
const READ_ROW_MS = 1100;
const READ_MS = 900;
const PICK_ONE_MS = 2600;
const PLAY_NOTE_MS = 520;
const COUNT_UP_MS = 900;
// Radians off the way where the stick is all the way over, and where it is time to stop walking and turn.
const PILOT_FULL = 0.45;
const PILOT_STOP = 1.0;

// Plays for tools/play.ts and tools/run.ts. `set view.pilot true` presses through whatever is being said or sung, as
// slowly as somebody who reads it with `set view.reading true`. `set view.walking true` walks to view.toX, view.toY.
(:debug)
class Pilot {
    private var mRested as Number = 0;

    function press(view as GameView, ms as Number) as Void {
        steer(view);
        mRested += ms;
        if (!view.pilot) { return; }
        var plates = view.plates;
        var play = view.play;
        var panel = play == null ? null : play.panel();
        if (mRested < (view.reading ? patience(plates, panel) : panel instanceof Choose ? CHOOSE_LEAST_MS + PILOT_MS : PILOT_MS)) { return; }
        mRested = 0;
        if (plates != null) {
            plates.press();
            return;
        }
        if (play == null) { return; }
        if (panel instanceof Tune) {
            play.key([WatchUi.KEY_DOWN, WatchUi.KEY_ENTER, WatchUi.KEY_UP][panel.wanted()] as Number);
        } else if (panel instanceof Choose) {
            panel.picked = view.choice;
            play.key(WatchUi.KEY_ENTER);
        } else if (panel != null || play.dawning()) {
            play.key(WatchUi.KEY_ENTER);
        }
    }

    private function patience(plates as Plates?, panel as Panel?) as Number {
        if (plates != null) { return plates.counting() ? 60000 : READ_MS + plates.words().rows() * READ_ROW_MS; }
        if (panel instanceof Talk) { return READ_MS + panel.words().rows() * READ_ROW_MS; }
        return panel instanceof Tune ? PLAY_NOTE_MS : panel instanceof Choose ? PICK_ONE_MS : COUNT_UP_MS;
    }

    // Holds the stick as a finger would.
    private function steer(view as GameView) as Void {
        var play = view.play;
        if (!view.walking || play == null || play.covered()) { return; }
        var walk = play.walk;
        if (walk == null || walk.held) { return; }
        var east = view.toX - walk.hero.x;
        var north = view.toY - walk.hero.y;
        var far = Math.sqrt(east * east + north * north);
        if (far < view.near) {
            view.walking = false;
            walk.letGo();
            return;
        }
        var off = within((Math.atan2(east, north) - walk.hero.facing).toFloat());
        var aside = off.abs() < 0.05 ? 0.0 : STICK_LEAST + (STICK_FULL - STICK_LEAST) * (off.abs() > PILOT_FULL ? 1.0 : off.abs() / PILOT_FULL);
        walk.hold(off < 0 ? -aside : aside, off.abs() > PILOT_STOP ? 0 : STICK_FORWARD * (far > 1 ? 1.0 : far) + aside / 2);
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
