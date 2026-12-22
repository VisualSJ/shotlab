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

DSL 见 [spec](dsl/spec.md)。0.1 实验只支持静态轴对齐盒、独立相机关键帧、环绕及指定帧求值。未实现人物、资产加载、完整约束与版本编辑。两组作品均为 Agent 原件。共用题面见 [tasks](tasks.md)。Blender 脚本通过 bpy 直接调用 Blender，无 DSL 依赖。

## 0.2 改拍实验

保留原始 out/dsl 和 out/blender 作为参照。先按上文运行原始两组生成 meta.json。依次执行以下命令。脚本默认会更新报告下的图片和测量结果，复跑请使用单独工作副本。

```sh
python3 -m unittest bench.edit.test_takes
for variant in edit revision; do
  flag=--edits
  if [ "$variant" = revision ]; then flag=--revision; fi
  .venv/bin/python bench/timing.py "$flag"
  cp "out/$variant/time.json" "report/$variant/"
  .venv/bin/python bench/score.py "$flag"
  .venv/bin/python bench/movie.py "$flag"
done
```

单独渲染可用 `python3 shotlab.py bench/dsl/shots.sl out/test --edits bench/edit/dsl/revision.sl`。首交失败版为 first.sl。编辑文件从原镜头首帧创建新轨道，保持场景对象不变。compose 的单参数形式仅支持水平、无滚转、眼高 1 米且目标在 (0,1,0) 的场景。truck 为相对位移，world_x 使用世界坐标。重复帧复用只适用于当前静态布景。

接缝检查使用 `.venv/bin/python bench/edit/seams.py 旧版DSL目录 新版DSL目录 Blender目录`，均为原始 B09 题。旧版由 e129733 构建。Agent JSON 的 Token 为会话累计值，seconds 仅对应该次任务。usage-last 中 Blender 行沿用首交，勿重复累加。
