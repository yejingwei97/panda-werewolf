# 对局信息管理架构设计

## 设计目标

1. **信息安全**: 确保每个玩家只能获取符合其角色权限的信息，避免信息泄露
2. **上帝视角**: 引入上帝角色统一管理信息生成和分发
3. **玩家记忆**: 每个玩家维护独立的信息记忆库
4. **可追溯性**: 所有信息流转有明确的来源和权限验证

## 核心模块

### 1. GameInfoManager（对局信息管理模块）

**职责**:
- 作为游戏信息的中心仓库
- 存储所有游戏事件和信息
- 管理信息的权限和可见性
- 提供信息查询接口

**核心功能**:
```python
class GameInfoManager:
    def __init__(self, game_state: GameState):
        self.game_state = game_state
        self.god_role = GodRole(self)
        self.info_storage = {
            "public": [],      # 公开信息（所有人可见）
            "team": {},        # 阵营信息（同阵营可见）
            "private": {},     # 私有信息（个人可见）
            "god_view": []     # 上帝视角（仅用于复盘）
        }
    
    def add_info(self, info_type: str, content: dict, 
                 visibility: str, target_ids: List[int] = None):
        """添加信息到对应的存储层"""
        pass
    
    def get_visible_info(self, player_id: int, 
                         info_type: str = None) -> List[dict]:
        """获取玩家可见的信息（根据权限过滤）"""
        pass
    
    def query_info(self, player_id: int, 
                   query_params: dict) -> List[dict]:
        """查询特定条件的信息"""
        pass
```

### 2. GodRole（上帝角色）

**职责**:
- 生成游戏事件的描述信息
- 根据角色特性生成差异化的信息
- 分发信息到不同的可见层级
- 处理角色技能触发的特殊信息

**核心功能**:
```python
class GodRole:
    def __init__(self, info_manager: GameInfoManager):
        self.info_manager = info_manager
    
    def announce_night_result(self, night_results: dict):
        """公布夜晚结果，生成差异化信息"""
        # 为不同角色生成不同的信息
        # 例如：预言家看到验人结果，女巫看到刀口，普通人只看到死讯
        pass
    
    def generate_role_specific_info(self, player: Player, 
                                    event_type: str, 
                                    event_data: dict) -> dict:
        """为特定角色生成专属信息"""
        pass
    
    def broadcast_public_event(self, event: dict):
        """广播公开事件（所有人可见）"""
        pass
    
    def send_private_info(self, player_id: int, info: dict):
        """发送私有信息给特定玩家"""
        pass
    
    def send_team_info(self, team: Team, info: dict):
        """发送阵营信息（同阵营可见）"""
        pass
```

### 3. PlayerMemory（玩家记忆）

**职责**:
- 存储玩家自己的观察和分析
- 维护信息的时间线
- 提供信息检索和摘要
- 支持AI推理使用

**核心功能**:
```python
class PlayerMemory:
    def __init__(self, player: Player, info_manager: GameInfoManager):
        self.player = player
        self.info_manager = info_manager
        self.memory = {
            "events": [],           # 事件时间线
            "observations": [],     # 观察记录
            "analysis": {},         # 分析推理
            "suspicions": {},       # 怀疑列表
            "trust": {},           # 信任列表
            "role_claims": {},      # 身份声明记录
            "voting_history": [],   # 投票历史
            "speech_history": []    # 发言历史
        }
    
    def pull_latest_info(self):
        """从信息管理器拉取最新可见信息"""
        visible_info = self.info_manager.get_visible_info(
            self.player.player_id
        )
        self.update_memory(visible_info)
    
    def add_observation(self, observation: dict):
        """添加观察记录"""
        pass
    
    def update_analysis(self, target_id: int, analysis: dict):
        """更新对某玩家的分析"""
        pass
    
    def get_context_for_decision(self, decision_type: str) -> dict:
        """获取用于决策的上下文信息"""
        pass
    
    def get_summary(self, rounds: int = None) -> str:
        """获取记忆摘要（用于生成prompt）"""
        pass
```

### 4. InfoPermission（信息权限）

**职责**:
- 定义信息可见性规则
- 验证信息访问权限
- 管理特殊角色的信息权限

**核心定义**:
```python
class InfoVisibility(Enum):
    """信息可见性级别"""
    PUBLIC = "public"           # 所有人可见
    TEAM_WEREWOLF = "team_werewolf"  # 狼人阵营可见
    TEAM_GOOD = "team_good"     # 好人阵营可见（仅特定情况）
    ROLE_SPECIFIC = "role_specific"  # 特定角色可见
    PRIVATE = "private"         # 仅个人可见
    GOD_ONLY = "god_only"       # 仅上帝视角（复盘用）

class InfoPermission:
    @staticmethod
    def can_access(player: Player, info: dict) -> bool:
        """检查玩家是否有权限访问某信息"""
        visibility = info.get("visibility")
        
        if visibility == InfoVisibility.PUBLIC:
            return True
        
        if visibility == InfoVisibility.TEAM_WEREWOLF:
            return player.role.team == Team.EVIL
        
        if visibility == InfoVisibility.ROLE_SPECIFIC:
            return player.role.name in info.get("allowed_roles", [])
        
        if visibility == InfoVisibility.PRIVATE:
            return player.player_id in info.get("target_ids", [])
        
        if visibility == InfoVisibility.GOD_ONLY:
            return False
        
        return False
    
    @staticmethod
    def filter_info_list(player: Player, info_list: List[dict]) -> List[dict]:
        """过滤信息列表，只返回玩家有权限访问的信息"""
        return [
            info for info in info_list 
            if InfoPermission.can_access(player, info)
        ]
```

## 信息流转流程

### 夜晚阶段信息流

```
1. 狼人行动
   ├─ 狼人AI → PlayerMemory.get_context_for_decision("attack")
   ├─ 狼人AI → GameEngine: 做出决策
   └─ GameEngine → GodRole.announce_night_result()
       ├─ GodRole → GameInfoManager.add_info(
       │     type="werewolf_attack",
       │     visibility=GOD_ONLY,  # 刀口信息仅上帝知道
       │     content={target_id: X}
       │   )
       └─ GodRole → GameInfoManager.add_info(
             type="werewolf_discussion",
             visibility=TEAM_WEREWOLF,  # 狼人讨论记录
             content={...}
           )

2. 预言家验人
   ├─ 预言家AI → PlayerMemory.get_context_for_decision("check")
   ├─ 预言家AI → GameEngine: 选择验人目标
   └─ GameEngine → GodRole.send_private_info(
           player_id=预言家ID,
           info={
               type="seer_result",
               target_id: X,
               result: "好人/狼人",
               visibility: PRIVATE
           }
       )
       └─ 预言家的PlayerMemory自动pull到此信息

3. 女巫行动
   ├─ GodRole → 女巫PlayerMemory: 发送刀口信息
   │     (visibility=ROLE_SPECIFIC, allowed_roles=["女巫"])
   ├─ 女巫AI → PlayerMemory.get_context_for_decision("witch_action")
   │     （包含刀口信息）
   └─ 女巫AI → GameEngine: 决策是否救人/毒人
```

### 白天阶段信息流

```
1. 天亮公布结果
   └─ GodRole.announce_night_result()
       ├─ 生成公开信息: "X号玩家死亡"
       │   └─ GameInfoManager.add_info(
       │         type="death_announcement",
       │         visibility=PUBLIC,
       │         content={死亡玩家列表}
       │       )
       ├─ 生成上帝视角: 完整的夜晚行动记录
       │   └─ GameInfoManager.add_info(
       │         type="night_complete_record",
       │         visibility=GOD_ONLY,
       │         content={所有夜晚行动细节}
       │       )
       └─ 所有玩家的PlayerMemory自动pull更新

2. 玩家发言
   ├─ 玩家AI → PlayerMemory.get_context_for_decision("speech")
   ├─ 玩家AI → 生成发言
   └─ GameEngine → GodRole.broadcast_public_event({
           type: "speech",
           player_id: X,
           content: "发言内容",
           visibility: PUBLIC
       })
       └─ 所有其他玩家的PlayerMemory自动pull更新
```

## 数据结构设计

### 信息对象结构

```python
class GameInfo:
    """标准化的游戏信息对象"""
    def __init__(self):
        self.info_id: str           # 唯一标识
        self.round_number: int      # 轮次
        self.phase: str             # 阶段（night/day/voting）
        self.info_type: str         # 信息类型
        self.timestamp: float       # 时间戳
        self.visibility: InfoVisibility  # 可见性
        self.source: str            # 信息来源（god/player/system）
        self.target_ids: List[int]  # 目标玩家ID（用于PRIVATE）
        self.allowed_roles: List[str]  # 允许的角色（用于ROLE_SPECIFIC）
        self.content: dict          # 实际内容
        self.metadata: dict         # 元数据
```

### 常见信息类型

```python
INFO_TYPES = {
    # 公开信息
    "death_announcement": {
        "visibility": InfoVisibility.PUBLIC,
        "content": {"player_ids": [int], "death_type": str}
    },
    "speech": {
        "visibility": InfoVisibility.PUBLIC,
        "content": {"player_id": int, "speech": str}
    },
    "vote": {
        "visibility": InfoVisibility.PUBLIC,
        "content": {"voter_id": int, "target_id": int}
    },
    
    # 阵营信息
    "werewolf_discussion": {
        "visibility": InfoVisibility.TEAM_WEREWOLF,
        "content": {"discussion": str, "votes": dict}
    },
    
    # 角色专属信息
    "seer_result": {
        "visibility": InfoVisibility.ROLE_SPECIFIC,
        "allowed_roles": ["预言家"],
        "content": {"target_id": int, "result": str}
    },
    "witch_death_info": {
        "visibility": InfoVisibility.ROLE_SPECIFIC,
        "allowed_roles": ["女巫"],
        "content": {"target_id": int, "death_type": str}
    },
    
    # 上帝视角
    "night_complete_record": {
        "visibility": InfoVisibility.GOD_ONLY,
        "content": {"all_actions": dict}
    }
}
```

## 实施步骤

### Phase 1: 基础架构
1. 创建 `GameInfoManager` 类
2. 创建 `GodRole` 类
3. 创建 `InfoPermission` 和相关枚举
4. 单元测试：信息存储和权限验证

### Phase 2: 玩家记忆
1. 创建 `PlayerMemory` 类
2. 集成到 `AIPlayer` 中
3. 实现信息拉取机制
4. 测试：玩家记忆的更新和查询

### Phase 3: 信息流重构
1. 重构 `NightPhase`，使用 `GodRole` 分发信息
2. 重构 `DayPhase`，使用 `GodRole` 广播信息
3. 重构 `VotingPhase`，统一信息流
4. 测试：完整游戏流程的信息流转

### Phase 4: AI集成
1. 修改 `PromptBuilder`，使用 `PlayerMemory` 生成上下文
2. 修改 `AIPlayer`，所有信息获取通过 `PlayerMemory`
3. 确保AI决策不能访问超权限信息
4. 测试：AI决策的信息隔离

### Phase 5: 复盘和调试
1. 在 `GameReplaySaver` 中记录完整的上帝视角
2. 添加信息流追踪功能（调试用）
3. Web UI 支持分视角查看
4. 测试：复盘的完整性和准确性

## 优势

1. **信息安全**: 通过权限系统确保信息不会泄露
2. **清晰架构**: 信息流向明确，易于维护和调试
3. **扩展性强**: 新增角色只需定义其信息权限
4. **可追溯**: 所有信息都有来源和流转记录
5. **AI友好**: PlayerMemory 提供结构化的上下文
6. **调试方便**: 可以追踪每个玩家看到的信息
7. **复盘完整**: 上帝视角记录所有信息用于分析

## 示例代码

### 使用示例

```python
# 在GameEngine中初始化
class GameEngine:
    def __init__(self, num_players: int = 12):
        self.num_players = num_players
        self.players: List[Player] = []
        self.game_state: GameState = None
        self.info_manager: GameInfoManager = None  # 新增
        self.ai_players: Dict[int, AIPlayer] = {}
    
    def initialize_game(self):
        # ... 创建玩家和游戏状态 ...
        
        # 初始化信息管理器
        self.info_manager = GameInfoManager(self.game_state)
        
        # 创建AI玩家（带记忆）
        for player in self.players:
            memory = PlayerMemory(player, self.info_manager)
            self.ai_players[player.player_id] = AIPlayer(player, memory)

# 在NightPhase中使用
class NightPhase:
    async def execute(self):
        # 狼人行动
        for werewolf in werewolves:
            ai_player = self.ai_players[werewolf.player_id]
            # AI通过自己的memory获取上下文
            target = await ai_player.make_decision("attack")
        
        # 处理夜晚结果
        night_results = self._process_night_actions()
        
        # 通过GodRole分发信息
        self.info_manager.god_role.announce_night_result(night_results)
        
        # 所有玩家的memory自动更新
        for ai_player in self.ai_players.values():
            ai_player.memory.pull_latest_info()

# AI玩家使用memory
class AIPlayer:
    async def generate_speech(self, speech_order: int):
        # 从自己的memory获取上下文（已经过权限过滤）
        context = self.memory.get_context_for_decision("speech")
        
        # 生成prompt
        prompt = PromptBuilder.build_speech_prompt_v2(
            player=self.player,
            context=context,  # 使用过滤后的上下文
            speech_order=speech_order
        )
        
        # 调用LLM生成发言
        speech = await self.llm_service.generate_text(prompt)
        return speech
```

## 注意事项

1. **性能考虑**: 信息过滤可能影响性能，需要优化查询
2. **内存管理**: 长时间游戏需要考虑memory的大小控制
3. **调试模式**: 开发时可以添加"上帝模式"查看所有信息
4. **向后兼容**: 逐步迁移现有代码，确保不影响现有功能

## 未来扩展

1. **信息加密**: 对敏感信息进行加密存储
2. **信息审计**: 记录所有信息访问日志
3. **动态权限**: 支持游戏过程中权限的动态变化（如玩家死亡后视角变化）
4. **信息推理**: AI基于memory进行更复杂的推理
5. **多模态信息**: 支持图表、语音等多种信息形式

---

## 总结

这个新架构通过引入"对局信息管理模块"、"上帝角色"和"玩家记忆"三个核心组件，实现了：

1. **信息隔离**: 每个角色只能看到应该看到的信息
2. **中心化管理**: 所有信息由上帝角色统一生成和分发
3. **结构化存储**: 玩家memory提供清晰的信息组织
4. **可追溯性**: 完整的信息流转记录用于调试和复盘

这为游戏提供了更安全、更清晰、更易扩展的架构基础。

