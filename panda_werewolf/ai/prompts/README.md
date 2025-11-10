# Prompt 模块化管理

## 目录结构（两级目录）

```
prompts/
├── __init__.py              # 统一导出接口
├── README.md               # 本文件
│
├── roles/                  # 角色相关的 prompts
│   ├── __init__.py
│   ├── role_knowledge.py   # 角色特定知识和策略模板（统一入口）
│   ├── common_prompts.py   # 通用prompt（发言、投票、遗言）
│   ├── prophet_prompts.py  # 预言家相关prompt
│   ├── werewolf_prompts.py # 狼人相关prompt（讨论、攻击、投票）
│   ├── witch_prompts.py    # 女巫相关prompt
│   ├── hunter_prompts.py   # 猎人相关prompt
│   ├── wolf_king_prompts.py # 狼王相关prompt
│   └── sheriff_prompts.py  # 警长相关prompt
│
└── core/                   # 核心功能模块
    ├── __init__.py
    ├── prompt_builder.py   # 统一入口类（已整合 v2.0 深度思维框架）
    ├── base_rules.py       # 基础游戏规则和逻辑框架
    ├── core_thinking.py    # v2.0核心思维框架
    ├── language_mastery.py # v2.0语言技巧和心理战术
    └── utils.py            # 通用工具函数
```

## 模块说明

### PromptBuilder（统一入口）

`PromptBuilder` 类提供统一的接口，整合各个角色模块的功能。

**重要**：`PromptBuilder` 已自动整合 v2.0 深度思维框架，无需配置，直接使用即可。

- **发言相关**
- `build_speech_prompt()` - 白天发言
- `build_last_words_prompt()` - 遗言

- **夜晚行动相关**
  - `build_night_action_prompt()` - 夜晚行动（狼人讨论/预言家查验等）
- `build_werewolf_final_vote_prompt()` - 狼人最终投票
- `build_witch_action_prompt()` - 女巫行动
- `build_hunter_shot_prompt()` - 猎人开枪
  - `build_wolf_king_shot_prompt()` - 狼王开枪

- **投票相关**
- `build_vote_prompt()` - 白天投票

- **警长相关**
- `build_sheriff_candidacy_prompt()` - 警长竞选决策
- `build_sheriff_campaign_speech_prompt()` - 警上竞选发言
- `build_sheriff_withdraw_prompt()` - 退水决策
- `build_sheriff_vote_prompt()` - 投票选警长
- `build_speech_order_decision_prompt()` - 决定发言顺序

### v2.0 深度思维框架（已整合）

`PromptBuilder` 自动整合以下增强内容：

- **核心思维框架**（身份认知、目标设定、策略规划）- `core_thinking.py`
- **局势感知**（场上情况分析）- `core_thinking.py`
- **语言技巧指南**（专业术语、表达技巧）- `language_mastery.py`
- **角色专属策略**（高级策略模板）- 已整合到各角色的 prompt 文件中
- **心理战术**（心理博弈技巧）- `language_mastery.py`

**角色策略分布**：
- 预言家策略 → `prophet_prompts.py` 的 `get_advanced_strategy()`
- 女巫策略 → `witch_prompts.py` 的 `get_advanced_strategy()`
- 狼王策略 → `wolf_king_prompts.py` 的 `get_advanced_strategy()`
- 猎人策略 → `hunter_prompts.py` 的 `get_advanced_strategy()`
- 狼人策略 → `werewolf_prompts.py` 的 `get_advanced_strategy()`
- 白痴/村民策略 → `common_prompts.py` 的 `get_idiot_advanced_strategy()` / `get_villager_advanced_strategy()`

这些增强内容已应用到：
- `build_speech_prompt()` - 发言prompt
- `build_night_action_prompt()` - 夜晚行动prompt
- `build_vote_prompt()` - 投票prompt

## 使用方式

```python
from panda_werewolf.ai.prompts import PromptBuilder

# 构建发言prompt（自动使用 v2.0 深度思维框架）
prompt = PromptBuilder.build_speech_prompt(
    player, game_state, speech_order, current_round_speeches
)

# 构建夜晚行动prompt
prompt = PromptBuilder.build_night_action_prompt(
    player, game_state, action_type="check"
)

# 构建投票prompt
prompt = PromptBuilder.build_vote_prompt(player, game_state)
```

**注意**：v2.0 深度思维框架已完全整合到 `PromptBuilder` 中，无需任何配置，直接使用即可。

## 固定部分与动态部分分离

每个角色的 prompt 分为两部分：

### 固定部分
- **角色知识**：角色能力、基础策略、思考引导等（不随游戏状态变化）
- **策略模板**：高级策略、语言技巧、心理战术等
- 位置：各角色文件中的 `get_thinking_guide()`, `get_advanced_strategy()` 等方法

### 动态部分
- **历史特权信息**：根据游戏历史构建的角色特定信息（如预言家的历史查验、女巫的历史救/毒、狼人的历史攻击等）
- **夜晚特权信息**：根据当前夜晚行动构建的角色特定信息
- 位置：各角色文件中的 `build_historical_privilege_info()` 和 `build_night_privilege_info()` 方法

### 动态部分方法

每个角色文件都包含以下动态信息构建方法：

- **预言家** (`prophet_prompts.py`)
  - `build_historical_privilege_info()` - 构建历史轮次中的查验信息
  - `build_night_privilege_info()` - 构建夜晚的查验信息

- **女巫** (`witch_prompts.py`)
  - `build_historical_privilege_info()` - 构建历史轮次中的救/毒信息
  - `build_night_privilege_info()` - 构建夜晚的救/毒信息

- **狼人** (`werewolf_prompts.py`)
  - `build_historical_privilege_info()` - 构建历史轮次中的队友信息和攻击信息
  - `build_night_privilege_info()` - 构建夜晚的攻击信息

**优势**：
- 每个角色的动态部分都在自己的文件中维护，而不是集中在 `common_prompts.py`
- 修改某个角色的动态信息逻辑只需编辑对应角色文件
- 代码组织更清晰，职责更明确

## 模块化优势

1. **职责清晰** - 每个文件专注单一角色的prompt构建
2. **易于维护** - 修改某个角色的prompt只需编辑对应文件
3. **可扩展** - 添加新角色只需创建新的角色模块文件
4. **可测试** - 每个模块可独立测试
5. **代码组织** - 从2205行单文件拆分为多个小文件，更易阅读
6. **动态部分分离** - 每个角色的动态信息按角色维护，而非大一统文件

## 向后兼容

通过 `PromptBuilder` 类统一接口，保持与原有代码的兼容性。所有现有代码无需修改即可继续使用。
