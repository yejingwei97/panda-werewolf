# 新增功能说明

## 1. ✅ 9人局狼人数量调整为3个

### 修改内容
- **文件**: `panda_werewolf/core/game_engine.py`
- **变更**: 9人局配置从 `2狼人+1预言家+6村民` 改为 `3狼人+1预言家+5村民`

### 当前配置
```
9人局角色分配（随机打乱前）：
- 3个狼人
- 1个预言家
- 5个村民
```

---

## 2. ✅ 警长竞选环节

### 功能描述
- 在第一轮游戏开始前，玩家可以选择是否竞选警长
- 所有玩家投票选举警长
- 警长拥有**1.5票**的投票权（在投票时算作1.5票）

### 实现文件

#### `panda_werewolf/phases/sheriff_phase.py`
- **SheriffPhase类**: 处理警长竞选流程
- **execute()方法**: 
  1. 收集竞选意愿
  2. 进行投票选举
  3. 确定警长并记录

#### `panda_werewolf/ai/ai_player.py`
- **decide_sheriff_candidacy()**: AI决定是否竞选警长
- **vote_for_sheriff()**: AI投票选警长

#### `panda_werewolf/ai/prompt_builder.py`
- **build_sheriff_candidacy_prompt()**: 构建竞选提示词
- **build_sheriff_vote_prompt()**: 构建投票提示词

#### `panda_werewolf/phases/voting_phase.py`
- 修改投票统计逻辑，支持警长的1.5票

#### `panda_werewolf/models/player.py`
- 添加 `is_sheriff` 属性

#### `panda_werewolf/core/game_state.py`
- 添加 `sheriff_id` 和 `sheriff_election_done` 属性

### 游戏流程
```
初始化游戏
    ↓
警长竞选阶段（新增）
    ├── 玩家决定是否竞选
    ├── 收集候选人
    └── 投票选举警长
    ↓
第一轮夜晚
    ↓
第一轮白天
    ↓
...
```

### 警长效果
- 警长在投票时拥有1.5票
- 如果警长投票给某玩家，该玩家额外获得0.5票
- 警长身份会显示在玩家信息中

---

## 3. ✅ 游戏复盘保存功能

### 功能描述
游戏结束后自动保存复盘信息，包括：
- JSON格式（结构化数据）
- 文本格式（人类可读）

### 实现文件

#### `panda_werewolf/utils/game_replay.py`
- **GameReplaySaver类**: 负责保存复盘
- **save_replay()**: 保存JSON格式复盘
- **save_replay_text()**: 保存文本格式复盘

### 保存内容

#### JSON格式包含：
- 游戏基本信息（玩家数、轮次数、结果、警长）
- 玩家信息（身份、状态、发言数、投票数）
- 按轮次组织的事件
- 完整游戏历史

#### 文本格式包含：
- 游戏基本信息
- 玩家身份（复盘可见，包括真实身份）
- 按轮次输出所有事件
- 最终结果

### 保存位置
- **目录**: `panda_werewolf/replays/`
- **文件名格式**: `replay_YYYYMMDD_HHMMSS.json` / `.txt`

### 示例输出
```
游戏复盘已保存：
  JSON格式: /path/to/replays/replay_20241102_123456.json
  文本格式: /path/to/replays/replay_20241102_123456.txt
```

---

## 文件修改清单

### 新增文件
1. `panda_werewolf/phases/sheriff_phase.py` - 警长竞选阶段
2. `panda_werewolf/utils/game_replay.py` - 复盘保存工具

### 修改文件
1. `panda_werewolf/core/game_engine.py` - 添加警长竞选和复盘保存
2. `panda_werewolf/models/player.py` - 添加is_sheriff属性
3. `panda_werewolf/core/game_state.py` - 添加警长相关状态
4. `panda_werewolf/ai/ai_player.py` - 添加警长相关决策方法
5. `panda_werewolf/ai/prompt_builder.py` - 添加警长相关提示词
6. `panda_werewolf/phases/voting_phase.py` - 支持警长1.5票
7. `panda_werewolf/utils/formatter.py` - 显示警长信息

---

## 测试建议

### 测试警长竞选
1. 运行游戏，观察是否有玩家竞选
2. 检查是否成功选出警长
3. 验证警长的1.5票是否正确生效

### 测试复盘保存
1. 运行完整游戏
2. 检查 `replays/` 目录是否生成文件
3. 验证JSON和文本文件内容是否完整

---

## 注意事项

1. **警长竞选**: 如果无人竞选，会随机选择一名玩家作为警长（简化处理）
2. **警长投票**: 警长投票时计算为1.5票，在投票结果中会显示
3. **复盘保存**: 如果保存失败，会在日志中记录错误但不影响游戏流程
4. **复盘目录**: 首次运行会自动创建 `replays/` 目录

