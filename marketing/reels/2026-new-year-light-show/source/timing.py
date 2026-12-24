"""One clock for picture and sound. 128 bpm; every light change lands on a beat."""
FPS = 30
BEAT = 60 / 128
COUNT0 = 8 * BEAT                # "10" lands here
NUM = 2 * BEAT                   # each number holds two beats
DARK = COUNT0 + 20 * BEAT        # everything goes out for one beat
MID = DARK + BEAT                # midnight
BAR = 4 * BEAT
WISH = MID + 2 * BAR             # "2027" becomes "HAPPY NEW YEAR"
CARD = MID + 4 * BAR             # closing card
LAST = MID + 7 * BAR             # last note
END = 29.0
