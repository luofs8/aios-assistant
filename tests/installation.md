# 安装验收

每项填写 passed、failed、pending 或 not_applicable，并附脱敏证据。不要用样例代替实测。没有权限读取的项目记 pending。状态由下列条件判定，不是 AIOS 新增 API。

| 检查 | 通过证据 |
|---|---|
| 来源、版本 | 固定提交或可信本地快照，同一次安装内所有指引文件来自同一 commit，安装协议主版本 1、执行协议主版本 2，版本以清单为准 |
| 智能体持久化 | 新会话加载正确身份、版本、单实例上限与失去执行权规则 |
| MCP 与身份 | 初始化成功、必要工具齐全、授权归属经服务端或用户确认，秘密不出安全存储 |
| 唯一调度 | 同实例仅一个启用任务，按载体设定、无补跑、防重入、绑定正确身份和连接，可见下次时间 |
| 首次真实值班 | 定时触发记录与同一实例同一时段的服务端值班记录相符，无授权或身份错误；空闲也可通过 |

按最后通过阶段报告 prepared → installed → connected → manual_ready → autonomous_ready → autonomous_verified。缺少授权标记 authorization_required；缺少正确调度标记 schedule_required；扩展缺失另列 degraded 和不可用能力，不抹去已通过阶段。未真实触发保留 pending_verification；撤销为 revoked。手动测试、已有历史记录或单纯看到任务列表均不能替代本次真实调度。无法独立核对服务端记录时保留待验证。

```yaml
status: installing
version: null
runtime: {name: null, version: null, os: null}
instance_label: null
checks:
  source: pending
  persistent_identity: pending
  mcp_identity: pending
  unique_schedule: pending
  first_scheduled_run: pending
evidence_refs: []
next_run_with_timezone: null
remaining_actions: []
```

## 隔离环境验收矩阵

使用测试账号、无外发测试队列和受控调度。每个载体版本均独立记录，不能从一个载体推断另一个。

1. 首装后重启，重新执行安装两次：一个身份、一条连接、一个任务，资源 ID 不变。
2. 旧手工同名任务、身份冲突、重复触发：不自动接管、不重复执行。
3. 缺安全存储时不落凭据；缺调度时经确认仅手动；授权取消不留下活跃任务。
4. 真实时钟触发空闲轮次，核对实例与时段；断网、失去执行权、超时分别验证停止及对账，不重放写入。
5. 覆盖端点、使用私有服务、发生跳转时必须在发送凭据前停止。设备拒绝、过期、重复兑换、账号权限不足必须不发新令牌。重复安装使用原 installation，不重复配对。
6. 实例页的“近期有查询”只代表该令牌调用过领单工具；仅手动触发时仍为 pending_verification。核对定时器触发记录、相同实例和时间后再验收。到期或撤销后暂停值班，重新授权不继承原工单归属。
7. 按 [升级](../install/upgrade.md) 注入资源缺失，验证回退；按 [卸载](../install/uninstall.md) 重复执行两次，确认其他实例不受影响。
8. 指定新 commit 重新安装时不得混用新旧 commit 的文件；引导文本的小修订不触发已安装实例的升级。
9. 基础设备和 OAuth 连接分别核对六项默认工具及由原领单权限派生的 ticket_take 和 instance_info。缺少交付、预测、巡检或研发扩展时不扩大权限，仍可验收基础连接。
10. 用模拟回执覆盖必交项缺权限、草稿修订冲突、确认后单独交卷及研发重新领取的新 generation。模块定位不触发开单，影子巡检不提交补丁，正式送验释放工单归属后停止写入。
