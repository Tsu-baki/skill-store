# SkillPay 上架清单（剩余 7 个）

已在售：`zh-conversion-audit`（买断制 ¥9.9，v1）。下面 7 个照同样方式补上。

## 操作路径

创作者 → 商品管理 → 「+ 上架新商品」→ 填下表字段 → 上传对应 `dist/<name>.zip` → 提交。
平台会先做安全检测，通过后商品卡片显示「销售中」。

## 逐项填写值（简介可直接整段复制）

| 商品名称 | 买断价 | ZIP 文件 |
|---|---|---|
| `ai-delivery-proof` | ¥9.9 | `dist/ai-delivery-proof.zip`（11 KB） |
| `zh-funnel-blueprint` | ¥9.9 | `dist/zh-funnel-blueprint.zip`（13 KB） |
| `zh-platform-picker` | ¥9.9 | `dist/zh-platform-picker.zip`（10 KB） |
| `zh-quote-scope` | ¥9.9 | `dist/zh-quote-scope.zip`（11 KB） |
| `zh-server-tracking` | ¥9.9 | `dist/zh-server-tracking.zip`（14 KB） |
| `zh-ticket-breakdown` | ¥9.9 | `dist/zh-ticket-breakdown.zip`（9 KB） |
| `zh-upsell-flow` | ¥9.9 | `dist/zh-upsell-flow.zip`（13 KB） |

### 简介全文

**ai-delivery-proof**

```
交付验收铁律：没跑验证不许说完成。用户问「做完了吗」「测试过了吗」「能上线吗」「别忽悠我」时用；agent 宣布交付前也须自查。verification before completion
```

**zh-funnel-blueprint**

```
漏斗搭建蓝图：想线上卖东西不知道要建哪些页面时用。输出逐页结构、价格阶梯、每步指标。中文投放 funnel blueprint
```

**zh-platform-picker**

```
选建站/私域/微商城平台：算总成本、抽佣、数据归属与离场代价，SaaS 还是自建。Use when choosing a platform or cutting software cost.
```

**zh-quote-scope**

```
接单报价前榨需求：客户说不清要什么时逐轮追问，出需求确认单与报价。Use when scoping a freelance quote.
```

**zh-server-tracking**

```
转化回传对不上：广告后台说成交少了、订单对不上账时用。巨量/腾讯/百度 click id 回传、去重与对账 server-side tracking CAPI
```

**zh-ticket-breakdown**

```
把需求/方案拆成可交付工单：每单独立可验收、标明前置依赖与排期。Use when splitting work into tickets.
```

**zh-upsell-flow**

```
加购不付款挽回：客单价上不去、加购多却不付款时用。售后加购/交叉销售/挽单流程设计与合并支付技术要求，提升 AOV upsell
```

## 三点注意

1. **买断制 = 交付明文 ZIP**，买家拿到就能复制；订阅制不交明文、走云端。想护住内容就选订阅，想冲销量选买断。
2. 简介直接用 SKILL.md 的 description，与已上架的 `zh-conversion-audit` 保持一致。
3. 若被安全检测退回，看它标红的那个文件——`zh-server-tracking` 含 curl 回传示例，最可能被扫到，改写成占位参数即可。
