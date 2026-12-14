#!/usr/bin/env bash
# AI Video Studio 工具一键安装（Linux / macOS）
# 实测环境：Node v24、Python 3.12、2026-12-07
set -e

echo "==> 1/4 Node 包（动效 / 3D / 视频引擎）"
npm install \
  motion@15.0.1 \
  @lucasmarkes/hairline@0.5.1 \
  gsap@3.15.1 \
  lottie-web@5.13.0 \
  three@0.187.0 \
  @react-three/rapier@2.2.0 \
  @react-three/postprocessing@3.2.2 \
  three.quarks@0.18.0 \
  tweakpane@4.0.5 \
  remotion@4.0.548 \
  @remotion/cli@4.0.548

echo "==> 2/4 Python 包（Manim / librosa / WhisperX）"
# WhisperX 带 torch 体积大，/tmp 不够时改用本地临时目录
export TMPDIR="$PWD/.tmp"
mkdir -p "$TMPDIR"
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install manim==0.22.1 librosa==1.0.1 whisperx==3.8.6

echo "==> 3/4 Agent 技能（clone）"
mkdir -p skills
[ -d skills/motion-design-skill ] || git clone https://github.com/lottiefiles/motion-design-skill skills/motion-design-skill
[ -d skills/remotion-skills ]    || git clone https://github.com/remotion-dev/skills skills/remotion-skills
[ -d skills/anatomy ]            || git clone https://github.com/wheresryan22/anatomy skills/anatomy
[ -d skills/anatomy-reveal ]     || git clone https://github.com/annnguyentt/anatomy-reveal-skill skills/anatomy-reveal

echo "==> 4/4 系统工具检查"
command -v ffmpeg >/dev/null && ffmpeg -version | head -1 || echo "未装 FFmpeg：sudo apt install ffmpeg（或去 ffmpeg.org 下载）"
command -v blender >/dev/null && blender --version | head -1 || echo "未装 Blender：去 blender.org 下官方二进制包解压即用"
echo "Openverse 不用装，公共 API 直接用：curl \"https://api.openverse.org/v1/audio/?q=piano&page_size=1\""

echo "全部完成。WhisperX 首次使用会自动下载模型（几百 MB）。"
