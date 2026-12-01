#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill 上架前自检 —— 按成熟 skill（anthropics/skills 规范 + autonnel/superpowers 范式）校验。

用法:
    python tools/validate_skill.py skills/zh-conversion-audit
    python tools/validate_skill.py skills/            # 校验全部子目录
    python tools/validate_skill.py skills/xxx --strict  # 警告也算失败

退出码: 0 全部通过；1 有 ERROR（或 --strict 下有 WARN）

无第三方依赖，只解析文本，不执行 skill 内容。
"""

import os
import re
import sys

# ---------- 判定口径 ----------

# frontmatter 只允许这些键（官方 template 只有 name + description）
ALLOWED_KEYS = {"name", "description", "license", "metadata", "argument-hint", "allowed-tools"}

# description 里应该出现的中文触发词/场景词（至少命中若干个）
TRIGGER_HINTS = [
    "当用户", "用户说", "用户问", "时使用", "时用", "也应", "时主动", "use when", "Use when",
]

# 成熟 skill 的必需结构块：(正则, 说明, 是否必需)
REQUIRED_BLOCKS = [
    (r"^##\s+.*(什么时候用|何时使用|When to [Uu]se)", "使用场景（正向触发）", True),
    (r"^##\s+.*(什么时候不要用|何时不要|When [Nn]ot to [Uu]se|不适用)", "不适用场景（反向界定）", True),
    (r"^##\s+.*(流程|步骤|Procedure|排查|闸门)", "编号化执行流程", True),
    (r"^##\s+.*(输出格式|输出|Output)", "固定输出格式", True),
    (r"^##\s+.*(红线|禁止|Hard|必须拒|铁律)", "硬性红线", True),
    (r"^##\s+.*(来源|出处|Credit|License)", "来源与许可标注", False),
]

# name 规范：小写字母、数字、连字符
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

# 引用 references/xxx.md 或 scripts/xxx 的写法
REF_RE = re.compile(r"`?((?:references|scripts|templates)/[\w\-./]+\.\w+)`?")

# ---------- 交付质量硬指标（对应 README 「交付质量底线」）----------

# 模型索引行被裁剪到约 130 字符（含 name）。超出部分买家看不到，触发词写在那里等于没写。
INDEX_CLIP = 130

# references 合计上限：Reasonix 每次调用把每个 references/*.md 全量追加进正文
REFS_BUDGET = 20480

# 硬编码绝对路径：换台机器就失效
ABS_PATH_PATTERNS = [
    (r"C:/Program Files", "Windows 绝对路径"),
    (r"/Applications/[A-Za-z]", "macOS 绝对路径"),
    (r"[A-Z]:/path/to", "占位式 Windows 路径"),
    (r"/Users/[a-z]", "macOS 用户目录"),
    (r"C:\\\\Program Files", "Windows 绝对路径"),
]

# 可能损坏买家数据的命令（文档里作为警告提及不算违规，见 _is_negated）
DANGEROUS_PATTERNS = [
    (r"\bgit stash\b", "git stash：会连带吞掉买家未提交的改动"),
    (r"\bgit push\s+(-f|--force)\b", "git push --force：可能覆盖远端历史"),
    (r"\bgit reset\s+--hard\b", "git reset --hard：丢弃未提交改动"),
    (r"\bgit clean\s+-[a-z]*f", "git clean -f：删除未跟踪文件"),
    (r"\brm\s+-rf?\b", "rm -rf：递归删除"),
    (r"\bRemove-Item\b.*-Recurse.*-Force", "Remove-Item -Recurse -Force：递归删除"),
]

# bash 专属、在 PowerShell/cmd 下会报错的写法
BASH_ONLY_PATTERNS = [
    (r'echo\s+"?\$\?"?', "echo $?：PowerShell 用 $LASTEXITCODE，cmd 用 %ERRORLEVEL%"),
    (r"\bseq\s+\d+", "seq：PowerShell 用 1..N"),
    (r"/dev/null", "/dev/null：Windows 用 $null 或 NUL"),
]

# 判定某行是否为"警告/禁止/说明"语境的标记词——这类行不算违规
NEGATION_MARKERS = [
    "不要", "不许", "禁止", "别用", "避免", "会导致", "可能丢", "警告", "严禁", "不能用",
    "不存在", "通常在", "以你机器", "不要照抄", "用 $null",
]

# 章节中文编号的期望序列（用于检查「一、二、三、」是否连续）
CN_NUMS = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
           "十一", "十二", "十三", "十四", "十五"]


class Report:
    def __init__(self, skill_dir):
        self.skill_dir = skill_dir
        self.errors = []
        self.warns = []
        self.oks = []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warns.append(msg)

    def ok(self, msg):
        self.oks.append(msg)


def parse_frontmatter(text):
    """返回 (dict, 正文). 支持 YAML 的简单 key: value 与多行 |> 折叠。"""
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    raw = text[3:end].strip("\n")
    body = text[end + 4:]

    data, cur, buf = {}, None, []

    def flush():
        nonlocal cur, buf
        if cur is not None:
            data[cur] = "\n".join(buf).strip()
        cur, buf = None, []

    for line in raw.split("\n"):
        m = re.match(r"^([A-Za-z][\w\-]*):\s*(.*)$", line)
        if m:
            flush()
            cur, val = m.group(1), m.group(2).strip()
            # 处理 |> 或 > 折叠块
            buf = [] if val in (">", "|", ">-", "|-") else [val]
        elif cur is not None:
            buf.append(line.strip())
    flush()
    return data, body


def desc_readable(total_len):
    """索引行（name + 描述）是否在裁剪阈值内。"""
    return total_len <= INDEX_CLIP


def _is_negated(line):
    """判断该行是否为警告/禁止/说明语境——警告语、表格说明不算违规。"""
    if any(marker in line for marker in NEGATION_MARKERS):
        return True
    # 表格行通常是对照说明（如「bash 用 echo $? / PowerShell 用 $LASTEXITCODE」），不是可照抄命令
    if line.strip().startswith("|"):
        return True
    return False


def _is_bash_block(lines, ln):
    """向上回看最近的代码围栏标注，判断第 ln 行是否身处 bash 代码块内。

    已经在 `# bash` 块里的命令是正确的分平台写法，不该报错。
    """
    idx = min(ln - 1, len(lines) - 1)
    while idx >= 0:
        stripped = lines[idx].strip()
        if stripped.startswith("```"):
            return "bash" in stripped.lower() or "sh" == stripped.lower().lstrip("`").strip()
        idx -= 1
    return False


def check_skill(skill_dir):
    r = Report(skill_dir)

    if not os.path.isdir(skill_dir):
        r.err("目录不存在: %s" % skill_dir)
        return r

    base = os.path.basename(skill_dir.rstrip("/\\"))
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        r.err("缺少 SKILL.md")
        return r

    with open(skill_md, encoding="utf-8") as f:
        text = f.read()

    fm, body = parse_frontmatter(text)

    # --- 1. frontmatter ---
    if fm is None:
        r.err("缺少 frontmatter（文件必须以 --- 开头且有结束 ---）")
        fm, body = {}, text
    else:
        r.ok("frontmatter 存在")

    unknown = set(fm) - ALLOWED_KEYS
    if unknown:
        r.warn("frontmatter 含非标准键: %s（官方规范只用 name/description，其余键部分客户端忽略）"
               % ", ".join(sorted(unknown)))

    name = fm.get("name", "").strip()
    if not name:
        r.err("frontmatter 缺少 name")
    elif not NAME_RE.match(name):
        r.err("name 不合规范 '%s'：只允许小写字母/数字/连字符" % name)
    elif name != base:
        r.err("name '%s' 与目录名 '%s' 不一致（安装后容易找不到）" % (name, base))
    else:
        r.ok("name 合规且与目录一致: %s" % name)

    desc = fm.get("description", "").strip()
    if not desc:
        r.err("frontmatter 缺少 description（这是唯一被检索命中的入口，缺了等于不存在）")
    else:
        # description 长度
        if len(desc) < 60:
            r.warn("description 仅 %d 字符，触发词可能不足（建议 120+，堆满用户会说的原话）" % len(desc))
        elif len(desc) > 1200:
            r.warn("description 过长 %d 字符，可能被客户端截断" % len(desc))
        else:
            r.ok("description 长度合理: %d 字符" % len(desc))

        # 触发词
        hits = [h for h in TRIGGER_HINTS if h in desc]
        if not hits:
            r.warn("description 未见触发句式（如「当用户说…时使用」「use when」），可能降低命中率")
        else:
            r.ok("description 含触发句式: %s" % ", ".join(hits[:3]))

        # 中英双语（中文 skill 建议带英文关键词，便于英文 prompt 命中）
        has_cn = bool(re.search(r"[\u4e00-\u9fff]", desc))
        has_en = bool(re.search(r"[A-Za-z]{4,}", desc))
        if has_cn and not has_en:
            r.warn("description 无英文关键词，英文提问时可能命中不到")
        elif has_cn and has_en:
            r.ok("description 中英双语")

    lic = fm.get("license", "").strip()
    if not lic:
        r.warn("未声明 license（上架/分发时建议写 MIT 或其他）")
    else:
        r.ok("license: %s" % lic)

    # --- 2. 结构块 ---
    for pattern, label, required in REQUIRED_BLOCKS:
        found = re.search(pattern, body, re.MULTILINE)
        if found:
            r.ok("含结构块: %s" % label)
        elif required:
            r.err("缺少必需结构块: %s" % label)
        else:
            r.warn("建议补上结构块: %s" % label)

    # --- 3. 编号流程真正有编号 ---
    num_items = len(re.findall(r"^\s*(?:\d+\.|###\s*第?\s*\d+)", body, re.MULTILINE))
    if num_items >= 3:
        r.ok("含编号化步骤 %d 处" % num_items)
    else:
        r.err("编号化步骤不足（仅 %d 处），流程需可执行而非泛泛建议" % num_items)

    # --- 4. 引用的文件必须真实存在 ---
    refs = sorted(set(REF_RE.findall(body)))
    if not refs:
        r.warn("未引用任何 references/ 或 scripts/（纯单文件也可以，但深度通常不足）")
    for ref in refs:
        p = os.path.join(skill_dir, ref.replace("/", os.sep))
        if os.path.isfile(p):
            r.ok("引用文件存在: %s" % ref)
        else:
            r.err("引用了不存在的文件: %s" % ref)

    # --- 5. 空壳检测：正文太短通常说明没写完 ---
    words = len(re.sub(r"\s", "", body))
    if words < 800:
        r.warn("正文仅约 %d 字符，偏薄（成熟 skill 通常 2000+）" % words)
    else:
        r.ok("正文约 %d 字符" % words)

    # --- 6. 禁止"待补充"式占位符 ---
    placeholders = re.findall(r"(TODO|TBD|待补充|待完善|fill in|XXX)", body)
    if placeholders:
        r.warn("含占位符 %d 处: %s" % (len(placeholders), ", ".join(sorted(set(placeholders)))))

    # --- 7. 索引裁剪：超出部分买家看不到，触发词写在那里等于没写 ---
    desc_len = len(name) + 3 + len(desc)
    if desc_readable(desc_len):
        r.ok("索引行 %d 字符，未被裁剪（阈值 %d）" % (desc_len, INDEX_CLIP))
    else:
        r.err("索引行 %d 字符超阈值 %d，超出的 %d 字符会被裁掉——触发词要全部前移"
              % (desc_len, INDEX_CLIP, desc_len - INDEX_CLIP))

    # --- 8. references 体积预算：每次调用全量注入 ---
    refs_dir = os.path.join(skill_dir, "references")
    ref_bytes = 0
    if os.path.isdir(refs_dir):
        for fn in os.listdir(refs_dir):
            fp = os.path.join(refs_dir, fn)
            if os.path.isfile(fp) and fn.endswith(".md"):
                ref_bytes += os.path.getsize(fp)
    if ref_bytes > REFS_BUDGET:
        r.warn("references 合计 %d B 超预算 %d B（每次调用全量注入，超了会挤占上下文）"
               % (ref_bytes, REFS_BUDGET))
    else:
        r.ok("references 合计 %d B（预算 %d B）" % (ref_bytes, REFS_BUDGET))

    # --- 9. 全文件扫描：绝对路径 / 危险命令 / bash 专属语法 ---
    files_to_scan = [skill_md]
    if os.path.isdir(refs_dir):
        for fn in sorted(os.listdir(refs_dir)):
            fp = os.path.join(refs_dir, fn)
            if os.path.isfile(fp) and fn.endswith(".md"):
                files_to_scan.append(fp)

    for fp in files_to_scan:
        rel = os.path.relpath(fp, skill_dir).replace(os.sep, "/")
        try:
            with open(fp, encoding="utf-8") as f:
                lines = f.read().split("\n")
        except OSError as e:
            r.warn("无法读取 %s: %s" % (rel, e))
            continue

        for ln, line in enumerate(lines, 1):
            negated = _is_negated(line)

            for pat, label in ABS_PATH_PATTERNS:
                if re.search(pat, line) and not negated:
                    r.err("硬编码绝对路径（换机器即失效）%s:%d %s" % (rel, ln, label))

            for pat, label in DANGEROUS_PATTERNS:
                if re.search(pat, line) and not negated:
                    r.err("危险命令 %s:%d %s" % (rel, ln, label))

            for pat, label in BASH_ONLY_PATTERNS:
                if re.search(pat, line) and not negated and not _is_bash_block(lines, ln):
                    r.warn("bash 专属语法（PowerShell/cmd 会失败）%s:%d %s" % (rel, ln, label))

    # --- 10. 章节编号连续性：不允许孤立出现「五、」 ---
    nums = []
    for m in re.finditer(r"^##\s+([一二三四五六七八九十]+)、", body, re.MULTILINE):
        nums.append(m.group(1))
    if nums and len(nums) > 1:
        expected = CN_NUMS[:len(nums)]
        if nums != expected:
            r.warn("章节中文编号不连续: 实际 %s，应为 %s" % ("、".join(nums), "、".join(expected)))
        else:
            r.ok("章节中文编号连续: %s" % "、".join(nums))
    elif nums:
        r.warn("只有一个中文编号章节「%s、」，其他章节无编号——编号体系不统一，建议去掉或补齐" % nums[0])

    return r


def print_report(r, strict):
    name = os.path.basename(r.skill_dir.rstrip("/\\"))
    print("\n" + "=" * 60)
    print("校验: %s" % name)
    print("=" * 60)

    for m in r.oks:
        print("  ok   %s" % m)
    for m in r.warns:
        print("  WARN %s" % m)
    for m in r.errors:
        print("  FAIL %s" % m)

    print("-" * 60)
    print("通过 %d | 警告 %d | 失败 %d" % (len(r.oks), len(r.warns), len(r.errors)))
    return len(r.errors) == 0 and not (strict and r.warns)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv

    if not args:
        print("用法: python tools/validate_skill.py <skill目录|skills目录> [--strict]")
        return 2

    targets = []
    for a in args:
        if not os.path.isdir(a):
            print("目录不存在: %s" % a)
            return 2
        if os.path.isfile(os.path.join(a, "SKILL.md")):
            targets.append(a)
        else:
            for sub in sorted(os.listdir(a)):
                p = os.path.join(a, sub)
                if os.path.isdir(p) and os.path.isfile(os.path.join(p, "SKILL.md")):
                    targets.append(p)

    if not targets:
        print("未找到任何含 SKILL.md 的目录")
        return 1

    all_pass = True
    for t in targets:
        if not print_report(check_skill(t), strict):
            all_pass = False

    print("\n" + "=" * 60)
    print("总结论: %s（%d 个 skill）" % ("全部通过" if all_pass else "存在问题", len(targets)))
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
