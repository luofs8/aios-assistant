# 工作流YAML规范

> 适用对象：工序型 Ticket。导入新定义不会把旧 Run 改成新流程；旧运行和重试沿用冻结快照。缺失可信快照时先暂停核实。普通 Objective 和 DevFlow 研发合同不由此 YAML 定义。

> 中台的工作流**只能通过 YAML 导入**创建或更新。界面不提供编辑器：卡片列表上只有「查看 / 启用停用 / 删除」，详情里可以「复制 YAML」。
> 原因很实际：界面往返编辑曾把一个布尔字段写成字符串 `"false"`，而 Python 里 `bool("false")` 为真，导致「不需要人工确认」的步骤被当成卡点，流程卡住。YAML 文本是唯一真源，改动可 review、可回滚。

本文分四部分：

1. 最小可用模板（照抄就能跑）
2. 五类步骤的完整字段
3. 校验规则（哪些会拦、哪些只提示）
4. 产物检查清单 + 常见错误

---

## 1. 最小可用模板

```yaml
id: my-first-flow          # 必填，英文/数字/-/_，最长 64
title: 我的第一个流程
contract: 演示用
version: "2.0"
steps:
  - id: draft
    type: fill
    prompt: 写一份初稿
    output_schema:
      初稿: str
  - id: done
    type: stop
    submit: main
```

导入后即生效。`id` 是唯一键，重复导入同一个 `id` 会覆盖为新版本（版本历史保留）。

---

## 2. 五类步骤

每一步必须有 `id`（工作流内唯一）和 `type`。五类语义节点：

### 2.1 `fill` —— 让执行体产出内容（最常用）

```yaml
- id: research
  type: fill
  prompt: 汇总本周询盘的关键词与买家国家分布
  output_schema:      # key 是字段名，value 是类型描述（都当字符串处理）
    关键词: str
    国家分布: str
  needs_review: false # true = 产出后必须人工确认才能继续
```

- 适合「人来判断/写作」或「Agent 生成」的步骤。
- `output_schema` 为空也能过校验，但会记一条提示（会被当作人工自由步，没有必填约束）。
- `needs_review: true` 用于真正需要人点头的地方（审批、对外发送前）。

### 2.2 `action` —— 调一个能力

```yaml
- id: write_note
  type: action
  capability:
    connector: notes        # self = 中台自身；或连接器 id：notes / kb / erp / eagle / eason / hooks
    action: create          # 该连接器下的能力动作码
    params:                 # 可选，透传给能力
      visibility: PRIVATE
  do: 把会议结论写成一条笔记   # 人看的说明
```

- `action` 不能为空，否则硬拦。
- 能力码是否真实存在只记提示，不拦（影子校验），所以**写错能力码不会在导入时被拦下**，运行时才失败。可选值见「设置 → 能力」或 `capability_registry` 表。

### 2.3 `decide` —— 条件分支

```yaml
- id: check
  type: decide
  question: 对账是否平账？
  options:
    - value: 平账
      goto: close
    - value: 有差异
      goto: investigate
  default: investigate     # 兜底：值不匹配时走这里
```

- 每个 `options[].goto` 必须指向存在的步骤，否则硬拦。
- `default` 缺失只提示（运行时值不匹配会停住）。

### 2.4 `transfer` —— 转交给另一条工作流

```yaml
- id: handoff
  type: transfer
  workflow: weekly-review
```

转交本身就是出口（控制权移交，本流程结束），不需要再补 `stop`。

### 2.5 `stop` —— 结束（出口）

```yaml
- id: done
  type: stop
  submit: main            # 出口名，交卷走 main
```

**每条工作流必须至少有一个出口**（`stop` 或 `transfer`），否则导入被拒。

---

## 3. 校验规则

导入时先解析 YAML，再归一化成语义节点模型，然后校验。**有 error 就不会入库**（不会半写入）。

### 会被拦下（error）

| 规则 | 报错示例 |
|---|---|
| 顶层必须有 `id` | `missing_id` |
| `id` 只能用 `A-Za-z0-9_-`，1–64 字符 | `bad_id` |
| 顶层必须是对象 | `not_an_object` |
| YAML 语法必须正确 | `yaml_parse_error` |
| 至少一步 | `没有 steps` |
| 步骤 `id` 不能重复 | `步骤 id 重复：draft` |
| `action` 步必须有 `capability.action` | `write_note: action 步缺能力动作` |
| `decide` 的每个 `goto` 必须存在 | `check: 选项 平账 指向不存在的步骤 close` |
| `transfer` 必须有 `workflow` | `handoff: transfer 步缺目标工作流` |
| 必须有出口步 | `没有出口步（stop 且 submit=main）` |
| 单份不超过 2 MB | `too_large` |

### 只提示（warning，仍可入库）

| 情况 | 提示 |
|---|---|
| `fill` 没写 `output_schema` | `research: fill 步没有 output_schema（将作为人工自由步）` |
| `decide` 没写 `default` | `check: 分支没有 default 兜底（运行时值不匹配会停）` |
| `stop.submit` 不是 `main` | `done: 出口步 submit 不是 main` |
| 能力码在注册表里查不到 | 影子校验提示 |

---

## 4. 产物检查清单

交给中台之前，逐条对照：

- [ ] 顶层有 `id`，只含英文/数字/`-`/`_`，不含点号和斜杠
- [ ] `id` 与已有工作流不冲突（要覆盖就刻意用同一个 id）
- [ ] 每步都有唯一的 `id` 和合法的 `type`（五类之一）
- [ ] 至少一个 `stop`（`submit: main`）或 `transfer`
- [ ] 所有 `action` 步写了 `capability.connector` + `capability.action`
- [ ] 所有 `decide` 的 `goto` 指向真实存在的步骤 id
- [ ] 每个 `decide` 都写了 `default`
- [ ] `needs_review` 用**真正的布尔值** `true` / `false`，不要加引号
- [ ] 每个 `fill` 都写了 `output_schema`，字段名是业务语言

---

## 5. 常见错误

**布尔值加了引号**

```yaml
needs_review: "false"   # 错：会被当成真
needs_review: false     # 对
```

代码已做兼容（会识别 `"false"` 并还原），但源文件保持真布尔值才不会在别处出问题。

**id 里带点号**

```yaml
id: wf.store.refresh    # 错：点号会污染 skill_path 和工单 id
id: store-refresh       # 对
```

**忘了出口**

只有 fill 步没有 stop，导入直接失败。

**从别处搬来的工作流直接改 id 就导入**

第三方工作流里的 `actor`（角色）、`action`（自然语言）不是中台的能力码。搬过来先把每个节点转成 `fill` 步（角色+动作+依据写进 `prompt`，产出写进 `output_schema`），要真调用系统的再逐步改成 `action` 步。

---

## 6. 导入方式

**界面**：工作流页 → 「导入 YAML」 → 粘贴（多份用 `---` 分隔）或选择 `.yaml` 文件 → 校验并导入。结果逐条列出成功/失败原因。

**API**：

```bash
POST /api/workflows/import
{"yaml": "<单份>", "note": "说明"}          # 单份
{"files": ["<yaml1>", "<yaml2>"], "note": ""}  # 批量
```

返回 `{total, imported, failed, results[]}`，每条含 `id`、`step_count`、`version_no` 或失败原因。

**改一条已有工作流**：详情里「复制 YAML」→ 改 → 再导入（同 id 覆盖，生成新版本）。改错了可以在版本列表里回滚。

**导出**：`GET /api/workflows/{id}/yaml`。

---

## 附：从第三方工作流批量转换

阿里国际站那 148 条工作流的转换器在 `apps/redqueen/scripts/import_external_workflows.py`，规则是：

- 每个节点 → `fill` 步，产出物进 `output_schema`，动作/依据/角色拼进 `prompt`
- `agent.human_*` 或带人工检查点的节点 → `needs_review: true`
- 末尾补 `stop`
- 原始触发器、输入产出、异常处理原样存在 `source_workflow` 下供展示

要搬新的第三方工作流，复用这个转换器，或按上面第 4 节清单手工写 YAML。
