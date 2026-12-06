"""Soft original instrumental (no samples): warm electric-piano chords + gentle arpeggio, 76 bpm."""
import numpy as np, wave, sys
SR = 44100
def note(f, dur, amp=0.2, decay=2.2):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t * 60) * np.exp(-t * decay)
    # electric-piano-ish: sine + soft bell partial + slight detune chorus
    s = (np.sin(2*np.pi*f*t) + 0.25*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)
         + 0.08*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*6) + 0.5*np.sin(2*np.pi*f*1.003*t))
    return (s * env * amp).astype(np.float32)
def midi(m): return 440 * 2 ** ((m - 69) / 12)
def make(total):
    N = int(total * SR); out = np.zeros(N + SR * 4, np.float32)
    beat = 60 / 100; bar = 4 * beat
    prog = [[53, 60, 65, 69, 72], [48, 55, 64, 67, 72], [50, 57, 62, 65, 69], [46, 53, 62, 65, 70]]  # F C Dm Bb
    arp = [0, 2, 3, 4, 3, 2, 3, 1]
    t, k = 0.0, 0
    while t < total:
        ch = prog[k % 4]
        for m in ch[:4]:  # sustained chord
            s = note(midi(m), bar + 1.5, 0.07, 0.9); i = int(t * SR); out[i:i+len(s)] += s
        s = note(midi(ch[0] - 12), bar + 1, 0.10, 1.2); i = int(t * SR); out[i:i+len(s)] += s  # bass
        for j, a in enumerate(arp):  # eighth-note arpeggio, octave up
            tt = t + j * beat / 2
            s = note(midi(ch[a] + 12), 1.2, 0.035 if j % 2 else 0.05, 3.5); i = int(tt * SR); out[i:i+len(s)] += s
        for j in range(4):  # light off-beat plucks for a cheerful feel
            s = note(midi(ch[4] + 12 + (2 if j == 2 else 0)), 0.5, 0.03, 7); i = int((t + j * beat + beat / 2) * SR); out[i:i+len(s)] += s
        t += bar; k += 1
    out = out[:N]
    # simple low-pass for warmth + tiny room reverb
    kern = np.exp(-np.arange(40) / 8.0); kern /= kern.sum()
    out = np.convolve(out, kern, mode="same")
    rev = np.zeros_like(out)
    for d, g in [(0.031, .3), (0.047, .25), (0.073, .2), (0.11, .15)]:
        n = int(d * SR); rev[n:] += out[:-n] * g
    out = out + rev * 0.6
    tt = np.arange(N) / SR
    out *= np.minimum(1, tt / 2.0) * np.minimum(1, (total - tt) / 3.0)
    return (out / np.abs(out).max() * 0.9).astype(np.float32)
if __name__ == "__main__":
    total = float(sys.argv[1]); a = make(total)
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
