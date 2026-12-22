<div align="center">

<img src="docs/assets/shotlab.svg" alt="" width="72" height="72">

# Shotlab

**给 AI Agent 和创作者的 3D 白模运镜引擎**

用几行指令摆机位、试运镜，精确到帧地控制观众何时看见一个人。

[![CI](https://github.com/itharbors/shotlab/actions/workflows/ci.yml/badge.svg)](https://github.com/itharbors/shotlab/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-347e78)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)](#快速开始)
[![Rust](https://img.shields.io/badge/Rust-stable-b85c35)](renderer/README.md)

[快速开始](#快速开始) · [镜头示例](bench/dsl/shots.sl) · [设计文档](docs/README.md) · [对照实验](#与-blender-对照) · [English](README.en.md)

</div>

![同一段走廊跟拍，左侧在第 3 秒露出墙后的人，右侧在第 4 秒露出](docs/assets/reveal.gif)

## “让墙后的人晚一秒出现。”

主角照常向前走。布景、人物走位和焦距都锁住，只改摄影机横移的时机。

在这个 24 fps 的[六秒镜头](bench/holdout/dsl/program.sl)里，第一版在第 72 帧露出墙后的人。改拍时，只需改一行。

```diff
-reveal actor wall $F
+reveal actor wall $F+24
```

Shotlab 根据墙边和人物轮廓计算摄影机路线。保留下一行 `expose 0.5 8`，两版都会在首次露出后的第 8 帧让观众看见半个人。

## 快速开始

需要 Python 3.10+、稳定版 Rust 和系统 zlib 开发文件。macOS 可用 Xcode 命令行工具，Debian / Ubuntu 可安装 `zlib1g-dev`。渲染示例无需 Blender、GPU 或模型密钥。

在仓库根目录运行下面两条命令，生成上图的两个镜头。

```sh
cargo build --release --locked --manifest-path renderer/Cargo.toml
python3 shotlab.py bench/holdout/dsl/program.sl out/demo \
  --stage bench/holdout/example.json --frames 144 --hd \
  --style bench/readability/dsl/final.sl
```

对比 `out/demo/A_88.png` 和 `out/demo/B_88.png`。第 88 帧，只有 A 版能看到墙后的人。

| 你想调整什么 | 修改哪个文件 |
| --- | --- |
| 墙的位置、人物尺寸和走位 | [布景 · JSON](bench/holdout/example.json) |
| 机位、横移时长和揭示时刻 | [镜头 · DSL](bench/holdout/dsl/program.sl) |
| 角色和身体部件的明暗 | [样式 · DSL](bench/readability/dsl/final.sl) |

每帧输出 RGB 图和对象编号图（`.id.png`），`meta.json` 保存初始布景和逐帧机位。默认分辨率为 480 × 270，`--hd` 为 1280 × 720。

<details>
<summary>用 FFmpeg 合成 A 版视频</summary>

```sh
ffmpeg -framerate 24 -i out/demo/A_%02d.png -c:v libx264 -pix_fmt yuv420p out/demo/A.mp4
```

</details>

## 与 Blender 对照

我们让两位 Agent 分别使用 Shotlab DSL 和 Blender 原生 Python API，按同一份题面试拍。

| 实验 | Shotlab | Blender |
| --- | ---: | ---: |
| [十二套走廊布景](report/holdout/summary.json) · 时序验收通过 | 12 / 12 | 12 / 12 |
| [同一轮创作](report/holdout/agents.json) · Agent 输出 Token | 324 | 2,348 |
| [基础十题回放](report/readability/replay-time.json) · 240 帧完整进程中位数 | 0.38 秒 | 3.22 秒 |

创作数据来自一次配对试验，不含引擎开发。回放为 Apple M3 Pro 上的五轮测量，分辨率 480 × 270。两边的渲染配置和并行方式不同。[查看五轮实验、失败案例与复跑方法 →](docs/README.md#评测与实验)

当前为 **0.5 命令行原型**。Python 负责镜头求值，Rust 在 CPU 上渲染。白模由轴对齐方盒组成。示例中的自动揭示支持单面高墙、静止目标和水平摄影机。[查看适用范围](bench/holdout/README.md)

## 参与开发

[提交需求](https://github.com/itharbors/shotlab/issues/new?template=feature.yml) · [报告 Bug](https://github.com/itharbors/shotlab/issues/new?template=bug.yml) · [百题评测大纲](eval/outline.md)

<details>
<summary>本地运行 CI 检查</summary>

```sh
cargo fmt --manifest-path renderer/Cargo.toml -- --check
cargo test --locked --manifest-path renderer/Cargo.toml
cargo build --release --locked --manifest-path renderer/Cargo.toml
python3 -m unittest discover -v
python3 scripts/coverage.py
git diff --exit-code -- eval/coverage.md
```

</details>

[Apache License 2.0](LICENSE) · 外部作品及第三方软件保留各自许可。
