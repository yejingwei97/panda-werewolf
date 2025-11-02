# ⚠️ 重要：API Key 安全配置

## 🔒 安全问题说明

**已发现：** API keys 之前硬编码在代码中，并且已经提交到 GitHub。

**已处理：**
- ✅ 已修改代码，改为从环境变量读取 API keys
- ✅ 已将 .env 文件添加到 .gitignore
- ✅ 已创建 .env.example 作为配置模板

**⚠️ 您需要立即执行以下操作：**

## 🚨 紧急操作步骤

### 1. 更换所有已泄露的 API Keys（重要！）

由于 API keys 已经提交到 GitHub，任何人都可能看到并使用它们。

**请立即：**
1. 登录阿里云 DashScope 控制台
2. 删除或重新生成所有已泄露的 API keys：
   - sk-2f3f1f3b04ef4e76ad6501348e1cd5d3
   - sk-ce5c439bab084c319806015f21714a73
   - sk-2b8f6909a3154fe7932b026e10e0c532
   - sk-c818ea6ed80b44e9882fd668b2c755cd
   - sk-7a96ba155e2e400bacbdb0906a57f21e
   - sk-7c3fc2e0ff624e1fb4291e2757bf60f7
   - sk-58a8c9683e964e3e9b2704d6c2eb4b30

### 2. 配置新的 API Keys

#### 步骤1：创建 .env 文件

```bash
cd /Users/raymond/python3/panda_werewolf
cp .env.example .env
```

#### 步骤2：编辑 .env 文件

打开 `.env` 文件，填入您的新 API keys：

```bash
# 方式1：多个 keys 用逗号分隔（推荐）
QIANWEN_API_KEYS=sk-new-key-1,sk-new-key-2,sk-new-key-3,sk-new-key-4,sk-new-key-5,sk-new-key-6,sk-new-key-7

# 或者方式2：使用多个环境变量
# QIANWEN_API_KEY_0=sk-new-key-1
# QIANWEN_API_KEY_1=sk-new-key-2
# ...
```

### 3. 使用方式

#### 方式A：在 .env 文件中配置（推荐）

1. 创建 `.env` 文件（参考上面的步骤）
2. 安装 python-dotenv（如果未安装）：
   ```bash
   pip install python-dotenv
   ```
3. 在代码启动时加载环境变量（需要修改启动脚本）

#### 方式B：在命令行中设置环境变量

```bash
export QIANWEN_API_KEYS="sk-key-1,sk-key-2,sk-key-3"
python3 -m panda_werewolf
```

#### 方式C：在启动脚本中设置

修改 `run.sh`，添加环境变量加载：

```bash
# 加载 .env 文件（如果存在）
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi
```

### 4. 验证配置

运行游戏前，可以验证环境变量是否正确：

```bash
# 检查环境变量
echo $QIANWEN_API_KEYS

# 或者运行 Python 检查
python3 -c "import os; print('API Keys:', os.getenv('QIANWEN_API_KEYS', 'Not found'))"
```

## 📝 后续提交注意事项

**重要：** 
- ✅ `.env` 文件已添加到 `.gitignore`，不会被提交
- ✅ `.env.example` 是模板文件，可以提交
- ⚠️ 确保在提交前检查：`git status`，确认没有 `.env` 文件

## 🔍 检查是否还有 API keys 泄露

运行以下命令检查代码中是否还有硬编码的 API keys：

```bash
grep -r "sk-[a-zA-Z0-9]" --include="*.py" .
```

如果有发现，请立即移除并改为从环境变量读取。

## 📚 相关文件

- `.env.example` - API keys 配置模板
- `.gitignore` - 已排除 .env 文件
- `panda_werewolf/services/qianwen_service.py` - API keys 加载逻辑
