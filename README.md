# Shotlab

[![CI](https://github.com/itharbors/shotlab/actions/workflows/ci.yml/badge.svg)](https://github.com/itharbors/shotlab/actions/workflows/ci.yml) · [Apache-2.0](LICENSE)

一个从零设计、面向 AI 和创作者的 3D 白模与运镜引擎。当前版本 0.5 支持角色分组调色、遮挡节奏控制和白模出片。

[五轮实验结论和最新报告](report/readability/index.html) · [同机位对比视频](report/readability/comparison.mp4) · [运行说明](bench/readability/README.md)

## 快速开始

在仓库根目录运行。引擎需要 Python 3.10+、稳定版 Rust（含 Cargo）和系统 zlib 开发文件。Linux 可安装 `zlib1g-dev`，macOS 可使用 Xcode 命令行工具。只有跑 Blender 对照实验时才需要 bpy。

```sh
cargo build --release --locked --manifest-path renderer/Cargo.toml
python3 shotlab.py bench/dsl/shots.sl out/demo
```

打开 `out/demo/M07_12.png` 查看环绕镜头，配套的 `.id.png` 保存对象编号，`meta.json` 记录场景与逐帧机位。默认每个镜头生成 24 帧，使用 `--hd` 输出 1280 × 720。完整命令见 `python3 shotlab.py --help`。

## 测试与贡献

先执行上面的 release 构建，Python 集成测试会调用实际的渲染器。

```sh
cargo fmt --manifest-path renderer/Cargo.toml -- --check
cargo test --locked --manifest-path renderer/Cargo.toml
python3 -m unittest discover -v
python3 scripts/coverage.py
git diff --exit-code -- eval/coverage.md
```

[提交需求](https://github.com/itharbors/shotlab/issues/new?template=feature.yml) · [报告 Bug](https://github.com/itharbors/shotlab/issues/new?template=bug.yml)

## 产品与设计

从[产品定位](docs/01-product.md)开始。当前命令行原型提供 Python DSL 与 Rust CPU 渲染器，使用轴对齐方盒和有限的运动约束。以下设计文档还包括拟议的模型共享、版本管理和可视化编辑能力。百题是评测规划，已跑范围以各版报告为准。

- [一期白模库](docs/02-model-library.md)
- [可扩展的模型库与 DSL](docs/03-extensibility.md)
- [自研白模渲染器与性能验证](docs/04-rendering.md)
- [评测集 v0.1（讨论稿）](docs/05-evaluation.md)
- [100 道白模与运镜评测题大纲](eval/outline.md)
- [从百题到首轮试拍](docs/06-priorities.md)
- [能力覆盖表与逐题映射](eval/coverage.md)
- [核心数据模型与改拍流程](docs/07-data-model.md)

## 实验记录

HTML 报告请在本地浏览器打开，保留相邻图片与视频目录。复跑可能更新已跟踪的报告文件，建议使用独立副本。

### 原型 0.1

[十题对照报告](report/index.html) · [并排视频](report/comparison.mp4) · [构建与复跑](bench/README.md)

### 原型 0.2

[两轮改拍对照报告](report/edit/index.html) · [五项再修改视频](report/revision/comparison.mp4) · [改拍命令](bench/edit/dsl/spec.md)

### 原型 0.3

[走廊遮挡与延迟揭示报告](report/reveal/index.html) · [四宫格视频](report/reveal/comparison.mp4) · [复跑说明](bench/reveal/README.md)

### 原型 0.4

[12 套保留布景的改拍对照](report/holdout/index.html) · [示例视频](report/holdout/comparison.mp4) · [命令行出片与复跑](bench/holdout/README.md)


### 原型 0.5

[人物轮廓与明暗控制](report/readability/index.html) · [四宫格视频](report/readability/comparison.mp4) · [复跑说明](bench/readability/README.md)

## 许可

Shotlab 使用 [Apache License 2.0](LICENSE)。外部链接中的作品和第三方软件保留其各自许可。
