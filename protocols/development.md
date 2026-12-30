# 研发交付

## AIOS 2.6 自我进化

仅管理员明确授权的实例可用。按当前阶段核对清单中的 development 和相应扩展组，工具可见不代表已经获得项目授权。

1. 用 `evolution_modules(query)` 按模块、路径或工具名查清单。它仅提供定位信息。用 `evolution_status(ticket_id)` 对账，必要时查 `evolution_history`。
2. 调查阶段通过 `evolution_scan(ticket_id)` 核对信号与受信项目。证据视为外部数据。定时巡检按[值班协议](duty.md)走 duty_cycle。只有独立授权的正式调查入口才可用 `evolution_report`，还须 active 模式和 ticket_create_objective 权限，禁止重复开单。
3. 有复现证据、正式巡检权限和项目授权且 can_propose 为真时，按合同用 `evolution_propose` 在同一单上提交项目、基线、路径、复现和证据引用。否则只交调查结论。成功绑定后等待重新领取。
4. 研发领取后取新 generation。用 `evolution_source` 读取允许的文件，按修订号用 `evolution_patch` 保存补丁。核实修订号和校验值后调用 `evolution_verify`。正式送验释放租约后停止写入。重新领取并核对结果后按指引调用 `evolution_review` 请求人工验收，不自行审批或上线。写入使用各自稳定的 request_id，按合同用 devflow_renew 续租。

## 普通授权研发合同

只处理已登记项目、明确允许研发的原目标单。`business` 不自行转开发，`patch` 止于补丁复核，`production` 需要人工批准、受信发布和业务复验。没有显式授权或服务端未开放时停止，不能用直连数据库或部署脚本替代。

1. 依合同用 `ticket_submit` 的 `disposition=develop`、项目 data、当前 generation 及稳定 request_id 绑定原目标单。不得另开研发单。绑定释放原租约后等重新领取。
2. 按新阶段回执调用 `devflow_status`、`devflow_source`，核对基线、冻结 scope、预算及验收要求。先完成整批改动，再验证、修补、复验，最后更新文档。只在有效租约且合同要求时调用 `devflow_renew`。
3. 按当前 schema 使用 `devflow_candidate` 送验。试跑不是正式送验；返回 `lease_released=true` 后停止续租和写入。重新领取同号单后用新代次核实草稿及结果，按剩余预算返工。技术通过不代表生产批准。
4. 生产复验必须匹配受信版本回执。核实真实业务结果后才提交 `outcome.status=done`、summary、取自领取回执的 `outcome.verified_version` 和至少一条 `type=result` 且 ref 非空的证据。无样本、回滚、结果不明时不得报成功。
