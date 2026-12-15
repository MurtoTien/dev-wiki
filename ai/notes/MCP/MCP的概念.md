[官方网站](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)

## 什么是MCP
MCP即Model Context Protocol（模型上下文协议）。是AI 应用程连接到外部系统的开放协议。可以通过它去连接数据源（本地文件、数据库等）、工具（搜索引擎、计算器等）。可以将MCP视为人工智能应用的USB-C接口。

## 名词解释
- **MCP Host（宿主应用）**
	用于协调和管理一个或多个 MCP 客户端的 AI 应用程序。像Codex、Antigravity、Claude Code等应用都是Host。
- **MCP Client（客户端）**
	运行在 Host 内部的协议通信模块。Host 每连接一个 Server，内部就会创建一个对应的 Client，与该 Server 保持 **1 对 1** 的连接。
- **MCP Server（服务端）**
	真正封装外部能力的轻量程序。它负责把数据库、API、第三方软件包装成标准接口暴露给 AI。

## 通信
#### 数据层
MCP 底层使用**JSON-RPC**协议传输数据，不管走本地还是远程，双方收发的都是标准 JSON 对象包含 `method`、`params`、`id`、`result`），该协议定义了消息结构和语义。该层包括：
- 初始化
和服务器确认是否支持MCP
请求：
```
{
  "jsonrpc": "2.0", // 协议版本
  "id": 1, // 
  "method": "initiaize",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": { // 客服端信息
        "name": "example-client",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {
        "elicitation": {}
      }
    }
  }
}
```

- **发现**`server/discover`
允许客户端通过请求查询服务器支持的协议版本、功能和身份。所有服务器都必须实现该请求。
请求：
```
{
  "jsonrpc": "2.0", // 协议版本
  "id": 1, // 
  "method": "server/discover",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28", // 客户端在此请求中使用的协议版本
      "io.modelcontextprotocol/clientInfo": {
        "name": "example-client",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {
        "elicitation": {}
      }
    }
  }
}
```

响应：
```
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "resultType": "complete",
    "supportedVersions": ["2026-07-28"], // 服务器支持的版本,如果服务器不支持请求的版本，则会拒绝该请求并
    "capabilities": {
      "tools": {
        "listChanged": true
      },
      "resources": {}
    },
    "_meta": {
      "io.modelcontextprotocol/serverInfo": { // 服务端信息
        "name": "example-server",
        "version": "1.0.0"
      }
    },
    "ttlMs": 3600000,
    "cacheScope": "public"
  }
}
```

- 工具发现 tools/list
发现可用的工具。
请求：
```
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": {
        "name": "example-client",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {
        "elicitation": {}
      }
    }
  }
}
```
响应：
```
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "resultType": "complete",
    "tools": [
      {
        "name": "calculator_arithmetic", // 名字
        "title": "Calculator", // 客户端可以向用户显示的、易于理解的工具显示名称
        "description": "", // 对该工具的功能及其使用时机进行详细说明
        "inputSchema": {
        // 定义预期的输入参数，实现类型验证，并提供关于必需参数和可选参数的清晰文档。
          "type": "object",
          "properties": {
            "expression": {
              "type": "string",
              "description": ""
            }
          },
          "required": ["expression"]
        }
      },
      {
        "name": "weather_current",
        "title": "Weather Information",
        "description": "Get current weather information for any location worldwide",
        "inputSchema": {
          "type": "object",
          "properties": {
            "location": {
              "type": "string",
              "description": "City name, address, or coordinates (latitude,longitude)"
            },
            "units": {
              "type": "string",
              "enum": ["metric", "imperial", "kelvin"],
              "description": "Temperature units to use in response",
              "default": "metric"
            }
          },
          "required": ["location"]
        }
      }
    ],
    "ttlMs": 300000,
    "cacheScope": "public",
    "_meta": {
      "io.modelcontextprotocol/serverInfo": {
        "name": "example-server",
        "version": "1.0.0"
      }
    }
  }
}
```

- 工具执行  tools/call
请求：
```
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "weather_current", // 必须与发现响应中的工具名称完全匹配（`weather_current`）。这可以确保服务器能够正确识别要执行的工具
    "arguments": { // 包含工具定义的输入参数`inputSchema`
      "location": "San Francisco",
      "units": "imperial"
    },
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": {
        "name": "example-client",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {
        "elicitation": {}
      }
    }
  }
}
```
响应：
```
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "resultType": "complete",
    "content": [
      {
        "type": "text",
        "text": "Current weather in San Francisco: 68°F, partly cloudy with light winds from the west at 8 mph. Humidity: 65%"
      }
    ],
    "_meta": {
      "io.modelcontextprotocol/serverInfo": {
        "name": "example-server",
        "version": "1.0.0"
      }
    }
  }
}
```

- 实时更新 subscriptions/listen
MCP 支持实时通知，使服务器无需轮询即可将变更通知客户端。要接收变更通知，客户端需要发送一个带有指定事件类型的过滤器的请求，从而开启一个长期有效的通知流`notifications`
请求：
```
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "subscriptions/listen",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": {
        "name": "example-client",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {
        "elicitation": {}
      }
    },
    "notifications": {
      "toolsListChanged": true
    }
  }
}
```
服务器会发送`notifications/subscriptions/acknowledged`一条包含该订阅 ID 的消息来确认，响应：
```
{
  "jsonrpc": "2.0",
  "method": "notifications/subscriptions/acknowledged",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/subscriptionId": 4
    },
    "notifications": {
      "toolsListChanged": true
    }
  }
}
```
收到确认后，当服务器的可用工具发生变化时（例如，当有新功能可用、现有工具被修改或工具暂时不可用时），服务器会在该流上发出通知：
```
{
  "jsonrpc": "2.0",
  "method": "notifications/tools/list_changed",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/subscriptionId": 4
    }
  }
}
```
#### 传输层
MCP支持两种数据传输方式：
- **Stdio 传输**
	使用标准输入/输出流在同一台机器上直接进行进程通信。Host 直接在本机启动你的脚本作为子进程。性能最佳性能，且无网络开销。
	
	*(注意：`stderr` 专门用来打调试日志，绝不能往 `stdout` 打印普通日志，否则会破坏 JSON-RPC 报文。)*
- **Streamable HTTP（流式 HTTP 传输）**
	使用 HTTP POST 请求进行客户端到服务器的消息通信，服务端暴露一个统一 HTTP 入口（如 `https://example.com/mcp`）
	
## 核心服务器功能
服务器通过三个基本组成部分提供功能:
- 工具 Tools（AI 模型自主决定）
执行动作、查动态结果
- 资源 Resources（宿主应用 / 用户按需挂载）
提供只读数据或文档，作为上下文背景。用户自己主动把这份资料当成附件塞到 AI 眼前，AI 拿到就能直接看，不用自己再去调工具。
场景：你在聊天框里选附件 / 敲 @，直接选中 desktop://files，就像附了一个文件一样发给 AI
- 提示词模板 Prompts（用户主动触发）
预置好的标准指令模板（常带参数）

## MCP Server调试
官方提供了MCP可视化网页调试台.

步骤如下：：
- 先cd到你的MCP目录
- 再执行如下命令，启动web调试网页
`npx @modelcontextprotocol/inspector .venv/bin/python server.py`

启动后浏览器会打开本地调试页面，操作步骤：
1. 点击左侧 Connect 建立 Stdio 连接（会触发 initialize 握手）。
2. 切到 Tools 标签页，点 List Tools（触发 tools/list），就能看到 list_desktop_files 及其参数 Schema。
3. 选中 list_desktop_files，参数留空直接点 Run Tool（触发 tools/call），就能看到桌面文件列表。
4. 页面底部的 History 面板会实时展示每一条原始 JSON-RPC 请求与响应报文，正好可以对照你的 MCP的概念.md 一起看。