import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Timer;
import Toybox.WatchUi;

(:debug)
const DIAGNOSTICS = true;
(:release)
const DIAGNOSTICS = false;

const LOG_MS = 2000;
// A frame takes up to 170 ms on the watch. The game goes on by all of that, or it would run slow.
const MAX_STEP_MS = 180;
const LOAD_MS = 60;
// A message covers the game for less than this, and then nothing has to load again.
const COVERED_MS = 1500;
const RETRY_MS = 500;
// Parts of the screen's width and height where one touch zone ends and the next begins.
const SKY_PART = 0.17;
const TURN_TOP = 0.42;
const HERO_TOP = 0.52;
const HERO_LOW = 0.82;
const SIDE_PART = 0.33;
const STICK_PART = 0.68;

class HidApp extends Application.AppBase {
    private var mView as GameView?;

    function initialize() {
        AppBase.initialize();
    }

    function onStop(state as Dictionary?) as Void {
        var view = mView;
        if (view != null) { view.pack(); }
    }

    function getInitialView() as [WatchUi.Views] or [WatchUi.Views, WatchUi.InputDelegates] {
        var view = new GameView();
        mView = view;
        return [view, new GameInput(view)];
    }
}

// The title, then pictures, then a life, and so on: which of them is on is all in the story's stage.
class GameView extends WatchUi.View {
    var story as Story = new Story();
    var play as Play?;
    var plates as Plates?;
    var title as Title?;
    // Where a finger that steers has slid to since the last frame. A slide sends dozens of events a second, and only the
    // last one counts.
    var finger as Array<Number>?;
    // For Pilot.
    var pilot as Boolean = false;
    var choice as Number = 0;
    var reading as Boolean = false;
    var walking as Boolean = false;
    var toX as Float = 0.0;
    var toY as Float = 0.0;
    var near as Float = 1.0;
    private var mSound as Sound?;
    private var mFrame as Dictionary = {} as Dictionary;
    private var mWidth as Number = 0;
    private var mHeight as Number = 0;
    private var mShown as Boolean = false;
    // Never drawn. They are the only thing that hears a finger land and lift, but where one is no tap is heard, so they
    // are only there to walk by.
    private var mZones as Array<WatchUi.Drawable> = [] as Array<WatchUi.Drawable>;
    private var mWalking as Boolean = false;
    private var mOpening as Boolean = false;
    private var mCovered as Timer.Timer = new Timer.Timer();
    private var mRetryAt as Number = 0;
    private var mLast as Number = 0;
    // Where one is on the way to while a world is painted.
    private var mSign as String?;
    private var mSignLabel as Label?;
    private var mFrames as Number = 0;
    private var mFrom as Number = 0;

    function initialize() {
        View.initialize();
    }

    function onLayout(dc as Graphics.Dc) as Void {
        mWidth = dc.getWidth();
        mHeight = dc.getHeight();
        mZones = zones(mWidth, mHeight);
    }

    private function zones(width as Number, height as Number) as Array<WatchUi.Drawable> {
        var sky = (height * SKY_PART).toNumber();
        var turn = (height * TURN_TOP).toNumber();
        var top = (height * HERO_TOP).toNumber();
        var low = (height * HERO_LOW).toNumber();
        var side = (width * SIDE_PART).toNumber();
        return [
            zone("sky", 0, 0, width, sky),
            zone("stick", 0, sky, side, turn - sky),
            zone("stick", width - side, sky, side, turn - sky),
            zone("stick", 0, turn, side, height - turn),
            zone("stick", width - side, turn, side, height - turn),
            zone("stick", side, sky, width - 2 * side, top - sky),
            zone("hero", side, top, width - 2 * side, low - top),
            zone("stick", side, low, width - 2 * side, height - low)
        ] as Array<WatchUi.Drawable>;
    }

    private function zone(name as String, x as Number, y as Number, wide as Number, high as Number) as WatchUi.Selectable {
        return new WatchUi.Selectable({:identifier => name, :locX => x, :locY => y, :width => wide, :height => high});
    }

    function onShow() as Void {
        mCovered.stop();
        mLast = System.getTimer();
        WatchUi.requestUpdate();
    }

    function onHide() as Void {
        var p = play;
        if (p != null && p.walk != null) { (p.walk as Walk).stop(); }
        mCovered.start(method(:pack), COVERED_MS, false);
    }

    // Gives back the graphics memory, which an app under another one keeps otherwise (the watch never calls its onStop).
    // Whoever comes back goes on from the same place.
    function pack() as Void {
        mCovered.stop();
        if (play != null) { (play as Play).keep(); }
        mOpening = mOpening || play != null || plates != null;
        dropLife();
        plates = null;
        title = null;
        var sound = mSound;
        if (sound != null) { sound.stop(); }
        mShown = false;
    }

    private function dropLife() as Void {
        var p = play;
        if (p != null) { p.world.close(); }
        play = null;
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        var now = System.getTimer();
        var ms = now - mLast;
        mLast = now;
        if (ms > MAX_STEP_MS * 4) { ms = MAX_STEP_MS * 4; }
        try {
            frame(dc, ms);
        } catch (e instanceof Graphics.OutOfGraphicsMemoryException) {
            noRoom();
        }
        if (mSound != null) { (mSound as Sound).tick(ms); }
        if (DIAGNOSTICS) {
            $.fly(self, ms);
            log(now);
        }
        var p = play;
        var walking = p != null && p.walk != null && plates == null && !p.covered();
        if (walking != mWalking) {
            mWalking = walking;
            finger = null;
            if (p != null && p.walk != null) { (p.walk as Walk).letGo(); }
            setLayout(walking ? mZones : [] as Array<WatchUi.Drawable>);
        }
        WatchUi.requestUpdate();
    }

    // Back to the title, with the game that is saved. One that was only just started again isn't.
    private function noRoom() as Void {
        System.println("#E no memory");
        dropLife();
        plates = null;
        mOpening = false;
        story = new Story();
        mRetryAt = System.getTimer() + RETRY_MS;
    }

    // A press in a life, by a key or, with -1, by a finger. What it opens needs room for its pictures.
    function press(key as Number, x as Number, y as Number) as Void {
        var p = play;
        if (p == null) { return; }
        try {
            if (key < 0) {
                p.tap(x, y);
            } else {
                p.key(key);
            }
        } catch (e instanceof Graphics.OutOfGraphicsMemoryException) {
            noRoom();
        }
    }

    function turnSound() as Void {
        var sound = mSound;
        if (sound != null) { sound.turn(); }
    }

    // Opens what the story's stage says at the next frame, where running out of memory is survived and nothing holds on
    // to the life before.
    function begin() as Void {
        mOpening = true;
    }

    function jump(chapters as Array<Array<Array>>, chapter as Number, step as Number) as Void {
        story.jump(chapters, chapter, step);
        begin();
    }

    function jumpBack() as Void {
        story.jumpBack();
        begin();
    }

    private function frame(dc as Graphics.Dc, ms as Number) as Void {
        if (!mShown) {
            dc.setColor(LID, LID);
            dc.clear();
            mShown = true;
            return;
        }
        if (mSound == null) {
            mSound = new Sound();
            mFrame = WatchUi.loadResource(Rez.JsonData.StoryFrame) as Dictionary;
        }
        if (mOpening) {
            mOpening = false;
            open();
        }
        if (title == null && plates == null && play == null) {
            if (System.getTimer() < mRetryAt) { return; }
            title = new Title(mWidth, story, mSound as Sound);
            (mSound as Sound).music(true);
        }
        var t = title;
        if (t != null) {
            t.draw(dc, ms);
            return;
        }
        var p = play;
        var pictures = plates;
        if (pictures != null) {
            pictures.draw(dc, ms);
            var ready = p == null || p.load(LOAD_MS);
            if (!pictures.over()) {
                if (pictures.at() != story.page) { story.turnTo(pictures.at()); }
                return;
            }
            if (!ready) {
                waiting(dc, (p as Play).loaded);
                return;
            }
            plates = null;
            if (p == null) {
                nextStage();
            } else {
                p.unseen = false;
            }
            return;
        }
        if (p == null) { return; }
        if (!p.load(LOAD_MS)) {
            dc.setColor(LID, LID);
            dc.clear();
            waiting(dc, p.loaded);
            var text = mSign;
            if (text != null) { (mSignLabel as Label).draw(dc, mWidth / 2, mWidth / 2, text); }
            return;
        }
        mSign = null;
        var at = finger;
        if (at != null) {
            finger = null;
            if (p.walk != null && !p.covered()) { steer(p.walk as Walk, at[0], at[1]); }
        }
        // The GPU draws the picture while the app works out the next one.
        p.draw(dc, ms);
        p.advance(ms > MAX_STEP_MS ? MAX_STEP_MS : ms);
        if (p.moving) {
            mSign = p.sign;
            mSignLabel = new Label(mWidth * 4 / 5, Graphics.FONT_SMALL, 0xFFE9A8);
            dropLife();
            begin();
        } else if (p.ending != 0) {
            story.enter(p.ending > 0 ? p.ending : story.stage + 1);
            dropLife();
            begin();
        }
    }

    function steer(w as Walk, x as Numeric, y as Numeric) as Void {
        w.hold(x - mWidth / 2, mHeight * STICK_PART - y);
    }

    // Lamps along the bottom that come on as the world is painted.
    private function waiting(dc as Graphics.Dc, part as Float) as Void {
        dc.setAntiAlias(true);
        for (var i = 0; i < 9; i++) {
            var a = (i - 4) * 0.13;
            dc.setFill(i < part * 9 ? 0xFFFFE9A8 : 0xFF39446E);
            dc.fillCircle(mWidth / 2 + Toybox.Math.sin(a) * mWidth * 0.42, mWidth / 2 + Toybox.Math.cos(a) * mWidth * 0.42, 6);
        }
        dc.setAntiAlias(false);
    }

    // Starts what the story's stage says.
    private function open() as Void {
        title = null;
        var sound = mSound as Sound;
        var stage = story.stage;
        if (stage == STAGE_OPENING) {
            sound.music(true);
            show(mFrame["opening"] as Array<Dictionary>, "");
        } else if (stage == STAGE_KEEP || stage == STAGE_GIVE) {
            sound.music(true);
            show(mFrame[stage == STAGE_KEEP ? "keep" : "give"] as Array<Dictionary>, "");
        } else {
            sound.music(false);
            var index = story.life();
            var id = LIFE_NAMES[index];
            var life = WatchUi.loadResource($.lifeBook(id)) as Dictionary;
            if ((stage - STAGE_LIVES) % 2 == 1) {
                show(life["after"] as Array<Dictionary>, id);
                return;
            }
            checkRoom();
            play = new Play(mWidth, mHeight, story, index, life, mFrame["song"] as Song, $.names(), sound);
            // Only for whoever comes to a life, not for whoever comes back to it.
            if (story.place == null && story.hour != LAST_HOUR) {
                (play as Play).unseen = true;
                show([life["feet"]] as Array<Dictionary>, id);
            }
        }
    }

    private function show(pages as Array<Dictionary>, life as String) as Void {
        var some = [] as Array<Dictionary>;
        for (var i = 0; i < pages.size(); i++) {
            var when = pages[i]["when"] as String;
            var not = when.find("!") == 0;
            if (when.length() == 0 || story.knows(life, not ? when.substring(1, when.length()) as String : when) != not) { some.add(pages[i]); }
        }
        plates = new Plates(mWidth, some, $.names(), mFrame["song"] as Song, mSound as Sound, story.page);
    }

    private function nextStage() as Void {
        var stage = story.stage;
        if (stage == STAGE_KEEP) {
            // It is still morning there, and the cat asks again.
            story.enter(STAGE_LIVES + 2 * BETWEEN);
            story.hour = LAST_HOUR;
            var at = mFrame["again"] as Array<Numeric>;
            story.place = [at[0].toFloat(), at[1].toFloat(), at[2].toFloat()] as Array<Float>;
            story.save();
        } else if (stage == STAGE_GIVE) {
            story.finish();
            return;
        } else {
            story.enter(stage + 1);
        }
        open();
    }

    private function log(now as Number) as Void {
        mFrames++;
        if (now - mFrom < LOG_MS) { return; }
        var p = play;
        var w = p == null ? null : p.walk;
        System.println("#F fps=" + mFrames * 1000 / (now - mFrom) + (w == null ? "" : " at=" + w.hero.x.format("%.1f") + "," + w.hero.y.format("%.1f") + "," + w.hero.z.format("%.1f") + " hour=" + w.world.shop.hour + " seen=" + w.world.town.seen())
            + " stage=" + story.stage + " free=" + System.getSystemStats().freeMemory);
        mFrames = 0;
        mFrom = now;
    }
}

// The first thing one sees: the name, and where to go on from.
class Title {
    private var mPicture as WatchUi.BitmapResource;
    private var mWidth as Number;
    private var mClock as Number = 0;
    private var mTop as Label;
    private var mLow as Label;
    private var mItems as Array<String>;
    private var mPicked as Number = 0;
    private var mPick as Label;
    private var mWhere as Label;
    private var mPlace as String;
    private var mSound as Sound;

    function initialize(width as Number, story as Story, sound as Sound) {
        mWidth = width;
        mSound = sound;
        mPicture = WatchUi.loadResource($.plate("title")) as WatchUi.BitmapResource;
        mTop = new Label(width * 9 / 10, Graphics.FONT_MEDIUM, 0xFFE9A8);
        mLow = new Label(width * 9 / 10, Graphics.FONT_MEDIUM, 0xFFE9A8);
        mPick = new Label(width * 3 / 5, Graphics.FONT_XTINY, INK);
        mWhere = new Label(width * 3 / 4, Graphics.FONT_XTINY, 0xA8B0D8);
        mPlace = story.begun() ? $.chapterNames()[story.stage] : story.finished ? "Hold UP to pick a part" : "";
        mItems = story.begun() ? ["CARRY ON", "START AGAIN", "SOUND"] : ["PRESS START", "SOUND"];
    }

    // The key that is held for the menu has already moved this on.
    function unpick() as Void {
        mPicked = 0;
    }

    // True when the game begins.
    function press(key as Number, story as Story) as Boolean {
        var last = mItems.size() - 1;
        if (key == WatchUi.KEY_UP || key == WatchUi.KEY_DOWN) {
            mPicked = (mPicked + (key == WatchUi.KEY_UP ? last : 1)) % mItems.size();
            return false;
        }
        if (mPicked == last) {
            mSound.turn();
            return false;
        }
        if (mPicked == 1) { story.restart(); }
        return true;
    }

    function draw(dc as Graphics.Dc, ms as Number) as Void {
        mClock += ms;
        dc.drawBitmap((mWidth - mPicture.getWidth()) / 2, 0, mPicture);
        mTop.draw(dc, mWidth / 2, (mWidth * 0.16).toNumber(), "YOU HID");
        mLow.draw(dc, mWidth / 2, (mWidth * 0.26).toNumber(), "IT WELL");
        var many = mItems.size();
        var onSound = mPicked == many - 1;
        var text = onSound ? (mSound.on ? "TURN SOUND OFF" : "TURN SOUND ON") : mItems[mPicked];
        if (many > 2 || onSound || mClock / 700 % 3 != 2) { mPick.draw(dc, mWidth / 2, (mWidth * 0.88).toNumber(), text); }
        var about = onSound ? "" : mPicked == 0 ? mPlace : "From the beginning";
        if (about.length() > 0) { mWhere.draw(dc, mWidth / 2, (mWidth * 0.8).toNumber(), about); }
        for (var i = 0; i < many; i++) {
            dc.setFill(i == mPicked ? 0xFFFFC94A : 0xFF6A7296);
            dc.fillCircle(mWidth / 2 + (i * 2 - many + 1) * 8, mWidth * 0.94, 4);
        }
        $.drawSpeaker(dc, mSound.on);
    }
}

class GameInput extends WatchUi.BehaviorDelegate {
    private var mView as GameView;
    private var mWide as Number;
    private var mTall as Number;
    private var mSteering as Boolean = false;
    // A finger is on the hero or the sky, and hasn't slid. It counts when it lifts, so that a drag from there still steers.
    private var mOnHero as Boolean = false;
    private var mOnSky as Boolean = false;

    function initialize(view as GameView) {
        BehaviorDelegate.initialize();
        mView = view;
        var settings = System.getDeviceSettings();
        mWide = settings.screenWidth;
        mTall = settings.screenHeight;
    }

    // The title and the pictures take any press. True when one did.
    private function turned(key as Number) as Boolean {
        var title = mView.title;
        if (title != null) {
            if (title.press(key, mView.story)) { mView.begin(); }
            return true;
        }
        var plates = mView.plates;
        if (plates == null) { return false; }
        plates.press();
        return true;
    }

    function onKeyPressed(event as WatchUi.KeyEvent) as Boolean {
        var key = event.getKey();
        if (key != WatchUi.KEY_ENTER && key != WatchUi.KEY_UP && key != WatchUi.KEY_DOWN) { return false; }
        if (turned(key)) { return true; }
        mView.press(key, 0, 0);
        return true;
    }

    function onKeyReleased(event as WatchUi.KeyEvent) as Boolean {
        var key = event.getKey();
        // A long hold of UP ends as KEY_MENU.
        if (key != WatchUi.KEY_UP && key != WatchUi.KEY_DOWN && key != WatchUi.KEY_MENU) { return false; }
        var play = mView.play;
        if (play != null) { play.release(); }
        return true;
    }

    function onKey(event as WatchUi.KeyEvent) as Boolean {
        return event.getKey() != WatchUi.KEY_ESC;
    }

    // BACK is under the thumb that steadies the watch while a finger presses UP, so one press isn't enough.
    function onBack() as Boolean {
        var play = mView.play;
        return play != null && mView.plates == null && !play.askToLeave();
    }

    function onMenu() as Boolean {
        var title = mView.title;
        if (title != null) {
            title.unpick();
            $.showChapters(mView);
        }
        return true;
    }

    // On the title it's for whoever has no buttons to hold. Anywhere else it's a slow tap.
    function onHold(event as WatchUi.ClickEvent) as Boolean {
        return mView.title != null ? onMenu() : onTap(event);
    }

    // Zones say when a finger lands and lifts, and taps say exactly where: walking needs the first, panels the second.
    function onTap(event as WatchUi.ClickEvent) as Boolean {
        var at = event.getCoordinates();
        if ((mView.title != null || mView.plates != null) && $.onSpeaker(mWide, at[0], at[1])) {
            mView.turnSound();
            return true;
        }
        if (turned(-1)) { return true; }
        var play = mView.play;
        if (play == null || !play.covered()) { return true; }
        mView.press(-1, at[0], at[1]);
        return true;
    }

    private function walk() as Walk? {
        var play = mView.play;
        return play == null || mView.plates != null || play.covered() ? null : play.walk;
    }

    function onSelectable(event as WatchUi.SelectableEvent) as Boolean {
        var w = walk();
        if (w == null) { return true; }
        var zone = event.getInstance() as WatchUi.Selectable;
        if (zone.getState() == :stateHighlighted) {
            if ("sky".equals(zone.identifier)) {
                mOnSky = true;
            } else if ("hero".equals(zone.identifier)) {
                mOnHero = true;
            } else {
                steer(w, zone.locX + zone.width / 2, zone.locY + zone.height / 2);
            }
        } else {
            if (mOnHero && "hero".equals(zone.identifier)) { mView.press(WatchUi.KEY_ENTER, 0, 0); }
            if (mOnSky && "sky".equals(zone.identifier)) { (mView.play as Play).sky(); }
            mOnHero = false;
            mOnSky = false;
            letGo(w);
        }
        return true;
    }

    // A finger that slides from one zone to the next lights nothing, but sends drags.
    function onDrag(event as WatchUi.DragEvent) as Boolean {
        var type = event.getType();
        if (mSteering && type == WatchUi.DRAG_TYPE_CONTINUE) {
            mView.finger = event.getCoordinates();
            return true;
        }
        var w = walk();
        if (w == null) { return true; }
        mOnHero = false;
        mOnSky = false;
        if (type == WatchUi.DRAG_TYPE_STOP) {
            letGo(w);
        } else {
            var at = event.getCoordinates();
            if (mSteering || at[1] > mTall * SKY_PART) { steer(w, at[0], at[1]); }
        }
        return true;
    }

    private function steer(w as Walk, x as Numeric, y as Numeric) as Void {
        mSteering = true;
        mView.steer(w, x, y);
    }

    private function letGo(w as Walk) as Void {
        mSteering = false;
        mView.finger = null;
        w.letGo();
    }
}
