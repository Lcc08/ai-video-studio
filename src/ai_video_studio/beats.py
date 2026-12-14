"""鼓点检测：用 librosa 抓歌曲节拍，给动画卡点用。"""

from __future__ import annotations

from pathlib import Path


def detect_beats(audio_path: Path) -> tuple[float, list[float]]:
    """返回 (BPM, 每个鼓点的时间戳秒)。需要 librosa。"""
    try:
        import librosa
    except ImportError as exc:
        raise RuntimeError(
            "没装 librosa，先运行：pip install 'ai-video-studio[beats]'"
        ) from exc
    y, sr = librosa.load(str(audio_path), sr=None, mono=True)
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    bpm = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)
    timestamps = librosa.frames_to_time(beat_frames, sr=sr)
    return bpm, [float(t) for t in timestamps]
