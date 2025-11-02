# VS Code 自动环境配置

本项目已配置为在 VS Code 中**自动激活虚拟环境**。

## 已配置的功能

1. **自动选择 Python 解释器**：打开项目时自动使用 `venv/bin/python3`
2. **终端自动激活**：在 VS Code 终端中自动激活虚拟环境
3. **自动设置 PYTHONPATH**：自动包含项目依赖路径
4. **调试配置**：可按 `F5` 直接运行游戏

## 如何使用

### 方法1：使用 VS Code 终端（推荐）
1. 打开项目文件夹
2. 按 `` Ctrl+` `` 打开终端
3. 终端会自动激活虚拟环境（提示符会显示 `(venv)`）
4. 直接运行：`python3 -m panda_werewolf`

### 方法2：使用启动脚本
在终端中执行：
```bash
./run.sh
```

### 方法3：使用调试功能
1. 按 `F5` 或点击"运行和调试"
2. 选择"运行游戏"配置
3. 游戏会自动启动

## 注意事项

- 首次打开项目时，VS Code 可能会提示选择 Python 解释器
- 如果提示，请选择 `./venv/bin/python3`
- 如果虚拟环境不存在，运行 `./run.sh` 会自动创建

## 验证环境

打开终端后，如果看到提示符前有 `(venv)`，说明环境已激活：
```bash
(venv) user@hostname panda_werewolf %
```

或者运行：
```bash
which python3
# 应该显示：/Users/raymond/python3/panda_werewolf/venv/bin/python3
```
