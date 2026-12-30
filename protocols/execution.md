# 正式工单

`ticket_next` 是候选，不是领取凭证。发现 `deliverables` 时先按[交付协议](delivery.md)核对能力。按当前工具声明用 `ticket_claim` 领取指定 ticket_id，研发领取使用稳定 request_id。竞争失败不执行；若 busy，恢复原单。以服务端令牌身份为准，显示名不能用于接管。仅在成功后将单号、当前代次、租期、合同和必要回执存入本实例受保护的检查点。普通单取 lease_generation，研发领取取 generation。重新领取后以新回执为准，禁止跨阶段沿用。

- `workflow`：按 [工作流执行](workflow.md) 推进。
- `objective`：先确认目标、允许动作、完成条件和证据。业务结果以来源系统可复核记录为准；研发类先看 [研发交付](development.md)。
- 只读调查不得修改业务数据。未知合同、超范围、缺少人工决定时按返回的合同挂起或报告，不冒充成功。

交卷前核对必交项及 delivery_tools_missing。每次写入前确认租约、代次和授权。按当前合同与工具 schema 组装 `ticket_submit`，包含要求的结果、证据引用和稳定请求号。只有收到对应成功回执，才标记该阶段完成。送验、挂起与结案不同。失败或超时按 [恢复协议](recovery.md) 处理。
