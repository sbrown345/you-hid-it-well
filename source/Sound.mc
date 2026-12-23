import Toybox.Application;
import Toybox.Audio;
import Toybox.Lang;

enum { SOUND_TICK, SOUND_HOUR, SOUND_LEARN, SOUND_ECHO, SOUND_CAT, SOUND_FIRE, SOUND_SHEEP, SOUND_GOOSE, SOUND_NOTES }

const KEEP_WARM_MS = 1500;

// One sound plays at a time. Playing the clip that is already playing stops it on the fenix 9 Pro
// (profile facts.audioReplayStops), so the notes alternate between two clips each.
class Sound {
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
        keepWarm();
    }

    private function clip(id as ResourceId) as Audio.AudioResource {
        return Application.loadResource(id) as Audio.AudioResource;
    }

    function tick(ms as Number) as Void {
        if (!mWorks) { return; }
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
    function music(on as Boolean) as Void {
        if (!mWorks || on == (mMusic != null)) { return; }
        if (on) {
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
        if (!mWorks) { return; }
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
        if (!mWorks) { return; }
        mMusic = null;
        try {
            Audio.Output.stop();
        } catch (e) {
            mWorks = false;
        }
    }
}
