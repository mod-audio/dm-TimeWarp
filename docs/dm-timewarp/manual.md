# TimeWarp — User Manual

**A granular delay, looper & sampler built for sonic exploration.** A plugin by Dave Mollen (DM Audio).

For TimeWarp 1.2 · December 2026 edition

## 1. What TimeWarp does

TimeWarp records what you play into a **buffer**, then plays it back as a cloud of tiny overlapping pieces of sound
called **grains**. Because each grain is played on its own, TimeWarp can **stretch time and change pitch independently**:
slow a phrase down without lowering it, play it backwards, freeze one moment, or send it an octave up and feed it back
into itself.

It fills the buffer in three ways, the **Sample Mode**:

* **Delay:** a delay line, with the delay time set by the Time knob.
* **Looper:** the buffer is as long as your first recording.
* **Sampler:** the buffer holds an audio file you load.

You can record and overdub in all three modes. The results go from subtle enhancements to lush soundscapes.

Connect a **MIDI** keyboard or sequencer and TimeWarp becomes **polyphonic**: each note plays the buffer at its own pitch,
with up to 8 voices, turning any sound into a playable, multi-layered instrument.

> [!NOTE] Good to know
> TimeWarp is stereo in and stereo out, with its own Dry and Wet levels, so it can sit anywhere in a pedalboard. The
> presets that play only the processed sound set Dry to its minimum.

## 2. Quick start

1. **Add TimeWarp** to a pedalboard, after your instrument.
2. **Leave Sample Mode on Delay**, as it starts. The Time knob sets the delay time (2000 ms to start with).
3. **Turn Record / Dub on and play.** While it is on, what you play goes into the buffer. Play / Stop is already on, so
   you hear the grains right away.
4. **Turn Stretch to −1.** The grains now run backwards through the buffer: you hear what you play in reverse.
5. **Bring Stretch back to 1 and turn Pitch to 12.** The grains play an octave up.
6. **Press Erase** to clear the buffer before you try something else.

**The one trick to learn:** the buffer keeps what you recorded until you erase it. **Erase before you load a preset**, or
the new settings will play what is still in the buffer in unexpected ways.

> [!NOTE] To check
> Steps 3 to 5 follow Dave's control descriptions and his presets (Back In Time is Stretch −1, Stardust is Pitch 12),
> not a test on a unit. Check them on a device before this manual goes online.

## 3. The controls

All the controls are on the panel. Every one of them can be assigned to the device's actuators.

### Switches

![Switches (1 to 4) and granular controls (5 to 13)](images/dm-timewarp-controls-switches-granular.webp)

| # | Control | What it does |
| ----- | ----- | ----- |
| 1 | On / Off | Turns the effect on or off (bypass). |
| 2 | Record / Dub | Starts recording, or overdubbing, into the buffer. Off to start with. |
| 3 | Play / Stop | Starts or stops playback. On to start with. |
| 4 | Erase | Clears the buffer. |

### Granular controls

| # | Control | Range (default) | What it does |
| ----- | ----- | ----- | ----- |
| 5 | Scan | 0 to 1 (0) | The position in the buffer the grains are taken from. |
| 6 | Spray | 0 to 500 ms (0) | Random variation in each grain's position. Turn it up for more random, diffuse textures; at 0, glitchy, digital sounds. |
| 7 | Freeze | off / on (off) | Holds the playback position where it is. Scan still moves it, but Stretch no longer advances it. |
| 8 | Stretch | −2 to 2 (1) | Playback speed and direction through the buffer. 0 holds the position still, −1 plays in reverse, 2 at double speed. |
| 9 | Size | 0 to 1 (1) | The length of each grain. Fully counter-clockwise: 10 ms, the shortest. Middle: 500 ms. Fully clockwise: the whole buffer. |
| 10 | Density | 1 to 16 (1) | How many grains play at once. Fully counter-clockwise: one grain at a time. |
| 11 | Stereo | 0 to 1 (0) | How the grains spread. At 0 all grains are mono; at 1 each grain is panned hard left or right at random. |
| 12 | Detune | −100 to 100 cents (0) | Fine pitch, in cents. |
| 13 | Pitch | −24 to 24 semitones (0) | Pitch, in semitones. |

**Straight playback or grains.** With Density fully counter-clockwise and Size fully clockwise, TimeWarp plays the whole
buffer back with no overlap: you hear it straight. Move Density or Size away from there and you are in granular
territory.

> [!NOTE] To check
> Density: Dave's PDF (updated 2026-12-05) still says "At full clockwise you will get 8 grains at a time", but the plugin
> allows 1 to 16, and his presets In The Clouds (12) and Back To The Future (16) go above 8. His 12-12 forum post says
> only "Allow a higher value for the density parameter". This manual says 16. Question for Dave: the PDF says 8, the
> plugin allows 16, which is right?

### Buffer controls

![Buffer controls (14 to 19)](images/dm-timewarp-controls-buffer.webp)

| # | Control | Range (default) | What it does |
| ----- | ----- | ----- | ----- |
| 14 | Sample | a file | The audio file to load. Active only when Sample Mode is Sampler. |
| 15 | Sample Mode | Delay, Looper, Sampler (Delay) | How the buffer is written: see below. |
| 16 | Time | 10 to 10000 ms (2000) | The delay time. Only in Delay mode. |
| 16 | Length | 0 to 1 (1) | The buffer length, as a fraction of the loaded sample or the recorded loop. Only in Looper and Sampler mode. |
| 17 | Highpass | 20 to 20000 Hz (20) | Cutoff of the high-pass filter in the feedback path. |
| 17 | Lowpass | 20 to 20000 Hz (20000) | Cutoff of the low-pass filter in the feedback path. |
| 18 | Recycle | 0 to 1 (0) | What is fed back: at 0 only the original signal, at 1 only the processed signal. |
| 19 | Feedback | 0 to 1 (1) | How much is fed back while you overdub. |

**Sample Mode**

* **Delay:** the delay time is the Time knob.
* **Looper:** the delay time is the length of your first recording.
* **Sampler:** the delay time is the length of the file you loaded with Sample.

You can record and overdub in each of these modes.

The two filters sit in the feedback path, and they only work while you record or overdub. Recycle sets the balance
between the original and the processed sound in that path; Feedback sets the overall amount.

**Sample files.** TimeWarp reads AAC, ADPCM, AIFF, ALAC, CAF, FLAC, MKV, MP1, MP2, MP3, MP4, OGG, Vorbis, WAV and WebM.
A file must be mono or stereo, and between 10 ms and 1 minute long.

> [!NOTE] To check
> Where to put the files: the plugin lists files of the types Audio Loops, Audio Recordings and Audio Tracks (its TTL).
> My inference is that these are the folders of the same names in the device's file manager. Check on a unit.

### MIDI controls

![MIDI controls (20 to 23) and mix controls (24 and 25)](images/dm-timewarp-controls-midi-mix.webp)

| # | Control | Range (default) | What it does |
| ----- | ----- | ----- | ----- |
| 20 | Attack | 0.1 to 15000 ms (1) | The amplitude envelope of each voice. |
| 20 | Decay | 1 to 30000 ms (5) | |
| 20 | Sustain | 0 to 1 (1) | |
| 20 | Release | 1 to 30000 ms (5) | |
| 21 | MIDI | off / on (off) | Turns MIDI control on. See below. |
| 22 | Sync Position | off / on (off) | On: all voices share one playback position, and new notes follow the first active voice. Off: each voice has its own. |
| 23 | Voices | 1 to 8 (1) | How many notes can sound at once. |

**With MIDI on:** MIDI notes set the pitch and trigger the voices. Middle C plays the original pitch. Pitch bend bends
the pitch, velocity sets the volume, and the sustain pedal holds notes until you release it.

### Mix controls

| # | Control | Range (default) | What it does |
| ----- | ----- | ----- | ----- |
| 24 | Dry | −70 to 12 dB (0) | The level of your direct sound. |
| 25 | Wet | −70 to 12 dB (0) | The level of the processed sound. |

## 4. Recipes: the presets

TimeWarp comes with these presets, by Dave. **Before you load one, stop recording and press Erase**: a preset can change
what is in the buffer a lot.

### Ascension

Clouds of sound that keep rising in pitch. The rise comes from Detune at 20 cents, Recycle at 1 and Feedback at 0.74:
each pass goes back in a little higher.

### Back In Time

Plays what you play in reverse: Stretch at −1.

### Back To The Future

Evolving clouds of sound: your playing is time-stretched and played in reverse, with Stretch at −0.2.

### In The Clouds

A reverb-like cloud. Size at 0.18 and Density at 12 make the texture; Spray at 182 ms makes it more diffuse, and Stereo
at 0.75 adds width without losing focus.

### Slow Motion

A loop in slow motion (Looper mode). Press **Record / Dub** to start recording and again to stop. The loop plays back as
a cloud of sound at 0.3× speed (Stretch 0.3).

You can also stop recording with **Play / Stop**, if it was off: Record / Dub then stays on, and you can overdub right
away.

### Stardust

Your playing comes back one octave up and is fed back into the delay: a recirculating octave-up effect. Pitch at 12,
Recycle at 0.33, Feedback at 0.71, and the Lowpass at 2.3 kHz rolls off some highs.

### Telescope

A sampler you play with MIDI (Sampler mode, MIDI on, 8 voices). Choose a file with **Sample**, connect your MIDI device
or a MIDI generator to TimeWarp, and play a note to start playback. Move **Scan** to scrub through the sample. The
position stays put because Stretch is at 0; Freeze would do the same.

### Temporal Drift

A delay with random timing: Spray adds a random offset of up to 200 ms, renewed every 500 ms.

### Wormhole

A digital-sounding, slowly evolving texture: pitched up, time-stretched and chopped into very small pieces. The digital
character comes from Spray at 0 ms. Move Size or Density to hear the grain size as distinct frames.

### Default

TimeWarp's starting point, as a preset: a 250 ms delay (Delay mode) with Detune at 5 cents and Feedback at 0.66.

## 5. Tips

**Glitchy or smooth.** Spray at 0 gives glitchy, digital sounds; turn it up for more random, diffuse textures.

**Hold a moment.** Freeze, or Stretch at 0, holds the playback position; Scan still moves it.

**Add movement with CV.** Modulate different controls with CV signals to create more movement, as Dave suggests.

**Play the pitch with your feet.** Dave made his sequencer plugin, dm-Seq, to control TimeWarp's pitch with
footswitches: try the two together.

**Always find 0.** When you assign a knob to Pitch or Stretch, set 0 as the minimum or the maximum of its range. You lose
part of the knob's range, but you can always reach 0.

**Overdub straight away.** In Looper mode, stop your first recording with Play / Stop (if it was off) instead of
Record / Dub: Record / Dub stays on and you are already overdubbing.

**Shape the repeats.** Highpass and Lowpass only act on what is fed back, and only while you record or overdub.

## 6. Questions & answers

### Nothing comes out of TimeWarp.

Check that Play / Stop is on, that Record / Dub is on (in Delay mode, the buffer only fills while it is on) and that
Wet is not at its minimum.

### Is it stereo?

Yes: two inputs and two outputs. Stereo spreads the grains across the two sides.

### How many notes can I play over MIDI?

Up to 8 at once: set Voices, and turn MIDI on.

### Which audio files can I load?

Mono or stereo files between 10 ms and 1 minute long, in AAC, ADPCM, AIFF, ALAC, CAF, FLAC, MKV, MP1, MP2, MP3, MP4,
OGG, Vorbis, WAV or WebM. Set Sample Mode to Sampler first.

### How long can the buffer be?

About 1 minute. If a file is longer, the part beyond that limit is ignored.

### A preset sounds strange.

The buffer still holds what you played before. Stop recording, press Erase, then load the preset.

> [!NOTE] To check
> "Nothing comes out": the answer about Record / Dub in Delay mode is my inference from the presets (all the Delay-mode
> presets that process what you play have Record / Dub on). Check on a unit.

## 7. Specifications

| Field | Value |
| ----- | ----- |
| Plugin | TimeWarp (dm-TimeWarp), by Dave Mollen (DM) |
| Type | Granular delay, looper and sampler |
| Audio | Stereo: 2 inputs, 2 outputs |
| MIDI | 1 input (notes, velocity, pitch bend, sustain) |
| Voices | Up to 8 |
| Platforms | MOD Dwarf, MOD Duo X, MOD Duo |
| Presets | 10 |
| Licence | GPL-3.0 |
| Source | [github.com/davemollen/dm-TimeWarp](https://github.com/davemollen/dm-TimeWarp) |
| Plugin version | 1.2 |
