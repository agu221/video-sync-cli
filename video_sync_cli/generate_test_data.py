import os

import numpy as np
from moviepy.audio.AudioClip import AudioArrayClip
from moviepy.editor import ColorClip, concatenate_videoclips
from scipy.io import wavfile


def generate_master_track(duration, sample_rate=44100):
    """Generates a master track with unique background noise and two claps."""
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

    # 1. Create a unique "fingerprint" simulating speech and room tone
    noise = np.random.normal(0, 0.05, len(t))
    speech_sim = np.sin(2 * np.pi * 1.5 * t) * 0.1 + np.sin(2 * np.pi * 5.3 * t) * 0.05
    audio = noise + speech_sim

    # 2. Add Clap 1 at 5.0s
    c1_start, c1_end = int(5.0 * sample_rate), int(5.1 * sample_rate)
    audio[c1_start:c1_end] += np.sin(2 * np.pi * 440 * t[c1_start:c1_end])

    # 3. Add Clap 2 at 15.0s
    c2_start, c2_end = int(15.0 * sample_rate), int(15.1 * sample_rate)
    audio[c2_start:c2_end] += np.sin(2 * np.pi * 440 * t[c2_start:c2_end])

    # Normalize to prevent clipping
    audio = audio / np.max(np.abs(audio))
    return np.column_stack((audio, audio))


def make_flash_video(
    start_time, duration, color, master_audio, out_name, sample_rate=44100
):
    """Slices the master audio to ensure the scratch audio has a perfectly matching fingerprint."""
    start_idx = int(start_time * sample_rate)
    end_idx = int((start_time + duration) * sample_rate)
    scratch_audio = master_audio[start_idx:end_idx]

    # The flash happens 3 seconds into the clip
    flash_time = 3.0
    clip_before = ColorClip(size=(640, 360), color=color, duration=flash_time)
    clip_flash = ColorClip(size=(640, 360), color=(255, 255, 255), duration=0.1)
    clip_after = ColorClip(
        size=(640, 360), color=color, duration=(duration - flash_time - 0.1)
    )

    vid = concatenate_videoclips([clip_before, clip_flash, clip_after])
    vid = vid.set_audio(AudioArrayClip(scratch_audio, fps=sample_rate))
    vid.write_videofile(out_name, fps=24, logger=None)


def main():
    print("Generating realistic batch test data...")
    os.makedirs("test_data", exist_ok=True)
    sr = 44100

    # Master Audio 1: 20 seconds
    master_audio = generate_master_track(20.0, sr)
    wavfile.write("test_data/hq_audio_1.wav", sr, np.float32(master_audio[:, 0]))

    # Video 1A (Red): Starts at 2.0s, duration 5s
    make_flash_video(2.0, 5.0, (255, 0, 0), master_audio, "test_data/cam1A_red.mp4", sr)

    # Video 1B (Blue): Starts at 12.0s, duration 4s
    make_flash_video(
        12.0, 4.0, (0, 0, 255), master_audio, "test_data/cam1B_blue.mp4", sr
    )

    print("Done!")


if __name__ == "__main__":
    main()
