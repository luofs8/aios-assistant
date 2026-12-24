# 研发交付

只处理已登记项目、明确允许研发的原目标单。`business` 不自行转开发，`patch` 止于补丁复核，`production` 需要人工批准、受信发布和业务复验。没有显式授权或服务端未开放时停止，不能用直连数据库或部署脚本替代。

1. 依合同用 `ticket_submit` 的 `disposition=develop`、项目 data、当前 generation 及稳定 request_id 绑定原目标单。不得另开研发单。绑定释放原租约后等重新领取。
2. 按新阶段回执调用 `devflow_status`、`devflow_source`，核对基线、冻结 scope、预算及验收要求。先完成整批改动，再验证、修补、复验，最后更新文档。只在有效租约且合同要求时调用 `devflow_renew`。
3. 按当前 schema 使用 `devflow_candidate` 送验。试跑不是正式送验；返回 `lease_released=true` 后停止续租和写入。重新领取同号单后用新代次核实草稿及结果，按剩余预算返工。技术通过不代表生产批准。
4. 生产复验必须匹配受信版本回执。核实真实业务结果后才提交 `outcome.status=done`、summary、取自领取回执的 `outcome.verified_version` 和至少一条 `type=result` 且 ref 非空的证据。无样本、回滚、结果不明时不得报成功。
