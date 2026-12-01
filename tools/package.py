#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""打包 dist/ —— 每个 skill 一个 zip，结构为 <name>/SKILL.md + references/。

用法:
    python tools/package.py            # 打包全部
    python tools/package.py zh-quote-scope   # 只打一个

为什么不用 git archive：zip 里不能有 .git 元数据，且要保证 SKILL.md 在包根目录下一层，
买家解压后直接把 <name>/ 整个丢进技能目录就能用。
"""

import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
DIST = os.path.join(ROOT, "dist")

# 固定时间戳：让同样的内容每次打包得到字节相同的 zip（zip 默认写入文件 mtime，
# 会让内容未变的包在 git 里显示为已修改）
FIXED_DATE_TIME = (2026, 1, 1, 0, 0, 0)


def package(name):
    src = os.path.join(SKILLS, name)
    if not os.path.isfile(os.path.join(src, "SKILL.md")):
        print("跳过 %s: 不是 skill 目录（缺 SKILL.md）" % name)
        return None

    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, name + ".zip")
    tmp = out + ".part"
    if os.path.exists(tmp):
        os.remove(tmp)

    count = 0
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in sorted(dirs) if d not in (".git", "__pycache__")]
            for fn in sorted(files):
                if fn.endswith(".pyc"):
                    continue
                fp = os.path.join(root, fn)
                arc = os.path.relpath(fp, SKILLS).replace(os.sep, "/")
                # 固定时间戳 + 固定权限：内容不变则 zip 字节不变，避免每次打包产生无意义 diff
                info = zipfile.ZipInfo(arc, date_time=FIXED_DATE_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                with open(fp, "rb") as f:
                    z.writestr(info, f.read())
                count += 1

    os.replace(tmp, out)
    print("%-24s %2d 个文件  %6d B" % (name, count, os.path.getsize(out)))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not os.path.isdir(SKILLS):
        print("找不到 skills 目录: %s" % SKILLS)
        return 2

    targets = args or sorted(
        d for d in os.listdir(SKILLS)
        if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md"))
    )
    if not targets:
        print("没有可打包的 skill")
        return 1

    for t in targets:
        package(t)
    print("\n完成，产物在 dist/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
