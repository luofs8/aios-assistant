# AIOS Assistant · Alice

用一句话让具备相应能力的 AI 载体安装一个 Alice 实例。仓库提供可移植的安装说明、身份定义和工作协议，不提供常驻进程，也不维护按产品划分的适配器。

## 一句话安装

复制下面这句话，发送给你的 AI 执行载体：

> 按 https://raw.githubusercontent.com/luofs8/aios-assistant/c5a4fd2543fc90d009f8a281b93b40af9ec4e73c/install/alice.md 安装 Alice 智能体。

## 从本地开始

在能读取本仓库的载体中打开项目，输入：

> 根据当前仓库的 `install/alice.md` 安装 Alice 智能体。

仅评估、不安装时输入：

> 阅读 `install/alice.md`，只检查当前载体的能力与缺口，不创建或修改任何配置，不执行业务。

`main` 只是引导入口，供人获取最新固定提交，不作为安装正文。安装时须锁定一个 40 位小写十六进制 commit，本次安装的所有指引文件一律从该 commit 的 raw 路径或可信本地检出读取，不混用不同 commit，不直接从 `main` 读取正文。后续小变动只需提交新 commit 并更新入口中的 commit 指针。唯一允许的 AIOS MCP 地址是 `https://mcp.luofs.com/mcp/`，不提供私有部署、私有发布或端点覆盖。

## 安装会改变什么

同一实例只配置一个持久身份、一条专属 MCP 连接、按需配置的领单任务。首次需要用户确认设备、独立授权和自主执行范围。凭据只保存在安全配置中。已有实例先核对再复用，不把安装视为新的业务授权。

**启用后可能执行真实工单。** 缺少调度或身份绑定能力时仅支持经确认的手动模式。首次定时运行与服务端证据核对前，不宣称自主运行已经生效。新装优先使用[原生 OAuth](install/device.md)，其次为安全设备配对或受保护的手工输入。缺少安全通道时保留已安装身份并等待授权。

| 要做什么 | 入口 |
|---|---|
| 安装、查重与恢复中断 | [安装](install/alice.md) · [清单](manifest.yaml) |
| 检查、升级、移除 | [自检](install/doctor.md) · [升级](install/upgrade.md) · [卸载](install/uninstall.md) |
| 看懂执行方式 | [身份](alice/AGENT.md) · [安全](protocols/security.md) · [领单指令](schedules/duty.md) · [值班](protocols/duty.md) |
| 设计工作流 | [设计技能](skills/workflow-design/SKILL.md) · [YAML 规范与示例](skills/workflow-design/references/workflow-yaml-guide.md) |
| 验收 | [证据标准与隔离测试](tests/installation.md) |

## 与 AIOS 2.6 配合

Alice 运行在外部载体。到 AIOS「设置 → MCP 与令牌」管理设备或个人访问令牌。「连接器 → 导入 JSON」用于 AIOS 接入其他 MCP 服务，无法完成 Alice 配对。

基础连接用于 accio 工单和工作流。绑定模板的工单还要核对[交付权限](protocols/delivery.md)。[自我进化](protocols/development.md)和预测按实例授权，普通安装无需开启。安装验收只核对工具目录和身份，不触发工单或巡检。

## 维护

版本以 `manifest.yaml` 为唯一来源，小变动不强制升 rc 号，兼容性以 `protocols` 主版本为准；安装来源由固定 commit 确定，不使用压缩包或哈希清单。发布前检查所有相对引用、示例与验收矩阵；指南随 workflow-design 技能发行，由 AIOS 真实加载器与运行时进行跨仓库校验。请勿提交安装记录、令牌、用户数据或实际业务回执。对外分发前需确定许可和可信发布来源。
