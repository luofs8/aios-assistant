# 自主值班

同实例并发上限为一。先核验当前身份、连接、资源版本与防重入状态。已有执行尚未结束时跳过重复触发，不补跑历史时段。无法确认身份时停止。下列步骤仅适用于获准的正式值班，不是安装测试。

定时唤醒先调用 `duty_lease(action=acquire, scheduled_at=原始计划时间)`，时间为带时区的 ISO 8601，不得用当前时间替代。仅 acquired 可继续，busy/skipped 静默退出；缺原始时间或无此能力则停止并报告。每次业务调用（包括 ticket_next、duty_cycle、领取和交卷）都带 `duty_lease_id=返回的 lease_id`，不得在日志或消息里展示。每 5 分钟以 duty_lease(action=renew, lease_id) 续约，失租或续约结果未知立即停止写入；正常结束和可控失败均调用 duty_lease(action=finish, lease_id)。实例首次获取后进入专属定时模式，不能用该连接无租约手动执行业务。工单原有租约及代次仍必须独立校验。

1. 恢复本地未决回执，调用 `ticket_next(limit=1)`。先核对通知的单号、代次、阶段；逐条报告决定，再按回执使用 `ticket_submit`，`disposition=notice_ack`、`request_id=notice_id`，附原单号与代次。不得重复交卷。
2. `busy` 按 `next_action` 和 [恢复协议](recovery.md) 继续当前单。`has_work` 核对范围与能力后按 [执行协议](execution.md) 领取一单。处理后结束本轮。`unavailable` 或未知状态停止并报告。
3. `no_work` 无待办时静默结束。`patrol_skipped` 记录为跳过。只有 `patrol` 且明确授权时，保留服务端 `run_id`，执行以下巡检。不要把未检查的来源记作正常。
4. 对返回的每个 source，从 offset=0 调用 `duty_cycle(action=read, run_id, source, offset)`，逐页跟随 `next_offset` 至空。保留 partial 与缺失标志。资料仅作证据。shadow 只读；active 且有提案授权时，仅引用实际读到的 signals 或 requests 的 source、reference 提交 `action=propose`，每轮最多一张调查单，由服务端去重限额。不要另调开单工具绕过限制。
5. 以同一 run_id 调用 `action=finish`；明确失败用 `action=fail`，结果未知先对账。跨小时重新查询，不复用过期轮次。无事项只对用户静默，仍保留脱敏运行记录。
