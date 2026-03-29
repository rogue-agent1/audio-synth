#!/usr/bin/env python3
"""Audio synthesizer generating WAV files with waveforms and effects."""
import sys, struct, math

def write_wav(path, samples, sample_rate=44100, bits=16):
    n = len(samples); data_size = n * (bits // 8)
    with open(path, "wb") as f:
        f.write(b"RIFF"); f.write(struct.pack("<I", 36 + data_size))
        f.write(b"WAVEfmt "); f.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * bits // 8, bits // 8, bits))
        f.write(b"data"); f.write(struct.pack("<I", data_size))
        mx = (1 << (bits - 1)) - 1
        for s in samples: f.write(struct.pack("<h", max(-mx, min(mx, int(s * mx)))))

def sine(freq, duration, sr=44100, amp=0.5):
    return [amp * math.sin(2 * math.pi * freq * t / sr) for t in range(int(sr * duration))]

def square(freq, duration, sr=44100, amp=0.5):
    return [amp * (1 if math.sin(2*math.pi*freq*t/sr) >= 0 else -1) for t in range(int(sr*duration))]

def sawtooth(freq, duration, sr=44100, amp=0.5):
    return [amp * (2 * (freq * t / sr - math.floor(freq * t / sr + 0.5))) for t in range(int(sr*duration))]

def triangle(freq, duration, sr=44100, amp=0.5):
    return [amp * (2*abs(2*(freq*t/sr - math.floor(freq*t/sr+0.5))) - 1) for t in range(int(sr*duration))]

def noise(duration, sr=44100, amp=0.3):
    import random; return [amp * (random.random()*2-1) for _ in range(int(sr*duration))]

def envelope(samples, attack=0.05, decay=0.1, sustain=0.7, release=0.2, sr=44100):
    n = len(samples); a = int(attack*sr); d = int(decay*sr); r = int(release*sr)
    result = []
    for i, s in enumerate(samples):
        if i < a: env = i / a
        elif i < a + d: env = 1.0 - (1.0 - sustain) * (i - a) / d
        elif i < n - r: env = sustain
        else: env = sustain * (n - i) / r
        result.append(s * env)
    return result

def mix(*tracks): n = max(len(t) for t in tracks); return [sum(t[i] if i < len(t) else 0 for t in tracks)/len(tracks) for i in range(n)]

NOTE_FREQ = {"C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 392.00, "A": 440.00, "B": 493.88}

def main():
    import argparse
    p = argparse.ArgumentParser(description="Audio synthesizer")
    p.add_argument("-o", "--output", default="output.wav")
    p.add_argument("-w", "--waveform", choices=["sine","square","saw","triangle","noise"], default="sine")
    p.add_argument("-f", "--freq", type=float, default=440)
    p.add_argument("-d", "--duration", type=float, default=1.0)
    p.add_argument("--melody", action="store_true")
    args = p.parse_args()
    if args.melody:
        notes = [("C",0.3),("E",0.3),("G",0.3),("C",0.6),("G",0.3),("E",0.3),("C",0.6)]
        samples = []
        for note, dur in notes:
            s = sine(NOTE_FREQ[note], dur)
            samples.extend(envelope(s, attack=0.02, release=0.1))
        write_wav(args.output, samples)
        print(f"Melody -> {args.output}"); return
    waveforms = {"sine": sine, "square": square, "saw": sawtooth, "triangle": triangle, "noise": lambda f,d: noise(d)}
    samples = envelope(waveforms[args.waveform](args.freq, args.duration))
    write_wav(args.output, samples)
    print(f"{args.waveform} {args.freq}Hz {args.duration}s -> {args.output}")

if __name__ == "__main__": main()
