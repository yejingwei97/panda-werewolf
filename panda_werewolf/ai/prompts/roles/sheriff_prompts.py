"""
警长 Prompt 构建器
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from .common_prompts import format_player_id, build_role_strategy_text


class SheriffPrompts:
    """警长 Prompt 构建器"""
    
    @staticmethod
    def _get_seer_strategy() -> str:
        """获取预言家的上警策略"""
        return """**预言家**：
- **强烈建议上警**：你有查验信息，需要在警上发言时报告查验结果，引导好人阵营
- 警上发言是预言家报查验的最佳时机，因为所有人都会听到
- 如果不上警，你的查验信息可能无法有效传播
- **思考**：作为预言家，上警报查验是你的核心职责，不上警会让好人失去重要信息"""
    
    @staticmethod
    def _get_witch_strategy() -> str:
        """获取女巫的上警策略"""
        return """**女巫**：
- **可以考虑上警**：如果你救过人，可以在警上说明（但要谨慎，避免暴露身份）
- 如果你有明确的怀疑目标或信息，上警可以传播这些信息
- 如果场上信息已经足够，也可以选择不上警，避免成为焦点
- **思考**：女巫上警的收益是传播信息，但代价是可能暴露身份，需要权衡"""
    
    @staticmethod
    def _get_hunter_strategy() -> str:
        """获取猎人的上警策略"""
        return """**猎人**：
- **可以考虑上警**：如果你有信心带领好人阵营，上警可以发挥带队作用
- 如果场上已经有强身份（如预言家）上警，可以退让
- 上警可以建立好身份，但也会暴露身份，需要权衡
- **思考**：猎人上警可以建立强身份，但也会成为狼人的目标，需要根据场上形势判断"""
    
    @staticmethod
    def _get_villager_strategy() -> str:
        """获取村民的上警策略"""
        return """**村民**：
- ⚠️ **通常不建议上警！** 村民没有信息，上警抢警徽意义不大
- ⚠️ **让给有身份的人！** 如果有预言家、女巫等强身份上警，你应该不上警，把机会让给他们
- ⚠️ **不要所有村民都上警！** 那样会稀释警徽的价值，让狼人更容易浑水摸鱼
- **思考**：村民没有信息，上警抢警徽的意义是什么？
- **思考**：如果所有村民都上警，会有什么后果？是否会影响警下投票的公平性？
- **思考**：在什么情况下，村民上警是有意义的？"""
    
    @staticmethod
    def _get_werewolf_strategy() -> str:
        """获取狼人的上警策略"""
        return """**狼人**：
- ⚠️ **建议上警，但需要配合！** 警徽对狼人重要，但狼队需要配合！
- ⚠️ **上警是同时决策的，你不知道队友是否会上警！** 但狼队需要分工：
  * 1-2个狼人上警悍跳预言家
  * 其他狼人不上警，在下面配合做身份或倒钩
- ⚠️ **不要所有狼人都上警！** 那样太明显了，好人会怀疑
- 如果不上警，好人拿到警徽，预言家带队，狼人胜率会大幅下降！
- 上警后如果跳预言家，必须发查杀或金水，争取警徽
- **思考**：作为狼人，上警悍跳预言家是抢警徽的主要手段，但也要考虑队友可能也会上警"""
    
    @staticmethod
    def _get_role_specific_strategy(player: Player) -> str:
        """根据玩家身份获取对应的上警策略"""
        role_name = player.role.name
        if role_name == "预言家":
            return SheriffPrompts._get_seer_strategy()
        elif role_name == "女巫":
            return SheriffPrompts._get_witch_strategy()
        elif role_name == "猎人":
            return SheriffPrompts._get_hunter_strategy()
        elif role_name == "村民":
            return SheriffPrompts._get_villager_strategy()
        elif role_name == "狼人":
            return SheriffPrompts._get_werewolf_strategy()
        else:
            # 默认策略（适用于其他角色）
            return f"""**{role_name}**：
- 思考：作为{role_name}，上警是否符合你的战略目标？
- 思考：你是否有特权信息需要传播？
- 思考：上警的收益和代价分别是什么？"""
    
    @staticmethod
    def build_candidacy_prompt(player: Player, game_state: GameState, player_memory=None) -> str:
        """
        构建警长竞选的提示词
        
        Args:
            player: 当前玩家
            game_state: 游戏状态
            player_memory: 玩家记忆对象（可选，用于获取特权信息）
        
        Returns:
            完整的提示词
        """
        # ⚠️ 重要：警长竞选阶段（上警阶段），上帝还没有播报夜晚结果！
        # 根据游戏规则，夜晚结果（死亡信息或平安夜）的播报是在白天阶段开始时进行的
        # 所以在警上竞选阶段，普通玩家不应该知道昨晚发生了什么
        # 只有有特权信息的玩家（女巫、预言家、狼人）才能通过特权知道夜晚信息
        night_info = ""
        
        # 特权信息（只有角色自己知道）- 从消息系统获取
        privilege_info = ""
        if game_state.round_number == 1 and player_memory:
            # 先拉取最新信息
            player_memory.pull_latest_info()
            
            # 从PlayerMemory获取特权信息
            # 查找预言家查验结果
            if player.role.name == "预言家":
                for info in player_memory.memory.get("private_info", []):
                    if info.info_type == "seer_result" and info.round_number == 1:
                        target_id = info.content.get("target_id")
                        result = info.content.get("result")
                        if target_id and result:
                            target = next((p for p in game_state.players if p.player_id == target_id), None)
                            target_name = target.name if target else format_player_id(target_id)
                            privilege_info = f"\n【预言家特权】你昨晚查验了 {format_player_id(target_id)} ({target_name})，身份是：{result}"
                            break
            
            # 查找女巫刀口信息（女巫知道狼人攻击了谁，无论是否救人）
            elif player.role.name == "女巫":
                for info in player_memory.memory.get("private_info", []):
                    if info.info_type == "witch_death_info" and info.round_number == 1:
                        werewolf_target = info.content.get("werewolf_target")
                        was_saved = info.content.get("was_saved", False)
                        if werewolf_target:
                            if was_saved:
                                # 如果救了人
                                if werewolf_target == player.player_id:
                                    privilege_info = f"\n【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己。"
                                else:
                                    privilege_info = f"\n【女巫特权】你知道昨晚 {format_player_id(werewolf_target)} 被狼人攻击，你使用解药救了他。"
                            else:
                                # 如果没有救人，女巫也知道刀口信息
                                privilege_info = f"\n【女巫特权】你知道昨晚 {format_player_id(werewolf_target)} 被狼人攻击（你没有使用解药）。"
                            break
        
        # ⚠️ 重要：上警是同时决策的，玩家在决策时不知道其他玩家（包括队友）是否已经上警
        # 所以不能检查队友是否已经上警，只能提供一般性的策略建议
        
        prompt = f"""现在是警长竞选阶段（上警阶段）。

{build_role_strategy_text(player, game_state)}

⚠️⚠️⚠️ **【上警的重要意义和限制】** ⚠️⚠️⚠️：

🎯 **警徽的重要性**：
1. **归票权**：警长可以在发言时归票，引导投票方向，对游戏走向有决定性影响
2. **1.5票投票权**：警长投票算1.5票，在平票时能决定胜负
3. **移交警徽**：警长死亡后可以移交警徽，传递信息（如预言家的警徽流）
4. **带队能力**：警长更容易获得信任，能更好地引导好人阵营

🚫 **⚠️⚠️⚠️ 重要限制：上警后不能投票选警长！⚠️⚠️⚠️**：
- **只有警下玩家（未上警的玩家）才有投票权！**
- **如果你上警，你将失去投票选警长的权利！**
- **这意味着：如果你上警，你只能通过警上发言争取警徽，但无法通过投票影响警长选举结果！**
- **如果你不上警，你可以在警下投票，决定谁当警长！**
- **⚠️ 这个规则非常重要！避免无限上警！如果所有人都上警，就没有人能投票了！**

💡 **上警的收益和代价**：
- **收益**：可以发言争取警徽，传播信息，多一轮发言机会
- **代价**：失去投票权，无法通过投票影响警长选举，成为焦点

=== 你的角色信息 ===
你是：{format_player_id(player.player_id)}
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}

⚠️ 重要：发言时请直接说"我是{format_player_id(player.player_id)}"或"{format_player_id(player.player_id)}"，不要说自己是其他号码的玩家！

=== 当前状态 ===
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players])}{night_info}{privilege_info}

=== 你需要考虑的因素 ===
作为{player.role.name}，你需要基于以下因素决定是否上警：

**你的身份和目标：**
- 你是什么角色？你的胜利条件是什么？
- 上警是否符合你的战略目标？

**你掌握的信息：**
{privilege_info if privilege_info else "- 当前你没有掌握特权信息"}
- 如果你有特权信息（如预言家查验结果），上警可以让你在警上发言时传播这些信息，引导好人阵营
- ⚠️ 注意：只有女巫自己知道救人的信息，被救的玩家不会收到通知
- 如果你没有特权信息，上警可能是为了观察其他上警玩家的发言，或者建立好身份

**当前局势思考：**
- 思考：上警意味着你将失去投票权，只有警下玩家才能投票选警长
- 思考：如果所有人都上警，就没有人能投票了，这会影响警徽归属的公平性
- 思考：上警后你可以在警上发言，但无法通过投票影响警长选举结果
- 思考：作为{player.role.name}，你是否真的需要上警？上警的收益和代价分别是什么？

💡 **基于你的角色的战略考虑：**

{SheriffPrompts._get_role_specific_strategy(player)}

**⚠️ 重要决策原则：**
- **上警不是随机的**，必须基于你的身份、掌握的信息、战略目标做出理性决策
- **思考上警的收益和代价**：
  * 上警的收益：可以发言争取警徽，传播信息
  * 上警的代价：失去投票权，无法通过投票影响警长选举
- **思考警下玩家数量的重要性**：
  * 只有警下玩家（未上警的玩家）才有投票权
  * 如果所有人都上警，就没有人能投票了
  * 警下玩家数量是否充足，会影响投票的公平性
- **如果你有特权信息需要传播**（如预言家查验），通常应该上警
- **如果你没有明确上警的理由**，需要仔细权衡是否真的需要上警

请基于以上因素，理性分析并决定是否上警。

请回答：你是否要竞选警长（上警）？
请直接回答"是"或"否"，并在回答后简要说明你的决策理由（1-2句话）。"""
        return prompt
    
    @staticmethod
    def build_campaign_speech_prompt(player: Player, game_state: GameState,
                                    candidates: List[int], player_memory=None) -> str:
        """
        构建警上竞选发言的提示词
        
        Args:
            player: 竞选玩家
            game_state: 游戏状态
            candidates: 候选人列表
            player_memory: 玩家记忆对象（可选，用于获取特权信息）
        
        Returns:
            完整的提示词
        """
        # 特权信息（只有角色自己知道）- 从消息系统获取
        privilege_info = ""
        if game_state.round_number == 1 and player_memory:
            # 先拉取最新信息
            player_memory.pull_latest_info()
            
            # 从PlayerMemory获取特权信息
            # 查找预言家查验结果
            if player.role.name == "预言家":
                for info in player_memory.memory.get("private_info", []):
                    if info.info_type == "seer_result" and info.round_number == 1:
                        target_id = info.content.get("target_id")
                        result = info.content.get("result")
                        if target_id and result:
                            target = next((p for p in game_state.players if p.player_id == target_id), None)
                            target_name = target.name if target else format_player_id(target_id)
                            privilege_info = f"\n【预言家特权】你昨晚查验了 {format_player_id(target_id)} ({target_name})，身份是：{result}"
                            break
            
            # 查找女巫刀口信息（女巫知道狼人攻击了谁，无论是否救人）
            elif player.role.name == "女巫":
                for info in player_memory.memory.get("private_info", []):
                    if info.info_type == "witch_death_info" and info.round_number == 1:
                        werewolf_target = info.content.get("werewolf_target")
                        was_saved = info.content.get("was_saved", False)
                        if werewolf_target:
                            if was_saved:
                                # 如果救了人
                                if werewolf_target == player.player_id:
                                    privilege_info = f"\n【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己。"
                                else:
                                    privilege_info = f"\n【女巫特权】你知道昨晚 {format_player_id(werewolf_target)} 被狼人攻击，你使用解药救了他。"
                            else:
                                # 如果没有救人，女巫也知道刀口信息
                                privilege_info = f"\n【女巫特权】你知道昨晚 {format_player_id(werewolf_target)} 被狼人攻击（你没有使用解药）。"
                            break
        
        # 检查是否有前置位候选人已经发言
        current_speaker_index = candidates.index(player.player_id) if player.player_id in candidates else -1
        previous_speeches = []
        for idx, cid in enumerate(candidates):
            if idx < current_speaker_index:
                # 查找这个候选人的警上发言
                for event in game_state.game_history:
                    if event.event_type == "sheriff_speech" and event.player_id == cid and event.round_number == game_state.round_number:
                        previous_speeches.append({
                            "player_id": cid,
                            "speech": event.content[:200] if isinstance(event.content, str) else ""
                        })
                        break
        
        # 检查前置位是否有队友（狼人专用）
        teammate_speeches = []
        teammate_ids = []
        if player.role.team.value == "evil":
            teammates = [p for p in game_state.alive_players 
                        if p.role.team.value == "evil" and p.player_id != player.player_id]
            teammate_ids = [t.player_id for t in teammates]
            for ps in previous_speeches:
                if ps['player_id'] in teammate_ids:
                    teammate_speeches.append(ps)
        
        previous_speeches_text = ""
        if previous_speeches:
            previous_speeches_text = "\n\n=== 前置位候选人的发言 ===\n"
            for ps in previous_speeches:
                marker = "【你的队友】" if ps['player_id'] in teammate_ids else ""
                previous_speeches_text += f"{marker}{format_player_id(ps['player_id'])}: {ps['speech']}...\n"
            previous_speeches_text += "\n⚠️ 注意：前置位已经有人发言了，你需要根据他们的发言调整你的策略！\n"
        
        # 狼人队友配合提示
        teammate_coordination_hint = ""
        if player.role.team.value == "evil" and teammate_speeches:
            teammate_coordination_hint = f"""
🚨 **【重要】你的队友已经发言了！** 🚨

前置位队友的发言：
{chr(10).join([f"- {format_player_id(ps['player_id'])}: {ps['speech'][:150]}..." for ps in teammate_speeches])}

⚠️ **关键决策**：
- **如果队友已经跳了预言家**：你不要再跳预言家了！应该：
  * 支持队友，帮他拿警徽
  * 或者跳其他身份（女巫、猎人等）配合
  * 或者只竞选不跳身份，给队友让路
- **如果队友没有跳预言家**：你可以跳预言家抢警徽
- **不要所有狼人都跳预言家！** 那样太假了，好人一眼就能看出来！
- **狼队需要配合**：有人悍跳，其他人要配合做身份，而不是都跳同一个身份！

**思考**：
- 队友已经跳了什么身份？
- 我应该如何配合队友？
- 如果我也跳预言家，会不会和队友冲突？
- 我的最佳策略是什么？
"""
        
        # 警徽重要性说明（通用规则，不涉及具体角色）
        sheriff_importance = """
🎯 **警徽的重要性**：

1. **归票权**：警长可以在发言时归票，引导投票方向
2. **1.5票投票权**：警长投票算1.5票，在平票时能决定胜负
3. **移交警徽**：警长死亡后可以移交警徽，传递信息
4. **带队能力**：警长更容易获得信任，能更好地引导好人阵营

💡 **如何争取警徽？**
- 跳身份：跳预言家、女巫等强身份，更容易获得信任
- 发查杀/金水：给出明确的验人信息，建立可信度
- 逻辑清晰：发言要有逻辑，不要自相矛盾
- 时机把握：如果前置位已经有人跳预言家，你需要对跳或质疑
"""
        
        prompt = f"""你现在在警上发言环节，你需要为自己的警长竞选进行发言。

{build_role_strategy_text(player, game_state)}

=== 你的角色信息 ===
你是：{format_player_id(player.player_id)}
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}

⚠️ 重要：发言时请直接说"我是{format_player_id(player.player_id)}"或"{format_player_id(player.player_id)}"，不要说自己是其他号码的玩家！

=== 当前状态 ===
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players])}{privilege_info}
警长候选人：{', '.join([format_player_id(c) for c in candidates])}
{previous_speeches_text}

{sheriff_importance}

{teammate_coordination_hint}

请直接输出你的发言内容，用自然的口语化方式表达，直接开始："""
        return prompt
    
    @staticmethod
    def build_withdraw_prompt(player: Player, game_state: GameState,
                              candidates: List[int]) -> str:
        """
        构建退水决策的提示词
        
        Args:
            player: 竞选玩家
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            完整的提示词
        """
        prompt = f"""警上发言环节结束后，你现在需要决定是否退水（退出竞选）。

=== 你的角色 ===
{player.role.name}（{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}）

=== 当前状态 ===
警长候选人：{', '.join([format_player_id(c) for c in candidates])}
你也是候选人之一

请分析：
1. 你是否应该继续竞选警长
2. 其他候选人的发言是否让你觉得应该退水
3. 作为{player.role.name}，当警长是否对你有利

请回答：你是否要退水（退出竞选）？
请直接回答"是"或"否"，不需要其他解释。"""
        return prompt
    
    @staticmethod
    def build_vote_prompt(player: Player, game_state: GameState, candidates: List[int]) -> str:
        """
        构建警长投票的提示词
        
        Args:
            player: 当前玩家
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            完整的提示词
        """
        candidates_info = ", ".join([format_player_id(c) for c in candidates])
        
        # 获取警上发言内容（从游戏历史中提取）
        sheriff_speeches = []
        for event in game_state.game_history:
            if (event.event_type == "sheriff_speech" and 
                event.round_number == game_state.round_number and
                event.player_id in candidates):
                sheriff_speeches.append({
                    "player_id": event.player_id,
                    "speech": event.content
                })
        
        # 构建警上发言摘要
        speeches_text = ""
        claimed_roles = {}  # 记录声称的身份
        reported_checks = {}  # 记录验人结果
        
        if sheriff_speeches:
            speeches_text = "\n=== 警上发言内容 ===\n"
            for sp in sheriff_speeches:
                pid = sp["player_id"]
                speech = sp["speech"]
                speeches_text += f"{format_player_id(pid)}: {speech[:200]}{'...' if len(speech) > 200 else ''}\n\n"
                
                # 简单识别关键信息
                if "预言家" in speech and ("我是预言家" in speech or "我查" in speech):
                    claimed_roles[pid] = "预言家"
                    # 尝试提取验人结果
                    import re
                    gold_match = re.search(r'(\d+)号.*?[是金水好人]', speech)
                    kill_match = re.search(r'(\d+)号.*?[是查杀狼人]', speech)
                    if gold_match:
                        reported_checks[pid] = {"type": "gold", "target": int(gold_match.group(1))}
                    elif kill_match:
                        reported_checks[pid] = {"type": "kill", "target": int(kill_match.group(1))}
                
                if "女巫" in speech and "我是女巫" in speech:
                    claimed_roles[pid] = "女巫"
                if "猎人" in speech and "我是猎人" in speech:
                    claimed_roles[pid] = "猎人"
        
        # 构建关键信息和分析框架
        analysis_framework = "\n=== 关键信息识别 ===\n"
        
        # 检查自己是否被报金水或查杀
        self_check_info = None
        for pid, check_info in reported_checks.items():
            if check_info.get("target") == player.player_id:
                self_check_info = {
                    "reporter_id": pid,
                    "type": check_info.get("type"),
                    "claimed_role": claimed_roles.get(pid)
                }
                break
        
        if claimed_roles:
            analysis_framework += "从警上发言中识别到的关键信息：\n"
            for pid, role in claimed_roles.items():
                analysis_framework += f"  - {format_player_id(pid)} 声称：{role}\n"
                if pid in reported_checks:
                    check = reported_checks[pid]
                    check_type = "金水（好人）" if check['type'] == 'gold' else "查杀（狼人）"
                    analysis_framework += f"    └─ 报了 {format_player_id(check['target'])} 是 {check_type}\n"
            analysis_framework += "\n"
        
        if self_check_info:
            check_type = "金水（好人）" if self_check_info['type'] == 'gold' else "查杀（狼人）"
            analysis_framework += f"⚠️ 关键：{format_player_id(self_check_info['reporter_id'])} 声称是{self_check_info['claimed_role']}，报你是 {check_type}\n\n"
        
        # 提供思考框架而非答案
        thinking_framework = "\n=== 分析和判断框架 ===\n"
        
        thinking_framework += "**游戏规则理解**：\n"
        thinking_framework += "- 警长拥有1.5票投票权，可以归票带队，死后可移交警徽\n"
        thinking_framework += "- 预言家能验证身份，是好人核心；女巫能救人毒人；猎人能开枪带人\n"
        thinking_framework += "- 神职拿警徽通常对该阵营更有利（更强的带队能力和信息输出）\n\n"
        
        if self_check_info:
            thinking_framework += "**你被报了验人结果，你需要思考**：\n"
            thinking_framework += f"1. {format_player_id(self_check_info['reporter_id'])} 是真{self_check_info['claimed_role']}还是狼人悍跳？如何判断？\n"
            thinking_framework += f"   - 你知道自己的真实身份是{player.role.name}，验人结果是否准确？\n"
            thinking_framework += f"   - 如果准确，说明他很可能是真的；如果不准确，说明他在撒谎\n"
            thinking_framework += f"2. 如果他是真的，让他拿警徽对你的阵营有何影响？\n"
            thinking_framework += f"3. 如果他是假的，投给他会有什么后果？\n"
            thinking_framework += f"4. 还有其他候选人吗？相比之下谁更值得投票？\n"
            thinking_framework += f"5. 综合分析：哪个选择最有利于你的阵营获胜？\n\n"
        elif claimed_roles:
            thinking_framework += "**场上有人跳身份，你需要思考**：\n"
            thinking_framework += "1. 这些身份声称是否可信？如何判断真假？\n"
            thinking_framework += "2. 如果有多人跳同一身份（对跳），谁更可能是真的？\n"
            thinking_framework += "3. 神职拿警徽对各阵营的影响是什么？\n"
            thinking_framework += "4. 你应该投给谁才能最大化你的阵营胜率？\n\n"
        else:
            thinking_framework += "**本轮警上无人跳明身份，你需要思考**：\n"
            thinking_framework += "1. 从发言质量、逻辑清晰度判断谁更可信\n"
            thinking_framework += "2. 谁的发言更像好人？谁更可疑？\n"
            thinking_framework += "3. 你的投票如何影响局势？\n"
            thinking_framework += "4. 哪个选择最有利于你的阵营？\n\n"
        
        # 特殊情况：狼人阵营的额外思考点
        if player.role.team.value == "evil":
            thinking_framework += "**狼人阵营的额外考虑**：\n"
            thinking_framework += "- 你的队友：" + ", ".join([format_player_id(p.player_id) for p in game_state.alive_players if p.role.team.value == "evil" and p.player_id != player.player_id]) + "\n"
            thinking_framework += "- 你的队友有人在警上吗？帮他拿警徽是否有利？\n"
            thinking_framework += "- 场上如果有真预言家跳明，你是对跳压制还是倒钩融入？\n"
            thinking_framework += "- 没有固定答案，要根据你的风格、队友情况、场上形势独立判断\n\n"
        
        # ⚠️ 重要：检查当前玩家是否是候选人（上警玩家）
        is_candidate = player.player_id in candidates
        candidate_warning = ""
        if is_candidate:
            candidate_warning = "\n🚫 **⚠️⚠️⚠️ 重要：你是警上玩家（候选人），你没有投票权！⚠️⚠️⚠️**\n"
            candidate_warning += "- **只有警下玩家（未上警的玩家）才有投票权！**\n"
            candidate_warning += "- **你上警后已经失去了投票选警长的权利！**\n"
            candidate_warning += "- **你只能通过警上发言争取警徽，但无法通过投票影响警长选举结果！**\n"
            candidate_warning += "- **如果你返回投票目标，你的投票将被忽略！**\n\n"
        
        prompt = f"""现在是警长投票阶段。{"⚠️ 注意：你是警上玩家，没有投票权！" if is_candidate else "你需要投票给一名候选人。"}

{candidate_warning if candidate_warning else ""}
=== 你的身份 ===
你是：{format_player_id(player.player_id)}
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}
阵营目标：{"淘汰所有狼人" if player.role.team.value == "good" else "狼人数量 >= 好人数量"}
{"⚠️ 你是警上玩家（候选人），没有投票权！" if is_candidate else "你是警下玩家，拥有投票权！"}

=== 候选人 ===
{candidates_info}

{speeches_text}

{analysis_framework}

{thinking_framework}

=== 你的决策目标 ===
你的一切决策都应该以**帮助你的阵营获胜**为最终目标。

请基于以上信息，进行独立思考和分析：
1. 识别关键信息（谁跳了什么身份，验人结果是什么）
2. 判断真假（基于逻辑、自己的身份、场上形势）
3. 分析影响（每个选择对你的阵营胜率的影响）
4. 做出决策（选择最有利于你的阵营获胜的候选人）

⚠️ 重要：
- 没有固定答案，要根据具体情况独立判断
- 不要被"应该"束缚，要思考"为什么"
- 你的目标是胜利，而不是遵循某个固定玩法

{f"⚠️⚠️⚠️ **关键规则提醒** ⚠️⚠️⚠️：\n- **只有警下玩家（未上警的玩家）才有投票权！**\n- **警上玩家（候选人）没有投票权！**\n- **请务必从候选人列表中选择，不要投给不在列表中的玩家。**\n" if not is_candidate else "⚠️ 注意：你是警上玩家，没有投票权。如果你返回投票目标，你的投票将被忽略。\n"}

请以JSON格式返回：{{"target_id": <候选人编号>, "reason": "<你的分析思考过程和判断>"}}"""
        return prompt
    
    @staticmethod
    def build_speech_order_decision_prompt(player: Player, game_state: GameState, 
                                          alive_players: List[Player], 
                                          deaths: List[str]) -> str:
        """
        构建警长决定发言顺序的提示词
        
        Args:
            player: 警长玩家
            game_state: 游戏状态
            alive_players: 存活玩家列表（已排序）
            deaths: 死亡玩家列表（字符串格式）
        
        Returns:
            完整的提示词
        """
        # 构建存活玩家信息（不包括警长自己，因为警长要最后发言）
        alive_others = [p for p in alive_players if p.player_id != player.player_id]
        alive_others_info = ", ".join([f"{format_player_id(p.player_id)} ({p.name})" 
                                      for p in alive_others])
        
        # 构建死亡信息
        deaths_info = ""
        if deaths:
            deaths_info = f"\n昨晚死亡：{', '.join(deaths)}"
        else:
            deaths_info = "\n昨晚是平安夜。"
        
        # 确定警长的左右玩家
        sheriff_index = None
        left_player = None
        right_player = None
        for i, p in enumerate(alive_players):
            if p.player_id == player.player_id:
                sheriff_index = i
                # 左（前一个）
                if i > 0:
                    left_player = alive_players[i - 1]
                else:
                    left_player = alive_players[-1]  # 循环到最后一个
                # 右（后一个）
                if i < len(alive_players) - 1:
                    right_player = alive_players[i + 1]
                else:
                    right_player = alive_players[0]  # 循环到第一个
                break
        
        left_info = f"{format_player_id(left_player.player_id)} ({left_player.name})" if left_player else "无"
        right_info = f"{format_player_id(right_player.player_id)} ({right_player.name})" if right_player else "无"
        
        prompt = f"""你是警长，现在需要决定本轮白天阶段的发言顺序。你将最后一个发言进行归票。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
你是：{format_player_id(player.player_id)} (警长)
存活玩家（除你外）：{alive_others_info}{deaths_info}

=== 发言顺序规则 ===
1. **你必须最后一个发言**（用于归票）
2. **你决定从警左还是警右开始发言**
   - **警左（你的左边）**：{left_info}
   - **警右（你的右边）**：{right_info}
3. **你决定发言方向**
   - **顺时针**：按玩家编号从小到大（如1→2→3...→12→1）
   - **逆时针**：按玩家编号从大到小（如12→11→10...→1→12）

=== 决策说明 ===
- **警左/警右**：决定从你的左边还是右边的玩家开始发言
- **顺时针/逆时针**：决定发言的遍历方向
- 例如：
  - 如果选择"警右 + 顺时针"：从你右边的玩家开始，按编号从小到大发言，最后到你
  - 如果选择"警左 + 逆时针"：从你左边的玩家开始，按编号从大到小发言，最后到你

💡 **战术考量**：
- 你可能想让某个特定位置的玩家先发言或后发言
- 你可能想通过发言顺序影响局势走向
- 考虑场上存活玩家的分布和位置

请以JSON格式返回你的决定：
{{"start_from": "left" 或 "right", "direction": "clockwise" 或 "counterclockwise", "reason": "<简要说明选择理由>"}}

说明：
- "start_from": "left" 表示从警左开始，"right" 表示从警右开始
- "direction": "clockwise" 表示顺时针，"counterclockwise" 表示逆时针"""
        
        return prompt

