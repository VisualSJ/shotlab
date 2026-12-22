# 0.4 控制首次可见和露出比例

仓库根目录执行。单独使用引擎只需 Python 3 标准库、Rust 与系统 zlib。

```sh
cargo build --release --manifest-path renderer/Cargo.toml
python3 shotlab.py bench/holdout/dsl/program.sl out/example --stage bench/holdout/example.json --frames 144 --hd
python3 -m unittest bench.edit.test_takes bench.reveal.test_reveal bench.holdout.test_expose
```

[示例布景](example.json) 使用米和 Y 向上，boxes 的值为中心 XYZ 和完整尺寸 XYZ，groups 引用方盒名。translate 指定组或实例的全程线性位移，depth 是摄影机起止 Z，眼高固定 1.45 米，朝向 −Z，垂直视场角 52°。分辨率建议 HD，帧号从零开始。输出对象 ID 按 boxes 顺序从 1 开始。

[镜头文件](dsl/program.sl) 用 world_x 限定起终点，reveal 指定静态人物组、墙体和首次出现帧，expose 0.5 8 表示再过八帧露出一半。ease 是期望运动窗口长度，指定 expose 后为满足地标时刻可调整。只支持单面足够高的墙和水平横移，目标在画幅内且无遮挡竞争。通过投影矩形并集估算面积，不保证每种形状都精确到像素。极端输入需另验速度、加速度与遮挡。移动目标和移动遮挡墙会报错。

## 重做对照

沿用 [bpy 与影片环境](../README.md)，在独立工作副本运行，避免覆盖报告。评分用轨迹，不渲染全部布景。run.py 建立原生 Blender 摄影机，调用作者函数后逐帧读取实际坐标。首套成片重放保存的坐标。

```sh
.venv/bin/python bench/holdout/run.py old
.venv/bin/python bench/holdout/run.py new
.venv/bin/python bench/holdout/check.py dsl-old blender-old dsl-new blender-new
.venv/bin/python bench/holdout/summary.py
.venv/bin/python bench/reveal/run.py dsl --holdout
.venv/bin/python bench/reveal/run.py blender --holdout
.venv/bin/python bench/reveal/movie.py --holdout
```

如需核查作者计量，见 [会话用量](../../report/holdout/agents.json)。运动平滑性诊断使用每条轨迹的横坐标三阶帧差绝对值峰值，再取 24 条轨迹中位数。它不是预设通过条件。使用本机首次测量数据，不据此估计其他平台的吞吐。
