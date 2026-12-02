import wave, struct, math, random, os

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

def save(name, samples):
    with wave.open(os.path.join(OUT, name), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32000)) for s in samples))

def tone(freq, dur, vol=0.5, decay=6.0, kind="sine"):
    n = int(RATE * dur); out = []
    for i in range(n):
        t = i / RATE
        ph = 2 * math.pi * freq * t
        if kind == "square":
            v = 1.0 if math.sin(ph) >= 0 else -1.0
        elif kind == "tri":
            v = 2 / math.pi * math.asin(math.sin(ph))
        else:
            v = math.sin(ph)
        out.append(v * vol * math.exp(-decay * t / dur))
    return out

def mix(*tracks):
    n = max(len(t) for t in tracks)
    return [sum(t[i] for t in tracks if i < len(t)) for i in range(n)]

def concat(*tracks):
    r = []
    for t in tracks: r += t
    return r

# coin: two quick rising notes
save("coin.wav", concat(tone(988, 0.07, 0.4, 3, "square"), tone(1319, 0.20, 0.4, 5, "square")))

# click
save("click.wav", tone(700, 0.05, 0.4, 5, "tri"))

# bomb: noise burst + low thump
random.seed(1)
n = int(RATE * 0.6)
noise = [(random.uniform(-1, 1)) * 0.7 * math.exp(-5 * i / n) for i in range(n)]
thump = tone(70, 0.6, 0.9, 4)
save("bomb.wav", mix(noise, thump))

# game over: descending notes
save("gameover.wav", concat(tone(440, 0.22, 0.4, 3, "tri"), tone(370, 0.22, 0.4, 3, "tri"),
                            tone(311, 0.22, 0.4, 3, "tri"), tone(220, 0.7, 0.45, 4, "tri")))

# music: 8 bars of Am - F - C - G arpeggios + bass, loopable
bpm = 112
beat = 60 / bpm
chords = [  # (bass, [arp notes])
    (110.00, [220.00, 261.63, 329.63, 440.00]),
    (87.31,  [174.61, 220.00, 261.63, 349.23]),
    (130.81, [261.63, 329.63, 392.00, 523.25]),
    (98.00,  [196.00, 246.94, 293.66, 392.00]),
]
melody_scale = [440.00, 523.25, 587.33, 659.25, 783.99]
random.seed(5)
total = []
for bar in range(8):
    bass, arp = chords[bar % 4]
    bar_len = int(RATE * beat * 4)
    track = [0.0] * bar_len
    # bass on beats 1 and 3
    for b in (0, 2):
        s = tone(bass, beat * 1.8, 0.28, 3, "tri")
        off = int(RATE * beat * b)
        for i, v in enumerate(s):
            if off + i < bar_len: track[off + i] += v
    # eighth-note arpeggio
    for k in range(8):
        note = arp[k % 4]
        s = tone(note, beat * 0.5, 0.14, 4, "sine")
        off = int(RATE * beat * 0.5 * k)
        for i, v in enumerate(s):
            if off + i < bar_len: track[off + i] += v
    # sparse melody in second half of the loop
    if bar >= 4:
        for b in (0, 1.5, 2.5):
            if random.random() < 0.8:
                s = tone(random.choice(melody_scale), beat * 1.0, 0.12, 3.5, "tri")
                off = int(RATE * beat * b)
                for i, v in enumerate(s):
                    if off + i < bar_len: track[off + i] += v
    total += track
save("music.wav", total)
print("assets done:", os.listdir(OUT))
