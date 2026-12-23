import Toybox.Application;
import Toybox.Audio;
import Toybox.Graphics;
import Toybox.Lang;

enum { SOUND_TICK, SOUND_HOUR, SOUND_LEARN, SOUND_ECHO, SOUND_CAT, SOUND_FIRE, SOUND_SHEEP, SOUND_GOOSE, SOUND_NOTES }

const KEEP_WARM_MS = 1500;
const SOUND_KEY = "sound";
// The speaker's middle and the part of the screen that a tap on it may land in, in screen widths.
const SPEAKER_Y = 0.062;
const SPEAKER_LOW = 0.13;
const SPEAKER_SIDE = 0.18;

function onSpeaker(width as Number, x as Number, y as Number) as Boolean {
    return y < width * SPEAKER_LOW && (x - width / 2).abs() < width * SPEAKER_SIDE;
}

function drawSpeaker(dc as Graphics.Dc, on as Boolean) as Void {
    var x = dc.getWidth() / 2;
    var y = (dc.getWidth() * SPEAKER_Y).toNumber();
    dc.setAntiAlias(true);
    dc.setFill(0xA0080A14);
    dc.fillCircle(x, y, 23);
    dc.setFill(on ? 0xFFFFC94A : 0xFFD8E4FF);
    dc.fillPolygon([[x - 13, y - 4], [x - 8, y - 4], [x - 1, y - 11], [x - 1, y + 11], [x - 8, y + 4], [x - 13, y + 4]] as Array<[Numeric, Numeric]>);
    dc.setStroke(on ? 0xFFFFC94A : 0xFFD8E4FF);
    dc.setPenWidth(3);
    if (on) {
        dc.drawArc(x, y, 7, Graphics.ARC_COUNTER_CLOCKWISE, 310, 50);
        dc.drawArc(x, y, 13, Graphics.ARC_COUNTER_CLOCKWISE, 310, 50);
    } else {
        dc.drawLine(x + 5, y - 5, x + 14, y + 5);
        dc.drawLine(x + 5, y + 5, x + 14, y - 5);
    }
    dc.setPenWidth(1);
    dc.setAntiAlias(false);
}

// One sound plays at a time. Playing the clip that is already playing stops it on the fenix 9 Pro
// (profile facts.audioReplayStops), so the notes alternate between two clips each.
class Sound {
    // Off until the player turns it on, and then as it was left.
    var on as Boolean = false;
    private var mWantsMusic as Boolean = false;
    private var mClips as Array<Array<Audio.AudioResource>> = [] as Array<Array<Audio.AudioResource>>;
    private var mSilence as Audio.AudioResource?;
    private var mMusic as Audio.AudioResource?;
    private var mLast as Audio.AudioResource?;
    private var mWorks as Boolean = false;
    private var mFlip as Number = 0;
    private var mQuietMs as Number = 0;
    private var mBusyMs as Number = 0;

    function initialize() {
        if (!(Toybox has :Audio) || !(Audio has :Output)) { return; }
        var ids = [
            [Rez.Audios.Tick], [Rez.Audios.Hour], [Rez.Audios.Learn], [Rez.Audios.Echo], [Rez.Audios.Cat], [Rez.Audios.Fire], [Rez.Audios.Sheep], [Rez.Audios.Goose],
            [Rez.Audios.Low, Rez.Audios.LowB], [Rez.Audios.Middle, Rez.Audios.MiddleB], [Rez.Audios.High, Rez.Audios.HighB]] as Array<Array<ResourceId>>;
        for (var i = 0; i < ids.size(); i++) {
            var pair = [] as Array<Audio.AudioResource>;
            for (var k = 0; k < ids[i].size(); k++) { pair.add(clip(ids[i][k])); }
            mClips.add(pair);
        }
        mSilence = clip(Rez.Audios.Silence);
        mWorks = true;
        var kept = Application.Storage.getValue(SOUND_KEY) as Boolean?;
        on = kept != null && kept;
        if (on) { keepWarm(); }
    }

    function turn() as Void {
        on = !on;
        Application.Storage.setValue(SOUND_KEY, on);
        if (on) {
            music(mWantsMusic);
            if (!mWantsMusic) { play(SOUND_LEARN); }
        } else {
            silence();
        }
    }

    private function clip(id as ResourceId) as Audio.AudioResource {
        return Application.loadResource(id) as Audio.AudioResource;
    }

    function tick(ms as Number) as Void {
        if (!mWorks || !on) { return; }
        if (mBusyMs > 0) { mBusyMs -= ms; }
        mQuietMs += ms;
        if (mQuietMs < KEEP_WARM_MS || mBusyMs > 0) { return; }
        mQuietMs = 0;
        var music = mMusic;
        if (music == null) {
            keepWarm();
        } else if (Audio.Output.getState() != Audio.Output.PLAYBACK_PLAYING) {
            start(music);
        }
    }

    // Starting a sound after a silence longer than facts.audioColdAfterMs stops the app for Audio.play.first.
    private function keepWarm() as Void {
        mQuietMs = 0;
        var silence = mSilence;
        if (silence != null) { start(silence); }
    }

    // The lullaby on a music box, over and over.
    function music(wanted as Boolean) as Void {
        mWantsMusic = wanted;
        if (!mWorks || !on || wanted == (mMusic != null)) { return; }
        if (wanted) {
            mMusic = clip(Rez.Audios.Lullaby);
            start(mMusic as Audio.AudioResource);
            return;
        }
        mMusic = null;
        keepWarm();
    }

    private function start(clip as Audio.AudioResource) as Void {
        try {
            if (clip == mLast && Audio.Output.getState() == Audio.Output.PLAYBACK_PLAYING) { return; }
            mLast = clip;
            Audio.Output.play(clip, 0);
        } catch (e) {
            mWorks = false;
        }
    }

    function play(which as Number) as Void {
        if (!mWorks || !on) { return; }
        mFlip = 1 - mFlip;
        mQuietMs = 0;
        mBusyMs = 900;
        var pair = mClips[which];
        start(pair[mFlip % pair.size()]);
    }

    // 0 is low and 2 is high.
    function note(which as Number) as Void {
        play(SOUND_NOTES + which);
    }

    function stop() as Void {
        mWantsMusic = false;
        if (on) { silence(); }
    }

    private function silence() as Void {
        if (!mWorks) { return; }
        mMusic = null;
        mBusyMs = 0;
        try {
            Audio.Output.stop();
        } catch (e) {
            mWorks = false;
        }
    }
}
