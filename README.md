# MCP WeChat Notification (Docker Version)

[![MCP](https://img.shields.io/badge/MCP-Compatible-blue)](https://modelcontextprotocol.io)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)

这是一个基于 [Model Context Protocol (MCP)](https://modelcontextprotocol.io) 标准开发的消息通知服务。它允许 AI 助手（如 VS Code Cline）通过 Docker 容器直接调用企业微信（WeChat Work）群机器人发送通知。

## ✨ 特性

- **🐳 Docker 化部署**：环境隔离，体积小（基于 Python Slim），启动快，不污染本地环境。
- **⚡️ 高性能**：使用 `httpx` 异步客户端，非阻塞 I/O，响应迅速。
- **🔒 安全可配置**：Webhook 地址通过环境变量注入，敏感信息不写入镜像。
- **🛠 开箱即用**：完美适配 VS Code Cline 等支持 MCP 协议的客户端。
- **智能默认值**：支持自定义消息内容，若未提供内容则自动发送默认提醒。

## 🚀 快速开始

### 1. 获取企业微信 Webhook
在企业微信群中添加“群机器人”，获取 Webhook 地址（通常格式为 `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxxx`）。

### 2. 构建 Docker 镜像

在项目根目录下运行：

```bash
docker build -t mcp-notifier .
```

### 3. 配置 VS Code Cline

打开 Cline 的 MCP 配置文件（通常位于 `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` 或通过 Cline 界面设置）。

添加以下配置：

```json
{
  "mcpServers": {
    "wechat-notifier": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-e", "WECHAT_WEBHOOK_URL=你的企业微信Webhook地址",
        "mcp-notifier"
      ],
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

> **⚠️ 注意**：
> 1. 请将 `你的企业微信Webhook地址` 替换为实际的 URL。
> 2. 参数 `-i` (interactive) 是必须的，它允许 MCP 协议通过标准输入与容器通信。
> 3. 参数 `--rm` 建议加上，容器停止后自动删除，节省空间。

## 💬 使用方法

配置完成后，重启 Cline。你现在可以用自然语言让 AI 发送消息：

**场景 1：发送自定义消息**
> "给企业微信发个消息，告诉大家代码已经部署上线了。"

**场景 2：发送默认提醒**
> "发个微信通知确认一下。"
> *(此时会发送默认消息："您有新的 mcp 消息，请确认知悉消息")*

## 🛠 开发与调试

如果你想在本地不使用 Docker 进行调试：

1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 设置环境变量并运行：
   ```bash
   export WECHAT_WEBHOOK_URL="你的key"
   python server.py
   ```

## 📝 工具定义 (Tool Definition)

该 MCP Server 暴露了一个工具 `send_wechat_notification`：

| 参数 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `content` | string | 否 | 消息内容。默认值："您有新的 mcp 消息，请确认知悉消息" |
| `webhook_url` | string | 否 | 覆盖默认的环境变量 Webhook URL |