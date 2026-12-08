# Android MCP 服务端预览

本版本是单用户 MCP 转发服务，不是共享手机控制平台。每位使用者部署自己的实例，绑定自己的 MacroDroid MCP URL。服务器不会保存屏幕状态或通知内容。设计参考 [Phone Screen MCP](https://github.com/3221675991-ops/ethan-wanwan-phone-mcp) 的自托管思路，独立实现安卓转发架构。

## 部署
1. 按 README 创建两个宏，确保同一 MacroDroid MCP URL 能提供两个工具。
2. 在 Railway 等支持 Dockerfile 的平台从本仓库部署。
3. 设置环境变量 MCP_TOKEN（至少32字符，使用随机密钥）和 PHONE_MCP_URL（自己的私密 HTTPS 地址）。不要提交真实 .env。
4. 生成 HTTPS 域名，访问 /health 检查进程是否启动。
5. MCP 客户端使用 https://你的域名/mcp 和 Authorization: Bearer 你的密钥。客户端必须支持自定义 Bearer 认证；若 ChatGPT 界面不支持，不要关闭认证，暂用 README 的直接连接方案。
6. 手动测试两个工具，再配置 TASK_PROMPT.zh-CN.md 中的定时任务。

本服务不会自行运行 AI 或定时任务。/health 仅表示服务进程在线。上游异常返回 unknown 或未确认回执，不自动重发。服务器、手机与客户端的端到端连接尚未实测；这是开发预览，不是稳定版本。不要分享自己的部署密钥或实例给其他人，分享仓库即可。
