#!/usr/bin/env python3
"""Render a straight-cut master and write an editor handoff from a locked cut list."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")


def media(root, name):
    path = (root / name).resolve()
    if root not in path.parents or not path.is_file():
        raise ValueError(f"Media is missing or outside the episode: {name}")
    return path


def ffmpeg(*args, cwd):
    subprocess.run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error",
                    "-y", *map(str, args)], cwd=cwd, check=True)


def streams(path):
    result = subprocess.check_output([FFPROBE, "-v", "error", "-show_streams",
                                      "-of", "json", str(path)])
    return json.loads(result)["streams"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edit", type=Path)
    args = parser.parse_args()
    root = args.edit.resolve().parent
    edit = json.loads(args.edit.read_text(encoding="utf-8"))
    width, height, fps = (edit[key] for key in ("width", "height", "fps"))
    if not all(type(n) is int and n > 0 for n in (width, height, fps)):
        raise ValueError("Width, height and fps must be positive integers.")
    if width % 2 or height % 2 or fps not in {24, 25, 30, 50, 60}:
        raise ValueError("Use even dimensions and 24, 25, 30, 50 or 60 fps.")
    if not edit["shots"]:
        raise ValueError("At least one shot is required.")
    subtitles = media(root, edit["subtitles"]) if edit.get("subtitles") else None
    mix = media(root, edit["mix"]) if edit.get("mix") else None
    output = root / "delivery"
    if output.exists():
        raise ValueError("Delivery folder already exists. Use a new edit folder for a revision.")

    h264 = ("-c:v", "libx264", "-preset", "fast", "-crf", "18")
    with tempfile.TemporaryDirectory(prefix=".render-", dir=root) as staging:
        work = Path(staging)
        shots = work / "shots"
        shots.mkdir()
        handoff = []
        position = 0
        for index, shot in enumerate(edit["shots"], start=1):
            source = media(root, shot["path"])
            start, frames = shot["in_frame"], shot["frames"]
            if type(start) is not int or type(frames) is not int or start < 0 or frames < 1:
                raise ValueError(f"Invalid trim for shot {index}.")
            has_audio = any(stream["codec_type"] == "audio" for stream in streams(source))
            name = f"shots/{index:03d}.mp4"
            video_filter = (
                f"fps={fps},trim=start_frame={start}:end_frame={start + frames},"
                f"setpts=PTS-STARTPTS,scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1"
            )
            duration = f"{frames / fps:.9f}"
            filters = ["-map", "0:a:0", "-af",
                       f"atrim=start={start / fps:.9f},asetpts=PTS-STARTPTS,apad"]
            inputs = ["-i", source]
            if not has_audio or mix:
                inputs += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
                filters = ["-map", "1:a:0"]
            ffmpeg(*inputs, "-map", "0:v:0", "-vf", video_filter, *filters, "-t", duration,
                   *h264, "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-ar", "48000", "-ac", "2", name, cwd=work)
            video = next(stream for stream in streams(work / name) if stream["codec_type"] == "video")
            if int(video.get("nb_frames", -1)) != frames:
                raise ValueError(f"Shot {index} has insufficient frames for its trim.")
            handoff.append({**shot, "prepared_clip": name, "record_frame": position})
            position += frames

        concat = work / "concat.txt"
        concat.write_text("".join(
            f"file '{shot['prepared_clip']}'\nduration {shot['frames'] / fps:.12f}\n"
            for shot in handoff
        ), encoding="utf-8")
        inputs = ["-f", "concat", "-safe", "1", "-i", concat]
        audio = ["-map", "0:a:0", "-c:a", "copy"]
        if mix:
            ffmpeg("-i", mix, "-vn", "-af", "apad", "-t", f"{position / fps:.9f}",
                   "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2", "mix.wav", cwd=work)
            inputs += ["-i", "mix.wav"]
            audio = ["-map", "1:a:0", "-c:a", "aac", "-ar", "48000", "-ac", "2"]
        ffmpeg(*inputs, "-map", "0:v:0", "-c:v", "copy", *audio,
               "-t", f"{position / fps:.9f}", "-movflags", "+faststart", "clean.mp4", cwd=work)

        if subtitles:
            shutil.copyfile(subtitles, work / "captions.srt")
            filters = subprocess.check_output([FFMPEG, "-hide_banner", "-filters"], text=True)
            if any(line.split()[1:2] == ["subtitles"] for line in filters.splitlines()):
                ffmpeg("-i", "clean.mp4", "-vf",
                       "subtitles=captions.srt:force_style='FontName=Noto Sans CJK SC,MarginV=22'",
                       *h264, "-c:a", "copy",
                       "-movflags", "+faststart", "captioned.mp4", cwd=work)
            else:
                ffmpeg("-i", "clean.mp4", "-i", "captions.srt", "-map", "0", "-map", "1:s:0",
                       "-c", "copy", "-c:s", "mov_text", "-disposition:s:0", "default",
                       "-movflags", "+faststart", "selectable-captions.mp4", cwd=work)

        (work / "edit.json").write_text(json.dumps(
            {**edit, "total_frames": position, "shots": handoff,
             "prepared_mix": "mix.wav" if mix else None,
             "prepared_subtitles": "captions.srt" if subtitles else None},
            ensure_ascii=False, indent=2
        ) + "\n", encoding="utf-8")
        concat.unlink()
        work.rename(output)
    print(output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, TypeError, KeyError, ValueError, StopIteration, subprocess.CalledProcessError) as error:
        print(f"Assembly: {error}", file=sys.stderr)
        sys.exit(1)
