# Prompt架构设计

## 问题根源

### ❌ 当前的问题
- 发现一个bug就加一条规则
- Prompt变得越来越长、越来越碎片化
- 像在打补丁而不是建立系统
- 治标不治本

### ✅ 应该的设计
- 建立层次化的知识体系
- 让AI从底层理解游戏
- 一次性解决所有类似问题
- 可扩展、可维护

---

## Prompt层次结构

### Level 0: 元规则层（Meta Rules）
**目的**: 让AI理解"这是一个什么样的游戏"

```
你在玩狼人杀，这是一个：
- 信息不对称的推理游戏
- 阵营对抗游戏（好人 vs 狼人）
- 需要通过分析、推理、判断来找出对手
- 每个决策都影响胜负

核心原则：
1. 你的目标是帮助你的阵营获胜
2. 你需要基于已知信息进行逻辑推理
3. 你可以说谎、伪装、误导（如果你是狼人）
4. 你需要识别真假、判断身份、做出决策
```

### Level 1: 游戏规则层（Game Rules）
**目的**: 让AI理解基本的游戏机制

```
胜利条件：
- 好人：淘汰所有狼人
- 狼人：数量 >= 好人数量

核心角色：
- 预言家：每晚验证一个人的身份（好人/狼人）
  * 验人结果只有他自己知道
  * 可以选择公开或隐藏
  * 是好人阵营的核心信息来源
  
- 女巫：有解药（救人）和毒药（杀人）
  * 只有在有解药时才能看到刀口
  * 一晚只能用一瓶药
  
- 狼人：知道所有队友，夜晚协商刀人
  * 知道刀口信息（谁被刀，是否被救）
  * 白天需要隐藏身份

游戏流程：
- 夜晚：狼人刀人，预言家查人，女巫用药
- 白天：公布死讯 → 依次发言 → 投票淘汰
- 发言顺序固定，不能提前发言
```

### Level 2: 信息逻辑层（Information Logic）
**目的**: 让AI理解"如何从信息中推理"

```
信息类型：
1. 确定信息（你100%知道的）
   - 你自己的身份和阵营
   - 你的角色能力产生的信息（预言家的查验结果等）
   - 公开发生的事件（死亡、投票等）

2. 推理信息（可以推导的）
   - 如果A说B是金水，B知道自己是好人 → 可以判断A验得准不准
   - 如果只有1人跳预言家 → 后面如果没人对跳，可能是真的
   - 如果2人跳预言家，一个查杀C，一个金水C → C可以判断谁真谁假

3. 不确定信息（需要分析的）
   - 其他人的身份声称（可能真可能假）
   - 其他人的发言（可能诚实可能撒谎）

推理方法：
- 从确定信息出发
- 利用逻辑推导
- 评估可能性
- 做出判断
```

### Level 3: 决策框架层（Decision Framework）
**目的**: 让AI理解"如何做决策"

```
决策流程：
1. 识别当前情况
   - 场上谁死了？谁活着？
   - 谁跳了什么身份？
   - 有什么关键信息？

2. 分析对我的影响
   - 这对我的阵营意味着什么？
   - 威胁还是机会？
   - 我现在的处境如何？

3. 评估可能选择
   - 我能做什么？
   - 每个选择的风险和收益？
   - 哪个最有利于胜利？

4. 做出判断
   - 综合分析
   - 选择最优方案
   - 执行决策

判断标准：
- 这个选择提高了我方胜率吗？
- 风险可控吗？
- 有更好的选择吗？
```

### Level 4: 角色特定层（Role Specific）
**目的**: 提供角色特定的能力和考虑

```
如果你是预言家：
- 你能验证身份（这是你的核心价值）
- 你需要思考：何时跳明？跳了如何带队？
- 你的决策影响好人阵营的信息优势

如果你是狼人：
- 你知道队友（这是你的信息优势）
- 你需要伪装、误导、压制好人核心
- 你的决策影响狼人阵营的隐蔽性

（以此类推，每个角色）
```

### Level 5: 场景具体层（Context Specific）
**目的**: 提供当前具体情况和需要决策的内容

```
当前具体情况：
- 轮次、阶段、发言顺序
- 前置位发言内容
- 历史信息
- 你的发言历史

需要你做的决策：
- 投票给谁
- 或：如何发言
- 或：验谁/刀谁
```

---

## 新的Prompt组织方式

### 通用基础Prompt（所有场景共享）

```python
class BasePrompt:
    """
    Level 0-3: 所有玩家共享的基础知识
    """
    
    @staticmethod
    def get_meta_rules():
        """元规则：游戏本质"""
        return """
你在玩狼人杀，这是一个阵营对抗的推理游戏。

核心目标：帮助你的阵营获胜
核心方法：分析信息、逻辑推理、判断真假

你需要：
- 理解游戏规则和机制
- 基于已知信息进行推理
- 评估每个选择的胜率影响
- 做出最有利于胜利的决策
"""
    
    @staticmethod
    def get_game_rules():
        """基础游戏规则"""
        return """
胜利条件：
- 好人阵营：淘汰所有狼人
- 狼人阵营：数量 >= 好人数量

核心角色：
- 预言家：每晚验一人（好人/狼人），是好人信息核心
- 女巫：有解药（救）和毒药（毒），各一次
- 猎人：死后可开枪带一人
- 狼人：知道队友，夜晚刀人，白天伪装

游戏流程：
- 夜晚：狼人刀人、预言家验人、女巫用药（你只知道自己的行动）
- 白天：公布死讯 → 依次发言 → 投票淘汰
- 发言顺序固定，按序进行，不能提前

警长机制：
- 竞选：第一轮白天前竞选
- 权力：1.5票投票权，可归票
- 死亡：可移交警徽
"""
    
    @staticmethod
    def get_reasoning_framework():
        """推理框架"""
        return """
如何从信息中推理：

1. 确定信息（100%可靠）：
   - 你自己的身份
   - 你的角色能力产生的信息
   - 公开事件（死亡、投票结果等）

2. 验证方法：
   - 如果有人说你是X身份，你知道对不对
   - 如果验得准 → 增加可信度
   - 如果验得不准 → 降低可信度甚至确定是假

3. 对跳分析：
   - 如果1人跳某身份 → 要么真要么假
   - 如果2人跳同一身份 → 至少一个是假的
   - 如果多轮没人对跳 → 可能性：真的/狼不敢跳/狼在等

4. 位置信息：
   - 你是第X个发言/共Y个人
   - 前X-1人已发言（能分析）
   - 后Y-X人未发言（不知道）
   - 如果X=Y（最后一位）→ 所有信息已知，不会再有新信息
"""
    
    @staticmethod
    def get_decision_framework():
        """决策框架"""
        return """
决策思路：

1. 识别关键信息
   - 谁跳了什么身份？
   - 验人结果是什么？
   - 我是否被提及？

2. 逻辑推理
   - 基于我知道的确定信息
   - 推导可能的真相
   - 识别矛盾和漏洞

3. 评估选择
   - 我能做什么？
   - 每个选择如何影响胜率？
   - 风险和收益是什么？

4. 做出判断
   - 综合分析
   - 选择最有利于胜利的方案
"""
```

### 角色特定Prompt

```python
class RolePrompt:
    """
    Level 4: 角色特定的知识和考虑
    """
    
    @staticmethod
    def get_prophet_knowledge():
        """预言家的特定知识"""
        return """
预言家的核心价值：
- 能验证身份，是好人唯一的信息来源
- 跳明带队，可以统一好人票型
- 验人准确，可以逐步找出狼人

你的考虑：
- 何时跳明？（有查杀时/被怀疑时/合适时机）
- 如何利用验人信息？（报查杀/报金水/隐藏）
- 如何带队？（归票、警徽流）
"""
    
    @staticmethod  
    def get_werewolf_knowledge():
        """狼人的特定知识"""
        return """
狼人的信息优势：
- 知道所有队友身份
- 知道夜晚刀口（谁被刀，是否被救）

狼人的挑战：
- 需要隐藏身份（不能泄露刀口等特权信息）
- 需要压制或混淆预言家
- 需要推动好人出局

应对预言家的考虑：
- 真预言家跳明，威胁有多大？
- 对跳压制 vs 倒钩融入，哪个更有利？
- 基于局势（队友数、轮次、形势）判断
"""
```

### 场景具体Prompt

```python
class ContextPrompt:
    """
    Level 5: 当前具体场景
    """
    
    @staticmethod
    def build_full_prompt(base, role, context):
        """组合所有层次"""
        return f"""
{BasePrompt.get_meta_rules()}

{BasePrompt.get_game_rules()}

{BasePrompt.get_reasoning_framework()}

{BasePrompt.get_decision_framework()}

{role.get_specific_knowledge()}

=== 当前情况 ===
{context.current_state}

=== 你的决策 ===
基于以上规则理解、推理框架、角色知识，
分析当前情况，做出最有利于胜利的决策。
"""
```

---

## 核心改进思路

### 1. 分离通用和特定
- **通用规则**：所有玩家都需要知道（游戏规则、推理方法）
- **角色特定**：特定角色才需要知道（能力、策略考虑）
- **场景具体**：当前情况的具体信息

### 2. 建立理解而非规则
- ❌ "不要说'等后面对跳'"
- ✅ "你是第X个/共Y个，如果X=Y，后面没人了"

### 3. 教会思考方法
- ❌ "金水应该投给预言家"
- ✅ "如果验得准，说明什么？如何利用这个信息判断？"

### 4. 一次性解决同类问题
- 建立完整的"位置信息系统" → 解决所有位置相关错误
- 建立完整的"推理框架" → 解决所有逻辑推理错误
- 建立完整的"决策框架" → 解决所有决策不合理

---

## 具体实施方案

### 重构prompt_builder.py

```python
class PromptBuilder:
    
    # Level 0-3: 基础知识（静态，不常变）
    BASE_KNOWLEDGE = """
    {元规则 + 游戏规则 + 推理框架 + 决策框架}
    """
    
    # Level 4: 角色知识（按角色）
    ROLE_KNOWLEDGE = {
        "预言家": """预言家的理解和考虑""",
        "狼人": """狼人的理解和考虑""",
        ...
    }
    
    # Level 5: 动态构建
    @staticmethod
    def build_speech_prompt(player, game_state, speech_order, ...):
        # 1. 基础知识（通用）
        base = PromptBuilder.BASE_KNOWLEDGE
        
        # 2. 角色知识
        role = PromptBuilder.ROLE_KNOWLEDGE[player.role.name]
        
        # 3. 当前情况（动态）
        context = PromptBuilder._build_context(
            game_state, speech_order, ...
        )
        
        # 4. 关键分析（根据情况动态生成）
        analysis = PromptBuilder._build_analysis(
            player, game_state, speech_order, ...
        )
        
        # 5. 组合
        return f"{base}\n{role}\n{context}\n{analysis}"
    
    @staticmethod
    def _build_context(game_state, speech_order, ...):
        """构建当前情况"""
        total_speakers = len(game_state.alive_players)
        
        context = f"""
=== 当前情况 ===
轮次：第{game_state.round_number}轮
发言位置：第{speech_order}个/共{total_speakers}个
- 已发言：{speech_order-1}人（你能听到）
- 未发言：{total_speakers-speech_order}人（你听不到）
{"- ⚠️ 你是最后一位，所有人已发言完毕" if speech_order == total_speakers else ""}

{存活/死亡玩家}
{前置位发言}
{历史信息}
"""
        return context
    
    @staticmethod
    def _build_analysis(player, game_state, speech_order, ...):
        """构建当前情况的关键分析"""
        
        # 分析场上预言家情况
        prophet_count = ...  # 统计跳预言家的人数
        prophet_analysis = f"""
=== 预言家情况分析 ===
场上跳预言家的人数：{prophet_count}人

{if prophet_count == 0:}
  暂无人跳预言家
  - 可能：神职还在观望
  - 你是第{speech_order}/{total_speakers}，{"后面可能有人跳" if speech_order < total_speakers else "后面没人了，本轮无预言家"}

{if prophet_count == 1:}
  只有1人跳预言家：{X号}
  - 验人结果：{Y号是Z}
  
  关键判断方法：
  {if player被报金水/查杀:}
    - 你知道自己是{player.role.name}
    - 他说你是{报的身份}
    - 验得{"准" if 一致 else "不准"} → {"大概率真预言家" if 一致 else "肯定是假的"}
  
  {if 后面还有人:}
    - 你后面还有{X}人未发言，可能有狼人对跳
  {else:}
    - 你是最后一位，所有人已发言，无人对跳
    - 单预言家的情况下，可信度相对较高（狼人通常会对跳）

{if prophet_count >= 2:}
  有{prophet_count}人跳预言家：对跳了！
  - {列出所有跳预的人和他们的查验}
  
  如何分辨真假：
  - 如果你被其中一个查验，利用自己的真实身份判断
  - 对比双方的查验逻辑和发言质量
  - 观察谁在保谁、谁在打谁
"""
        
        return prophet_analysis
```

---

## 关键改进点

### 1. 位置信息系统化
```python
# 不是零散的说明，而是系统化的位置信息
position_info = {
    "speech_order": speech_order,
    "total_speakers": total_speakers,
    "speakers_before": speech_order - 1,
    "speakers_after": total_speakers - speech_order,
    "is_last": speech_order == total_speakers,
    "is_first": speech_order == 1
}

# 基于此生成清晰的提示
if position_info["is_last"]:
    "⚠️ 你是最后一位！所有人已发言，后面没人了！"
    "- 场上所有信息已知"
    "- 不会再有新的身份跳出"
    "- 现在是分析和决策的时候"
```

### 2. 预言家分析系统化
```python
# 自动分析场上预言家情况
prophet_analysis = analyze_prophets(game_state, current_speeches)
# 返回：
# - 跳预言家的人数
# - 每个预言家的查验
# - 是否对跳
# - 如果当前玩家被查验，验得准不准

# 基于分析生成推理引导
if prophet_analysis.count == 1 and player in prophet_analysis.checked:
    "关键：{X号}说你是{Y}，你实际是{player.role}"
    "验得准吗？准 → 增加他是真预的概率"
    
if prophet_analysis.count == 1 and position_info.is_last:
    "你是最后一位，场上只有{X号}跳了预言家，无人对跳"
    "这意味着：要么他是真的，要么狼人没有对跳"
```

### 3. 决策引导逻辑化
```python
# 不是告诉AI"应该怎么做"
# 而是提供逻辑推理路径

decision_guide = f"""
基于以上分析，你需要思考：

1. 关键事实：
   - 场上{prophet_count}人跳预言家
   - 你是第{speech_order}/{total_speakers}个发言
   {"- 你被报了" + check_result if checked else ""}

2. 逻辑推导：
   {if checked:}
   - 你知道自己是{player.role}
   - 他说你是{reported_role}
   - 验得{"准" if match else "不准"}
   - 推导：他{"大概率是真预言家" if match else "肯定是假预言家"}
   
   {if single_prophet and is_last:}
   - 场上只有1人跳预言家
   - 你是最后一位，无人对跳
   - 推导：单预言家 + 无对跳 → 可信度较高

3. 胜率评估：
   - 如果相信他，对我方胜率影响？
   - 如果不信他，对我方胜率影响？
   - 哪个选择更优？

4. 做出决策
"""
```

---

我现在明白了，需要**完全重构prompt系统**，建立层次化的知识体系。这不是简单修改几行代码，而是重新思考整个prompt架构。

需要我开始实施这个完整的重构吗？这会是一个比较大的工程，但能从根本上解决问题。
