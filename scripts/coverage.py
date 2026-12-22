"""从题纲和人工标注重建覆盖表。仅依赖 Python 3 标准库。"""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
read = lambda name: (root / 'eval' / name).read_text(encoding='utf8')
cases = {}
for line in read('outline.md').splitlines():
    fields = [v.strip() for v in line.split('|')]
    if len(fields) == 6 and re.fullmatch('[A-Z][0-9]{2}', fields[1]):
        assert fields[1] not in cases, line
        cases[fields[1]] = fields[2]
assert len(cases) == 100
items = {}
for line in read('capabilities.txt').splitlines():
    if not line or line.startswith('#'):
        continue
    left, right = line.split('|')
    stage, code, deps, title, test = left.split(maxsplit=4)
    assert code not in items and stage in '0123'
    ids = set()
    for token in right.split():
        first, _, last = token.partition('-')
        assert first in cases and int(last or first[1:]) >= int(first[1:]), token
        for i in range(int(first[1:]), int(last or first[1:]) + 1):
            task = f'{first[0]}{i:02}'
            assert task in cases and task not in ids, (code, task)
            ids.add(task)
    assert ids
    items[code] = (stage, [] if deps == '-' else deps.split(','), title, test, ids)

def expand(code, path=()):
    assert code not in path, path
    stage, deps, *_ = items[code]
    result = {code}
    for dep in deps:
        assert items[dep][0] <= stage, (code, dep)
        result.update(expand(dep, path + (code,)))
    return result

direct = {t: [k for k, v in items.items() if t in v[4]] for t in cases}
assert all(direct.values())
needed = {t: set().union(*(expand(k) for k in keys)) for t, keys in direct.items()}
phase = {t: max(items[k][0] for k in keys) for t, keys in needed.items()}
out = ['# 百题能力覆盖表', '',
       f'共 {len(items)} 项能力。直接题数按人工标注去重，含依赖题数沿依赖关系递归计算。同一题可涉及多项能力，各行不可相加。阶段表示建议顺序，累计题数只代表所列能力齐备的题目数量，不代表通过率。','',
       '修改 [标注](capabilities.txt) 后在仓库根目录执行 `python3 scripts/coverage.py`。另见[题目大纲](outline.md)。']
for p, name in enumerate(['静态白模与空间查询','连续拍摄与受限改拍','复用资产、编排与诊断','人物细节与特殊镜头']):
    count = sum(v <= str(p) for v in phase.values())
    out += ['', f'## P{p}　{name}（累计 {count} 题）', '',
            '| 编号 | 能力 | 直接题数 | 含依赖题数 | 前置能力 | 独立验收观察点 |',
            '| --- | --- | ---: | ---: | --- | --- |']
    for k,(s,d,n,test,ids) in sorted(items.items(),key=lambda row:-len(row[1][4])):
        if s == str(p):
            total = sum(k in v for v in needed.values())
            out.append(f'| {k} | {n} | {len(ids)} | {total} | {", ".join(d) or "无"} | {test.strip()} |')
out += ['', '## 逐题映射', '', '| 题号 | 题目 | 直接考查 | 最早阶段 |','| --- | --- | --- | --- |']
for t,n in cases.items():
    out.append(f'| {t} | {n} | {", ".join(direct[t])} | P{phase[t]} |')
(root/'eval/coverage.md').write_text('\n'.join(out)+'\n',encoding='utf8')
