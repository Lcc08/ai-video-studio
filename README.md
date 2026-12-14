# AI Video Studio

**一条命令，把文案变成带配音、字幕、配乐的短视频。**

写好文案，剩下的交给它：逐句 AI 配音、字幕自动对齐烧录、配图缓推运镜、
背景音乐自动压低。适合做口播短视频、产品介绍、朋友圈/公众号配视频，
不用打开剪辑软件。

```bash
avs create --script 文案.txt --images ./photos --bgm 音乐.mp3 --out 成片.mp4
```

## 功能

- **文案成片** `avs create`：文案按句切分，逐句配音（Edge-TTS，多种中文音色），
  字幕按配音时长精确对齐并烧录进画面。
- **配图运镜**：给一个图片文件夹，每句轮换一张，带缓慢推进的 Ken Burns 效果；
  不给图片则用纯色背景。
- **背景音乐**：自动循环、压低音量不盖人声、结尾淡出。
- **多比例输出**：9:16 竖屏 / 16:9 横屏 / 1:1 / 4:5，一条命令切换。
- **鼓点检测** `avs beats 音乐.mp3`：输出 BPM 和每个鼓点的时间戳，给动画卡点用。
- **环境自检** `avs doctor`：一眼看清本机哪些工具装齐了、缺什么、怎么装。
- **音色列表** `avs voices`：常用中文配音音色。

## 快速开始

环境要求：Python 3.10+、FFmpeg（配音需要联网）。

```bash
git clone https://github.com/Lcc08/ai-video-studio.git
cd ai-video-studio
pip install -e .
avs doctor          # 检查环境
avs create --script examples/script.txt --out output.mp4
```

常用参数：

| 参数 | 说明 | 默认 |
|------|------|------|
| `--script` | 文案文件（一行一句效果最好） | — |
| `--text` | 直接传入文案文本 | — |
| `--images` | 配图文件或图片文件夹 | 纯色背景 |
| `--bgm` | 背景音乐文件 | 无 |
| `--voice` | 配音音色（`avs voices` 查看） | xiaoxiao |
| `--rate` | 语速，如 `+10%` | +0% |
| `--ratio` | 9:16 / 16:9 / 1:1 / 4:5 | 9:16 |
| `--out` | 输出路径 | output.mp4 |

可选功能：

```bash
pip install -e ".[beats]"       # 鼓点检测（librosa）
pip install -e ".[subtitles]"   # WhisperX 字幕打轴
```

## 它是怎么工作的

```
文案 ──切句──▶ 逐句配音（Edge-TTS）──▶ 按时长生成字幕（SRT）
                                            │
配图 ──缓推运镜（FFmpeg zoompan）──▶ 场景拼接 ──▶ 字幕烧录 + 配音/配乐混音 ──▶ MP4
```

源码在 `src/ai_video_studio/`：`cli.py` 命令行、`tts.py` 配音、
`subtitles.py` 切句与字幕、`render.py` FFmpeg 合成、`beats.py` 鼓点、
`doctor.py` 环境自检。测试：`python -m unittest discover -s tests`。

## 工具生态：20 个开源动效工具

本项目站在开源工具的肩膀上。下面这套组合覆盖分镜、3D、动效、配乐、字幕全流程，
2026-12-07 已在 Linux 环境逐个安装验证。想装全套，运行仓库里的 `install.sh`。

| # | 工具 | 干什么用 | 仓库 |
|---|------|----------|------|
| 01 | motion-design-skill | 迪士尼 12 项动画法则与缓动节奏（Agent 技能） | https://github.com/lottiefiles/motion-design-skill |
| 02 | Motion | 弹簧物理动效与丝滑转场 | https://github.com/motiondivision/motion |
| 03 | Remotion Skills | Remotion 官方视频生成技能库（14 个子技能） | https://github.com/remotion-dev/skills |
| 04 | hairline | SVG 变交互式动态线条艺术 | https://github.com/lucasmarkes/hairline |
| 05 | anatomy | 机械结构转 3D 剖面图（Agent 技能） | https://github.com/wheresryan22/anatomy |
| 06 | anatomy-reveal | 产品 3D 爆炸拆解展示视频（Agent 技能） | https://github.com/annnguyentt/anatomy-reveal-skill |
| 07 | Blender | 3D 骨骼绑定与角色动画 | https://github.com/blender/blender |
| 08 | Three.js | 3D 空间场景与电影运镜 | https://github.com/mrdoob/three.js |
| 09 | react-three-rapier | 3D 真实物理引擎 | https://github.com/pmndrs/react-three-rapier |
| 10 | react-postprocessing | 光晕、景深模糊等电影后期特效 | https://github.com/pmndrs/react-postprocessing |
| 11 | three.quarks | 粒子轨迹与视觉特效 | https://github.com/Alchemist0823/three.quarks |
| 12 | Tweakpane | 运行中实时拖拽调参面板 | https://github.com/cocopon/tweakpane |
| 13 | GSAP | 行业标杆动画时间轴（现已彻底免费） | https://github.com/greensock/GSAP |
| 14 | Remotion | 基于 React 的可编程视频引擎 | https://github.com/remotion-dev/remotion |
| 15 | Manim | 科普、公式与几何动画 | https://github.com/ManimCommunity/manim |
| 16 | Lottie | 轻量级矢量动画渲染 | https://github.com/airbnb/lottie-web |
| 17 | Openverse API | 免 API Key 搜免费音效和音乐 | https://github.com/WordPress/openverse |
| 18 | librosa | 自动抓取歌曲鼓点，动画卡点 | https://github.com/librosa/librosa |
| 19 | WhisperX | 自动精准打轴字幕（支持多语言） | https://github.com/m-bain/whisperX |
| 20 | FFmpeg | 格式转换与无损导出 | https://github.com/FFmpeg/FFmpeg |

安装全套的注意事项（实测踩过的坑）：

- hairline 的真实 npm 包名是 `@lucasmarkes/hairline`，裸名 `hairline` 是另一个 CSS 工具，别装错。
- Remotion 的 CLI 在 `@remotion/cli` 包里，和 `remotion` 本体分开装。
- Remotion Skills 仓库名是 `remotion-dev/skills`，官方装法 `npx remotion skills add`。
- WhisperX 带 torch 体积大，`/tmp` 空间不够会装失败；先 `export TMPDIR=$PWD/.tmp` 再装。
- Openverse 不用装，公共 API 匿名可用（100 次/分钟、1000 次/天）。

## 路线图

- [ ] WhisperX 给已有视频自动打字幕（`avs subtitle 视频.mp4`）
- [ ] 模板系统：标题卡、结尾卡、品牌水印
- [ ] 鼓点卡点转场：场景切换自动对齐 `avs beats` 的鼓点
- [ ] Remotion 渲染后端：更丰富的动效模板

## 反馈与贡献

用的时候遇到问题或想要新功能，欢迎到
[Issues](https://github.com/Lcc08/ai-video-studio/issues) 反馈，
附上运行命令和报错信息。参与开发见 [CONTRIBUTING.md](CONTRIBUTING.md)。
更新记录见 [CHANGELOG.md](CHANGELOG.md)。

## 许可证

[MIT](LICENSE)。工具生态表中各工具的版权归其原仓库所有，使用前请看各自的 LICENSE。
