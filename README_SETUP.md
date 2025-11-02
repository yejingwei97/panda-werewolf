# 环境自动配置说明

本项目已配置为**自动激活虚拟环境**，下次打开项目时无需手动操作。

## 自动激活方式

### 1. VS Code 用户（推荐）

1. **打开项目文件夹**：直接在 VS Code 中打开 `panda_werewolf` 文件夹
2. **自动激活**：VS Code 会自动：
   - 使用项目虚拟环境作为 Python 解释器
   - 在集成终端中自动激活虚拟环境
   - 配置正确的 PYTHONPATH

3. **运行游戏**：
   - 方法1：按 `F5` 或点击"运行和调试"运行游戏
   - 方法2：打开终端（`` Ctrl+` ``），输入 `python3 -m panda_werewolf`
   - 方法3：在终端执行 `./run.sh`

### 2. 终端用户

在项目根目录执行：

```bash
./run.sh
```

或

```bash
bash run.sh
```

脚本会自动：
- 检查并创建虚拟环境（如果不存在）
- 激活虚拟环境
- 安装依赖（如果需要）
- 设置 PYTHONPATH
- 运行游戏

### 3. 手动激活（可选）

如果需要手动激活虚拟环境：

```bash
source venv/bin/activate
export PYTHONPATH=/Users/raymond/python3/panda_factor/panda_common:/Users/raymond/python3/panda_factor/panda_llm:$PYTHONPATH
python3 -m panda_werewolf
```

## 配置文件说明

- **`.vscode/settings.json`**：VS Code 配置，自动使用虚拟环境和激活终端
- **`.vscode/launch.json`**：VS Code 调试配置，可直接按 F5 运行游戏
- **`.python-version`**：Python 版本标识文件
- **`run.sh`**：一键启动脚本

## 注意事项

- 首次打开项目时，VS Code 可能会提示选择 Python 解释器，选择 `./venv/bin/python3` 即可
- 如果虚拟环境不存在，`run.sh` 会自动创建
- 如果依赖缺失，脚本会自动安装

## 验证环境

运行以下命令验证环境是否正确：

```bash
source venv/bin/activate
python -c "import panda_werewolf; print('环境配置正确！')"
```
