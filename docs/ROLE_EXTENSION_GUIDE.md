# 角色扩展指南

本文档说明如何添加新的角色到游戏中。

## 角色系统架构

### 1. 角色定义 (`panda_werewolf/models/role.py`)

在 `ROLES` 字典中添加新角色：

```python
ROLES = {
    # ... 现有角色 ...
    "new_role": Role(
        name="新角色名",
        team=Team.GOOD,  # 或 Team.EVIL
        night_action=True,  # 是否有夜晚行动
        description="角色描述",
        win_condition="胜利条件"
    )
}
```

### 2. 玩家属性扩展 (`panda_werewolf/models/player.py`)

如果新角色有特殊属性，在 `Player` 类中添加：

```python
class Player:
    def __init__(self, ...):
        # ... 现有属性 ...
        # 新角色特殊属性
        self.new_role_attribute: bool = False
```

### 3. 游戏配置 (`panda_werewolf/core/game_engine.py`)

在 `_assign_roles()` 方法中添加新角色到配置：

```python
if self.num_players == 12:
    roles = [
        # ... 现有角色 ...
        get_role("new_role"),  # 新角色
    ]
```

### 4. 夜晚行动 (`panda_werewolf/phases/night_phase.py`)

如果角色有夜晚行动，在 `NightPhase.execute()` 中添加处理逻辑：

```python
# 新角色夜晚行动
new_roles = [p for p in self.game_state.alive_players 
             if p.role.name == "新角色名"]
if new_roles:
    new_role_player = new_roles[0]
    # 处理夜晚行动...
```

### 5. 投票/死亡处理 (`panda_werewolf/phases/voting_phase.py`)

如果角色有特殊死亡处理（如白痴、猎人），在投票阶段添加：

```python
if eliminated.role.name == "新角色名":
    # 特殊处理逻辑
    pass
```

### 6. AI提示词 (`panda_werewolf/ai/prompt_builder.py`)

确保提示词中包含新角色的能力描述（已在 `Role.description` 中定义）。

### 7. 复盘显示 (`panda_werewolf/utils/game_replay.py`)

如果新角色有特殊事件，在复盘文件中添加显示逻辑。

## 扩展示例：添加"守卫"角色

### 步骤1: 定义角色

```python
# panda_werewolf/models/role.py
"guard": Role(
    name="守卫",
    team=Team.GOOD,
    night_action=True,
    description="每晚可以守护一名玩家（不能连续两晚守护同一人），被守护的玩家不会被狼人攻击",
    win_condition="所有狼人被淘汰"
)
```

### 步骤2: 添加玩家属性

```python
# panda_werewolf/models/player.py
self.guarded_player_id: Optional[int] = None  # 守卫专用：守护的玩家ID
self.last_guarded_player_id: Optional[int] = None  # 守卫专用：上一晚守护的玩家ID
```

### 步骤3: 实现夜晚行动

```python
# panda_werewolf/phases/night_phase.py
# 守卫守护（在狼人攻击之后）
guards = [p for p in self.game_state.alive_players 
          if p.role.name == "守卫"]
if guards:
    guard = guards[0]
    ai_player = self.ai_players[guard.player_id]
    guard_target = await ai_player.make_guard_action(
        self.game_state, guard.last_guarded_player_id
    )
    # 处理守护逻辑...
```

## 扩展示例：添加"白狼王"角色（功能性狼人）

### 步骤1: 定义角色

```python
"white_wolf_king": Role(
    name="白狼王",
    team=Team.EVIL,
    night_action=True,
    description="狼人阵营，可以自爆带走一名玩家（自爆后立即出局，被带走的玩家也出局）",
    win_condition="狼人数量 >= 好人数量"
)
```

### 步骤2: 实现自爆能力

```python
# 在投票阶段或白天阶段添加自爆处理
if player.role.name == "白狼王":
    # 处理自爆逻辑
    pass
```

## 注意事项

1. **角色唯一性**: 某些角色应该只有一个（如预言家、女巫），某些可以有多个（如村民）
2. **平衡性**: 添加新角色时要考虑游戏平衡
3. **测试**: 添加新角色后要充分测试其特殊能力
4. **文档**: 更新相关文档说明新角色的作用

## 当前支持的角色

- **好人阵营**:
  - 村民 (villager)
  - 预言家 (seer)
  - 女巫 (witch)
  - 猎人 (hunter)
  - 白痴 (idiot)

- **狼人阵营**:
  - 狼人 (werewolf)

## 未来可扩展的角色

- **好人阵营**:
  - 守卫 (guard)
  - 骑士 (knight)
  - 长老 (elder)
  - 替罪羊 (scapegoat)

- **狼人阵营**:
  - 白狼王 (white_wolf_king)
  - 狼美人 (beautiful_wolf)
  - 隐狼 (hidden_wolf)

