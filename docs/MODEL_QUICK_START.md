# 多模型支持 - 快速开始

## 🚀 一分钟上手

### 配置 DeepSeek API Key

```bash
# 设置环境变量
export DEEPSEEK_API_KEY=sk-2c963c0801d249848edc9ed5b4c938ae

# 运行游戏
./run.sh
```

就这么简单！系统会自动检测并使用 DeepSeek-Reasoner 模型。

## 📊 当前配置

你的 API Key: `sk-2c963c0801d249848edc9ed5b4c938ae`

系统会自动加载以下模型：
- ✅ DeepSeek Chat
- ✅ DeepSeek-Reasoner (R1推理模型)

## 🎮 游戏中的模型分配

当你运行12人局时，系统会轮询分配模型：

| 玩家 | 模型 | 特点 |
|------|------|------|
| 1, 3, 5, 7, 9, 11 | deepseek-chat | 快速响应 |
| 2, 4, 6, 8, 10, 12 | deepseek-reasoner | 深度推理 |

**推荐**：让关键角色（预言家、女巫）使用 deepseek-reasoner！

## 📚 更多信息

- 详细配置：`docs/DEEPSEEK_SETUP.md`
- 模型扩展：`docs/MODEL_EXTENSION_GUIDE.md`
- 完整总结：`MULTI_MODEL_SUPPORT_SUMMARY.md`

## ⚡ 快速测试

```bash
# 使用快速启动脚本
./quick_start_deepseek.sh
```

## 💡 提示

- DeepSeek-Reasoner 会生成详细的推理过程，游戏质量更高
- 但响应时间会比普通模型稍长
- 混合使用可以平衡速度和质量
