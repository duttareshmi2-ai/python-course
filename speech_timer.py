  """Speak as close to 10 seconds as possible. Press Ctrl+C to finish."""
import numpy as np
import sounddevice as sd

SAMPLE_RATE = 16000
FRAME_MS = 32
SAMPLES = SAMPLE_RATE * FRAME_MS // 1000
TARGET_SECONDS = 10


def rms(data):
    samples = np.frombuffer(data, dtype=np.int16).astype(np.float64)
    return float(np.sqrt(np.mean(samples * samples)))


def main():
    print("Stay quiet for 1 second to calibrate the microphone...")
    with sd.RawInputStream(samplerate=SAMPLE_RATE, channels=1,
                           dtype="int16", blocksize=SAMPLES) as mic:
        background = []
        for _ in range(1000 // FRAME_MS):
            data, _ = mic.read(SAMPLES)
            background.append(rms(data))
        threshold = max(250, (sum(background) / len(background)) * 3)
        print("Speak now! Press Ctrl+C when finished.")

        # Part 1: two clocks, updated using 32 ms audio frames.
        clock = 0.0
        speech_time = 0.0
        silence = 0.0
        longest_gap = 0.0
        started = False
        in_gap = False
        try:
            while True:
                data, overflowed = mic.read(SAMPLES)
                if overflowed:
                    print("Warning: audio input overflowed; timing may be inaccurate")
                speaking = rms(data) > threshold
                if not started:
                    if not speaking:
                        continue
                    started = True
                clock += FRAME_MS / 1000
                if speaking:
                    speech_time += FRAME_MS / 1000
                    # Part 2: only completed gaps BETWEEN speech count.
                    if in_gap:
                        longest_gap = max(longest_gap, silence)
                        silence = 0.0
                        in_gap = False
                else:
                    silence += FRAME_MS / 1000
                    in_gap = True
                print(f"\rClock: {clock:5.2f}s | Speech: {speech_time:5.2f}s", end="", flush=True)
        except KeyboardInterrupt:
            pass

    # Part 3: score the spoken time's distance from 10 seconds.
    difference = abs(TARGET_SECONDS - speech_time)
    if difference < 0.5:
        stars = 5
    elif difference < 1:
        stars = 4
    elif difference < 2:
        stars = 3
    elif difference < 3:
        stars = 2
    else:
        stars = 1
    print(f"\nClock: {clock:.2f} seconds")
    print(f"Speech: {speech_time:.2f} seconds")
    print(f"Longest completed silent gap: {longest_gap:.2f} seconds")
    print(f"Distance from 10 seconds: {difference:.2f} seconds")
    print(f"Score: {'*' * stars} ({stars}/5 stars)")


if __name__ == "__main__":
    try:
        main()
    except sd.PortAudioError as error:
        print("Microphone error:", error)
        print("Check your microphone input and Windows microphone permissions.")
