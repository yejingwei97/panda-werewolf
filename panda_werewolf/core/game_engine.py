
"""
游戏引擎 - 核心状态机和流程控制
"""
import random
import os
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.models.role import Role, get_role
from panda_werewolf.core.game_state import GameState
from panda_werewolf.core.game_info_manager import GameInfoManager
from panda_werewolf.core.god_role import GodRole
from panda_werewolf.core.player_memory import PlayerMemory
from panda_werewolf.core.message_bus import MessageBus, Subscriber, create_default_subscription
from panda_werewolf.ai.ai_player import AIPlayer
from panda_werewolf.phases.sheriff_phase import SheriffPhase
from panda_werewolf.phases.night_phase import NightPhase
from panda_werewolf.phases.day_phase import DayPhase
from panda_werewolf.phases.voting_phase import VotingPhase
from panda_werewolf.phases.game_end_checker import GameEndChecker
from panda_werewolf.utils.formatter import GameFormatter
from panda_werewolf.utils.game_replay import GameReplaySaver
from panda_werewolf.config import BOARD_CONFIGS, BoardConfig, get_config
from panda_common.logger_config import logger


def _get_project_root() -> str:
    """获取项目根目录"""
    current_file = os.path.abspath(__file__)
    # 从当前文件向上查找，直到找到包含 panda_werewolf 目录的目录
    current_dir = os.path.dirname(current_file)
    while current_dir != os.path.dirname(current_dir):  # 未到达根目录
        if os.path.exists(os.path.join(current_dir, "panda_werewolf")):
            return current_dir
        current_dir = os.path.dirname(current_dir)
    # 如果找不到，返回当前文件所在目录的父目录
    return os.path.dirname(os.path.dirname(current_dir))


class GameEngine:
    """游戏引擎"""
    
    def __init__(self, num_players: int = 12, board_name: Optional[str] = None):
        """
        初始化游戏引擎
        
        Args:
            num_players: 玩家数量（当board_name为None时使用）
            board_name: 游戏板型名称（如"预女猎白+狼王"，优先级高于num_players）
        """
        # 配置游戏板型
        if board_name and board_name in BOARD_CONFIGS:
            self.board_config = BOARD_CONFIGS[board_name]
            self.num_players = self.board_config.total_players
            logger.info(f"使用游戏板型：{board_name}，{self.num_players}人局")
        else:
            # 使用默认板型或根据人数选择
            if num_players == 12:
                self.board_config = BOARD_CONFIGS["预女猎白+狼王"]
            elif num_players == 9:
                self.board_config = BOARD_CONFIGS["标准9人局"]
            else:
                self.board_config = None  # 自定义配置
        self.num_players = num_players
        
        self.players: List[Player] = []
        self.game_state: GameState = None
        self.ai_players: Dict[int, AIPlayer] = {}
        
        # 从配置读取最大轮次
        config = get_config()
        self.max_rounds = config.game.max_rounds
        
        # 信息管理系统
        self.info_manager: GameInfoManager = None
        self.player_memories: Dict[int, PlayerMemory] = {}
        
        # 消息总线系统（发布订阅模式）
        self.message_bus: MessageBus = None
        self.player_subscribers: Dict[int, Subscriber] = {}  # {player_id: Subscriber}
        
        # 确保复盘文件保存在项目根目录的 replays/ 目录下
        project_root = _get_project_root()
        config = get_config()
        replay_path = config.game.replay_save_path
        if not os.path.isabs(replay_path):
            replay_dir = os.path.join(project_root, replay_path)
        else:
            replay_dir = replay_path
        self.replay_saver = GameReplaySaver(output_dir=replay_dir)
    
    def initialize_game(self):
        """初始化游戏"""
        logger.info("========== 初始化游戏 ==========")
        
        # 分配角色
        roles = self._assign_roles()
        
        # 创建玩家
        self.players = []
        for i in range(1, self.num_players + 1):
            role = roles[i - 1]
            player = Player(
                player_id=i,
                name=f"Player {i}",
                role=role
            )
            self.players.append(player)
        
        # 创建游戏状态
        self.game_state = GameState(self.players)
        
        # 初始化消息总线系统
        logger.info("初始化消息总线系统...")
        self.message_bus = MessageBus()
        
        # 初始化信息管理系统（保留用于向后兼容和复盘）
        logger.info("初始化信息管理系统...")
        self.info_manager = GameInfoManager(self.game_state)
        god_role = GodRole(self.info_manager, self.message_bus)
        self.info_manager.set_god_role(god_role)
        
        # 为每个玩家创建订阅
        logger.info("为每个玩家创建消息订阅...")
        self.player_subscribers = {}
        for player in self.players:
            # 创建默认订阅规则（OR组合）
            rules = create_default_subscription(player, self.players)
            subscriber = Subscriber(player, rules, rule_operator="OR")
            subscription_id = self.message_bus.subscribe(subscriber)
            self.player_subscribers[player.player_id] = subscriber
            logger.debug(f"玩家 {player.player_id} ({player.role.name}) 已订阅消息总线")
        
        # 为每个玩家创建记忆（记忆系统会从消息总线获取信息）
        logger.info("为每个玩家创建记忆系统...")
        self.player_memories = {}
        for player in self.players:
            memory = PlayerMemory(player, self.info_manager, self.message_bus)
            self.player_memories[player.player_id] = memory
        
        # 自动分配模型（在创建AI玩家之前）
        logger.info("自动分配模型（轮询分配）...")
        from panda_werewolf.services import get_model_manager
        model_manager = get_model_manager()
        player_ids = [p.player_id for p in self.players]
        model_manager.auto_assign_models(player_ids)
        logger.info("模型分配完成")
        logger.info(model_manager.get_model_summary())
        
        # 创建AI玩家（带记忆）
        logger.info("初始化AI玩家...")
        self.ai_players = {}
        for player in self.players:
            memory = self.player_memories[player.player_id]
            self.ai_players[player.player_id] = AIPlayer(player, memory)
        
        # 初始化复盘文件（在游戏开始时创建）
        try:
            json_path, txt_path = self.replay_saver.initialize_replay(self.players)
            logger.info(f"复盘文件已创建：{json_path}")
        except Exception as e:
            logger.warning(f"初始化复盘文件失败: {str(e)}，游戏将继续进行")
        
        # 初始化女巫的解药和毒药
        for player in self.players:
            if player.role.name == "女巫":
                player.has_antidote = True
                player.has_poison = True
        
        # 公布游戏开始信息
        logger.info("公布游戏开始信息...")
        self.info_manager.god_role.announce_game_start(self.players)
        
        # 所有玩家从消息总线拉取初始信息
        for player_id, memory in self.player_memories.items():
            memory.pull_latest_info()
        
        logger.info("游戏初始化完成")
        logger.info(f"玩家配置：{len([p for p in self.players if p.role.team.value == 'evil'])} 狼人, "
                   f"{len([p for p in self.players if p.role.name == '村民'])} 村民, "
                   f"{len([p for p in self.players if p.role.name in ['预言家', '女巫', '猎人', '白痴']])} 神职（"
                   f"{len([p for p in self.players if p.role.name == '预言家'])}预言家, "
                   f"{len([p for p in self.players if p.role.name == '女巫'])}女巫, "
                   f"{len([p for p in self.players if p.role.name == '猎人'])}猎人"
                   f"{', ' + str(len([p for p in self.players if p.role.name == '白痴'])) + '白痴' if len([p for p in self.players if p.role.name == '白痴']) > 0 else ''}）")
    
    def _assign_roles(self) -> List[Role]:
        """
        分配角色
        
        Returns:
            角色列表
        """
        roles = []
        
        # 使用板型配置
        if self.board_config:
            role_names = self.board_config.get_role_list()
            roles = [get_role(name) for name in role_names]
            logger.info(f"使用板型 {self.board_config.board_name} 分配角色：{role_names}")
        else:
            # 自定义配置（简化：至少2狼人，1预言家，其余村民）
            num_werewolves = max(2, self.num_players // 4)
            roles = [get_role("werewolf") for _ in range(num_werewolves)]
            roles.append(get_role("seer"))
            while len(roles) < self.num_players:
                roles.append(get_role("villager"))
            logger.info(f"使用自定义配置分配角色：{self.num_players}人局")
        
        # 随机打乱
        random.shuffle(roles)
        return roles
    
    async def run_game(self) -> Dict[str, Any]:
        """
        运行游戏
        
        Returns:
            游戏结果
        """
        self.initialize_game()
        
        # 打印初始状态
        print(GameFormatter.format_round_header(self.game_state))
        print(GameFormatter.format_players_info(self.game_state))
        print()
        
        # 游戏循环
        while self.game_state.round_number < self.max_rounds:
            # 进入下一轮
            self.game_state.next_round()
            
            # 检查游戏是否已结束（在轮次开始前）
            is_end, result = GameEndChecker.check(self.game_state)
            if is_end:
                print(result)
                break
            
            logger.info(f"\n开始第 {self.game_state.round_number} 轮游戏")
            
            # 公布轮次开始
            self.info_manager.god_role.announce_round_start(self.game_state.round_number)
            
            # 夜晚阶段
            night_phase = NightPhase(self.game_state, self.ai_players, self.info_manager)
            night_results = await night_phase.execute()
            await night_phase.apply_night_results(night_results)
            
            # 检查游戏是否结束（夜晚后）
            is_end, result = GameEndChecker.check(self.game_state)
            if is_end:
                print(GameFormatter.format_game_result(self.game_state))
                break
            
            # 第一轮特殊流程：警长竞选 -> 公布死讯 -> 遗言 -> 发言 -> 投票
            if self.game_state.round_number == 1:
                # 1. 警长竞选（第一轮首先进行）
                if not self.game_state.sheriff_election_done:
                    sheriff_phase = SheriffPhase(self.game_state, self.ai_players, self.info_manager)
                    sheriff_id = await sheriff_phase.execute()
                    if sheriff_id:
                        sheriff = next((p for p in self.players if p.player_id == sheriff_id), None)
                        if sheriff:
                            print(f"\n警长竞选结果：{sheriff_id}号玩家 ({sheriff.name}) 当选警长\n")
                    print()
            
                # 2. 公布死讯（在警长竞选之后，遗言之前）
                logger.info("========== 公布昨夜死亡信息 ==========")
                deaths = []
                attacks = night_results.get("attacks", [])
                saves = night_results.get("saves", [])
                saved_ids = {s["target_id"] for s in saves}
                poisons = night_results.get("poisons", [])
                
                # 收集所有死亡
                for attack in attacks:
                    if attack["target_id"] not in saved_ids:
                        deaths.append(f"{attack['target_id']}号玩家（被狼人攻击）")
                
                for poison in poisons:
                    deaths.append(f"{poison['target_id']}号玩家（被女巫毒死）")
                
                # 生成播报
                if deaths:
                    announcement_text = f"[上帝播报] 昨夜，{', '.join(deaths)} 死亡。共 {len(deaths)} 人死亡。"
                else:
                    announcement_text = "[上帝播报] 昨夜是平安夜。"
                
                logger.info(announcement_text)
                print(announcement_text)
                
                # 记录死讯播报事件到游戏历史（用于复盘）
                from panda_werewolf.core.game_state import GameEvent
                death_event = GameEvent(
                    event_type="death_announcement",
                    round_number=self.game_state.round_number,
                    phase="day",
                    player_id=None,
                    content=announcement_text
                )
                self.game_state.add_event(death_event)
                
                # 2.5 检查首夜死亡玩家中是否有猎人（被刀死亡的猎人可开枪）
                # 规范：开枪技能在公布死讯后立即发动
                for attack in attacks:
                    target_id = attack["target_id"]
                    if target_id not in saved_ids:  # 被刀且未被救
                        target_player = next((p for p in self.players if p.player_id == target_id), None)
                        if target_player and not target_player.alive and target_player.role.name == "猎人":
                            if not target_player.was_poisoned and not target_player.hunter_shot_used:
                                logger.info(f"========== 猎人 {target_id}号 被刀死亡，可以开枪 ==========")
                                ai_player = self.ai_players[target_id]
                                shot_target = await ai_player.make_hunter_shot(self.game_state)
                                if shot_target:
                                    shot_player = next((p for p in self.players if p.player_id == shot_target and p.alive), None)
                                    if shot_player:
                                        target_player.hunter_shot_used = True
                                        shot_player.kill()
                                        logger.info(f"猎人 {target_id}号 开枪带走了 {shot_target}号玩家")
                                        print(f"猎人 {target_id}号 开枪带走了 {shot_target}号玩家")
                                        
                                        # 通过消息总线分发
                                        if self.info_manager:
                                            self.info_manager.god_role.announce_hunter_shot(
                                                target_id, shot_target, self.game_state.round_number
                                            )
                
                # 3. 遗言阶段（首夜死亡有遗言）
                from panda_werewolf.phases.last_words_phase import LastWordsPhase
                last_words_phase = LastWordsPhase(self.game_state, self.ai_players, night_results, self.info_manager)
                await last_words_phase.execute()
            
            # 白天阶段（发言，第一天不再公布死讯）
            day_phase = DayPhase(self.game_state, self.ai_players, self.info_manager, self.message_bus, self.player_subscribers)
            speeches = await day_phase.execute(night_results, is_first_day=(self.game_state.round_number == 1))
            
            # 后续轮次：检查并处理夜间被刀死亡的猎人开枪
            if self.game_state.round_number > 1 and hasattr(self.game_state, 'night_hunters_to_shoot'):
                for hunter_id in getattr(self.game_state, 'night_hunters_to_shoot', []):
                    hunter = next((p for p in self.players if p.player_id == hunter_id), None)
                    if hunter and not hunter.alive and not hunter.hunter_shot_used:
                        logger.info(f"========== 猎人 {hunter_id}号 被刀死亡，可以开枪 ==========")
                        ai_player = self.ai_players[hunter_id]
                        shot_target = await ai_player.make_hunter_shot(self.game_state)
                        if shot_target:
                            shot_player = next((p for p in self.players if p.player_id == shot_target and p.alive), None)
                            if shot_player:
                                hunter.hunter_shot_used = True
                                shot_player.kill()
                                logger.info(f"猎人 {hunter_id}号 开枪带走了 {shot_target}号玩家")
                                print(f"猎人 {hunter_id}号 开枪带走了 {shot_target}号玩家")
                                
                                if self.info_manager:
                                    self.info_manager.god_role.announce_hunter_shot(
                                        hunter_id, shot_target, self.game_state.round_number
                                    )
            
            # 投票阶段（包含放逐后续处理：猎人/狼王开枪、白痴翻牌）
            voting_phase = VotingPhase(self.game_state, self.ai_players, self.info_manager)
            voting_result = await voting_phase.execute()
            
            # 被放逐者遗言阶段（在放逐后续处理之后）
            if voting_result and voting_result.get("eliminated_id"):
                eliminated_id = voting_result["eliminated_id"]
                eliminated_player = next((p for p in self.players if p.player_id == eliminated_id), None)
                
                # 只有非白痴的被放逐者有遗言
                if eliminated_player and not eliminated_player.alive and eliminated_player.role.name != "白痴":
                    logger.info(f"========== {eliminated_id}号玩家遗言 ==========")
                    ai_player = self.ai_players[eliminated_id]
                    
                    try:
                        from panda_werewolf.ai.prompts import PromptBuilder
                        prompt = PromptBuilder.build_last_words_prompt(eliminated_player, self.game_state)
                        messages = [{"role": "user", "content": prompt}]
                        from panda_werewolf.config import get_config
                        config = get_config()
                        response = await ai_player.llm_service.generate_text(messages, temperature=config.game.ai_temperature_general)
                        
                        last_words = response.strip()
                        if len(last_words) > 100:
                            last_words = last_words[:100] + "..."
                        
                        logger.info(f"{eliminated_id}号玩家的遗言：\"{last_words}\"")
                        print(f"\n{eliminated_id}号玩家的遗言：\"{last_words}\"\n")
                        
                        # 记录遗言事件
                        from panda_werewolf.core.game_state import GameEvent
                        event = GameEvent(
                            event_type="last_words",
                            round_number=self.game_state.round_number,
                            phase="voting",
                            player_id=eliminated_id,
                            content=last_words
                        )
                        self.game_state.add_event(event)
                        
                        # 广播遗言信息给所有玩家（公共信息）
                        if self.info_manager:
                            self.info_manager.god_role.announce_last_words(
                                player_id=eliminated_id,
                                player_name=eliminated_player.name,
                                role_name=eliminated_player.role.name,
                                last_words=last_words,
                                round_number=self.game_state.round_number,
                                phase="voting"
                            )
                    except Exception as e:
                        logger.error(f"{eliminated_id}号玩家生成遗言失败: {str(e)}")
            
            # 打印本轮摘要
            round_summary = GameFormatter.format_round_summary(
                self.game_state, night_results, speeches, voting_result
            )
            print(round_summary)
            print()
            
            # 检查游戏是否结束（投票后）
            is_end, result = GameEndChecker.check(self.game_state)
            if is_end:
                print(GameFormatter.format_game_result(self.game_state))
                break
        
        # 如果达到最大轮次仍未结束
        if self.game_state.round_number >= self.max_rounds:
            logger.warning("达到最大轮次限制，游戏强制结束")
            self.game_state.phase = "ended"
            self.game_state.game_result = "达到最大轮次限制，游戏强制结束"
            print(GameFormatter.format_game_result(self.game_state))
        
        # 保存游戏复盘
        game_result = {
            "result": self.game_state.game_result,
            "rounds": self.game_state.round_number,
            "final_state": self.game_state.to_dict(),
            "info_flow": self.info_manager.export_for_replay(),  # 信息流数据
            "player_memories": {  # 玩家记忆数据
                player_id: memory.export_for_replay()
                for player_id, memory in self.player_memories.items()
            },
            "message_bus": self.message_bus.export_for_replay()  # 消息总线历史
        }
        
        try:
            # 使用已初始化的复盘保存器保存最终复盘
            json_path = self.replay_saver.save_replay(self.game_state, self.players, game_result)
            txt_path = self.replay_saver.save_replay_text(self.game_state, self.players, game_result)
            print(f"\n游戏复盘已保存：")
            print(f"  JSON格式: {json_path}")
            print(f"  文本格式: {txt_path}")
            
            # 打印信息统计
            info_stats = self.info_manager.get_statistics()
            logger.info(f"信息统计: 总计 {info_stats['total_info_count']} 条信息")
        except Exception as e:
            logger.error(f"保存游戏复盘失败: {str(e)}", exc_info=True)
            print(f"\n⚠️  保存游戏复盘失败: {str(e)}")
        
        return game_result

