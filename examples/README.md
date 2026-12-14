# 示例

用示例文案生成一条竖屏短视频：

```bash
avs create --script examples/script.txt --out output.mp4
```

带配图和背景音乐：

```bash
avs create --script examples/script.txt \
  --images ./photos \
  --bgm ./music.mp3 \
  --voice yunxi \
  --ratio 9:16 \
  --out output.mp4
```

文案写法：一行一句效果最好；没有换行也会按句号自动切分。
每句对应一段配音、一条字幕、一张配图（图片不够时轮换）。
