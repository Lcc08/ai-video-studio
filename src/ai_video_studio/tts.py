"""Edge-TTS 配音：逐段合成，返回每段音频路径与时长。"""

from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

DEFAULT_VOICE = "zh-CN-XiaoxiaoNeural"

# 常用中文音色（edge-tts 全部音色见 `edge-tts --list-voices`）
VOICES = {
    "xiaoxiao": "zh-CN-XiaoxiaoNeural",  # 女声，温暖
    "yunxi": "zh-CN-YunxiNeural",        # 男声，阳光
    "yunyang": "zh-CN-YunyangNeural",    # 男声，播音腔
    "xiaoyi": "zh-CN-XiaoyiNeural",      # 女声，活泼
    "yunjian": "zh-CN-YunjianNeural",    # 男声，沉稳
}


def resolve_voice(name: str) -> str:
    return VOICES.get(name.lower(), name)


def probe_duration(path: Path) -> float:
    """用 ffprobe 读媒体时长（秒）。"""
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "csv=p=0",
            str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


async def _synth_one(text: str, voice: str, rate: str, out: Path) -> None:
    import os

    import edge_tts

    # 公司/校园网等代理环境下，edge-tts 需要显式传代理
    proxy = (
        os.environ.get("HTTPS_PROXY")
        or os.environ.get("https_proxy")
        or os.environ.get("ALL_PROXY")
        or os.environ.get("all_proxy")
    )
    _apply_ca_bundle()
    communicate = edge_tts.Communicate(text, voice, rate=rate, proxy=proxy)
    await communicate.save(str(out))


def _apply_ca_bundle() -> None:
    """尊重 SSL_CERT_FILE（企业代理自签 CA 场景）。

    edge-tts 内部用模块级 SSL_CTX 建连，不读环境变量；
    设置了 SSL_CERT_FILE 时把它的上下文换成该 CA 包。
    """
    import os
    import ssl

    cert_file = os.environ.get("SSL_CERT_FILE")
    if not cert_file or not Path(cert_file).exists():
        return
    try:
        import edge_tts.communicate as _communicate

        _communicate.SSL_CTX = ssl.create_default_context(cafile=cert_file)
    except Exception:
        pass


def synthesize_segments(
    segments: list[str],
    workdir: Path,
    voice: str = DEFAULT_VOICE,
    rate: str = "+0%",
) -> tuple[list[Path], list[float]]:
    """逐段合成配音，返回 (音频路径列表, 时长列表)。需要联网。"""
    workdir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for index, text in enumerate(segments):
        out = workdir / f"voice_{index:03d}.mp3"
        try:
            asyncio.run(_synth_one(text, voice, rate, out))
        except Exception as exc:
            raise RuntimeError(
                f"第 {index + 1} 段配音失败（{exc}）。"
                "Edge-TTS 需要联网，请检查网络或代理设置（HTTPS_PROXY）。"
            ) from exc
        paths.append(out)
    durations = [probe_duration(p) for p in paths]
    return paths, durations
