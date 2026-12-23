// Written by story/build.ts.
import Toybox.Lang;

function names() as Dictionary<String, String> {
    return {
        "wren" => "Wren",
        "teague" => "Teague",
        "cat" => "The cat",
        "sael" => "Sael",
        "senbi" => "Senbi",
        "nan" => "Nan",
        "oan" => "Mother Oan",
        "dovic" => "Dovic",
        "pim" => "Pim",
        "athren" => "Warden Athren",
        "iput" => "Iput",
        "hori" => "Hori",
        "meret" => "Meret",
        "setna" => "Overseer Setna",
        "wat" => "Wat Fell",
        "tamsin" => "Tamsin",
        "pell" => "Reverend Pell",
        "crale" => "Josias Crale"
    } as Dictionary<String, String>;
}

// By the story's stage.
function chapterNames() as Array<String> {
    return ["Marrow Street", "The Drowning School", "Tape two", "The House of Life", "Tape three", "The Countless Stones", "Tape four", "The Place Between", "Kept", "Given away"] as Array<String>;
}

function lifeBook(life as String) as ResourceId {
    if (life.equals("house")) { return Rez.JsonData.StoryHouse; }
    if (life.equals("fell")) { return Rez.JsonData.StoryFell; }
    if (life.equals("between")) { return Rez.JsonData.StoryBetween; }
    return Rez.JsonData.StorySchool;
}
