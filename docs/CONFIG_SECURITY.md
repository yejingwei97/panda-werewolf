# 配置安全说明

## 🔒 安全原则

**所有配置信息只在本地读写，不会上传到 GitHub。**

## ✅ 已保护的文件

以下文件已被 `.gitignore` 忽略，不会被提交到 Git：

- `.env` - 本地配置文件（包含 API Keys）
- `.env.local` - 本地环境配置
- `.env.*.local` - 其他本地环境配置
- `config.local.*` - 本地配置文件
- `secrets.yaml` / `secrets.yml` - 密钥文件
- `*.key` / `*.pem` / `*.p12` - 密钥文件
- `config.local.py` / `local_config.py` - 本地配置脚本

## 📝 可以提交的文件

以下文件**不包含敏感信息**，可以安全提交：

- `.env.example` - 配置模板文件（不包含真实 API Keys）
- `panda_werewolf/config.py` - 统一配置管理器（只读取配置，不包含敏感信息）

## 🛡️ 配置加载机制

`panda_werewolf/config.py` 的工作方式：

1. **只读取配置**：从环境变量或 `.env` 文件读取配置
2. **不存储敏感信息**：代码中不包含任何 API Keys 或密码
3. **本地使用**：配置只在本地环境生效

## ⚠️ 安全提醒

### 不要提交的内容

- ❌ `.env` 文件
- ❌ 包含真实 API Keys 的文件
- ❌ 包含密码或令牌的文件
- ❌ 本地测试配置文件

### 提交前检查

在提交代码前，请运行：

```bash
# 检查是否有敏感文件被跟踪
git status | grep -E "\.env$|config\.local|secrets"

# 检查是否有硬编码的 API Keys
grep -r "sk-[a-zA-Z0-9]" --include="*.py" --include="*.md" . | grep -v ".env.example"
```

### 如果误提交了敏感信息

如果误将敏感信息提交到 Git：

1. **立即删除**：从 Git 历史中删除敏感文件
2. **更换密钥**：在服务商控制台删除并重新生成 API Keys
3. **检查泄露**：检查是否有其他人克隆了仓库

## 📚 相关文档

- [统一配置说明](UNIFIED_CONFIG.md) - 配置系统使用指南
- [API Key 配置指南](../API_KEY_SETUP.md) - API Keys 配置方法

