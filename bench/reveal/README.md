# 0.3 遮挡改拍复跑

从仓库根目录、沿用 [0.1 环境](../README.md)运行。使用单独的工作副本，输出会覆盖报告中的同名文件。镜头输入见 [task.md](task.md)，共享布景由 layouts.py 提供。两条路径独立读取作者交付的文件。只支持已锁定的刚性方盒演员、水平摄影机和平行于画幅的高墙。

```sh
cargo build --release --manifest-path renderer/Cargo.toml
python3 -m unittest bench.reveal.test_reveal
.venv/bin/python bench/reveal/run.py dsl
.venv/bin/python bench/reveal/run.py blender
.venv/bin/python bench/reveal/grade.py
.venv/bin/python bench/reveal/blender_masks.py
.venv/bin/python bench/reveal/movie.py
```

grade.py 用独立列射线判定箱体轮廓，并检查 Shotlab ID。blender_masks.py 重开 .blend 用 Workbench 纯色物体输出 Blender 原生无抗锯齿遮罩。可用以下检查核对两侧结果。

```sh
python3 bench/reveal/verify.py
```

运行时间取整个 run.py 进程的墙钟时间，遮罩复核另计。历史作者开销见 agents.json。两个 Agent 仅看到各自 spec.md 和共用题面，没有试跑。三组参数在两位作者完成前固定。相同解法已经批量复用，无额外模型调用。不得把一次解题开销当成每个镜头都需要支付的开销。
