"""文案切分与 SRT 字幕生成。"""

from __future__ import annotations

import re

_SENTENCE_END = re.compile(r"(?<=[。！？!?；;])")
MAX_SEGMENT_CHARS = 60


def split_script(text: str) -> list[str]:
    """把文案切成适合逐句配音的字幕段。

    先按行切，再按句号/问号/感叹号切；过长的段按逗号继续拆，
    保证每段不超过 MAX_SEGMENT_CHARS 字，字幕不溢出画面。
    """
    segments: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        for piece in _SENTENCE_END.split(line):
            piece = piece.strip()
            if not piece:
                continue
            segments.extend(_split_long(piece))
    return segments


def _split_long(piece: str) -> list[str]:
    if len(piece) <= MAX_SEGMENT_CHARS:
        return [piece]
    parts: list[str] = []
    current = ""
    for chunk in re.split(r"(?<=[，,、])", piece):
        if len(current) + len(chunk) > MAX_SEGMENT_CHARS and current:
            parts.append(current)
            current = chunk
        else:
            current += chunk
    if current:
        parts.append(current)
    return parts


def format_timestamp(seconds: float) -> str:
    """秒 -> SRT 时间戳 HH:MM:SS,mmm。"""
    if seconds < 0:
        seconds = 0.0
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def build_srt(segments: list[str], durations: list[float], pad: float = 0.3) -> str:
    """按每段配音时长生成 SRT。pad 是每段后留的呼吸间隔（秒）。"""
    if len(segments) != len(durations):
        raise ValueError("segments 与 durations 数量不一致")
    lines: list[str] = []
    cursor = 0.0
    for index, (text, duration) in enumerate(zip(segments, durations), start=1):
        start = cursor
        end = cursor + duration
        lines.append(str(index))
        lines.append(f"{format_timestamp(start)} --> {format_timestamp(end)}")
        lines.append(text)
        lines.append("")
        cursor = end + pad
    return "\n".join(lines)
