# 安装说明

本产品的每个 skill 就是一个目录，核心是 `SKILL.md`（YAML frontmatter + Markdown 正文），`references/` 是随包的知识文件。**所有支持 SKILL.md 格式的 Agent 都能用**，差别只在放到哪个目录。

## 通用原则

```
<skill 目录>/
├─ SKILL.md        ← 必需，Agent 靠它识别技能
├─ LICENSE
└─ references/     ← 随包知识文件，SKILL.md 里会引用
```

**整个目录一起复制，不要只拿 SKILL.md**——正文里引用了 `references/` 下的文件，缺了会让 skill 执行到一半失败。

## 方式一：skills.sh（最省事）

需要把仓库发布到 GitHub（公开），然后：

```bash
# 安装单个 skill（用完整地址，不要只写 owner/repo）
npx skills add https://github.com/Tsu-baki/skill-store --skill zh-conversion-audit

# 另一个
npx skills add https://github.com/Tsu-baki/skill-store --skill ai-delivery-proof

# 全部 8 个一起装
npx skills add https://github.com/Tsu-baki/skill-store --skill '*' -y
```

装完在 Agent 里 `/` 查看技能清单，或直接用自然语言触发。

> **注意**：只写 `owner/repo` 会被市场拒绝，因为它会尝试安装仓库内全部 skill。

## 方式二：手动放到全局技能目录

把 skill 目录整个复制进去。不同客户端目录不同，**下面是常见的，装之前先确认你用的版本**：

| 客户端 | 常见目录 | 说明 |
|---|---|---|
| Reasonix | `~/.reasonix/skills/` 或 `~/.reasonix/skills-external/` | 装完需重启 |
| Claude Code | `~/.claude/skills/` | 项目级可放 `<项目>/.claude/skills/` |
| 其他（Cursor / Codex / Windsurf 等） | 各自的 skills / rules 目录 | **以该客户端官方文档为准**，不要凭猜 |

Windows 下 `~` 是 `C:\Users\<你的用户名>`。

```bash
# bash / macOS / Linux
cp -r skills/zh-conversion-audit ~/.claude/skills/

# PowerShell
Copy-Item -Recurse skills\zh-conversion-audit "$env:USERPROFILE\.claude\skills\"
```

## 方式三：项目级安装（只对当前项目生效）

把 skill 目录放进项目的技能目录，随项目一起提交，团队共用：

```bash
# 例：项目根目录下
mkdir -p .claude/skills
cp -r /path/to/skills/ai-delivery-proof .claude/skills/
```

## 装完怎么验证

1. **能看到**：在 Agent 里输入 `/`，技能列表里应出现 `zh-conversion-audit` / `ai-delivery-proof`。
2. **能触发**：用自然语言说触发词，例如「帮我看看这个详情页为什么没人下单」，Agent 应主动调用。
3. **引用文件在**：确认 `references/` 目录跟着一起复制过来了。

**装完不生效的常见原因：**

| 现象 | 原因 | 处理 |
|---|---|---|
| 列表里没有 | 目录层级多了一层（变成 `skills/xxx/xxx/SKILL.md`） | 保证 `SKILL.md` 直接在技能目录下一层 |
| 有但从不自动触发 | description 被裁剪，或客户端不支持自动触发 | 用 `/技能名` 手动调用 |
| 执行到一半报找不到文件 | 只复制了 SKILL.md，漏了 references/ | 整目录复制 |
| 装了没反应 | 客户端需要重启 | 重启客户端 |

## 参数与调用

所有 skill **都不需要参数**，直接自然语言触发即可。

| skill | 触发说法示例 |
|---|---|
| `zh-conversion-audit` | 「诊断一下这个独立站首页」「详情页没人下单」 |
| `zh-funnel-blueprint` | 「想线上卖这个，要建哪些页面」 |
| `zh-upsell-flow` | 「客单价上不去」「加购多却不付款」 |
| `zh-server-tracking` | 「广告后台说成交少了，对不上账」 |
| `zh-platform-picker` | 「微商城用有赞还是自己开发」 |
| `zh-quote-scope` | 「客户问做个商城多少钱，但他说不清要什么」 |
| `zh-ticket-breakdown` | 「把这个需求拆成工单排期」 |
| `ai-delivery-proof` | 「帮我验收这个改动」「别忽悠我，真跑过了吗」 |

也可以手动调用：`/zh-conversion-audit`。

## 发布者流程（自己维护这个仓库时用）

```bash
# 1. 改完 skill 后先自检，--strict 下警告也算失败
python tools/validate_skill.py skills --strict

# 2. 重新打包（dist/ 里的 zip 是买家直接下载的交付物）
python tools/package.py

# 3. 提交
git add -A && git commit -m "feat: <改了什么>"
```

**发布前三条铁律**：

1. `--strict` 必须零警告零失败，否则别推。
2. `description` 是唯一被检索命中的入口，改它等于改销量。
3. 每个 skill 单独可装，不要写跨 skill 的隐式依赖。

## 最低要求

- 客户端需支持 SKILL.md / Agent Skills 格式（YAML frontmatter）
- 不需要任何第三方 Python 包；`tools/validate_skill.py` 只用标准库（仅作者自检用，买家不需要）
- 无需联网（除非你的诊断对象本身是网页）
