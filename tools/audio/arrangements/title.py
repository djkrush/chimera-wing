"""The main menu's song: the browser game's title song (legacy/js/audio.js, `title`), which the owner said "did
work pretty well" and asked to have ported or remixed (2026-12-03).

`title` is the old song's own bars (OLD: D and C sharp, the climb through F sharp, the theme, the climb again)
on approved instruments, laid out as 32 bars with a build-up and a breakdown (FORM). What is not the old song:
its timpani and orchestra hit have no approved instrument and are left out; the piano riff is moved a
sixteenth earlier so that it is on the beat; a piano chord marks the first beat of the loop and of each theme.
The remixes are the same theme as an idea in the styles in use; the idea's answer is new (the old climb's tune
does not fit under the theme's chords)."""
from compose import *
from styles import *

OLD = {
    "strings": [
        "D3+A3+D4+F#4:16",
        "C#3+G#3+C#4+F4:16",
        "D3+A3+D4+F#4:16",
        "C#3+G#3+C#4+F4:16",
        "F#3+C#4+F#4+A#4:16",
        "E3+B3+E4+G#4:16",
        "D3+A3+D4+F#4:16",
        "E3+B3+E4+G#4:16",
        "D3+A3+D4+F#4:16",
        "C#3+G#3+C#4+F4:16",
        "D3+A3+D4+F#4:16",
        "C#3+G#3+C#4+F4:16",
        "F#3+C#4+F#4+A#4:16",
        "E3+B3+E4+G#4:16",
        "D3+F#3+A#3+D4:16",
        "E3+B3+E4+G#4:16",
    ],
    "choir": [
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "F#3+C#4+F#4+A#4:16",
        "E3+B3+E4+G#4:16",
        "D3+A3+D4+F#4:16",
        "E3+B3+E4+G#4:16",
        "D3+A3+D4+F#4:16",
        "C#3+G#3+C#4+F4:16",
        "D3+A3+D4+F#4:16",
        "C#3+G#3+C#4+F4:16",
        "F#3+C#4+F#4+A#4:16",
        "E3+B3+E4+G#4:16",
        "D3+F#3+A#3+D4:16",
        "E3+B3+E4+G#4:16",
    ],
    "piano": [
        "R:1 D5:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1 R:1 D6:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1",
        "R:1 C#5:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1 R:1 C#6:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1",
        "R:1 D5:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1 R:1 D6:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1",
        "R:1 C#5:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1 R:1 C#6:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1",
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "R:1 D5:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1 R:1 D6:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1",
        "R:1 C#5:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1 R:1 C#6:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1",
        "R:1 D5:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1 R:1 D6:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1",
        "R:1 C#5:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1 R:1 C#6:1 R:1 G#5:1 R:1 F5:1 R:1 G#5:1",
        "R:16",
        "R:16",
        "R:16",
        "R:16",
    ],
    "bells": [
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "F#5:1 A#5:1 C#6:1 F#6:1 C#6:1 A#5:1 C#6:1 F#6:1 A#5:1 C#6:1 F#6:1 C#6:1 F#6:1 C#6:1 A#5:1 C#6:1",
        "E5:1 G#5:1 B5:1 E6:1 B5:1 G#5:1 B5:1 E6:1 G#5:1 B5:1 E6:1 B5:1 E6:1 B5:1 G#5:1 B5:1",
        "D5:1 F#5:1 A5:1 D6:1 A5:1 F#5:1 A5:1 D6:1 F#5:1 A5:1 D6:1 A5:1 D6:1 A5:1 F#5:1 A5:1",
        "E5:1 G#5:1 B5:1 E6:1 B5:1 G#5:1 B5:1 E6:1 G#5:1 B5:1 E6:1 B5:1 E6:1 B5:1 G#5:1 B5:1",
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "F#5:1 A#5:1 C#6:1 F#6:1 C#6:1 A#5:1 C#6:1 F#6:1 A#5:1 C#6:1 F#6:1 C#6:1 F#6:1 C#6:1 A#5:1 C#6:1",
        "E5:1 G#5:1 B5:1 E6:1 B5:1 G#5:1 B5:1 E6:1 G#5:1 B5:1 E6:1 B5:1 E6:1 B5:1 G#5:1 B5:1",
        "D5:1 F#5:1 A#5:1 D6:1 A#5:1 F#5:1 A#5:1 D6:1 F#5:1 A#5:1 D6:1 A#5:1 D6:1 A#5:1 F#5:1 A#5:1",
        "E5:1 G#5:1 B5:1 E6:1 B5:1 G#5:1 B5:1 E6:1 G#5:1 B5:1 E6:1 B5:1 E6:1 B5:1 G#5:1 B5:1",
    ],
    "sub": [
        "D2:16",
        "C#2:16",
        "D2:16",
        "C#2:16",
        "F#2:12 F#3:4",
        "E2:12 E3:4",
        "D2:12 D3:4",
        "E2:12 E3:4",
        "D2:12 D3:4",
        "C#2:12 C#3:4",
        "D2:12 D3:4",
        "C#2:12 C#3:4",
        "F#2:12 F#3:4",
        "E2:12 E3:4",
        "D2:12 D3:4",
        "E2:12 E3:4",
    ],
    "tune": [
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "R:16",
        "F#5:6 A5:2 C#6:4 A5:4",
        "G#5:6 F5:2 C#5:8",
        "F#5:4 A5:4 D6:4 C#6:2 A5:2",
        "C#6:6 A#5:2 G#5:4 F5:4",
        "C#6:8 F#6:8",
        "E6:6 D#6:2 B5:8",
        "A#5:8 F#6:8",
        "G#5:12 B5:4",
    ],
}

IDEA = Idea(
    id="title", title="Title", home="D", minor=False, bpm=104,
    chords=("D", "C#", "D", "C#"), turn=("F#", "E", "D", "E"),
    motif=("F#5:6 A5:2 C#6:4 A5:4", "G#5:6 F5:2 C#5:8", "F#5:4 A5:4 D6:4 C#6:2 A5:2", "C#6:6 A#5:2 G#5:4 F5:4"),
    answer=("A5:4 F#5:4 A5:4 C#6:4", "G#5:4 F5:4 G#5:8", "D6:4 C#6:4 A5:4 F#5:4", "G#5:6 A#5:2 C#6:8"),
    bass=("L...L..HL...L.H.", "L...L..HL..FL.H."),
    riff=".x.x.x.x.x.x.x.x",
    beat=(dict(K="x.......x.......", S="....x.......x..."), dict(K="x.......x.x.....", S="....x.......x...")),
    sounds={"melody": "lead_soft", "answer": "glock", "figure": "grand"},
    # His mixes of 2026-12-03 (percent of the page times styles.USUAL): both remixes are candidates, not the menu.
    mix={"progressive": {"shakes": 0.65, "air": 0.09, "tune": 0.455},
         "trance": {"shakes": 0.3, "figure_piano": 0, "air": 0.075, "choir": 0.65, "mallets": 0.4, "tune": 0.455, "bells": 0.55}})


TRACKS = (("strings", "pad_warm", dict(vol=0.26, pan=-0.25, verb=0.5, gate=1)),
          ("choir", "choir_ah", dict(vol=0.12, pan=0.25, verb=0.6, gate=1)),
          ("piano", "grand", dict(vol=0.3, pan=0.35, echo=0.25, verb=0.3)),
          ("bells", "glock", dict(vol=0.12, pan=-0.45, echo=0.6, verb=0.4)),
          ("sub", "sub_round", dict(vol=0.5, gate=1)),
          ("tune", "lead_soft", dict(vol=0.24, echo=0.4, verb=0.3, vib=0.006)))
HIT = "D2+D3+A3+D4+F#4:8 R:8"      # "a piano hit to solidify the beginning and the loop" (the owner): not in the old song


def on_the_beat(bar: str) -> str:
    """The old piano riff's bar moved a sixteenth earlier, so that its notes fall on the beat and the half beat
    and the first is on the downbeat. In the browser game the riff sat between the beats; with no drums to say
    where the beat is, the owner heard the piano and the bass as "off by half a beat" (2026-12-03)."""
    items = parts(bar)
    return join(items[1:] + [items[0]]) if items and items[0] == ("R", 1, "") else bar


# The old song's bars and instruments laid out as a longer song with a build-up and a breakdown (the owner scrapped
# the bar-for-bar port and asked: "use these same instruments to make a very similar song with the appropriate build up and break down
# and loop points"). Each section: its name, the old song's first bar it plays, and the tracks that play.
FORM = (("open", 0, {"strings", "piano"}),                                   # the riff over strings: the loop starts thin
        ("intro", 0, {"strings", "piano", "sub"}),                           # the bass arrives
        ("climb", 4, {"strings", "choir", "bells", "sub"}),                  # the old climb
        ("theme", 8, {"strings", "choir", "piano", "sub", "tune"}),          # the theme
        ("climb2", 12, {"strings", "choir", "bells", "sub", "tune"}),
        ("break", 8, {"strings", "choir", "tune"}),                          # breakdown: the theme alone over pads, no bass, no riff
        ("theme2", 8, {"strings", "choir", "piano", "bells", "sub", "tune"}),        # everything
        ("out", 0, {"strings", "piano", "sub"}))                             # down to riff and bass, which lead back to the top


def long_form() -> dict:
    # The echo is exactly one sixteenth long (the old song's was too): a three-sixteenth echo, halved to fit the
    # tool's longest delay, would repeat every note between the sixteenths, out of time.
    a = Arrangement("title", "Title", bpm=104, echo={"delay": round(15 / 104, 4), "fb": 0.3, "mix": 0.3, "tone": 3000})
    plan = {}
    for sec, first, playing in FORM:
        a.section(sec, [None] * 4)
        plan[sec] = (first, playing)

    def bar_of(n: str, b: Bar):
        first, playing = plan[b.sec]
        if n not in playing:
            return None
        text = OLD[n][first + b.i]
        if n == "bells" and b.in_("theme2"):                   # the shimmer over the theme's own chords
            text = shift(OLD["bells"][4], {0: -4, 1: -5, 2: -4, 3: -5}[b.i])
        return on_the_beat(text) if n == "piano" else text

    for name_, inst, opts in TRACKS:
        a.track(inst, lambda b, n=name_: bar_of(n, b), name=name_, **opts)
    a.track("grand", lambda b: HIT if b.i == 0 and b.in_("open", "theme", "theme2") else None, name="hit", vol=0.45, verb=0.4, gate=1)
    return a.build()


def songs() -> list[dict]:
    return [long_form()] + versions(IDEA, ["progressive", "trance"])      # ambient: scrapped
