# Alice 官方设备配对 v1

唯一 MCP 地址为 `https://mcp.luofs.com/mcp/`。禁止配置私有实例、从环境或参数替换服务、跟随跳转或关闭 TLS 校验。非官方配置不得自动迁移或复制原凭据。此协议为 AIOS 专用设备授权，不假设载体有通用 OAuth 设备插件。

## 连接方式（按顺序选一种）

优先复用安全引用和已验证的实例。否则由载体原生连接器发现官方 MCP OAuth，使用授权码 + PKCE S256，resource 为唯一 MCP 地址，scope 为 alice.basic。只信任 https://mcp.luofs.com 的发行方和端点；经用户核准，仅允许浏览器回到已注册且精确匹配的载体回调，不得转发 Bearer。原生客户端负责 state、回调、刷新和安全保存；模型不经手授权码或令牌。授权页核实当前账号、应用、回调和范围。自注册账号须先由根管理员启用。OAuth 授权由服务端创建独立实例并返回 instance_id，载体保存 instance_id 与本机档案的映射；重新安装不得自动发起第二次授权。撤销后停止执行。

不支持时才使用下方设备协议；也可由用户在载体受保护的凭据输入界面绑定独立个人令牌。禁止直接写明文 JSON。无安全通道则保存身份及检查点，标记 authorization_required。以下轮询、有效期只适用于设备协议。

## 本地准备

先查找该实例已验证的安全引用；已连接不重复申请。首次为该载体用户档案生成持久 UUID v4 `installation`，不是硬件 ID。每个克隆单独生成。仅在具备安全的结构化 HTTP 与密钥库直连能力时发起，响应不得进入会话、工具回显、日志或临时文件。若做不到，停在 authorization_required，提示需要安全配对支持；不要通过聊天收发令牌。

## 用户授权

1. POST JSON 至 `https://mcp.luofs.com/api/mcp-tokens/devices/start`：`installation`、`label`（设备别名 ≤48 字符）、`runtime`（载体与版本 ≤64 字符）、`version`（本地 Alice 发行版本）。不上传用户名、硬件序列号或本地路径。接口未上线时停止，不自动改用其他授权服务器。
2. 仅在原生本地授权窗口展示短 `user_code`、安装标识和固定地址 `https://mcp.luofs.com/#/settings:mcp-tokens`；核对返回的 verification_uri 完全相同。用户自行登录，输入短码，核对设备与权限，批准或拒绝。长 `device_code` 仅临时保存在受保护内存。短码有效 600 秒。
3. 每次至少间隔 5 秒 POST JSON 至 `https://mcp.luofs.com/api/mcp-tokens/devices/exchange`，仅传 `device_code`。`authorization_pending` 等待；`slow_down` 增加 5 秒间隔；429 尊重 Retry-After；拒绝、到期或到达本地截止时间立即停止。`already_paired` 先核对既有连接。换票结果未知时先从实例列表对账，不重复注册。
4. 核实 endpoint 与唯一地址完全相符、token_type 为 Bearer，安全存储一次性返回的 access_token，保存非秘密 instance_id 和到期时间。绑定原生秘密引用，清除临时授权数据。换票成功却未保存时，由用户核实并撤销失联实例，再重新授权。不得把秘密交给模型。

## 生命周期

AIOS 2.6 的设备配对和 OAuth 基础授权都要求普通账号具有「MCP 与令牌」「工单」「工作流」权限。用户在「设置 → MCP 与令牌 → 设备与实例」核对短码，独立个人令牌在「访问令牌」管理。修改登录名或密码不会撤销 MCP 访问令牌。

设备凭据默认 90 天。OAuth 访问令牌有效期 1 小时，由原生客户端处理刷新，授权期限以服务端回执为准。两者都限定 accio 队列，默认工具为 ticket_next、ticket_claim、ticket_get、ticket_submit、run_next、run_fill。instance_info、duty_lease 随 ticket_next 权限校验，仍要实际发现。基础授权不含交付物写入、业务连接器、巡检、工作流提案、预测、自我进化或发布。

到期或撤销后停止执行，用户重新批准后更新绑定；不要沿用旧租约。实例页显示配对时的载体和版本、最近令牌访问、最近 ticket_next 查询和过期状态。90 分钟观察窗不证明定时任务已运行，按 [验收表](../tests/installation.md) 核对本地触发记录。吊销远程访问不会自动删除本地定时任务。
