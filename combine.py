import random
import subprocess
from pydub import AudioSegment
from pydub.generators import Sine
import os

main_video = "output.mp4"
glitch_video = "glitch_resized.mp4"
output_video = "final_output.mp4"
output_with_audio = "final_output_with_audio.mp4"

# Video duration in seconds
duration = 26.1

# Generate random glitch intervals
min_duration = 0.1
max_duration = 0.8
min_interval = 0.3
max_interval = 1.0

intervals = []
current_time = 0
while current_time < duration:
    gap = random.uniform(min_interval, max_interval)
    current_time += gap
    if current_time >= duration:
        break
    dur = random.uniform(min_duration, max_duration)
    if current_time + dur > duration:
        dur = duration - current_time
    intervals.append((current_time, current_time + dur))
    current_time += dur

# Build overlay enable expression for ffmpeg filter
enable_expr = '+'.join([f'between(t,{start:.3f},{end:.3f})' for start, end in intervals])
filter_complex = f"[1:v]format=rgba[glitch];[0:v][glitch]overlay=0:0:enable='{enable_expr}'"

# Step 1: Generate video with overlay glitch effect (no audio modification here)
cmd = [
    "ffmpeg",
    "-i", main_video,
    "-i", glitch_video,
    "-filter_complex", filter_complex,
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-preset", "medium",
    "-crf", "18",
    "-y",
    output_video
]

print("Running ffmpeg command for video overlay:")
print(" ".join(cmd))
subprocess.run(cmd, check=True)

# === AUDIO GENERATION ===

# Convert glitch intervals start times to milliseconds for audio overlay
glitch_times_ms = [int(start * 1000) for start, _ in intervals]

# Merge nearby glitch times (to avoid overlapping sounds)
merged_times = []
min_gap_ms = 150
for t in glitch_times_ms:
    if not merged_times or t - merged_times[-1] > min_gap_ms:
        merged_times.append(t)

# Create silent base audio track matching video duration
video_duration_ms = int(duration * 1000)
base_audio = AudioSegment.silent(duration=video_duration_ms)

# Generate glitch beep sound (293.68 Hz)
glitch_sound = Sine(293.68).to_audio_segment(duration=100).apply_gain(-10).fade_in(5).fade_out(20)

# Overlay glitch sounds at merged glitch start times
for t in merged_times:
    base_audio = base_audio.overlay(glitch_sound, position=t)

# Export temp audio
temp_audio_path = "temp_audio.wav"
base_audio.export(temp_audio_path, format="wav")

# Step 2: Merge the generated audio with the glitch video (copy video codec)
ffmpeg_audio_merge_cmd = [
    "ffmpeg", "-y",
    "-i", output_video,
    "-i", temp_audio_path,
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "192k",
    "-map", "0:v:0",
    "-map", "1:a:0",
    output_with_audio
]

print("Merging generated glitch audio with video:")
print(" ".join(ffmpeg_audio_merge_cmd))
subprocess.run(ffmpeg_audio_merge_cmd, check=True)

# Clean up temp audio and intermediate video if you want
os.remove(temp_audio_path)
os.remove(output_video)  # comment out if you want to keep the intermediate video

print(f"Final output with glitch audio saved as: {output_with_audio}")
