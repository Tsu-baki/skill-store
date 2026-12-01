# 证据命令模板（跨平台）

每个场景给「命令 + 通过判据 + 不合格示例」。判据是硬条件，不满足就不许说完成。

## 先确认你在哪个 shell

命令写法在 Windows 和 macOS/Linux 上不同，抄错会直接报错。**动手前先确认环境**，不要照抄另一套：

| 环境 | 判断方法 | 退出码写法 |
|---|---|---|
| bash / zsh（macOS、Linux、Windows 的 Git Bash、WSL） | 提示符是 `$` | `echo $?` |
| PowerShell（Windows 默认） | 提示符是 `PS >` | `echo $LASTEXITCODE` |
| cmd（Windows 传统命令行） | 提示符是 `C:\>` | `echo %ERRORLEVEL%` |

**三个高频坑，抄命令前必看：**

1. **PowerShell 里 `curl` 不是 curl。** 它是 `Invoke-WebRequest` 的别名，参数完全不同。要真 curl 就写 `curl.exe`。
2. **`/dev/null` 在 Windows 不存在**，PowerShell 用 `$null`，cmd 用 `NUL`。
3. **`$(...)` 在 PowerShell 里语法不同**，`seq` 不存在。批次循环要换写法。

下面每条命令都给 bash 与 PowerShell 两版。**只抄你当前环境那一版。**

---

## 一、通用：退出码是判据的基石

```bash
# bash / zsh
npm run build
echo $?
```

```powershell
# PowerShell
npm run build
echo $LASTEXITCODE
```

```bat
:: cmd
npm run build
echo %ERRORLEVEL%
```

**判据：`0` 即成功，非 0 即失败。** 看不到这一行数字，就不算验过。

---

## 二、前端 / Web

### 1. 构建

```bash
npm run build; echo $?
```

```powershell
npm run build; echo $LASTEXITCODE
```

**通过判据：** 退出码 0，且输出无 `ERROR`（`warn` 可接受，但要读一遍）。

**不合格示例：**
- "lint 过了" ← lint 不检查类型与编译
- "看起来没报错" ← 没看退出码

### 2. 类型检查

```bash
npx tsc --noEmit; echo $?
```

```powershell
npx tsc --noEmit; echo $LASTEXITCODE
```

**通过判据：** 退出码 0，0 error。

### 3. 测试

```bash
npm test; echo $?
```

```powershell
npm test; echo $LASTEXITCODE
```

**通过判据：** 数清通过/失败数，例如 `34 passed, 0 failed`；**失败数必须为 0**，不是"大部分通过"。

### 4. 红绿循环：验证回归测试真的有效

新测试跑一次就过，**不能证明它有效**——它可能没断言到东西。必须让它在"没有修复"时失败。

**不要用 `git stash` 做这件事。** 它会连带吞掉你其他未提交的改动，`pop` 一旦冲突就可能丢工作。用文件副本最安全：

```bash
# 1. 先把要回退的文件备份一份（换个名字，别用 stash）
cp src/fix.js src/fix.js.bak

# 2. 跑测试，应通过
npm test; echo $?

# 3. 把修复改回原样（手动改回旧逻辑，或从 git 取旧版本另存），跑测试 —— 必须失败
npm test; echo $?     # 这一步退出码应为非 0

# 4. 恢复备份，再跑，应通过
mv src/fix.js.bak src/fix.js
npm test; echo $?
```

```powershell
Copy-Item src/fix.js src/fix.js.bak
npm test; echo $LASTEXITCODE
# 手动把修复改回旧逻辑
npm test; echo $LASTEXITCODE   # 必须非 0
Move-Item -Force src/fix.js.bak src/fix.js
npm test; echo $LASTEXITCODE
```

**只有第 3 步真的失败了，才证明这个测试在测那个 bug。**

**备份文件用完必须删掉**，别留在仓库里：
```bash
rm src/fix.js.bak
```

### 5. 实际渲染确认

构建通过 ≠ 页面正常。**必须真正打开看**：

- 控制台无红色报错
- 无 `Cannot read property of undefined` 类运行时错误
- 关键内容实际渲染（不是骨架屏卡住）
- 移动端宽度下不错乱

浏览器自动化截图比"我看过了"可靠；没有就如实说"人工目视，无截图留存"。

---

## 三、服务端 / 接口

**前提声明：** 下面的 `http://localhost:3000` 是**示例**，用你自己的端口；`api/xxx` 也是示例，换成真实路由。照抄示例打不通，不代表你的接口有问题。

### 1. 接口实测

```bash
# bash：只看状态码
curl -s -o /dev/null -w "%{http_code}\n" "http://localhost:3000/api/your-route"

# bash：看完整响应体
curl -s -X POST "http://localhost:3000/api/your-route" \
  -H "Content-Type: application/json" \
  -d '{"key":"value"}'
```

```powershell
# PowerShell 必须写 curl.exe，否则 curl 是 Invoke-WebRequest 的别名
curl.exe -s -o $null -w "%{http_code}`n" "http://localhost:3000/api/your-route"

curl.exe -s -X POST "http://localhost:3000/api/your-route" `
  -H "Content-Type: application/json" `
  -d '{\"key\":\"value\"}'
```

**通过判据：**
- 状态码符合预期（不是 500、不是 404）
- 响应体关键字段**实际存在且值正确**——不是 `{}`、不是 `null`、不是空数组
- 错误路径也测了（缺参数、越权、不存在的 id），返回合理错误而非崩溃

**不合格示例：**
- "接口应该能通" ← 从没请求过
- "返回 200 了" ← 200 也可能 body 是空的或错的

### 2. 日志检查

**前提：** 下面的 `server.log` 是你的实际日志文件路径，按项目实际情况替换（很多框架不写文件日志，而是打到控制台——那就看控制台输出）。

```bash
grep -n -E "ERROR|Exception|Unhandled|Traceback" server.log | tail -50
```

```powershell
Select-String -Path server.log -Pattern "ERROR|Exception|Unhandled|Traceback" |
  Select-Object -Last 50
```

**通过判据：** 请求期间无异常堆栈，无未处理的 Promise rejection。

**注意：** "没看到报错"必须基于**实际搜过日志**。没看到 ≠ 不存在。

### 3. 数据落库确认

接口返回成功**不等于数据写对了**。必须回查（SQLite 示例，换你的库和表）：

```bash
sqlite3 app.db "SELECT * FROM your_table ORDER BY id DESC LIMIT 3;"
```

若没装 `sqlite3` 命令行，用任何能查库的客户端（DBeaver、Navicat、DataGrip）等价。

**通过判据：** 新记录存在；字段值正确（时间、金额、关联 id 不是空或默认值）；重复提交不产生重复记录。

### 4. 并发与边界

```bash
# bash：20 个并发
for i in $(seq 1 20); do curl -s "http://localhost:3000/api/your-route" & done; wait
```

```powershell
# PowerShell 7+
1..20 | ForEach-Object -Parallel { curl.exe -s "http://localhost:3000/api/your-route" }
```

```powershell
# PowerShell 5.1（不支持 -Parallel）
1..20 | ForEach-Object { Start-Job { curl.exe -s "http://localhost:3000/api/your-route" } } |
  Wait-Job | Receive-Job
```

**通过判据：** 无 5xx，无死锁，无连接泄漏。

---

## 四、微信小程序

**前提：** 需要安装微信开发者工具。**路径各人机器不同，不要照抄**，先自己确认。找法：

- Windows：通常在 `C:\Program Files (x86)\Tencent\微信web开发者工具\cli.bat`，但**以你机器上的实际位置为准**；找不到就用 GUI 打开验证，不依赖 CLI。
- macOS：通常在 `/Applications/wechatwebdevtools.app/Contents/MacOS/cli`。

**CLI 是可选的自动化手段。没有 CLI 也不影响验收——用 GUI 编译 + 真机预览同样达标。**

### 1. 编译通过

用 GUI：开发者工具打开项目 → 看「编译」是否报错。

用 CLI（路径换成你自己的）：

```bash
"<你的开发者工具路径>/cli" open --project "<你的项目绝对路径>"
```

```powershell
& "<你的开发者工具路径>\cli.bat" open --project "<你的项目绝对路径>"
```

**通过判据：** 无编译错误；**特别注意「警告」里的 WXML/WXSS 语法错误**，它们常被忽略却会导致白屏。

### 2. 真机预览

**这一步必须真机，模拟器不算。** 模拟器不报的错（授权、支付、胶囊遮挡）真机会报。

用 GUI：点「预览」→ 手机扫码 → 逐项走查。

**真机必须验：**

- 首屏不被胶囊按钮遮挡
- 授权弹窗能正常唤起
- 支付能调起（无资质时验到调起即可）
- 分享卡片标题图正常

### 3. 关键路径走查清单

逐个页面走，**不要"大概点了一下"**：

```
□ 首页加载 → 首屏内容完整
□ 列表页 → 数据加载，空状态有兜底
□ 详情页 → 参数正确传递，返回不丢状态
□ 表单页 → 必填校验生效，提交有反馈
□ 支付路径 → 能调起，取消后状态正确回滚
□ 授权路径 → 拒绝授权后有降级，不白屏
```

### 4. 常见隐蔽故障

| 故障 | 怎么验 |
|---|---|
| 页面白屏 | 真机打开看，模拟器不白屏不代表真机不白 |
| 授权后仍无数据 | 拒绝授权再同意，看是否恢复 |
| 返回丢状态 | 详情 → 返回 → 列表滚动位置和筛选条件是否保留 |
| 分包加载失败 | 真机首次进入分包页（不能靠缓存） |
| 基础库兼容 | 开发者工具切到最低支持版本跑一遍 |

---

## 五、证据的格式要求

交付时证据必须写成「检查项 | 实际执行的命令 | 结果」：

**合格：**
```
| 构建 | `npm run build` | ✅ exit 0，无 ERROR |
| 测试 | `npm test` | ✅ 34 passed, 0 failed |
| 接口 | `curl.exe -s -w "%{http_code}" .../api/orders` | ✅ 200，返回 3 条记录，字段完整 |
| 小程序真机 | 扫码 iPhone 13 / 安卓 | ✅ 首页、详情、表单、支付调起均通过 |
```

**不合格：**
```
| 构建 | - | 应该没问题 |
| 测试 | - | 都过了 |
```

第二张表的问题不在格式，在**它没有信息**。等于没验证。

---

## 六、没法验证的时候怎么说

有时跑在别人环境、缺账号、缺真机。**不许假装验证过**，标准说法：

```
已验证：<列实际验过的，带证据>
未验证：<列没验的> —— 原因：<缺什么>，需要你做：<具体动作>
```

**示例：**
```
已验证：
- 构建：`npm run build` exit 0
- 接口：本地 curl.exe 返回 200，数据落库正确

未验证：
- 微信支付真实扣款 —— 需要商户号资质，我拿不到
  你需要做：用测试商户号走一遍，确认回调能正确更新订单状态
- iOS 真机 —— 我手上是安卓
  你需要做：iPhone 扫码预览，重点看首屏是否被胶囊遮挡
```

这种交代**比一句"应该没问题"有价值得多**：买家知道下一步干什么；"应该没问题"只能让他自己踩一遍坑。
