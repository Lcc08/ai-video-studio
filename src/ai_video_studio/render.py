"""FFmpeg 合成：场景画面（图片缓推 / 纯色背景）+ 字幕烧录 + 配音与配乐混音。"""

from __future__ import annotations

import subprocess
from pathlib import Path

RATIOS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def collect_images(images_dir: Path | None) -> list[Path]:
    if images_dir is None:
        return []
    if images_dir.is_file():
        return [images_dir]
    return sorted(
        p for p in images_dir.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES
    )


def _run(args: list[str]) -> None:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-15:])
        raise RuntimeError(f"ffmpeg 执行失败：\n{tail}")


def _render_scene(
    out: Path,
    duration: float,
    width: int,
    height: int,
    fps: int,
    image: Path | None,
    bg_color: str,
) -> None:
    frames = max(1, round(duration * fps))
    if image is not None:
        # 先放大再缓推，避免 zoompan 抖动（Ken Burns 效果）
        vf = (
            f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,"
            f"crop={width * 2}:{height * 2},"
            f"zoompan=z='min(1+0.0009*on,1.30)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":d={frames}:s={width}x{height}:fps={fps},format=yuv420p"
        )
        args = ["ffmpeg", "-y", "-i", str(image), "-vf", vf,
                "-frames:v", str(frames)]
    else:
        args = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"color=c={bg_color}:s={width}x{height}:r={fps}",
            "-vf", "format=yuv420p",
            "-frames:v", str(frames),
        ]
    args += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", str(out)]
    _run(args)


def render_video(
    *,
    segments: list[str],
    durations: list[float],
    voice_paths: list[Path],
    srt_text: str,
    out: Path,
    workdir: Path,
    images: list[Path] | None = None,
    bgm: Path | None = None,
    ratio: str = "9:16",
    pad: float = 0.3,
    bg_color: str = "0x14181f",
    fps: int = 30,
    bgm_volume: float = 0.12,
) -> Path:
    """把配音、字幕、画面、配乐合成一条 MP4，返回输出路径。"""
    if ratio not in RATIOS:
        raise ValueError(f"不支持的比例 {ratio}，可选：{', '.join(RATIOS)}")
    width, height = RATIOS[ratio]
    images = images or []
    workdir.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)

    # 1. 逐段渲染场景
    scene_paths: list[Path] = []
    for index, duration in enumerate(durations):
        scene = workdir / f"scene_{index:03d}.mp4"
        image = images[index % len(images)] if images else None
        _render_scene(scene, duration + pad, width, height, fps, image, bg_color)
        scene_paths.append(scene)

    # 2. 拼接场景
    concat_list = workdir / "scenes.txt"
    concat_list.write_text(
        "".join(f"file '{p.resolve()}'\n" for p in scene_paths), encoding="utf-8"
    )
    silent_video = workdir / "video_silent.mp4"
    _run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c", "copy", str(silent_video),
    ])

    # 3. 字幕文件
    srt_path = workdir / "subtitles.srt"
    srt_path.write_text(srt_text, encoding="utf-8")
    font_size = max(16, width // 48)
    style = (
        f"FontName=Noto Serif CJK SC,FontSize={font_size},"
        "PrimaryColour=&HFFFFFF,OutlineColour=&H90000000,"
        "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=42"
    )
    # subtitles 滤镜路径需要转义冒号与反斜杠
    srt_escaped = str(srt_path.resolve()).replace("\\", "/").replace(":", "\\:")

    # 4. 配音按时间轴对齐（adelay + amix），可选叠加配乐
    total = sum(durations) + pad * len(durations)
    args = ["ffmpeg", "-y", "-i", str(silent_video)]
    for voice in voice_paths:
        args += ["-i", str(voice)]
    if bgm is not None:
        args += ["-stream_loop", "-1", "-i", str(bgm)]

    filters: list[str] = [
        f"[0:v]subtitles='{srt_escaped}':force_style='{style}'[vout]"
    ]
    voice_labels: list[str] = []
    cursor = 0.0
    for index, duration in enumerate(durations):
        delay_ms = int(round(cursor * 1000))
        label = f"voice{index}"
        filters.append(
            f"[{index + 1}:a]aresample=44100,adelay={delay_ms}|{delay_ms}[{label}]"
        )
        voice_labels.append(f"[{label}]")
        cursor += duration + pad
    filters.append(
        "".join(voice_labels)
        + f"amix=inputs={len(voice_labels)}:duration=longest:normalize=0[narration]"
    )
    if bgm is not None:
        bgm_index = len(voice_paths) + 1
        fade_start = max(0.0, total - 1.5)
        filters.append(
            f"[{bgm_index}:a]aresample=44100,volume={bgm_volume},"
            f"atrim=0:{total:.3f},afade=t=out:st={fade_start:.3f}:d=1.5[bgm]"
        )
        filters.append(
            "[narration][bgm]amix=inputs=2:duration=first:normalize=0[aout]"
        )
    else:
        filters.append("[narration]anull[aout]")

    args += [
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k",
        "-t", f"{total:.3f}",
        "-movflags", "+faststart",
        str(out),
    ]
    _run(args)
    return out
