# AI Video Studio — 动效视频工具清单

把 Muse 改造成动效工作室的 20 个开源工具：从分镜、3D 物理到踩点配乐一条龙。
本清单于 2026-12-07 在 Linux 环境实际安装验证过一遍，版本号为当时实测版本。

## 工具清单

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

## 安装说明

环境要求：Node.js 20+、Python 3.12、git。全部装完约需预留 10GB 磁盘（主要是 WhisperX 带的 torch）。

一键安装（Linux / macOS）：

```bash
bash install.sh
```

脚本会依次完成下面四步，也可以照着手动装。

### 1. Node 包（动效 / 3D / 视频引擎）

```bash
npm install motion@15.0.1 @lucasmarkes/hairline@0.5.1 gsap@3.15.1 lottie-web@5.13.0 \
  three@0.187.0 @react-three/rapier@2.2.0 @react-three/postprocessing@3.2.2 \
  three.quarks@0.18.0 tweakpane@4.0.5 remotion@4.0.548 @remotion/cli@4.0.548
```

注意两个坑：

- hairline 的真实包名是 `@lucasmarkes/hairline`。npm 上裸名的 `hairline` 是另一个 CSS 极细线工具，别装错。
- `remotion` 包本身不带命令行，CLI 在 `@remotion/cli` 里，两个都要装。

### 2. Python 包（公式动画 / 鼓点 / 字幕）

```bash
python3 -m venv venv
./venv/bin/pip install manim==0.22.1 librosa==1.0.1 whisperx==3.8.6
```

- Manim 需要系统库 libcairo2-dev、libpango1.0-dev、libffi-dev（Debian/Ubuntu 用 apt 装）。
- WhisperX 会带入 torch，体积大，装的时候 /tmp 空间不够会失败；可以先 `export TMPDIR=$PWD/.tmp && mkdir -p .tmp` 再装。
- WhisperX 首次使用会自动下载 Whisper 模型（几百 MB），安装阶段不下。

### 3. Agent 技能（4 个，clone 下来用）

```bash
mkdir -p skills
git clone https://github.com/lottiefiles/motion-design-skill skills/motion-design-skill
git clone https://github.com/remotion-dev/skills skills/remotion-skills
git clone https://github.com/wheresryan22/anatomy skills/anatomy
git clone https://github.com/annnguyentt/anatomy-reveal-skill skills/anatomy-reveal
```

- Remotion Skills 的官方装法也可以用 `npx remotion skills add`。注意仓库名是 `remotion-dev/skills`，`remotion-dev/remotion-skills` 不存在。
- anatomy / anatomy-reveal 出片需要 Chrome/Chromium；anatomy-reveal 另外需要 ImageMagick 7（`magick` 命令）和 ffmpeg。

### 4. 系统工具

- FFmpeg：`sudo apt install ffmpeg`（或官网下载）。验证：`ffmpeg -version`。
- Blender：源码编译太重，直接下官方二进制包解压即用：https://www.blender.org/download/ （实测 5.3.0 Linux 包，无头模式可跑）。
- Openverse：不用装，公共 API 匿名可用（限流 100 次/分钟、1000 次/天）。例：
  `curl "https://api.openverse.org/v1/audio/?q=piano&page_size=1"`

## 一条龙用法

1. 分镜与节奏：motion-design-skill 定动画法则和缓动，librosa 抓鼓点定卡点。
2. 画面动起来：Motion / GSAP 做转场，Three.js + rapier + postprocessing + quarks 做 3D 场景、物理、后期和粒子，Blender 做角色动画，Manim 做公式几何，hairline / anatomy 系列做线条与拆解展示，Lottie 放轻量矢量动画。
3. 拼成视频：Remotion（配合 Remotion Skills）编程合成，Tweakpane 实时调参。
4. 配乐与字幕：Openverse 找免费音乐音效，WhisperX 自动打轴字幕。
5. 导出：FFmpeg 转码、无损导出。

## 说明

- 本仓库只做清单与安装说明，工具版权归各原仓库所有，使用前请看各自的 LICENSE。
- 无 GPU 也能跑，只是 WhisperX 转录、Blender 渲染会慢；大视频建议上 GPU。
