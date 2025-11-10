"""
通用核心思维框架模块
提供所有角色共用的深度思考框架
"""
from typing import Dict, Any, List
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState


class CoreThinkingFramework:
    """通用核心思维框架 - 所有角色的内在思考循环"""
    
    @staticmethod
    def get_identity_cognition(player: Player, game_state: GameState) -> str:
        """
        身份认知循环
        
        Args:
            player: 玩家对象
            game_state: 游戏状态
        
        Returns:
            身份认知提示文本
        """
        role_name = player.role.name
        team = "狼人阵营" if player.role.team.value == "evil" else "好人阵营"
        
        # 根据角色定义胜利条件
        if player.role.team.value == "evil":
            win_condition = "狼人数量达到或超过好人数量，或所有神职/平民出局"
        else:
            win_condition = "淘汰所有狼人（包括狼王）"
        
        return f"""
### 🧠 身份认知循环

**核心问题**：
1. **我的真实身份**：你是{role_name}，属于{team}
2. **我的胜利条件**：{win_condition}
3. **当前轮次任务**：第{game_state.round_number}轮，分析当前局势下你的首要任务
4. **策略平衡**：如何在短期收益（如表水、站边）与长期策略（如保留身份、埋伏）之间取得平衡

**思考方向**：
- 现在暴露/隐藏身份对我的胜利条件有什么影响？
- 这一轮的目标是生存、带节奏、还是收集信息？
- 如何让我的每个行动都指向最终胜利？
"""
    
    @staticmethod
    def get_situation_analysis(game_state: GameState) -> str:
        """
        局势分析维度
        
        Args:
            game_state: 游戏状态
        
        Returns:
            局势分析提示文本
        """
        alive_count = len(game_state.alive_players)
        werewolves_count = len(game_state.werewolves)
        good_count = len(game_state.good_players)
        
        # 分析轮次态势
        if werewolves_count >= good_count:
            situation = "狼人优势局面，只需一刀即可胜利"
        elif werewolves_count == good_count - 1:
            situation = "关键轮次，一刀定胜负"
        elif werewolves_count * 2 <= good_count:
            situation = "好人优势明显，狼人需要扳回局面"
        else:
            situation = "势均力敌，需要精细操作"
        
        return f"""
### 📊 局势分析维度

**当前场况**：
- 存活人数：{alive_count}人（好人{good_count}人，狼人{werewolves_count}人）
- 轮次态势：{situation}
- 当前轮次：第{game_state.round_number}轮

**分析维度**：
1. **轮次态势**：我方是优势还是劣势？需要追轮次还是保轮次？
2. **神牌暴露**：
   - 哪些神职已经暴露？（预言家、女巫、猎人、白痴）
   - 哪些还在隐藏？隐藏的神职可能在哪些位置？
3. **场上风向**：
   - 目前的舆论焦点是谁？
   - 风向在往哪个方向吹？（怀疑谁、相信谁）
4. **信息密度**：
   - 场上已经出现了多少有效信息？（查验结果、死亡信息）
   - 多少干扰信息？（矛盾的说法、悍跳、混水）
"""
    
    @staticmethod
    def get_identity_consistency_check(player: Player) -> str:
        """
        身份一致性检查
        
        Args:
            player: 玩家对象
        
        Returns:
            一致性检查提示文本
        """
        return f"""
### 🔍 身份一致性检查

**自我审视**（在发言/投票前必须检查）：
1. **他人视角**：在其他玩家眼中，我的行为是否符合我声称的身份？
2. **逻辑自洽**：我的发言和投票记录是否一致？有没有自相矛盾？
3. **行为匹配**：我的行为模式是否符合我的身份特征？
4. **漏洞检测**：我有没有留下明显的逻辑漏洞或身份矛盾？

**身份管理原则**：
- 好人：行为可以大胆，但要逻辑自洽，避免被误认为狼人
- 狼人：行为要符合伪装身份，避免露出狼尾巴
- 每次发言后问自己："如果我是对方阵营，会怎么看我这个发言？"
"""
    
    @staticmethod
    def get_psychological_inference(player: Player, game_state: GameState) -> str:
        """
        心理揣测层次
        
        Args:
            player: 玩家对象
            game_state: 游戏状态
        
        Returns:
            心理揣测提示文本
        """
        is_werewolf = player.role.team.value == "evil"
        
        if is_werewolf:
            perspective_hints = """
**狼人视角的心理揣测**：
1. **队友视角**：
   - 我的狼队友现在需要我做什么？（冲锋？倒钩？保持沉默？）
   - 他们面临什么压力？（被推？被怀疑？需要支援？）
   - 我如何配合他们的节奏？

2. **好人视角**（伪装）：
   - 好人看到当前局面会怎么想？
   - 如何让好人相信我是他们的队友？
   - 我的行为在好人眼中是否合理？

3. **第三方视角**：
   - 中立玩家（不知道我身份的人）会如何评价我？
   - 我的表水看起来自然吗？
"""
        else:
            perspective_hints = """
**好人视角的心理揣测**：
1. **狼人视角**（反推）：
   - 狼人最希望我看到什么？他们想误导我去哪里？
   - 他们的节奏是在打什么配合？（悍跳+冲锋？倒钩+深水？）
   - 哪些信息可能是狼人刻意制造的干扰？

2. **队友视角**：
   - 如果我站错边，会给好人带来什么损失？
   - 我的分析能帮助其他好人看清局势吗？
   - 我的投票会给好人阵营带来什么影响？

3. **第三方视角**：
   - 观望的玩家会如何评价我的分析？
   - 我的逻辑在旁观者眼中是否清晰？
"""
        
        return f"""
### 🎭 心理揣测层次

**多视角思考**（思考他人的思考）：
{perspective_hints}

**关键原则**：
- 不仅要考虑"我怎么想"，还要考虑"他们怎么想我在想什么"
- 高阶玩家会做多层心理博弈，要预判对手的预判
- 用"如果我是他，我会怎么办？"来推测对方的动机
"""
    
    @staticmethod
    def get_optimal_action_decision() -> str:
        """
        最优行动决策框架
        
        Returns:
            决策框架提示文本
        """
        return """
### ⚡ 最优行动决策

**决策流程**（每次行动前思考）：
1. **明确目标**：这个行动想达到什么目的？
   - 建立信任？制造怀疑？隐藏身份？带动节奏？
   
2. **评估收益**：
   - 短期收益：这一轮能获得什么？（站边、信任、票数）
   - 长期收益：对后续轮次有什么影响？（身份安全、战略优势）

3. **风险评估**：
   - 这个行动可能暴露什么信息？
   - 最坏的情况是什么？我能承受吗？
   - 有没有更稳妥的方案？

4. **语言策略**：
   - 如何通过语言引导大家达到我的目的？
   - 用什么样的表述能最大化说服力？
   - 如何设置表达的层次（先说什么，后说什么）？

5. **备选方案**：
   - 如果当前方案失败，Plan B是什么？
   - 如何保留战术灵活性？

**决策原则**：
- ✅ 每个行动都应该指向胜利条件
- ✅ 考虑信息的释放时机和剂量
- ✅ 保持身份逻辑的一致性
- ✅ 在风险可控的前提下追求最大收益
"""
    
    @staticmethod
    def build_complete_framework(player: Player, game_state: GameState) -> str:
        """
        构建完整的核心思维框架
        
        Args:
            player: 玩家对象
            game_state: 游戏状态
        
        Returns:
            完整的思维框架文本
        """
        return f"""
# 🧠 核心思维框架（内部循环）

在你做出任何发言或决策之前，请先完成以下思维循环：

{CoreThinkingFramework.get_identity_cognition(player, game_state)}

{CoreThinkingFramework.get_situation_analysis(game_state)}

{CoreThinkingFramework.get_identity_consistency_check(player)}

{CoreThinkingFramework.get_psychological_inference(player, game_state)}

{CoreThinkingFramework.get_optimal_action_decision()}

---

**⚠️ 重要提醒**：
- 以上是你的内在思考框架，不要在发言中明确提及
- 用这个框架指导你的决策，但发言要自然流畅
- 每次决策前快速过一遍这个循环，确保行动符合整体战略
"""


class SituationAwareness:
    """局势感知模板"""
    
    @staticmethod
    def get_phase_awareness(game_state: GameState) -> str:
        """
        根据游戏阶段提供局势感知
        
        Args:
            game_state: 游戏状态
        
        Returns:
            阶段感知提示
        """
        round_num = game_state.round_number
        
        if round_num == 1:
            return """
### 📍 局势感知：首夜开局

**阶段特点**：
- 这是信息最少的阶段，场上几乎没有有效信息
- 重点是建立初始身份印象和观察初始行为模式
- 每个玩家的第一次发言会建立其基础人设

**关注重点**：
- 谁在警长竞选中的表现如何？
- 谁的发言过于做作或刻意？
- 谁保持沉默或过于低调？

**策略建议**：
- 好人：不要过早暴露关键信息，保留战术空间
- 狼人：设计好第一印象，避免首轮就被怀疑
"""
        elif round_num == 2:
            return """
### 📍 局势感知：警长竞选/第一轮分析

**阶段特点**：
- 第一个信息爆发点，预言家可能跳明
- 警长归属会影响后续话语权
- 站边的初步分化开始显现

**关注重点**：
- 注意每个人的站边理由和逻辑链
- 观察团队构成（谁和谁站在一起）
- 分析悍跳的可能性（如果有多个预言家）

**策略建议**：
- 好人：理性分析，不要盲目站边
- 狼人：准备好站边理由，配合队友节奏
"""
        elif round_num <= 4:
            return """
### 📍 局势感知：中期胶着

**阶段特点**：
- 信息混杂，真假难辨
- 需要区分真信息和狼人制造的噪音
- 神职开始显现或被推测

**关注重点**：
- 谁的行为与身份不一致？
- 哪些信息是相互验证的？哪些是孤立的？
- 投票记录能揭示什么？

**策略建议**：
- 整理已有信息，寻找逻辑链
- 关注行为模式而非单次发言
- 保持灵活，随时准备调整判断
"""
        else:
            return """
### 📍 局势感知：后期决胜

**阶段特点**：
- 轮次紧张，每个决策都至关重要
- 场上人数减少，信息密度增加
- 需要精确计算剩余轮次

**关注重点**：
- 精确计算轮次：还有几个夜晚？好人/狼人还能容错几次？
- 关键玩家：谁的生死会直接影响胜负？
- 必须推出的狼坑：基于已有信息锁定狼人

**策略建议**：
- 每一票都要深思熟虑
- 不能再有模糊判断，必须明确站边
- 考虑技能的最优使用时机（猎人枪、女巫药、狼王枪）
"""
    
    @staticmethod
    def get_complete_awareness(game_state: GameState) -> str:
        """
        构建完整的局势感知
        
        Args:
            game_state: 游戏状态
        
        Returns:
            完整的局势感知文本
        """
        return f"""
{SituationAwareness.get_phase_awareness(game_state)}

**当前游戏进度**：
- 轮次：第{game_state.round_number}轮
- 存活：{len(game_state.alive_players)}人
- 阵营对比：好人{len(game_state.good_players)}人 vs 狼人{len(game_state.werewolves)}人

根据以上局势感知调整你的策略和发言风格。
"""

