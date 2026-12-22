# 百题能力覆盖表

共 39 项能力。直接题数按人工标注去重，含依赖题数沿依赖关系递归计算。同一题可涉及多项能力，各行不可相加。阶段表示建议顺序，累计题数只代表所列能力齐备的题目数量，不代表通过率。

修改 [标注](capabilities.txt) 后在仓库根目录执行 `python3 scripts/coverage.py`。另见[题目大纲](outline.md)。

## P0　静态白模与空间查询（累计 13 题）

| 编号 | 能力 | 直接题数 | 含依赖题数 | 前置能力 | 独立验收观察点 |
| --- | --- | ---: | ---: | --- | --- |
| CAM | 摄影机位姿 | 50 | 55 | POS | 独立改变位置或旋转并读回视图方向 |
| PRO | 透视投影 | 38 | 46 | LEN | 返回世界点的屏幕位置和深度并标记画外点 |
| POS | 世界位姿 | 28 | 97 | OBJ | 读取与设置物体的位置和朝向 |
| BOX | 包围范围 | 23 | 35 | POS | 返回指定朝向下的边界与净空 |
| REL | 局部坐标换算 | 22 | 41 | POS | 父节点旋转后局部偏移正确转到世界坐标 |
| MARK | 语义锚点 | 20 | 20 | REL | 通过名称取得眼点或把手的世界位姿 |
| OBJ | 对象标识 | 15 | 100 | 无 | 同名对象可分别查找，重命名不改变引用 |
| DRAW | 白模成像 | 13 | 19 | PRO | 前后重叠物按深度显示且保留轮廓 |
| LEN | 镜头内参 | 10 | 46 | CAM | 固定感光面时焦距翻倍使投影尺寸翻倍 |
| RAY | 视线求交 | 9 | 9 | POS | 回报眼点至目标之间最近的遮挡物 |
| FRAME | 画幅与安全区 | 7 | 7 | PRO | 改宽高比后重新计算边界余量 |
| GEO | 基础几何 | 6 | 6 | POS | 用定尺寸方块拼出留有开口的墙 |

## P1　连续拍摄与受限改拍（累计 54 题）

| 编号 | 能力 | 直接题数 | 含依赖题数 | 前置能力 | 独立验收观察点 |
| --- | --- | ---: | ---: | --- | --- |
| TIME | 按时间采样 | 70 | 70 | 无 | 乱序与顺序访问同一时刻得到一致状态 |
| MOVE | 平移插值 | 51 | 52 | TIME, POS | 经过指定时刻的位置且中间帧连续 |
| ROT | 旋转插值 | 25 | 33 | TIME, POS | 越过正负180度边界不反跳 |
| HIT | 路径碰撞 | 22 | 22 | BOX, MOVE | 报告两采样点间穿越薄墙的区间 |
| AIM | 目标朝向 | 17 | 17 | POS | 改变目标位置后局部前轴指向目标 |
| ID | 像素归属 | 14 | 14 | DRAW | 可按稳定对象标识统计可见像素 |
| CURVE | 曲线路径 | 14 | 14 | MOVE | 连接三个路标时接点两侧切向一致 |
| EVENT | 首次满足条件的帧 | 13 | 13 | TIME | 返回首个命中帧及前一帧，未命中明确返回空 |
| PASS | 通行检查 | 12 | 12 | BOX | 给定物体尺寸后判断两点间是否存在可行路径 |
| GAP | 间距查询 | 12 | 12 | POS | 给定两位置返回相对距离及前后顺序 |
| DIFF | 状态差异 | 10 | 11 | OBJ | 列出场景两版本中值有变化的对象和字段 |
| LOCK | 改动范围检查 | 9 | 9 | DIFF | 拒绝越界写入并返回被锁字段 |
| KEY | 属性轨道 | 8 | 8 | TIME | 定时改变焦距或开合量并单独读回 |
| EASE | 速度曲线 | 8 | 8 | TIME | 起止斜率可指定并验证 |
| ARC | 圆弧路径 | 5 | 5 | MOVE | 指定轴与半径后半圈终点落在对径位置 |
| SAVE | 场景快照 | 5 | 5 | DIFF | 重载后对象标识与轨道内容一致 |
| CON | 冲突说明 | 1 | 1 | LOCK | 列出阻止目标变化的锁定项及可放开项 |

## P2　复用资产、编排与诊断（累计 83 题）

| 编号 | 能力 | 直接题数 | 含依赖题数 | 前置能力 | 独立验收观察点 |
| --- | --- | ---: | ---: | --- | --- |
| SYNC | 事件时序约束 | 20 | 20 | TIME | 验证两个动作的先后或时间区间互斥 |
| COPY | 实例复用 | 12 | 12 | REL | 同一模板生成多个可独立修改的实例 |
| HINGE | 绕铰链旋转 | 5 | 5 | REL, ROT | 旋转过程中门轴两端世界位置不变 |
| LOAD | 资产加载 | 4 | 4 | OBJ | 本地包可按版本解析并报告缺失依赖 |
| RATE | 时间重映射 | 2 | 2 | TIME | 局部暂停或倍速时正确换算源时间 |

## P3　人物细节与特殊镜头（累计 100 题）

| 编号 | 能力 | 直接题数 | 含依赖题数 | 前置能力 | 独立验收观察点 |
| --- | --- | ---: | ---: | --- | --- |
| BODY | 人体关节 | 14 | 14 | MARK, ROT | 姿势可独立调整且骨段长度不变 |
| CONTACT | 接触约束 | 9 | 9 | BODY | 支撑脚或抓点在接触时间内无滑动 |
| GRIP | 动态挂接 | 4 | 4 | MARK, TIME | 切换父对象时保持世界位姿连续 |
| CUT | 多镜切换 | 2 | 2 | TIME | 指定帧切换机位且两侧不插值 |
| MIR | 平面镜反射 | 1 | 1 | DRAW | 从正确虚拟视点显示镜中目标 |

## 逐题映射

| 题号 | 题目 | 直接考查 | 最早阶段 |
| --- | --- | --- | --- |
| S01 | 餐桌落杯 | POS, BOX | P0 |
| S02 | 面向来客 | POS, REL, AIM | P1 |
| S03 | 靠墙书柜 | POS, REL, BOX | P0 |
| S04 | 车旁等候 | POS, REL, MARK | P0 |
| S05 | 圆桌会议 | POS, REL, AIM, COPY, GAP | P2 |
| S06 | 穿门搬箱 | POS, BOX, PASS | P1 |
| S07 | 层架归位 | POS, REL, BOX | P0 |
| S08 | 天桥相遇 | POS, BOX, TIME, MOVE, HIT, GAP | P1 |
| S09 | 窗外信号 | POS, REL, DRAW, RAY, MARK | P0 |
| S10 | 门后藏人 | POS, REL, BOX, TIME, ROT, HIT, HINGE | P2 |
| B01 | 走廊尽头 | POS, BOX, GEO, PASS | P1 |
| B02 | 三十人教室 | POS, BOX, RAY, COPY, PASS | P2 |
| B03 | 停车场 | POS, BOX, COPY, PASS | P2 |
| B04 | 街角商铺 | POS, BOX, GEO, COPY, PASS | P2 |
| B05 | 候车区 | POS, BOX, COPY, PASS | P2 |
| B06 | 小户型 | POS, BOX, GEO, PASS | P1 |
| B07 | 阶梯看台 | POS, BOX, GEO, RAY, COPY | P2 |
| B08 | 双门展厅 | OBJ, POS, REL, TIME, ROT, KEY, COPY, LOAD, HINGE, SAVE | P2 |
| B09 | 集装箱码头 | POS, BOX, COPY | P2 |
| B10 | 临时站台 | OBJ, POS, BOX, GEO | P0 |
| F01 | 人物近景 | CAM, LEN, PRO, MARK, FRAME | P0 |
| F02 | 行进留白 | CAM, PRO, FRAME | P0 |
| F03 | 双人对话 | CAM, LEN, PRO, DRAW, ID, FRAME | P1 |
| F04 | 低角度威压 | CAM, PRO | P0 |
| F05 | 高角度孤立 | CAM, LEN, PRO, FRAME | P0 |
| F06 | 隔窗窥视 | CAM, PRO, DRAW, RAY, ID, MARK | P1 |
| F07 | 纵深三层 | POS, CAM, PRO, DRAW, ID | P1 |
| F08 | 对称中轴 | CAM, PRO | P0 |
| F09 | 前后错觉 | POS, CAM, PRO, MARK | P0 |
| F10 | 竖屏合影 | CAM, LEN, PRO, FRAME | P0 |
| M01 | 直线推近 | CAM, LEN, PRO, TIME, MOVE | P1 |
| M02 | 后拉全景 | CAM, PRO, TIME, MOVE | P1 |
| M03 | 水平摇镜 | CAM, PRO, TIME, ROT | P1 |
| M04 | 垂直摇镜 | CAM, PRO, TIME, ROT | P1 |
| M05 | 横移视差 | CAM, PRO, DRAW, TIME, MOVE | P1 |
| M06 | 垂直升降 | CAM, PRO, TIME, MOVE | P1 |
| M07 | 半周环绕 | CAM, PRO, TIME, MOVE, ROT, AIM, ARC, GAP | P1 |
| M08 | 侧向跟拍 | REL, CAM, TIME, MOVE, AIM, GAP | P1 |
| M09 | 倒退迎拍 | REL, CAM, TIME, MOVE, AIM, GAP | P1 |
| M10 | 低位尾随 | REL, BOX, CAM, TIME, MOVE, HIT, CURVE, GAP | P1 |
| M11 | 原地变焦 | LEN, PRO, TIME, KEY | P1 |
| M12 | 倾斜地平线 | CAM, PRO, TIME, ROT | P1 |
| M13 | 柔和停机 | CAM, TIME, MOVE, EASE | P1 |
| M14 | 曲线穿行 | BOX, CAM, TIME, MOVE, HIT, EASE, CURVE | P1 |
| M15 | 定点观察 | CAM, PRO, TIME, MOVE, ROT, AIM | P1 |
| C01 | 推拉变焦 | CAM, LEN, PRO, DRAW, TIME, MOVE, KEY | P1 |
| C02 | 主观转过肩 | REL, CAM, LEN, PRO, DRAW, RAY, TIME, MOVE, ROT, ID, HIT, MARK, CURVE, FRAME, BODY | P3 |
| C03 | 绕柱揭示 | OBJ, POS, GEO, CAM, PRO, DRAW, RAY, TIME, MOVE, ID, EVENT, HIT | P1 |
| C04 | 甩镜接应 | CAM, PRO, TIME, ROT, AIM, EASE | P1 |
| C05 | 升臂揭幕 | CAM, PRO, TIME, MOVE, ROT, AIM | P1 |
| C06 | 贴地越顶 | CAM, DRAW, TIME, MOVE, HIT | P1 |
| C07 | 镜面揭示 | CAM, TIME, MOVE, MIR | P3 |
| C08 | 遮幅转场 | CAM, TIME, ID, EVENT, CUT | P3 |
| C09 | 环绕定格 | CAM, TIME, MOVE, ROT, AIM, ARC, RATE | P2 |
| C10 | 反向跟随 | REL, CAM, PRO, TIME, MARK, AIM, BODY | P3 |
| C11 | 纵深接力 | PRO, DRAW, TIME, MOVE, ID, EVENT | P1 |
| C12 | 螺旋逼近 | CAM, PRO, TIME, MOVE, ROT, AIM, ARC, CURVE | P1 |
| C13 | 平行掠窗 | CAM, PRO, DRAW, TIME, MOVE, ID, EVENT | P1 |
| C14 | 越轴交代 | REL, CAM, PRO, TIME, MOVE, ROT, ARC | P1 |
| C15 | 匹配剪辑 | PRO, TIME, CUT | P3 |
| P01 | 进门停步 | POS, TIME, MOVE, EVENT, EASE, SYNC | P2 |
| P02 | 回头张望 | REL, TIME, ROT, MARK, AIM, BODY | P3 |
| P03 | 落座 | TIME, MOVE, ROT, MARK, BODY, CONTACT | P3 |
| P04 | 取物 | REL, TIME, EVENT, MARK, SYNC, BODY, GRIP, CONTACT | P3 |
| P05 | 上楼 | TIME, MOVE, MARK, BODY, CONTACT | P3 |
| P06 | 绕障 | POS, BOX, TIME, MOVE, HIT, CURVE, PASS | P1 |
| P07 | 推门 | REL, TIME, MOVE, ROT, HIT, KEY, MARK, HINGE, SYNC, BODY, CONTACT | P3 |
| P08 | 走转跑 | TIME, MOVE, MARK, EASE, BODY, CONTACT | P3 |
| P09 | 下车 | REL, BOX, TIME, MOVE, ROT, HIT, KEY, MARK, HINGE, PASS, BODY, CONTACT | P3 |
| P10 | 躲藏探头 | RAY, TIME, ID, MARK, BODY | P3 |
| I01 | 擦肩而过 | POS, BOX, TIME, MOVE, HIT, GAP, SYNC | P2 |
| I02 | 递交钥匙 | OBJ, TIME, EVENT, MARK, SYNC, BODY, GRIP, CONTACT | P3 |
| I03 | 相互注视 | REL, TIME, ROT, MARK, AIM, BODY | P3 |
| I04 | 追逐 | TIME, MOVE, HIT, GAP | P1 |
| I05 | 排队前移 | TIME, MOVE, EASE, COPY, GAP, SYNC | P2 |
| I06 | 会车让行 | BOX, TIME, MOVE, EVENT, HIT, SYNC | P2 |
| I07 | 并肩转弯 | REL, TIME, MOVE, CURVE, GAP | P1 |
| I08 | 抬长桌 | REL, BOX, TIME, MOVE, HIT, MARK, PASS, SYNC, BODY, GRIP, CONTACT | P3 |
| I09 | 人群分流 | TIME, MOVE, HIT, CURVE, COPY, GAP, SYNC | P2 |
| I10 | 电梯交接 | TIME, MOVE, EVENT, HIT, KEY, SYNC | P2 |
| L01 | 错过末班车 | CAM, PRO, TIME, MOVE, ROT, EVENT, KEY, SYNC | P2 |
| L02 | 包裹接力 | OBJ, CAM, TIME, MOVE, ID, MARK, AIM, CURVE, SYNC, BODY, GRIP, CONTACT | P3 |
| L03 | 楼层追踪 | CAM, PRO, TIME, MOVE, HIT, CURVE, SYNC | P2 |
| L04 | 迟到的发现 | CAM, PRO, TIME, MOVE, ROT, ID, EVENT, AIM, SYNC | P2 |
| L05 | 迎面接班 | CAM, TIME, MOVE, ROT, AIM, EASE, CURVE, SYNC | P2 |
| L06 | 工厂巡览 | CAM, TIME, MOVE, CURVE, SYNC | P2 |
| L07 | 分岔选择 | CAM, PRO, TIME, MOVE, ROT, CURVE, SYNC | P2 |
| L08 | 宴会搜寻 | CAM, DRAW, RAY, TIME, MOVE, ID, HIT, AIM, CURVE, PASS | P1 |
| L09 | 险些相撞 | CAM, PRO, TIME, MOVE, ROT, HIT, GAP, SYNC | P2 |
| L10 | 回到起点 | CAM, PRO, TIME, MOVE, ROT, ID, EVENT, ARC, SYNC | P2 |
| R01 | 延迟揭示 | OBJ, CAM, LEN, DRAW, RAY, TIME, MOVE, ID, EVENT, HIT, DIFF, LOCK, SAVE | P1 |
| R02 | 主角换位 | OBJ, POS, DIFF, LOCK | P1 |
| R03 | 替换车型 | OBJ, REL, BOX, TIME, MOVE, HIT, DIFF, LOCK, MARK, LOAD, PASS | P2 |
| R04 | 单实例调整 | OBJ, TIME, ROT, KEY, DIFF, LOCK, COPY, LOAD, HINGE | P2 |
| R05 | 横转竖 | OBJ, CAM, LEN, PRO, DIFF, LOCK, FRAME | P1 |
| R06 | 压缩时长 | OBJ, TIME, DIFF, LOCK, SYNC, RATE | P2 |
| R07 | 局部修路 | OBJ, CAM, TIME, MOVE, HIT, DIFF, LOCK, EASE, CURVE | P1 |
| R08 | 保留手改 | OBJ, POS, DIFF, LOCK, COPY, SAVE | P2 |
| R09 | 冲突反馈 | OBJ, TIME, DIFF, LOCK, SAVE, CON | P1 |
| R10 | 分支回退 | OBJ, TIME, DIFF, LOAD, SAVE | P2 |
