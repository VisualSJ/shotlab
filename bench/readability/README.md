# 0.5 角色明暗控制

先按 [0.4 环境](../holdout/README.md) 编译 Rust 引擎。运行示例：

```sh
python3 shotlab.py bench/holdout/dsl/program.sl out/toned --stage bench/holdout/example.json --frames 144 --hd --style bench/readability/dsl/final.sl
```

样式是可选的，普通 shot 文件也支持。每行 `tone 名称 正面亮度 侧面基准亮度`，35 ≤ 侧面基准亮度 < 正面亮度 ≤ 255。名称可指向组或具体盒体，实例覆盖组。侧面基准指未受直射光的面，仍会叠加接触阴影。色阶使用显示空间，适用于预演。不改相机、网格和 ID。组名来自 stage JSON。没有样式时沿用暖白材质。

## 重现试验

独立副本中先运行 [0.3](../reveal/README.md) 生成两组轨迹、帧文件和 Blender 工程。以下脚本会覆盖本轮图片和统计，作者原始计量单独保存。

```sh
for tag in base style final; do
  .venv/bin/python bench/readability/dsl_run.py "$tag"
  .venv/bin/python bench/readability/blender_run.py "$tag"
done
.venv/bin/python bench/readability/grade.py base style final
.venv/bin/python bench/readability/movie.py
.venv/bin/python bench/readability/calibrate.py
.venv/bin/python bench/readability/blender_run.py matched
.venv/bin/python bench/readability/match_score.py
```

附加明度匹配组使用最终人物设置。以 222 帧每帧墙体像素中位亮度的中位数为依据，用 Standard 显示变换的反函数估算曝光增益。同步将 Blender 人物线性颜色除以增益。此组主动改变背景，不计入正式试题，保留用于检查结论对背景的依赖。计量文件 agents.json 是首轮，final-agents.json 的时间为第二轮、Token 为两轮累计。按任务时间求和，勿重复计算 Token。

同机回放十题：在已经构建当前 release 的工作目录运行 `.venv/bin/python bench/readability/replay.py`。需要保留 e129733 提交。脚本在临时目录重新编译旧版，重复使用同一组原始作品，给 Blender 也开启静帧复用，预热后交替顺序运行五轮。仅计完整命令进程，未重做作者计量。核对旧版与新版相机、场景元数据一致，并用十题独立探针检查新版与 Blender。
