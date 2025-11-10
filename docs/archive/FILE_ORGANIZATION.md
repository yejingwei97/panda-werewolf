# 文件组织结构说明

## 📁 项目目录结构

```
panda_werewolf/
├── README.md                  # 主文档（快速开始）⭐
├── setup.py                   # 包配置文件
├── requirements.txt           # 依赖列表
├── .gitignore                 # Git忽略规则
│
├── scripts/                   # 启动脚本目录
│   ├── run.sh                # 主要启动脚本（推荐）
│   ├── start_game.py         # Python启动器
│   └── README.md             # 脚本使用说明
│
├── docs/                      # 项目文档目录 ⭐
│   ├── README.md             # 文档索引
│   ├── PROJECT_SUMMARY.md    # 项目完整总结
│   ├── TECHNICAL_DESIGN.md   # 技术设计文档
│   ├── GAME_FLOW_FIXES.md    # 游戏流程修复
│   ├── NEW_FEATURES.md       # 新功能说明
│   └── ROLE_EXTENSION_GUIDE.md # 角色扩展指南
│
├── ui/                        # Web UI前端目录 ⭐
│   ├── web_ui.py             # Streamlit主应用
│   └── README.md             # UI使用指南
│
├── panda_werewolf/            # 核心代码包
│   ├── ai/                   # AI模块
│   ├── core/                 # 核心模块
│   ├── models/               # 数据模型
│   ├── phases/               # 游戏阶段
│   ├── services/             # 服务层
│   └── utils/                # 工具模块
│
├── replays/                   # 游戏复盘文件
│   └── replay_*.json/txt
│
├── replay_analysis/           # 复盘分析报告
│   ├── README.md
│   └── REPLAY_ANALYSIS_*.md
│
├── logs/                      # 日志目录
│   ├── archive/              # 日志归档
│   ├── panda_error_*.log
│   └── panda_info_*.log
│
├── docs_archive/              # 文档归档（过时文档）
│
└── venv/                      # 虚拟环境（不应提交）
```

## 📄 根目录文件说明

根目录只保留**必要的核心文件**：

### 必须文件
- ✅ `README.md` - 项目主文档（Git标准，必须）
- ✅ `setup.py` - 包配置文件
- ✅ `requirements.txt` - 依赖列表
- ✅ `.gitignore` - Git忽略规则

### 工具文件
- ✅ `web_ui.py` - Web UI界面（保留在根目录便于访问）

### 其他文件
- ✅ `scripts/` - 启动脚本目录
- ✅ `docs/` - 所有详细文档目录
- ✅ `panda_werewolf/` - 核心代码包

## 📚 文档组织原则

### 根目录文档
- **只保留 README.md**：这是GitHub/GitLab等平台的标准入口文档

### docs/ 目录文档
- 所有详细文档统一放在 `docs/` 目录
- 通过 `docs/README.md` 提供文档索引
- 便于管理和查找

### 归档目录
- **`docs_archive/`** - 过时的文档和脚本
  - 已废弃的文档（内容过时）
  - 已废弃的脚本（功能重复）
  - 历史整理记录（仅供参考）
  - **注意**：这些文件仅供参考，不建议基于此进行开发
  
- **`logs/archive/`** - 历史日志文件
  - 历史游戏运行日志
  - 定期清理旧日志

## 🎯 文件查找指南

- **快速开始** → `README.md`（根目录）
- **项目总结** → `docs/PROJECT_SUMMARY.md`
- **技术细节** → `docs/TECHNICAL_DESIGN.md`
- **启动脚本** → `scripts/README.md`
- **所有文档** → `docs/README.md`

## ✅ 最佳实践

1. **保持根目录简洁**：只保留README.md和配置文件
2. **文档分类管理**：详细文档放在docs/目录
3. **及时归档**：过时文件移到归档目录
4. **定期清理**：删除不再需要的归档文件

---

返回 [项目主文档](../README.md)

