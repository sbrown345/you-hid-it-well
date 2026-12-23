import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

const SAVE_KEY = "story";
const LIFE_NAMES = ["school", "house", "fell", "between"] as Array<String>;
const BETWEEN = 3;

// Where the story is. After the opening each life has its own stage and one for what is said after it.
const STAGE_OPENING = 0;
const STAGE_LIVES = 1;
const STAGE_KEEP = 8;
const STAGE_GIVE = 9;

// What is known, and how far the story has got. This is all that is saved.
class Story {
    var stage as Number = STAGE_OPENING;
    var hour as Number = 0;
    var finished as Boolean = false;
    private var mFacts as Dictionary<String, Boolean> = {} as Dictionary<String, Boolean>;

    function initialize() {
        var saved = Application.Storage.getValue(SAVE_KEY) as Dictionary<String, Application.Storage.ValueType>?;
        if (saved == null) { return; }
        stage = saved["stage"] as Number;
        hour = saved["hour"] as Number;
        finished = saved["finished"] as Boolean;
        var facts = saved["facts"] as Array<String>;
        for (var i = 0; i < facts.size(); i++) { mFacts[facts[i]] = true; }
    }

    function save() as Void {
        Application.Storage.setValue(SAVE_KEY, {"stage" => stage, "hour" => hour, "finished" => finished, "facts" => mFacts.keys()} as Dictionary<Application.Storage.KeyType, Application.Storage.ValueType>);
    }

    function begun() as Boolean {
        return stage > STAGE_OPENING;
    }

    function restart() as Void {
        stage = STAGE_OPENING;
        hour = 0;
        mFacts = {} as Dictionary<String, Boolean>;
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
