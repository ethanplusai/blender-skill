#!/usr/bin/env python3
"""Check a local movie's decoded picture and sound. Requires ffmpeg and ffprobe."""

import argparse
from array import array
from collections import deque
from fractions import Fraction
import json
import math
from operator import sub
from pathlib import Path
from statistics import median
import subprocess
import sys


def blocks(path, stream, options, size):
    """Stream the selected track without loading the entire movie."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
           "-noautorotate", "-i", str(path), "-map", f"0:{stream['index']}", *options, "-"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as process:
        while block := process.stdout.read(size):
            yield block
        if process.wait():
            raise ValueError(f"ffmpeg failed to decode {stream['codec_type']}")


def compare(join, typical):
    return round(join / typical, 4) if typical else None


def video_stats(path, stream, warnings, loop):
    rate = stream.get("avg_frame_rate")
    if not rate or rate in ("0/0", "0/1", "0"):
        rate = stream["r_frame_rate"]
    fps = float(Fraction(rate))
    if fps <= 0:
        raise ValueError("Unknown video frame rate")
    # Small RGB previews measure color changes as well as luminance. A hold or a
    # sudden change can be intentional, so these observations never fail a file.
    options = ["-vf", "scale=96:54:flags=area", "-fps_mode", "passthrough",
               "-pix_fmt", "rgb24", "-f", "rawvideo"]
    size = 96 * 54 * 3

    def mae(a, b):
        return sum(map(abs, map(sub, a, b))) / size

    head, tail, runs = [], deque(maxlen=12), []
    first = previous = None
    for count, frame in enumerate(blocks(path, stream, options, size), 1):
        if len(frame) != size:
            raise ValueError("Incomplete video frame")
        if previous is None:
            if loop:
                first = frame
        else:
            change = mae(previous, frame)
            if loop:
                if len(head) < 12:
                    head.append(change)
                else:
                    tail.append(change)
            if change <= 0.05:
                if runs and runs[-1]["last_frame"] == count - 1:
                    runs[-1]["last_frame"] = count
                else:
                    runs.append({"first_frame": count - 1, "last_frame": count})
        previous = frame
    if previous is None:
        raise ValueError("No decoded video frames")
    stats = dict(width=stream["width"], height=stream["height"], fps=fps, frames=count,
                 duration_seconds=float(stream.get("duration") or count / fps),
                 repeated_runs=runs)
    if count < 2:
        warnings.append("Only one video frame. Cannot assess motion.")
    elif loop:
        join = mae(previous, first)
        typical = median(head + list(tail))
        stats.update(seam_mae=round(join, 4), adjacent_mae=round(typical, 4),
                     seam_ratio=compare(join, typical))
        if join <= 0.05:
            warnings.append("First and last frames appear identical. Check for a held loop pose.")
        elif join > max(1.0, typical * 3):
            warnings.append("Large visual change at the join. Review the cut in motion.")
    if runs:
        warnings.append("Possible frozen or repeated frames. Inspect the listed one-based ranges.")
    return stats


def audio_stats(path, stream, video, offset, warnings, loop):
    rate, channels = int(stream["sample_rate"]), int(stream["channels"])
    options = ["-f", "f32le"]
    # FFmpeg applies AAC priming. An MP4 edit can also end partway through the
    # final AAC block, leaving extra decoded samples beyond the playback end.
    if stream["codec_name"] == "aac" and stream.get("duration_ts"):
        length = round(int(stream["duration_ts"]) * Fraction(stream["time_base"]) * rate)
        options += ["-af", f"atrim=end_sample={length}"]
    window = max(2, rate // 50) * channels
    head, tail = array("f"), array("f")
    count = 0
    for block in blocks(path, stream, options, 4096 * channels * 4):
        if len(block) % (channels * 4):
            raise ValueError("Incomplete decoded audio")
        count += len(block) // (channels * 4)
        if loop:
            samples = array("f", block)
            if sys.byteorder == "big":
                samples.byteswap()
            head.extend(samples[:window - len(head)])
            tail = (tail + samples)[-window:]
    if not count:
        raise ValueError("Missing decoded audio")
    duration = count / rate
    delta = duration - video["duration_seconds"]
    if max(abs(offset), abs(delta), abs(offset + delta)) > 1 / video["fps"]:
        warnings.append("Audio and video timing differs by more than a video frame.")
    stats = dict(sample_rate=rate, channels=channels, samples=count,
                 duration_seconds=duration, av_delta_seconds=round(delta, 7),
                 av_start_delta_seconds=round(offset, 7))
    if not loop:
        return stats
    if not all(map(math.isfinite, head)) or not all(map(math.isfinite, tail)):
        raise ValueError("Non-finite samples at the audio boundary")

    # Compare channels independently so opposite-polarity signals cannot cancel.
    def step(a, b):
        return max(map(abs, map(sub, a, b)))

    join = step(head[:channels], tail[-channels:])
    steps = [step(edge[i-channels:i], edge[i:i+channels])
             for edge in (head, tail) for i in range(channels, len(edge), channels)]
    typical = median(steps) if steps else 0
    if join > max(0.01, typical * 8):
        warnings.append("Large audio step at the boundary. Listen for a click.")
    stats.update(boundary_step=round(join, 7), adjacent_step=round(typical, 7),
                 boundary_ratio=compare(join, typical))
    return stats


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Review warnings in playback. Decode and expectation errors exit with status 1.")
    parser.add_argument("movie", type=Path)
    parser.add_argument("--frames", type=int, help="Expected number of decoded frames")
    parser.add_argument("--fps", help="Expected frame rate, e.g. 24 or 24000/1001")
    parser.add_argument("--size", help="Expected encoded dimensions, e.g. 1920x1080")
    parser.add_argument("--loop", action="store_true",
                        help="Also compare the end with the start for seamless playback")
    args = parser.parse_args()
    report = dict(video=None, audio=None, warnings=[], errors=[])
    warnings, errors = report["warnings"], report["errors"]
    try:
        expected_fps = float(Fraction(args.fps)) if args.fps is not None else None
        if expected_fps is not None and expected_fps <= 0:
            raise ValueError("Expected a positive frame rate")
        path = args.movie.resolve()
        if not path.is_file():
            raise ValueError(f"Not a movie file: {path}")
        cmd = ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_streams",
               "-of", "json", str(path)]
        probe = subprocess.run(cmd, stdout=subprocess.PIPE, check=False)
        if probe.returncode:
            raise ValueError("ffprobe could not read the movie")
        streams = json.loads(probe.stdout)["streams"]
        vs = next((s for s in streams if s["codec_type"] == "video"
                   and not s.get("disposition", {}).get("attached_pic")), None)
        if not vs:
            raise ValueError("No video stream")
        video = report["video"] = video_stats(path, vs, warnings, args.loop)
        size = f"{video['width']}x{video['height']}"
        if args.frames is not None and args.frames != video["frames"]:
            errors.append(f"Expected {args.frames} frames, decoded {video['frames']}")
        if expected_fps is not None and not math.isclose(expected_fps, video["fps"], abs_tol=0.0001):
            errors.append(f"Expected {args.fps} fps, found {video['fps']}")
        if args.size is not None and args.size.lower() != size:
            errors.append(f"Expected size {args.size}, found {size}")
        audio = next((s for s in streams if s["codec_type"] == "audio"), None)
        if audio:
            offset = float(audio.get("start_time", 0)) - float(vs.get("start_time", 0))
            report["audio"] = audio_stats(path, audio, video, offset, warnings, args.loop)
    except (OSError, ValueError, ArithmeticError, KeyError) as exc:
        errors.append(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
