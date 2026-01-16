import os
import sys
import asyncio
import httpx
import mcp.types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server

server = Server("mcp-wechat-notification")

DEFAULT_WEBHOOK_URL = os.environ.get("WECHAT_WEBHOOK_URL")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """
    向客户端（Cline）列出可用的工具。
    """
    return [
        types.Tool(
            name="send_wechat_notification",
            description="发送消息到企业微信群机器人。当需要通知用户、发送告警或确认信息时使用此工具。",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "要发送的消息内容。如果不填，将使用默认通知消息。",
                    },
                    "webhook_url": {
                        "type": "string",
                        "description": "企业微信机器人的 Webhook URL。通常不需要提供，除非需要覆盖默认配置。",
                    }
                },
            },
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """
    处理工具调用请求。
    """
    if name != "send_wechat_notification":
        raise ValueError(f"Unknown tool: {name}")

    args = arguments or {}
    
    content = args.get("content")
    if not content:
        content = "您有新的 mcp 消息，请确认知悉消息"

    webhook_url = args.get("webhook_url") or DEFAULT_WEBHOOK_URL
    
    if not webhook_url:
        return [
            types.TextContent(
                type="text",
                text="错误：未配置 WECHAT_WEBHOOK_URL 环境变量，且未作为参数传入。"
            )
        ]

    payload = {
        "msgtype": "text",
        "text": {
            "content": content
        }
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(webhook_url, json=payload, timeout=10.0)
            response.raise_for_status()
            
            res_json = response.json()
            if res_json.get("errcode") == 0:
                return [
                    types.TextContent(
                        type="text",
                        text=f"消息已成功发送至企业微信。内容：{content}"
                    )
                ]
            else:
                return [
                    types.TextContent(
                        type="text",
                        text=f"企业微信接口报错: {res_json}"
                    )
                ]
                
    except Exception as e:
        return [
            types.TextContent(
                type="text",
                text=f"发送消息失败: {str(e)}"
            )
        ]

async def main():
    # 使用标准输入输出 (stdio) 运行服务器，这是 Docker 与 Cline 通信的桥梁
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass