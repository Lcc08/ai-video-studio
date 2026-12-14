"""命令行入口：avs create / doctor / beats / voices。"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

from . import __version__
from .doctor import run_doctor
from .render import RATIOS, collect_images, render_video
from .subtitles import build_srt, split_script
from .tts import VOICES, resolve_voice, synthesize_segments


def _cmd_create(args: argparse.Namespace) -> int:
    if args.script:
        text = Path(args.script).read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        print("请用 --script 指定文案文件，或用 --text 直接给文案。", file=sys.stderr)
        return 2

    segments = split_script(text)
    if not segments:
        print("文案是空的，没法做视频。", file=sys.stderr)
        return 2
    print(f"文案切成 {len(segments)} 段，开始配音（音色 {args.voice}）……")

    out = Path(args.out)
    workdir = Path(tempfile.mkdtemp(prefix="avs-"))
    try:
        voice_paths, durations = synthesize_segments(
            segments, workdir, voice=resolve_voice(args.voice), rate=args.rate
        )
        print(f"配音完成，总时长约 {sum(durations):.1f} 秒，开始合成画面……")
        srt_text = build_srt(segments, durations, pad=args.pad)
        images = collect_images(Path(args.images)) if args.images else []
        if args.images and not images:
            print(f"提醒：{args.images} 里没找到图片，改用纯色背景。")
        render_video(
            segments=segments,
            durations=durations,
            voice_paths=voice_paths,
            srt_text=srt_text,
            out=out,
            workdir=workdir,
            images=images,
            bgm=Path(args.bgm) if args.bgm else None,
            ratio=args.ratio,
            pad=args.pad,
            bg_color=args.bg_color,
        )
    finally:
        if not args.keep_temp:
            shutil.rmtree(workdir, ignore_errors=True)
    print(f"完成：{out.resolve()}")
    return 0


def _cmd_beats(args: argparse.Namespace) -> int:
    from .beats import detect_beats

    try:
        bpm, timestamps = detect_beats(Path(args.audio))
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"BPM：{bpm:.1f}，共 {len(timestamps)} 个鼓点")
    print("鼓点时间戳（秒）：" + ", ".join(f"{t:.2f}" for t in timestamps))
    return 0


def _cmd_voices(_args: argparse.Namespace) -> int:
    print("常用中文音色（--voice 后面填左边或右边都行）：")
    for short, full in VOICES.items():
        print(f"  {short:<10} {full}")
    print("全部音色：edge-tts --list-voices")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="avs",
        description="AI Video Studio：一条命令把文案变成带配音、字幕、配乐的短视频",
    )
    parser.add_argument("--version", action="version",
                        version=f"ai-video-studio {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", help="文案 -> 短视频")
    create.add_argument("--script", help="文案文件路径（txt，一行一句效果最好）")
    create.add_argument("--text", help="直接传入文案文本")
    create.add_argument("--out", default="output.mp4", help="输出视频路径")
    create.add_argument("--images", help="配图文件或图片文件夹（逐段轮换，带缓推效果）")
    create.add_argument("--bgm", help="背景音乐文件（自动循环、压低音量、结尾淡出）")
    create.add_argument("--voice", default="xiaoxiao",
                        help="配音音色，默认 xiaoxiao，见 avs voices")
    create.add_argument("--rate", default="+0%", help="语速，如 +10%% / -10%%")
    create.add_argument("--ratio", default="9:16", choices=sorted(RATIOS),
                        help="画面比例，默认 9:16 竖屏")
    create.add_argument("--pad", type=float, default=0.3,
                        help="每句之间的停顿秒数，默认 0.3")
    create.add_argument("--bg-color", default="0x14181f",
                        help="无配图时的背景色（十六进制）")
    create.add_argument("--keep-temp", action="store_true", help="保留中间文件")
    create.set_defaults(func=_cmd_create)

    doctor = sub.add_parser("doctor", help="检查本机工具是否装齐")
    doctor.set_defaults(func=lambda _a: run_doctor())

    beats = sub.add_parser("beats", help="检测音乐鼓点（卡点用）")
    beats.add_argument("audio", help="音频文件路径")
    beats.set_defaults(func=_cmd_beats)

    voices = sub.add_parser("voices", help="列出常用配音音色")
    voices.set_defaults(func=_cmd_voices)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (RuntimeError, ValueError, FileNotFoundError) as exc:
        print(f"出错了：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
