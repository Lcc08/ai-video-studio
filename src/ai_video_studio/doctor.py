"""环境自检：看看这台机器上哪些工具已经装好。"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess


def _cmd_version(cmd: str) -> str | None:
    path = shutil.which(cmd)
    if path is None:
        return None
    for flag in ("-version", "--version"):
        try:
            result = subprocess.run(
                [cmd, flag], capture_output=True, text=True, timeout=10
            )
            first = (result.stdout or result.stderr).strip().splitlines()
            if result.returncode == 0 and first:
                return first[0]
        except Exception:
            continue
    return path


def _module_version(name: str) -> str | None:
    if importlib.util.find_spec(name) is None:
        return None
    try:
        module = importlib.import_module(name)
        return getattr(module, "__version__", "已安装")
    except Exception:
        return "已安装（导入异常）"


CHECKS = [
    ("FFmpeg（视频合成）", lambda: _cmd_version("ffmpeg"),
     "sudo apt install ffmpeg，或去 ffmpeg.org 下载"),
    ("ffprobe（时长探测）", lambda: _cmd_version("ffprobe"),
     "随 FFmpeg 一起安装"),
    ("Edge-TTS（配音）", lambda: _module_version("edge_tts"),
     "pip install edge-tts"),
    ("librosa（鼓点检测，可选）", lambda: _module_version("librosa"),
     "pip install 'ai-video-studio[beats]'"),
    ("WhisperX（字幕打轴，可选）", lambda: _module_version("whisperx"),
     "pip install 'ai-video-studio[subtitles]'"),
    ("Node.js（Remotion 等前端工具，可选）", lambda: _cmd_version("node"),
     "去 nodejs.org 安装 LTS 版"),
    ("Blender（3D 动画，可选）", lambda: _cmd_version("blender"),
     "去 blender.org 下官方二进制包"),
]


def run_doctor() -> int:
    print("AI Video Studio 环境自检")
    print("-" * 56)
    missing_required = 0
    for index, (name, check, hint) in enumerate(CHECKS):
        version = check()
        required = index < 3
        if version:
            print(f"[OK]   {name}：{version}")
        else:
            mark = "缺失" if required else "未装"
            print(f"[{mark}] {name} —— {hint}")
            if required:
                missing_required += 1
    print("-" * 56)
    if missing_required:
        print(f"有 {missing_required} 个必需工具没装好，装完再运行 avs create。")
        return 1
    print("必需工具齐全，可以运行 avs create 做视频了。")
    return 0
