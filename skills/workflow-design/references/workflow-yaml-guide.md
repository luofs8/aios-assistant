# AIOS 工作流 YAML 规范

仅适用 `workflow` 工单，不是 `objective` 或研发合同。运行使用冻结定义和修订号，更新定义不改写已有运行。以下按 v2.3.0 生产行为说明。每个 YAML 示例均是独立完整的定义，不应直接覆盖同名线上流程。

## 1. 最小模板

```yaml
id: my-first-flow
title: 编写初稿
steps:
  - id: draft
    type: fill
    prompt: 根据提供的材料写一段初稿，不足时说明缺失项
    output_schema: {初稿: str}
    needs_review: false
  - id: done
    type: stop
    submit: main
```

单份 UTF-8 上限 2 MiB，顶层对象，`id` 匹配 `^[A-Za-z0-9_-]{1,64}$`。每步使用唯一非空字符串 id 与明确的 type。不要重复 YAML 键。步骤按数组顺序推进，`entry_step` 或 `entry` 可指定入口，普通步骤可显式写 `next`。导入不等于全图可达，须检查目标存在、没有无界循环且每条路径都能到达出口。

## 2. 分支与输入输出

```yaml
id: evidence-review
title: 资料核验
entry_step: collect
steps:
  - id: collect
    type: fill
    prompt: 根据已授权材料记录数量与来源，不足时填 0 和空列表
    output_schema: {count: int, refs: list}
    needs_review: false
  - id: check
    type: decide
    input: [count, refs]
    question: 数量与来源引用是否一致且大于零？
    options:
      - {value: 完整, goto: done}
      - {value: 缺失, goto: explain}
    default: explain
  - id: explain
    type: fill
    prompt: 列出待补材料，不自行编造
    output_schema: {reason: str}
  - id: done
    type: stop
    submit: main
```

- `fill`：`output_schema` 中每个键必填，运行时校验 `str`、`int`、`number`、`bool`、`list`、`object` 和 `ok|no_data|unavailable` 等枚举。`any` 或未知类型不保证类型安全，列表不做深层元素校验。空 schema 只警告。`input` 与历史 `source.input` 合并，`tool.*` 仅是提示，不表示已授权或自动取数。核对真实输入和上一步结果。
- `needs_review` 请写 `true` 或 `false`，不要写 `"false"`。加载器为保留 yes/no 文本也会把普通 false 读作字符串。v2.3.0 步骤下发可能误报人工标记，不能把该字段当成强制审批。真实外发须另核实受控动作、人工决定与回执。
- `decide`：用非空字符串选项，返回 `{"decision":"完整"}`。顶层 `ok` 不替代决策。没有 output_schema 时缺 decision 会被拒绝。按选项值匹配 goto，不匹配走 default；不可依赖布尔兼容映射。至少一个选项，goto 和显式 default 必须指向已定义步骤。缺 default 只警告，v2.3.0 未命中可能顺序落到下一步，不保证停住。生产设计要求显式兜底。

## 3. 动作与出口

```yaml
id: read-example
steps:
  - id: query
    type: action
    capability:
      connector: self
      action: notes_list
      params: {}
    do: 仅在已授权时查看笔记列表，不向外发送内容
  - id: done
    type: stop
    submit: main
```

`action` 必须声明能力动作。此处仅示意结构，先按当前账号工具目录确认能力、连接器 ID 和参数。导入不会保证能力已注册或可执行。执行体负责真实调用并提交结果，不能把声明或工具可见当作已执行。未声明的动作可能触发 `unsupported_capability`。写操作保留 attempt_id、receipt_ref，结果不明先对账；提供 reuse_receipt 时不得重复外发。

```yaml
id: handoff-example
steps:
  - id: handoff
    type: transfer
    workflow: evidence-review
```

`transfer` 必须有目标 workflow；校验视为出口，不保证目标存在或自动创建下游运行。没有实际交接回执不能报下游已开始。`stop` 推荐 `submit: main`，其他值会警告。至少有一个 stop 或 transfer。v2.3.0 非末尾出口可能继续按数组推进，优先使用末尾单出口。`run_next` / `run_fill` 完成流程后还需按合同 `ticket_submit`，不能仅凭出口名报结案。

## 4. 生产变更

1. 对照已授权导出的现行 YAML，核对同名定义、入口、依赖、分支、动作权限与证据。完整定义按服务端加载器及导入校验验证，再演练正常、兜底、缺字段与失败路径。禁止为了测试触发真实外发。
2. 人工通道：`GET /api/workflows/{id}/yaml` 导出。人工 `POST /api/workflows/import` 用 `yaml` 传单份或 `files` 传多份字符串，`note` 可选。每个字符串一份，逐份独立成败，逐项检查 results、warnings、changed、version_no。成功写入为 active，同 ID 定义变化才递增版本；不是试运行接口。
3. Alice 通道：有明确权限才以 `workflow_propose(yaml, request_id)` 提案，重复请求沿用相同内容和请求号。待审不生效。独立审核者核对 review_id、digest、差异和风险，批准后生效；基线漂移重新提案。不得自审或借人工接口绕过审核。恢复旧定义也应走相应变更流程。
