import os

import moviepy.editor as mp
import numpy as np
from scipy import signal
from scipy.io import wavfile


def find_audio_offset(hq_mono, cam_mono, sample_rate=44100):
    """Calculates the time delay using FFT cross-correlation."""
    hq_norm = hq_mono / (np.max(np.abs(hq_mono)) + 1e-8)
    cam_norm = cam_mono / (np.max(np.abs(cam_mono)) + 1e-8)

    correlation = signal.fftconvolve(hq_norm, cam_norm[::-1], mode="full")
    peak_idx = np.argmax(correlation)

    delay_samples = peak_idx - len(cam_mono) + 1
    return delay_samples / sample_rate


def process_session(hq_path, video_paths, out_path):
    print(f"\n--- Processing Session: {out_path} ---")

    # 1. Load HQ Audio
    sample_rate, hq_audio_array = wavfile.read(hq_path)
    hq_mono = hq_audio_array.mean(axis=1) if hq_audio_array.ndim > 1 else hq_audio_array
    hq_audio_clip = mp.AudioFileClip(hq_path)

    synced_clips = []

    # 2. Process each video clip
    for vid_path in video_paths:
        if not os.path.exists(vid_path):
            print(f"  [WARNING] File not found, skipping: {vid_path}")
            continue

        print(f"  Aligning {vid_path}...")
        cam_clip = mp.VideoFileClip(vid_path)
        cam_audio_array = cam_clip.audio.to_soundarray(fps=sample_rate)
        cam_mono = cam_audio_array.mean(axis=1)

        delay_sec = find_audio_offset(hq_mono, cam_mono, sample_rate)
        print(f"  -> Offset: {delay_sec:.3f} seconds")

        # 3. Position the clip on the master timeline
        if delay_sec >= 0:
            positioned_clip = cam_clip.set_start(delay_sec)
        else:
            positioned_clip = cam_clip.subclip(abs(delay_sec)).set_start(0)

        synced_clips.append(positioned_clip)

    if not synced_clips:
        print("  [ERROR] No valid videos were processed for this session.")
        return

    # 4. Composite and Render
    print("  Compositing timeline...")
    final_video = mp.CompositeVideoClip(synced_clips, size=synced_clips[0].size)
    final_video = final_video.set_duration(hq_audio_clip.duration)
    final_video = final_video.set_audio(hq_audio_clip)

    print(f"  Rendering {out_path}...")
    final_video.write_videofile(
        out_path, fps=24, codec="libx264", audio_codec="aac", logger=None
    )
    print("  Done!\n")


def main():
    print("=========================================")
    print("   Batch Audio-Video Sync CLI Tool       ")
    print("=========================================")

    session_count = 1
    while True:
        print(f"\n[SESSION {session_count}]")
        hq_path = input("Path to Master HQ Audio (or press Enter to exit): ").strip()

        # Exit condition
        if not hq_path:
            print("Exiting. Have a great day!")
            break

        if not os.path.exists(hq_path):
            print("File does not exist. Please try again.")
            continue

        vid_input = input("Paths to Video Files (comma-separated): ").strip()
        video_paths = [v.strip() for v in vid_input.split(",")]

        out_path = input("Output filename (e.g., final_session1.mp4): ").strip()

        # Run the batch logic
        process_session(hq_path, video_paths, out_path)
        session_count += 1


if __name__ == "__main__":
    main()
