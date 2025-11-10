# 游戏规则引擎改造总结 v1.2

## 改造日期
2025-11-09

## 改造目标
根据"预女猎白+狼王 (12人局) 游戏流程规范 v1.2"对游戏引擎进行改造，支持新的游戏规则和角色配置。

---

## 核心改造内容

### 1. 角色系统改造

#### 1.1 新增狼王角色 (`models/role.py`)
```python
"wolf_king": Role(
    name="狼王",
    team=Team.EVIL,
    night_action=True,
    description="拥有狼人所有能力，被投票放逐或被猎人开枪时可以开枪带走一名玩家（被女巫毒杀不能开枪）",
    win_condition="狼人数量 >= 好人数量"
)
```

#### 1.2 更新Player模型 (`models/player.py`)
新增属性：
- `antidote_used_on_self`: 女巫是否已对自己使用过解药（首夜后不可自救）
- `idiot_can_speak`: 白痴是否保留发言权（翻牌后失去投票权但保留发言权）
- `hunter_shot_used`: 猎人是否已使用开枪技能
- `wolf_king_shot_used`: 狼王是否已使用开枪技能
- `is_suicide`: 是否是自爆（自爆的狼王不能开枪）

### 2. 游戏板型配置系统 (`config.py`)

#### 2.1 新增BoardConfig类
支持可插拔的游戏板型配置：
```python
@dataclass
class BoardConfig:
    board_name: str  # 板型名称
    total_players: int  # 总玩家数
    good_count: int  # 好人数量
    evil_count: int  # 狼人数量
    roles: Dict[str, int]  # 角色配置
```

#### 2.2 预定义游戏板型
- **预女猎白+狼王** (12人局)：1狼王 + 3普通狼人 + 1预言家 + 1女巫 + 1猎人 + 1白痴 + 4平民
- **标准9人局**：3狼人 + 1预言家 + 1女巫 + 1猎人 + 3平民

### 3. 游戏引擎改造 (`core/game_engine.py`)

#### 3.1 支持板型配置
```python
def __init__(self, num_players: int = 12, board_name: Optional[str] = None):
    # 支持通过board_name选择预定义板型
    if board_name and board_name in BOARD_CONFIGS:
        self.board_config = BOARD_CONFIGS[board_name]
```

#### 3.2 灵活的角色分配
使用BoardConfig进行角色分配，保持扩展性。

### 4. 游戏流程调整

#### 4.1 第一天流程顺序 (`core/game_engine.py`)
按规范v1.2调整为：
1. 警长竞选
2. 公布死讯
3. 遗言阶段（首夜死亡）
4. 发言阶段
5. 投票阶段

#### 4.2 遗言规则 (`phases/last_words_phase.py`)
- ✅ 首夜被狼人击杀（且未被救）有遗言
- ✅ 每个被放逐的玩家有遗言
- ✅ 被女巫毒杀无遗言
- ✅ 后续夜晚死亡无遗言

### 5. 特殊技能实现

#### 5.1 狼王开枪 (`phases/voting_phase.py`)
- ✅ 被投票放逐时可开枪
- ✅ 被猎人开枪时可开枪
- ✅ 被女巫毒杀不能开枪
- ⚠️ 自爆后不能开枪（需AI决策支持）

#### 5.2 猎人开枪 (`phases/voting_phase.py`)
- ✅ 被投票放逐时可开枪
- ✅ 夜间被狼人击杀可开枪
- ✅ 被女巫毒杀不能开枪
- ✅ 支持连锁开枪（猎人射中狼王，狼王再开枪）

#### 5.3 白痴翻牌 (`phases/voting_phase.py`)
- ✅ 被投票放逐时翻牌免死
- ✅ 失去投票权但保留发言权
- ✅ 夜间死亡则正常出局

#### 5.4 女巫规则 (`phases/night_phase.py`)
- ✅ 首夜被刀可自救
- ✅ 之后不可自救
- ✅ 使用解药后不再得知刀口
- ✅ 每晚最多使用一瓶药

### 6. 游戏结束条件 (`core/game_state.py`)

#### 6.1 好人胜利
- ✅ 所有狼人（包括狼王）出局

#### 6.2 狼人胜利
- ✅ 所有神职（预、女、猎、白）出局
- ✅ 所有平民出局
- ✅ 屠边成功（狼人数量 >= 好人数量）

---

## 架构扩展性设计

### 1. 可插拔角色系统
通过`BoardConfig`支持自定义板型：
```python
custom_board = BoardConfig(
    board_name="自定义板型",
    total_players=15,
    good_count=11,
    evil_count=4,
    roles={
        "wolf_king": 1,
        "werewolf": 3,
        "seer": 1,
        "witch": 1,
        "hunter": 1,
        "idiot": 1,
        "guard": 1,  # 可扩展新角色
        "villager": 6
    }
)
```

### 2. 可扩展人数
只需添加新的`BoardConfig`即可支持不同人数局。

### 3. 模块化设计
- 角色定义：`models/role.py`
- 游戏状态：`core/game_state.py`
- 阶段处理：`phases/`目录
- 配置管理：`config.py`

---

## 待完善功能

### ⚠️ 自爆机制
**状态**: 基础框架已预留，完整实现需要进一步开发

**已完成**:
- ✅ Player模型中添加了`is_suicide`标记
- ✅ 狼王开枪逻辑中检测自爆状态（自爆不能开枪）
- ✅ AI决策层预留了接口结构

**规则要求**:
- 狼人可以在白天任意阶段自爆
- 自爆后立即终止当前阶段，进入黑夜
- 自爆玩家无遗言
- 如果自爆发生在警长竞选阶段，则本局没有警长
- 自爆狼王不能开枪

**需要进一步完善的工作**:
1. 在`ai_player.py`中实现自爆决策方法
2. 在各个阶段（警长竞选、发言、投票）中添加自爆检测
3. 实现自爆后的流程控制逻辑（立即跳转到夜晚阶段）
4. 添加自爆的提示词（PromptBuilder）
5. 测试自爆对游戏流程的影响

**建议实现时机**: 
当前版本的核心功能已完成，自爆机制可作为增强功能在后续版本中实现。

---

## 使用方式

### 启动游戏（使用新板型）
```python
from panda_werewolf.core.game_engine import GameEngine

# 方式1：指定板型名称
engine = GameEngine(board_name="预女猎白+狼王")
await engine.run_game()

# 方式2：默认12人局自动使用新板型
engine = GameEngine(num_players=12)
await engine.run_game()

# 方式3：使用9人局
engine = GameEngine(num_players=9)
await engine.run_game()
```

---

## 测试建议

### 1. 角色技能测试
- [ ] 狼王被投票放逐后开枪
- [ ] 狼王被猎人射中后开枪
- [ ] 狼王被女巫毒死不能开枪
- [ ] 白痴被投票后翻牌保留发言权
- [ ] 女巫首夜自救功能
- [ ] 女巫使用解药后不得知刀口

### 2. 游戏结束判定测试
- [ ] 所有狼人出局时好人胜利
- [ ] 所有神职出局时狼人胜利
- [ ] 所有平民出局时狼人胜利
- [ ] 狼人数量达到好人数量时狼人胜利

### 3. 流程测试
- [ ] 第一天：警长竞选->死讯->遗言->发言->投票
- [ ] 首夜死亡有遗言
- [ ] 被毒死无遗言

---

## 版本信息

- **规范版本**: v1.2
- **实现版本**: v1.0
- **最后更新**: 2025-11-09
- **状态**: ✅ 核心功能已完成，⚠️ 自爆机制待AI支持

---

## 文件变更清单

### 修改的文件
1. `panda_werewolf/models/role.py` - 新增狼王角色
2. `panda_werewolf/models/player.py` - 新增角色特殊属性
3. `panda_werewolf/config.py` - 新增BoardConfig和板型配置
4. `panda_werewolf/core/game_engine.py` - 支持板型配置和流程调整
5. `panda_werewolf/core/game_state.py` - 更新游戏结束判定
6. `panda_werewolf/phases/night_phase.py` - 更新女巫逻辑
7. `panda_werewolf/phases/day_phase.py` - 修复白痴发言权
8. `panda_werewolf/phases/voting_phase.py` - 实现狼王开枪和白痴翻牌
9. `panda_werewolf/phases/last_words_phase.py` - 完善遗言规则

### 新增的文件
- `docs/GAME_RULES_UPDATE_V1.2.md` - 本文档

---

## 后续扩展指南

### 添加新角色
1. 在`models/role.py`的`ROLES`字典中定义新角色
2. 如有特殊属性，在`models/player.py`中添加
3. 在相应的`phases/`文件中实现技能逻辑
4. 在`config.py`的`BOARD_CONFIGS`中配置新板型

### 添加新板型
```python
BOARD_CONFIGS["新板型名称"] = BoardConfig(
    board_name="新板型名称",
    total_players=玩家数,
    good_count=好人数,
    evil_count=狼人数,
    roles={角色配置}
)
```

---

## 注意事项

1. **AI决策接口**: 狼王开枪、猎人开枪等功能需要在`ai_player.py`中实现相应的决策方法
2. **遗言系统**: 仅首夜死亡和投票死亡有遗言，其他情况无遗言
3. **白痴发言权**: 白痴翻牌后失去投票权但保留发言权
4. **女巫自救**: 只有首夜可以自救，之后不可自救
5. **连锁开枪**: 猎人射中狼王时，狼王可以再开枪

---

## 联系与反馈

如有问题或建议，请参考：
- 规范文档：游戏流程规范 v1.2
- 技术文档：`docs/TECHNICAL_DESIGN.md`
- 角色扩展指南：`docs/ROLE_EXTENSION_GUIDE.md`

