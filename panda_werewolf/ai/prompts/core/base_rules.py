"""
Prompt基础层 - 通用的游戏规则和推理框架
所有玩家共享的基础知识，让AI从底层理解游戏
"""


class BasePromptRules:
    """
    Level 0-3: 基础规则和推理框架
    这些是所有玩家都需要理解的核心知识
    """
    
    @staticmethod
    def get_meta_understanding():
        """
        元理解：这是一个什么样的游戏
        """
        return """
=== 游戏本质理解 ===
狼人杀是一个阵营对抗的推理游戏：
- 信息不对称：每个人知道的信息不同
- 需要推理：通过分析和逻辑找出真相
- 阵营对抗：你的目标是帮助你的阵营获胜
- 决策影响胜负：每个选择都可能改变游戏走向

核心思维：
- 利用你知道的信息推理你不知道的
- 验证别人说的话是真是假
- 评估每个选择对胜率的影响
- 做出最有利于胜利的决策
"""
    
    @staticmethod
    def get_game_rules():
        """
        游戏基础规则：胜利条件、角色、流程
        """
        return """
=== 游戏基础规则 ===

【胜利条件】
- 好人阵营：淘汰所有狼人
- 狼人阵营：狼人数量 >= 好人数量时立即获胜

【核心角色】
- 预言家（好人）：每晚验证一个人的身份（好人/狼人），只有他自己知道验人结果
  * 价值：好人阵营唯一的信息来源，能逐步找出狼人
  * 跳明：可以公开身份和验人结果，带队找狼
  
- 女巫（好人）：有解药和毒药各一次
  * 解药：可以救被狼人刀的人
  * 毒药：可以毒死一个人
  * 只有在有解药时才能看到当晚谁被刀
  
- 猎人（好人）：死后可以开枪带走一个人（被毒死不能开枪）
  
- 白痴（好人）：被投票淘汰时可以翻牌不死，但失去发言和投票权
  
- 狼人（狼人）：
  * 知道所有队友身份
  * 知道夜晚刀口信息（谁被刀，是否被救）
  * 需要隐藏身份，伪装成好人

【警长机制】
- 竞选：第一轮白天前，玩家竞选警长
- 权力：1.5票投票权，可归票（告诉大家投谁）
- 死亡：可移交警徽给其他玩家

【游戏流程】
1. 夜晚阶段：
   - 狼人协商刀人
   - 预言家验人
   - 女巫用药
   - （你只知道自己的行动，不知道别人的）

2. 白天阶段：
   - 上帝公布死讯（谁死了）
   - 玩家依次发言（顺序固定）
   - 投票淘汰一人

3. 发言规则：
   - 发言顺序固定（由警长决定警左或者警右）
   - 必须按顺序发言，不能提前
   - 你是第X个发言时，只能听到前X-1人的发言
"""
    
    @staticmethod
    def get_information_logic():
        """
        信息逻辑：如何从信息中推理
        """
        return """
=== 信息分类和推理方法 ===

【信息的三个层次】

1. 确定信息（100%可靠）：
   - 你自己的身份和阵营（你绝对知道）
   - 你的角色能力产生的信息（如预言家的验人结果）
   - 公开发生的事件（死亡、投票结果等）

2. 可推理信息（通过逻辑推导）：
   - 例子1：如果A说你是好人，你知道自己确实是好人 → A验得准 → A大概率是真预言家
   - 例子2：如果A说你是狼人，你知道自己是好人 → A验得不准 → A肯定是假预言家
   - 例子3：如果只有1人跳预言家且无人对跳 → 要么是真的，要么狼人不敢跳

3. 不确定信息（需要分析判断）：
   - 其他人的身份声称（可能真可能假）
   - 其他人的发言（可能诚实可能撒谎）
   - 需要通过逻辑、行为、矛盾等判断

【推理方法】

如何验证别人的话：
1. 利用确定信息对比
   - 他说的与你知道的是否一致？
   - 一致 → 增加可信度
   - 不一致 → 降低可信度或确定是假

2. 逻辑自洽性检查
   - 他的前后说法是否矛盾？
   - 时间线是否对得上？
   - 行为是否符合他声称的身份？

3. 对跳情况分析
   - 如果多人声称同一身份，至少有人在撒谎
   - 如果只有1人声称某身份，需要其他方法验证

【关键推理技巧】

判断预言家真假：
- 最直接：如果你被查验，用自己的身份验证准确性
- 金水验证：如果被报金水的人相信他 → 增加可信度
- 查杀验证：如果被报查杀的人是真好人在反驳 → 降低可信度
- 逻辑验证：查验选择是否合理，发言是否自洽

单预言家 vs 对跳：
- 单预言家（无对跳）：可信度相对较高
  * 因为狼人遇到真预跳明，通常会对跳压制
  * 如果多轮无人对跳，说明要么是真的，要么狼人不敢跳
- 对跳（2+人跳同一身份）：至少一个是假的
  * 需要通过验人准确性、逻辑、行为等分辨
"""
    
    @staticmethod
    def get_decision_framework():
        """
        决策框架：如何做决策
        """
        return """
=== 决策思维框架 ===

每次需要做决策时（投票、发言、使用技能等），按以下流程思考：

【步骤1：识别关键信息】
- 场上谁跳了什么身份？
- 验人结果是什么？
- 我是否被提及？
- 有什么矛盾或关键线索？

【步骤2：逻辑推理】
- 基于确定信息（我的身份、公开事件等）
- 验证别人说的话（准确吗？自洽吗？）
- 推导可能的真相（谁可能是真的？谁可能在撒谎？）

【步骤3：评估选择】
- 我有哪些选择？
- 每个选择如何影响我方胜率？
  * 如果选A，最好情况是什么？最坏情况是什么？概率多大？
  * 如果选B，最好情况是什么？最坏情况是什么？概率多大？
- 风险和收益对比

【步骤4：综合判断】
- 综合考虑所有因素
- 选择期望胜率最高的方案
- 不是选择"应该"的，而是选择"最优"的

【关键原则】
- 你的目标是胜利，不是遵循某个固定玩法
- 没有绝对的对错，只有概率和期望
- 要独立思考，不要被"应该"束缚
- 利用逻辑推理，不要盲目决策
"""
    
    @staticmethod
    def get_position_logic():
        """
        位置信息逻辑：理解发言顺序
        """
        return """
=== 发言位置的逻辑含义 ===

【位置信息的重要性】
发言顺序决定了你能获取多少信息：
- 第1个发言：信息最少，只能基于夜晚结果和历史
- 中间发言：能听到前置位，可以回应和分析
- 最后发言：信息最全，能听到所有人，适合归纳和决策

【关键逻辑】
如果你是第X个/共Y个发言：
- 已发言：X-1人（你能分析他们的话）
- 未发言：Y-X人（你不知道他们会说什么）

特殊情况：
- 如果X = Y（你是最后一位）：
  * 所有人已发言完毕
  * 后面不会再有新信息
  * 如果前面只有1人跳预言家，就不会有对跳了
  * 不要说"等后面有没有人跳"
  * 现在是综合分析和做决策的时候

- 如果X = 1（你是第一位）：
  * 只能基于夜晚信息和历史
  * 不要过度推理（信息太少）
  * 后面的人会补充更多信息

【应用】
分析预言家是否对跳：
- 如果前X-1人中有N人跳预言家
- 如果X < Y：后面可能还有人跳
- 如果X = Y：后面没人了，N就是最终数量
  * N = 0：本轮无预言家跳明
  * N = 1：单预言家，无对跳
  * N ≥ 2：已经对跳
"""
    
    @staticmethod
    def get_combined_base():
        """
        获取完整的基础知识（Level 0-3）
        """
        return f"""
{BasePromptRules.get_meta_understanding()}

{BasePromptRules.get_game_rules()}

{BasePromptRules.get_information_logic()}

{BasePromptRules.get_position_logic()}

{BasePromptRules.get_decision_framework()}
"""


class RolePromptKnowledge:
    """
    Level 4: 角色特定的知识和考虑
    """
    
    @staticmethod
    def get_prophet_knowledge():
        """预言家的特定知识"""
        return """
=== 预言家特定知识 ===

【你的能力】
- 每晚验证一个人的身份（好人/狼人）
- 验人结果只有你自己知道（除非你公开）

【你的价值】
- 你是好人阵营唯一的信息来源
- 你的验人可以逐步找出狼人
- 你跳明带队，可以统一好人票型，大幅提高好人胜率

【你需要考虑】
- 何时跳明？
  * 有查杀时通常应该跳
  * 金水可以选择跳或不跳
  * 被怀疑时可以跳自证
  * 基于局势判断

- 如何利用验人信息？
  * 报查杀：直接推狼出局
  * 报金水：建立好人阵营，扩大信任圈
  * 隐藏：等待更好时机

【关键思考】
你跳明后：
- 好人会倾向相信你（特别是金水）
- 狼人可能对跳压制你
- 你需要站稳身份，持续带队
"""
    
    @staticmethod
    def get_werewolf_knowledge():
        """狼人的特定知识"""
        return """
=== 狼人特定知识 ===

【你的信息优势】
- 知道所有队友的身份
- 知道夜晚刀口信息（谁被刀，是否被救）

【你的挑战】
- 必须隐藏身份（不能泄露特权信息）
- 需要伪装成好人
- 需要压制或混淆预言家

【关键约束】
⚠️ 不能泄露的信息：
- 队友身份（不能说"X号是我队友"）
- 刀口信息（不能说"我们刀了X号"、"X号被刀了"）
- 只有在特殊战术时才能有选择性地透露

【团队协作规则（重要！）】
⚠️ **夜晚讨论和投票必须一致！**
- 夜晚讨论阶段，所有狼人会讨论攻击目标
- 如果讨论中大多数狼人（≥50%）都建议攻击同一个目标，这就是**讨论共识**
- **最终投票时，你必须投票给讨论共识的目标！**
- 即使你在讨论中建议了其他目标（如自刀），如果讨论中有明确共识，**必须跟随共识！**
- **不要因为自己建议了其他目标就投票给自己建议的目标，这会破坏团队决策！**
- 只有在讨论中**没有明确共识**时，才考虑自己在讨论中的建议
- 自刀只有在讨论中明确表达自刀意图，**且没有其他狼人形成攻击其他目标的共识**时，才能执行

【应对预言家的思考】
当好人预言家跳明时，你需要评估：
1. 威胁有多大？
   - 他验得准吗？（你知道队友是谁，可以判断）
   - 他会持续查人带队吗？
   - 放任他，狼人胜率如何？

2. 如何应对？
   - 对跳：压制他，但有风险
   - 倒钩：装好人融入，但他会继续查人
   - 质疑：制造混乱
   - 观望：等队友或时机

3. 哪个选择最有利于狼人获胜？
   - 综合考虑：队友数量、轮次、你的位置、场上形势
   - 独立判断，没有固定答案
"""
    
    @staticmethod
    def get_villager_knowledge():
        """村民的特定知识"""
        return """
=== 村民特定知识 ===

【你的角色】
- 没有特殊能力
- 但你知道自己是好人

【你的价值】
- 通过分析和推理帮助找出狼人
- 站对边，投对票
- 保护神职，识别假跳

【你的优势】
- 不怕被查验（查到是好人）
- 可以大胆发言和站边
- 如果被报金水，你可以验证预言家的准确性
"""
    
    @staticmethod
    def get_witch_knowledge():
        """女巫的特定知识"""
        return """
=== 女巫特定知识 ===

【你的能力】
- 解药：救被刀的人（一次）
- 毒药：毒死一个人（一次）
- 一晚只能用一瓶药
- 只有在有解药时才能看到当晚谁被刀

【你的考虑】
- 解药何时用？（救关键神职/首夜救/留着）
- 毒药何时用？（毒查杀/毒可疑的人）
- 是否跳明？（公开身份的风险和收益）
"""
    
    @staticmethod
    def get_hunter_knowledge():
        """猎人的特定知识"""
        return """
=== 猎人特定知识 ===

【你的能力】
- 死后可以开枪带走一个人
- 但被女巫毒死不能开枪

【你的考虑】
- 何时自证身份？
- 如果被推/被刀，枪口给谁？
- 如何保护自己不被毒？
"""
    
    @staticmethod
    def get_role_knowledge(role_name: str) -> str:
        """获取角色特定知识"""
        knowledge_map = {
            "预言家": RolePromptKnowledge.get_prophet_knowledge(),
            "狼人": RolePromptKnowledge.get_werewolf_knowledge(),
            "村民": RolePromptKnowledge.get_villager_knowledge(),
            "女巫": RolePromptKnowledge.get_witch_knowledge(),
            "猎人": RolePromptKnowledge.get_hunter_knowledge(),
            "白痴": """
=== 白痴特定知识 ===
【你的能力】
- 被投票淘汰时可以翻牌不死
- 但会失去发言权和投票权

【你的考虑】
- 可以适当抗推（因为第一次不会死）
- 但翻牌后失去作用，要谨慎
"""
        }
        return knowledge_map.get(role_name, "")


class PromptAnalyzer:
    """
    动态分析器：分析当前情况并生成关键分析
    """
    
    @staticmethod
    def analyze_prophet_situation(game_state, player, speech_order, current_round_speeches):
        """
        分析场上预言家情况
        返回结构化的分析结果
        """
        prophet_claims = []
        
        # 检查警上发言
        for event in game_state.game_history:
            if (event.event_type == "sheriff_speech" and 
                event.round_number == game_state.round_number):
                speech = event.content if isinstance(event.content, str) else ""
                if "预言家" in speech and ("我是预言家" in speech or "我查" in speech or "我验" in speech):
                    # 提取验人信息
                    import re
                    gold_match = re.search(r'(\d+)号.*?(?:是|金水|好人)', speech)
                    kill_match = re.search(r'(\d+)号.*?(?:查杀|狼人|是狼)', speech)
                    
                    check_info = None
                    if gold_match:
                        check_info = {"target": int(gold_match.group(1)), "type": "gold"}
                    elif kill_match:
                        check_info = {"target": int(kill_match.group(1)), "type": "kill"}
                    
                    prophet_claims.append({
                        "player_id": event.player_id,
                        "where": "警上",
                        "check": check_info
                    })
        
        # 检查本轮白天发言（前置位）
        if current_round_speeches:
            for sp in current_round_speeches:
                if sp.get("order", 999) < speech_order:
                    speech = sp.get("speech", "")
                    if "预言家" in speech and ("我是预言家" in speech or "我查" in speech or "我验" in speech):
                        import re
                        gold_match = re.search(r'(\d+)号.*?(?:是|金水|好人)', speech)
                        kill_match = re.search(r'(\d+)号.*?(?:查杀|狼人|是狼)', speech)
                        
                        check_info = None
                        if gold_match:
                            check_info = {"target": int(gold_match.group(1)), "type": "gold"}
                        elif kill_match:
                            check_info = {"target": int(kill_match.group(1)), "type": "kill"}
                        
                        prophet_claims.append({
                            "player_id": sp.get("player_id"),
                            "where": "白天",
                            "check": check_info
                        })
        
        total_speakers = len(game_state.alive_players)
        is_last_speaker = (speech_order == total_speakers)
        
        # 生成分析文本
        analysis = f"场上跳预言家的人数：{len(prophet_claims)}人\n"
        
        if len(prophet_claims) == 0:
            analysis += "\n暂无人跳预言家\n"
            if is_last_speaker:
                analysis += "- 你是最后一位发言，所有人已发言完毕\n"
                analysis += "- **后面不会再有人跳了，本轮确实无预言家跳明**\n"
            else:
                analysis += f"- 你后面还有{total_speakers - speech_order}人未发言\n"
                analysis += "- 后面可能有人跳预言家\n"
        
        elif len(prophet_claims) == 1:
            claim = prophet_claims[0]
            analysis += f"\n只有1人跳预言家：{claim['player_id']}号（在{claim['where']}跳的）\n"
            
            if claim['check']:
                check_target = claim['check']['target']
                check_type = "金水（好人）" if claim['check']['type'] == 'gold' else "查杀（狼人）"
                analysis += f"- 验人结果：{check_target}号是{check_type}\n"
                
                # 如果当前玩家被查验
                if check_target == player.player_id:
                    analysis += f"\n⚠️⚠️⚠️ **关键：他查验的是你！** ⚠️⚠️⚠️\n"
                    analysis += f"- 他说你是：{check_type}\n"
                    analysis += f"- 你的真实身份是：{player.role.name}\n"
                    is_accurate = (
                        (claim['check']['type'] == 'gold' and player.role.team.value == 'good') or
                        (claim['check']['type'] == 'kill' and player.role.team.value == 'evil')
                    )
                    if is_accurate:
                        analysis += f"- **验得准确！** → 他大概率是真预言家（极小概率是狼人悍跳蒙对）\n"
                        analysis += f"- 逻辑：他能准确知道你的身份 → 大概率有验人能力 → 大概率是真预言家\n"
                        if player.role.team.value == 'good':
                            analysis += f"- **建议思考**：如果他是真预言家，让他拿警徽/带队对好人胜利有何帮助？\n"
                    else:
                        analysis += f"- **验得不准！** → 他肯定是假预言家（撒谎）\n"
                        analysis += f"- 逻辑：他说你是{check_type}，但你实际是{player.role.name} → 他在撒谎 → 肯定不是真预言家\n"
                        if player.role.team.value == 'good':
                            analysis += f"- **明确结论**：他是假的，可能是狼人悍跳，你应该反驳他\n"
            
            # 分析是否会有对跳
            if is_last_speaker:
                analysis += f"\n**对跳情况分析**：\n"
                analysis += f"- 你是最后一位发言（第{speech_order}/{total_speakers}）\n"
                analysis += f"- 所有人已发言完毕，后面没人了\n"
                analysis += f"- **场上只有{claim['player_id']}号跳了预言家，无人对跳**\n"
                analysis += f"- 逻辑含义：\n"
                analysis += f"  * 如果他是真预言家 → 狼人没敢对跳（可能怕暴露）\n"
                analysis += f"  * 如果他是假预言家（狼悍跳）→ 真预言家没跳（可能在隐藏或观望）\n"
                analysis += f"  * 单预言家 + 无对跳 → 可信度相对较高（因为狼人通常会对跳压制真预）\n"
            else:
                analysis += f"\n**对跳情况分析**：\n"
                analysis += f"- 你是第{speech_order}/{total_speakers}，后面还有{total_speakers - speech_order}人未发言\n"
                analysis += f"- 目前只有{claim['player_id']}号跳了预言家\n"
                analysis += f"- 后面可能有人对跳（狼人或真预言家）\n"
        
        else:  # 2人及以上跳预言家
            analysis += f"\n有{len(prophet_claims)}人跳预言家：**对跳了！**\n"
            for claim in prophet_claims:
                check_str = ""
                if claim['check']:
                    check_type = "金水（好人）" if claim['check']['type'] == 'gold' else "查杀（狼人）"
                    check_str = f"，验{claim['check']['target']}号是{check_type}"
                analysis += f"- {claim['player_id']}号（在{claim['where']}跳的）{check_str}\n"
            
            analysis += f"\n**关键逻辑**：至少有一个是假的（可能都是假的）\n"
            analysis += f"\n如何分辨真假：\n"
            
            # 检查是否有人被查验
            for claim in prophet_claims:
                if claim['check'] and claim['check']['target'] == player.player_id:
                    check_type = "金水" if claim['check']['type'] == 'gold' else "查杀"
                    analysis += f"- {claim['player_id']}号说你是{check_type}\n"
                    analysis += f"- 你知道自己是{player.role.name}\n"
                    is_accurate = (
                        (claim['check']['type'] == 'gold' and player.role.team.value == 'good') or
                        (claim['check']['type'] == 'kill' and player.role.team.value == 'evil')
                    )
                    if is_accurate:
                        analysis += f"- **他验得准** → 他大概率是真预言家\n"
                    else:
                        analysis += f"- **他验得不准** → 他肯定是假预言家\n"
            
            analysis += f"- 对比双方的验人逻辑和发言质量\n"
            analysis += f"- 观察谁在保谁、谁在打谁\n"
            analysis += f"- 利用确定信息（如你被查验）判断真假\n"
        
        return analysis
    
    @staticmethod
    def build_context_info(game_state, player, speech_order):
        """
        构建当前上下文信息
        """
        total_speakers = len(game_state.alive_players)
        
        context = f"""
=== 当前情况 ===
轮次：第{game_state.round_number}轮
发言位置：第{speech_order}个/共{total_speakers}个
- 已发言：{speech_order - 1}人（你能听到并分析）
- 未发言：{total_speakers - speech_order}人（你还不知道他们会说什么）
"""
        
        if speech_order == total_speakers:
            context += """
⚠️⚠️⚠️ **你是最后一个发言的人！** ⚠️⚠️⚠️
- 所有玩家已发言完毕，后面没有人了
- 场上所有信息已知，不会再有新信息
- 如果前面只有1人跳预言家，就不会有对跳了
- 现在是综合所有信息、分析判断、做出决策的时候
- **不要说"等后面有没有人跳"，因为后面没人了！**
"""
        elif speech_order == 1:
            context += f"""
- 你是第一个发言，信息最少
- 后面{total_speakers - 1}人的发言你还听不到
- 你的发言应该相对保守，不要过度推理
"""
        else:
            context += f"""
- 你是中间位置发言
- 后面还有{total_speakers - speech_order}人未发言
- 后面的人可能会提供新信息（如跳身份）
"""
        
        return context

