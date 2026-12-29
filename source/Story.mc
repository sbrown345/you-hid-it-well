import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

const SAVE_KEY = "story";
// The player's own game, put aside by a jump.
const ASIDE_KEY = "aside";
const LIFE_NAMES = ["school", "house", "fell", "between"] as Array<String>;
const BETWEEN = 3;

// Where the story is. After the opening each life has its own stage and one for what is said after it.
const STAGE_OPENING = 0;
const STAGE_LIVES = 1;
const STAGE_KEEP = 8;
const STAGE_GIVE = 9;

typedef Saved as Dictionary<Application.Storage.KeyType, Application.Storage.ValueType>;

// What is known, how far the story has got and where the hero stands. This is all that is saved.
class Story {
    var stage as Number = STAGE_OPENING;
    var hour as Number = 0;
    var finished as Boolean = false;
    // The picture that is shown, in a stage of pictures.
    var page as Number = 0;
    // East, north and the way the hero looks. Null at the start of a life, and in its last hour, which begins again.
    var place as Array<Float>?;
    // In the world inside the life's own: the Vault, under the School.
    var inside as Boolean = false;
    private var mFacts as Dictionary<String, Boolean> = {} as Dictionary<String, Boolean>;
    // Started again, but not yet far enough to put it over the old game.
    private var mFresh as Boolean = false;
    // This game was jumped into. The one it was jumped from is put aside.
    private var mJumped as Boolean = false;

    function initialize() {
        read(Application.Storage.getValue(SAVE_KEY) as Saved?);
    }

    private function read(saved as Saved?) as Void {
        if (saved == null) { return; }
        stage = saved["stage"] as Number;
        hour = saved["hour"] as Number;
        finished = saved["finished"] as Boolean;
        page = saved.hasKey("page") ? saved["page"] as Number : 0;
        place = saved["place"] as Array<Float>?;
        inside = saved.hasKey("inside") ? saved["inside"] as Boolean : false;
        // Older versions didn't say.
        mJumped = saved.hasKey("jumped") ? saved["jumped"] as Boolean : jumped();
        mFacts = {} as Dictionary<String, Boolean>;
        var facts = saved["facts"] as Array<String>;
        for (var i = 0; i < facts.size(); i++) { mFacts[facts[i]] = true; }
        // Before the Vault could be walked in, the shell was behind its door.
        if (knows("school", "line")) { learn("school", ["listened", "read", "gone"] as Array<String>); }
    }

    private function written() as Saved {
        var out = {"stage" => stage, "hour" => hour, "finished" => finished, "page" => page, "jumped" => mJumped, "facts" => mFacts.keys()} as Saved;
        var at = place;
        if (at != null) { out["place"] = at; }
        if (inside) { out["inside"] = true; }
        return out;
    }

    function save() as Void {
        mFresh = false;
        Application.Storage.setValue(SAVE_KEY, written());
        // Once a new game has got to its first life, that is the player's game.
        if (!mJumped && stage > STAGE_OPENING && jumped()) { Application.Storage.deleteValue(ASIDE_KEY); }
    }

    // Goes on to the start of a stage.
    function enter(next as Number) as Void {
        stage = next;
        hour = 0;
        page = 0;
        place = null;
        inside = false;
        save();
    }

    function turnTo(next as Number) as Void {
        page = next;
        if (!mFresh) { save(); }
    }

    // Starts from a step of a chapter, as someone who has learned all that comes before it.
    function jump(chapters as Array<Array<Array>>, chapter as Number, step as Number) as Void {
        if (!mJumped && (stage > STAGE_OPENING || !jumped())) { Application.Storage.setValue(ASIDE_KEY, written()); }
        restart();
        mJumped = true;
        for (var i = 0; i <= chapter; i++) {
            var steps = chapters[i];
            for (var j = 0; j < steps.size() && (i < chapter || j <= step); j++) {
                var facts = steps[j][3] as Array<String>;
                for (var k = 0; k < facts.size(); k++) { mFacts[facts[k]] = true; }
            }
        }
        enter(chapter);
        var to = chapters[chapter][step];
        hour = to[2] as Number;
        var at = to[4] as Array<Numeric>?;
        if (at != null) {
            place = [at[0].toFloat(), at[1].toFloat(), at[2].toFloat()] as Array<Float>;
            inside = at[3] == 1;
        }
        save();
    }

    function jumped() as Boolean {
        return Application.Storage.getValue(ASIDE_KEY) != null;
    }

    function jumpBack() as Void {
        read(Application.Storage.getValue(ASIDE_KEY) as Saved?);
        mJumped = false;
        save();
        Application.Storage.deleteValue(ASIDE_KEY);
    }

    // The story has been told to its end. A game that was jumped into gives way to the player's own.
    function finish() as Void {
        if (mJumped && jumped()) {
            jumpBack();
        } else {
            restart();
        }
        finished = true;
        save();
    }

    function begun() as Boolean {
        return stage > STAGE_OPENING || page > 0;
    }

    function restart() as Void {
        stage = STAGE_OPENING;
        hour = 0;
        page = 0;
        place = null;
        inside = false;
        mFacts = {} as Dictionary<String, Boolean>;
        mFresh = true;
        mJumped = false;
    }

    function life() as Number {
        return (stage - STAGE_LIVES) / 2;
    }

    // A fact belongs to the life it was learned in: "school:taught".
    function knows(life as String, fact as String) as Boolean {
        return mFacts.hasKey(fact.find(":") == null ? life + ":" + fact : fact);
    }

    function learn(life as String, facts as Array<String>) as Void {
        for (var i = 0; i < facts.size(); i++) { mFacts[life + ":" + facts[i]] = true; }
    }

    function forget(life as String, fact as String) as Void {
        mFacts.remove(life + ":" + fact);
    }

    function echoes() as Number {
        var keys = mFacts.keys() as Array<String>;
        var out = 0;
        for (var i = 0; i < keys.size(); i++) { if (keys[i].find(":echo") != null) { out++; } }
        return out;
    }
}
