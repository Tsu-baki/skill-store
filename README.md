# Skill Store — 中文 AI Agent 技能产品线

面向中文买家的 AI Agent Skill 产品线。每个 skill 单独可上架，仿 GitHub / skills.sh 上已被市场验证的成熟范式，但**知识层换成中文互联网环境**——原版那些 Meta Ads / Google Analytics / 英文 SaaS 的链路，对国内买家直接不可用。

## 为什么值得做

调研数据（2026-11 实测）：

| 参照 | Stars | skills.sh 安装 | 说明 |
|---|---|---|---|
| `obra/superpowers` | 331K | 数百万 | 方法论框架，行业范式源头 |
| `anthropics/skills` | 202K | — | 官方规范 + `spec/agent-skills-spec.md` |
| `DietrichGebert/ponytail` | 202K | 1.5K | 核心只 3.5KB，证明短也能成 |
| `autonnel/autonnel-skills` | **10** | **147.5K** | star 极少、安装极多 = 纯需求驱动 |

最后一行的对比结论很关键：**在 skill 市场里，需求强度比代码声望重要一个量级**。autonnel 用 7 个单体 markdown 拿下 147.5K 安装；而它的所有知识都是英文投放链路，中文市场是空的。

## 产品线

| Skill | 状态 | 买家 | 仿自 | 差异化 |
|---|---|---|---|---|
| `zh-conversion-audit` | 已上架销售中 | 电商运营、独立站、小程序商家、投手 | `autonnel/landing-page-conversion-audit`（147.5K） | 微信/小红书/抖音/巨量链路，小程序与私域合规 |
| `ai-delivery-proof` | 已可上架 | 所有用 AI 写代码的人、外包交付方 | `obra/superpowers/verification-before-completion` + `systematic-debugging` | 中式交付场景，含小程序/服务端/前端三套证据命令（bash + PowerShell 双版本） |
| `zh-funnel-blueprint` | 已可上架 | 电商运营、独立站、课程/服务商家 | `autonnel/sales-funnel-blueprint` | 四渠道漏斗形态差异 + 人民币价格阶梯，含「加微优先于下单」中文节点 |
| `zh-upsell-flow` | 已可上架 | 电商运营、小程序商家、私域操盘 | `autonnel/post-purchase-upsell-flow` | 微信/支付宝/淘宝/抖店合并支付能力对照，含购物车挽回与「等券」副作用 |
| `zh-server-tracking` | 已可上架 | 投手、技术负责人、独立站 | `autonnel/server-side-conversion-tracking` | 巨量/腾讯/百度/小红书/快手参数与回传，含微信剥 referer、小程序无 Cookie 等中文独有断点 |
| `zh-platform-picker` | 已可上架 | 商家老板、政务/运营负责人、乙方 | `autonnel/funnel-platform-picker` | 小程序主体 + 支付商户号 + 平台佣金 + 认证资质，按交叉点算三年总成本 |
| `zh-quote-scope` | 已可上架 | 自由职业者、外包团队、接单工作室 | `mattpocock/skills/grilling` + `to-questionnaire` | 分层追问榨需求，出需求确认单与分项报价，含变更计价 |
| `zh-ticket-breakdown` | 已可上架 | 开发负责人、外包团队、甲方项目经理 | `mattpocock/skills/to-tickets` | 竖切 tracer bullet 工单 + 前置依赖标注，含宽改动扩-迁-收三段法 |
| 转化页文案重写 | 规划 | 同 zh-conversion-audit | `proseify.xyz/anti-prose-slop` | 中文 AI 味句式库 |

**系列关系**：`zh-conversion-audit` → `zh-funnel-blueprint` → `zh-upsell-flow` → `zh-server-tracking` 构成一条完整链路（诊断 → 搭建 → 提客单 → 回传对账），可单独买，也可整套买。

另有两条并列线：`zh-platform-picker` 管"用什么承载"（选型与离场代价）；`zh-quote-scope` → `zh-ticket-breakdown` 管"怎么接、怎么拆"（报价边界 → 工单排期），面向接单方与交付负责人。

## 成熟 skill 的共用骨架（仿制标准）

拆完上述仓库，成熟 skill 结构高度一致，与领域无关。本产品线每个 skill 都必须满足：

1. **frontmatter 只有 `name` + `description`**。description 里堆用户会说的**原话触发词**（中英双语），这是被检索命中的唯一入口，写不好等于不存在。
2. **description 必须短到不被裁剪**。模型索引行约 130 字符（含 name），超出部分会被裁掉——**触发词写在裁剪线之后等于没写**。本产品线要求 name + description 全程控制在 130 字符内。
3. **`When to use` / `When not to use` 成对出现**。反向界定是防误触发的关键，autonnel 甚至明写"这个场景别用我"。
4. **编号 Procedure，每步有确定产出**，不写泛泛建议。
5. **证据硬要求**——这是唯一真正的护城河。原版原话：*"every finding must name the element, the failure mode, and what to change it to"*，禁止"多加社会证明"这类空话。
6. **固定输出格式**（排序清单 / 表格 / 分级），让买家拿到东西就能贴进工单。
7. **命令必须跨平台**。买家可能在 Windows（PowerShell/cmd）或 macOS/Linux（bash/zsh）上跑。凡是给命令的地方都要标明 shell，不能只给 bash 写法。
8. **可选层**：`references/` 长知识、`scripts/` 校验脚本、`levels` 参数。

## 目录

```
skill-store/
├─ README.md                        本文件
├─ skills/
│  ├─ zh-conversion-audit/          转化页诊断（中文投放版）
│  │  ├─ SKILL.md
│  │  ├─ LICENSE
│  │  └─ references/
│  │     ├─ channels.md             五个中文渠道的链路差异与规则红线
│  │     ├─ funnel-metrics.md       漏斗指标判定方法（不给行业基准数字）
│  │     └─ copy-patterns.md        中文文案失效模式 + 广告法红线
│  ├─ ai-delivery-proof/            AI 交付验收铁律
│  │  ├─ SKILL.md
│  │  ├─ LICENSE
│  │  └─ references/
│  │     └─ evidence-commands.md    三套证据命令（bash + PowerShell 双版本）
│  ├─ zh-funnel-blueprint/          漏斗搭建蓝图（四渠道形态 + 人民币价格阶梯）
│  ├─ zh-upsell-flow/               售后加购与购物车挽回（合并支付能力对照）
│  ├─ zh-server-tracking/           服务端回传与去重对账（中文渠道参数）
│  ├─ zh-platform-picker/           平台选型（三年总成本 + 离场代价）
│  │  └─ references/
│  │     ├─ platform-cost-model.md  五类收费结构与交叉点算法
│  │     └─ lockin-exit.md          数据导出 / 主体绑定 / 迁移人天
│  ├─ zh-quote-scope/               接单报价前需求榨取
│  │  └─ references/
│  │     ├─ scope-questions.md      分层追问清单 + 需求确认单模板
│  │     └─ quote-sheet.md          分项报价、变更计价、付款节奏
│  └─ zh-ticket-breakdown/          需求拆工单与排期
│     └─ references/
│        ├─ ticket-template.md      工单模板与验收标准写法
│        └─ wide-refactor.md        宽改动扩-迁-收三段法
├─ dist/                            每个 skill 一个 zip（可直接交付/上传）
└─ tools/
   ├─ validate_skill.py             上架前自检
   └─ INSTALL.md                    各客户端安装说明
```

## 已上线

- 仓库：<https://github.com/Tsu-baki/skill-store>（公开）
- skills.sh 仓库页：<https://www.skills.sh/tsu-baki/skill-store>（8 个 skill 已全部收录）
- 一键安装：`npx skills add https://github.com/Tsu-baki/skill-store --skill <name>`

## 上架流程

1. **本地自检**：`python tools/validate_skill.py skills --strict`（零警告零失败才能推）
2. **单 skill 打包**：`python tools/package.py` — 一个 skill 目录 = 一个可安装单元，产物落 `dist/<name>.zip`，结构固定为 `<name>/SKILL.md` + `references/`
3. **发布渠道**
   - **skills.sh**：`npx skills add https://github.com/Tsu-baki/skill-store --skill <name>`
     （需公开 GitHub 仓库；用完整地址，不要只写 `owner/repo`）
   - **SkillPay / 支付宝技能市场**：可收付费，明文交付需注意防复制，清单见 `tools/skillpay-upload.md`
   - **自有分发**：GitHub 仓库 + 说明页，安装方式见 `tools/INSTALL.md`
4. **定价**：低价试水换评价优先。一次性付费在明文交付下挡不住复制，真正防复制的是**持续更新**和技术深度。

### skills.sh 索引机制（重要）

skills.sh 不是"提交"制，而是由**带 telemetry 的 CLI 安装事件**驱动：

- 仓库被 `npx skills add` 安装过，才会出现在 skills.sh 并生成详情页
- **只有被安装过的 skill 才进仓库页**；新增 skill 后必须有人（通常是维护者自己）装一次，它才会出现
- `skills.sh.json` 只控制仓库页的分组展示，不能替代安装事件
- 仓库页有缓存，安装后需等一段时间刷新

所以每次**新增或改名** skill 后的发布动作是：

```bash
npx skills add https://github.com/Tsu-baki/skill-store -s <新skill名> -a claude-code --copy -y
```

然后访问 <https://www.skills.sh/tsu-baki/skill-store> 确认已收录。

## 交付质量底线

上架前必须满足（`validate_skill.py --strict` 会逐项检查）：

- name + description ≤ 130 字符，触发词不被裁剪
- references 合计 ≤ 20KB（每次调用会全量注入，体积就是上下文成本）
- 不含硬编码绝对路径（如 `C:/Program Files/...`、`/Applications/...`）
- 不含 `git stash`、`rm -rf`、`git push --force` 等可能损坏买家数据的命令
- 章节编号连续，无孤立的「五、」
- SKILL.md 引用的 references 文件真实存在

## 许可与来源

- 每个 skill 目录内有 `LICENSE` 文件，frontmatter 也标注 `license: MIT`
- 第三方范式借鉴在对应 `SKILL.md` 末尾注明来源，避免侵权下架
- 本产品线代码与文本原创，仅借鉴结构范式与公开方法论，未复制原仓库内容
