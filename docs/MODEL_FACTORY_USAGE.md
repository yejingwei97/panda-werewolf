# 模型客户端工厂函数使用指南

## 概述

`model_factory.py` 提供了一组简洁的工厂函数，用于创建和配置模型客户端。这些函数通过环境变量管理 API Key 和服务地址，增强了代码的灵活性和安全性。

## 基本用法

### 1. 使用环境变量（推荐）

最简单的方式是直接调用工厂函数，所有配置从环境变量读取：

```python
from panda_werewolf.services import create_deepseek_client, create_qianwen_client

# 从环境变量读取配置
service = create_deepseek_client()

# 使用服务
response = await service.chat_completion([
    {"role": "user", "content": "你好"}
])
```

### 2. 使用自定义配置

你也可以显式传入配置参数：

```python
import os
from panda_werewolf.services import create_deepseek_client

service = create_deepseek_client(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    model="deepseek-chat",
    base_url="https://api.deepseek.com/v1",
    temperature=0.8,
    max_tokens=2000
)
```

### 3. 使用通用工厂函数

`create_model_client` 可以根据提供商名称自动选择合适的工厂函数：

```python
from panda_werewolf.services import create_model_client

# 自动识别提供商
service = create_model_client("deepseek")
service = create_model_client("qianwen")
service = create_model_client("deepseek-reasoner")

# 使用自定义配置
service = create_model_client(
    provider="deepseek",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    model="deepseek-chat",
    temperature=0.7
)
```

## 支持的模型

### DeepSeek

```python
from panda_werewolf.services import create_deepseek_client

service = create_deepseek_client()
```

**环境变量：**
- `DEEPSEEK_API_KEY` 或 `DEEPSEEK_API_KEYS` - API 密钥
- `DEEPSEEK_MODEL` - 模型名称（默认从配置读取）
- `DEEPSEEK_BASE_URL` - API 基础 URL（默认从配置读取）
- `DEEPSEEK_TEMPERATURE` - 温度参数（默认从配置读取）
- `DEEPSEEK_MAX_TOKENS` - 最大 token 数（默认从配置读取）

### DeepSeek-Reasoner

```python
from panda_werewolf.services import create_deepseek_reasoner_client

service = create_deepseek_reasoner_client()
```

**环境变量：**
- `DEEPSEEK_REASONER_API_KEY` 或 `DEEPSEEK_REASONER_API_KEYS` - API 密钥
  - 如果没有设置，会回退到 `DEEPSEEK_API_KEY`
- `DEEPSEEK_REASONER_MODEL` - 模型名称（默认从配置读取）
- `DEEPSEEK_REASONER_BASE_URL` - API 基础 URL（默认从配置读取）
- `DEEPSEEK_REASONER_MAX_TOKENS` - 最大 token 数（默认从配置读取）

**注意：** DeepSeek-Reasoner 的 `temperature` 固定为 1.0，无法修改。

### 千问（Qianwen）

```python
from panda_werewolf.services import create_qianwen_client

service = create_qianwen_client()
```

**环境变量：**
- `QIANWEN_API_KEY` 或 `QIANWEN_API_KEYS` - API 密钥
- `QIANWEN_MODEL` - 模型名称（默认从配置读取）
- `QIANWEN_BASE_URL` - API 基础 URL（默认从配置读取）
- `QIANWEN_TEMPERATURE` - 温度参数（默认从配置读取）
- `QIANWEN_MAX_TOKENS` - 最大 token 数（默认从配置读取）

## 完整示例

### 示例 1：基本使用

```python
import asyncio
from panda_werewolf.services import create_deepseek_client

async def main():
    # 创建客户端（从环境变量读取配置）
    service = create_deepseek_client()
    
    # 发送请求
    response = await service.chat_completion([
        {"role": "user", "content": "解释一下什么是狼人杀游戏"}
    ])
    
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
```

### 示例 2：使用自定义配置

```python
import os
import asyncio
from panda_werewolf.services import create_model_client

async def main():
    # 使用通用工厂函数，传入自定义配置
    service = create_model_client(
        provider="deepseek",
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
        base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
        temperature=0.8,
        max_tokens=2000
    )
    
    response = await service.chat_completion([
        {"role": "user", "content": "你好"}
    ])
    
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
```

### 示例 3：多个模型客户端

```python
import asyncio
from panda_werewolf.services import (
    create_deepseek_client,
    create_qianwen_client,
    create_deepseek_reasoner_client
)

async def main():
    # 创建多个客户端
    deepseek = create_deepseek_client()
    qianwen = create_qianwen_client()
    reasoner = create_deepseek_reasoner_client()
    
    # 并发调用
    responses = await asyncio.gather(
        deepseek.chat_completion([{"role": "user", "content": "问题1"}]),
        qianwen.chat_completion([{"role": "user", "content": "问题2"}]),
        reasoner.chat_completion([{"role": "user", "content": "问题3"}])
    )
    
    for i, response in enumerate(responses, 1):
        print(f"响应 {i}: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

## 与现有系统的兼容性

这些工厂函数与现有的 `ModelManager` 系统完全兼容。你可以：

1. **继续使用 ModelManager**（用于游戏中的玩家模型分配）
2. **使用工厂函数**（用于独立的脚本或工具）

两者可以共存，互不干扰。

## 优势

1. **简洁性**：一行代码即可创建配置好的客户端
2. **灵活性**：支持环境变量和显式参数两种方式
3. **安全性**：API Key 通过环境变量管理，不会硬编码在代码中
4. **一致性**：所有模型使用统一的接口
5. **向后兼容**：与现有的 `ModelManager` 系统完全兼容

## 错误处理

如果缺少必要的配置（如 API Key），工厂函数会抛出清晰的错误信息：

```python
try:
    service = create_deepseek_client()
except ValueError as e:
    print(f"配置错误: {e}")
    # 输出: 配置错误: 未找到 DeepSeek API Key！请设置环境变量...
```

## 最佳实践

1. **使用环境变量**：将敏感信息（如 API Key）存储在环境变量中，不要硬编码
2. **使用 .env 文件**：在开发环境中使用 `.env` 文件管理环境变量
3. **统一配置**：对于项目级别的配置，使用配置文件；对于临时或测试用途，使用工厂函数
4. **错误处理**：始终处理可能的配置错误

## 相关文档

- [API Key 配置指南](../API_KEY_SETUP.md)
- [模型扩展指南](./MODEL_EXTENSION_GUIDE.md)
- [配置系统文档](./CONFIG_SYSTEM.md)

