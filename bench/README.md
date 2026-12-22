# Shotlab 0.1 配对试拍

从仓库根目录执行。macOS、Rust、系统 zlib、Python 3.13。引擎自身只需 Python 标准库与 Rust 可执行文件。

```sh
cargo test --manifest-path renderer/Cargo.toml
cargo build --release --manifest-path renderer/Cargo.toml
python3 shotlab.py bench/dsl/shots.sl out/dsl
uv venv --python 3.13 .venv
uv pip install bpy==5.3.1 pillow numpy
.venv/bin/python bench/blender/run.py
.venv/bin/python bench/timing.py
.venv/bin/python bench/score.py
.venv/bin/python bench/movie.py
```

最后一步需要 ffmpeg 和 macOS Helvetica 字体。计时写入 out/time.json，报告保留原测量 report/time.json。评分输出 report/score.json，各列依次为 DSL 对参考、Blender 对参考、两者之间的最大投影误差（像素）和 RGB 平均绝对误差。HTML 为当次静态快照，重新实验时请另存结果。Agent 创作耗时及 Token 无法由渲染复跑获得。

DSL 见 [spec](dsl/spec.md)。只支持静态轴对齐盒、独立相机关键帧、环绕及指定帧求值。未实现人物、资产加载、完整约束与版本编辑。两组作品均为 Agent 原件。共用题面见 [tasks](tasks.md)。Blender 脚本通过 bpy 直接调用 Blender，无 DSL 依赖。
