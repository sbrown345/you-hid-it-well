import Toybox.Lang;
import Toybox.WatchUi;

const BACK_ID = -1;

// A way into any part of the story, for trying things out. Holding UP on the title opens it.
function showChapters(view as GameView) as Void {
    var chapters = WatchUi.loadResource(Rez.JsonData.StoryJumps) as Array<Array<Array>>;
    var names = $.chapterNames();
    var menu = new WatchUi.Menu2({:title => "Jump to"});
    if (view.story.jumped()) { menu.addItem(new WatchUi.MenuItem("Back to my game", "Undo the jumps", BACK_ID, null)); }
    for (var i = 0; i < names.size(); i++) { menu.addItem(new WatchUi.MenuItem(names[i], null, i, null)); }
    WatchUi.pushView(menu, new ChapterInput(view, chapters), WatchUi.SLIDE_UP);
}

class ChapterInput extends WatchUi.Menu2InputDelegate {
    private var mView as GameView;
    private var mChapters as Array<Array<Array>>;

    function initialize(view as GameView, chapters as Array<Array<Array>>) {
        Menu2InputDelegate.initialize();
        mView = view;
        mChapters = chapters;
    }

    function onSelect(item as WatchUi.MenuItem) as Void {
        var chapter = item.getId() as Number;
        if (chapter == BACK_ID) {
            mView.jumpBack();
        } else if (mChapters[chapter].size() == 1) {
            mView.jump(mChapters, chapter, 0);
        } else {
            var steps = mChapters[chapter];
            var menu = new WatchUi.Menu2({:title => item.getLabel()});
            for (var i = 0; i < steps.size(); i++) {
                var when = steps[i][1] as String;
                menu.addItem(new WatchUi.MenuItem(steps[i][0] as String, when.length() == 0 ? null : when, i, null));
            }
            WatchUi.pushView(menu, new StepInput(mView, mChapters, chapter), WatchUi.SLIDE_LEFT);
            return;
        }
        WatchUi.popView(WatchUi.SLIDE_DOWN);
    }
}

class StepInput extends WatchUi.Menu2InputDelegate {
    private var mView as GameView;
    private var mChapters as Array<Array<Array>>;
    private var mChapter as Number;

    function initialize(view as GameView, chapters as Array<Array<Array>>, chapter as Number) {
        Menu2InputDelegate.initialize();
        mView = view;
        mChapters = chapters;
        mChapter = chapter;
    }

    function onSelect(item as WatchUi.MenuItem) as Void {
        mView.jump(mChapters, mChapter, item.getId() as Number);
        WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
        WatchUi.popView(WatchUi.SLIDE_DOWN);
    }
}
