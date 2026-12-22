# Shotlab 文档

[返回首页](../README.md) · [English](../README.en.md)

## 使用引擎

| 想完成的事 | 示例与说明 |
| --- | --- |
| 用盒体搭景，设置摄影机和关键帧 | [基础语法](../bench/dsl/spec.md) · [十个镜头](../bench/dsl/shots.sl) |
| 保持场景不动，改拍一条 | [改拍语法](../bench/edit/dsl/spec.md) · [改拍文件](../bench/edit/dsl/revision.sl) |
| 指定人物第一次露出和露出一半的时刻 | [场景格式与约束](../bench/holdout/README.md) · [镜头文件](../bench/holdout/dsl/program.sl) |
| 按角色、部件调整灰度 | [样式说明](../bench/readability/README.md) · [样式文件](../bench/readability/dsl/final.sl) |
| 直接调用 Rust 渲染器 | [帧格式、相机约定与输出](../renderer/README.md) |

## 产品与设计

[产品定位](01-product.md) · [白模库](02-model-library.md) · [可扩展模型与 DSL](03-extensibility.md) · [渲染器](04-rendering.md) · [数据模型](07-data-model.md)

这些文档同时记录已实现的行为和设计提案。社区模型分发、可视化编辑器和完整的场景版本系统仍在规划中。

## 评测与实验

[评测方法](05-evaluation.md) · [百题大纲](../eval/outline.md) · [能力覆盖表](../eval/coverage.md) · [优先级](06-priorities.md)

百题是规划范围。下表列出实际试验。下载仓库后，在浏览器中打开对应的 HTML，保留相邻的图片和视频。复跑脚本可能更新报告文件，建议使用独立工作副本。

| 版本 | 验证的问题 | 证据 | 复跑 |
| --- | --- | --- | --- |
| 0.5 | 白模人物能否从背景中分辨出来？ | [报告](../report/readability/index.html) · [视频](../report/readability/comparison.mp4) | [同机位对照](../bench/readability/README.md) |
| 0.4 | 更换布景后，人物出场节奏能否保持？ | [报告](../report/holdout/index.html) · [视频](../report/holdout/comparison.mp4) | [十二套布景](../bench/holdout/README.md) |
| 0.3 | 只改摄影机能否延迟揭示？ | [报告](../report/reveal/index.html) · [视频](../report/reveal/comparison.mp4) | [遮罩复核](../bench/reveal/README.md) |
| 0.2 | 局部修改会误改其他镜头吗？ | [报告](../report/edit/index.html) · [视频](../report/revision/comparison.mp4) | [改拍试验](../bench/README.md) |
| 0.1 | 基础构图与原生 Blender 是否一致？ | [报告](../report/index.html) · [视频](../report/comparison.mp4) | [十题基准](../bench/README.md) |
