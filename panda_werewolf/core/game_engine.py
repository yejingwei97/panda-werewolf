"""
游戏引擎 - 核心状态机和流程控制
"""
import random
import os
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.models.role import Role, get_role
from panda_werewolf.core.game_state import GameState
from panda_werewolf.ai.ai_player import AIPlayer
from panda_werewolf.phases.sheriff_phase import SheriffPhase
from panda_werewolf.phases.night_phase import NightPhase
from panda_werewolf.phases.day_phase import DayPhase
from panda_werewolf.phases.voting_phase import VotingPhase
from panda_werewolf.phases.game_end_checker import GameEndChecker
from panda_werewolf.utils.formatter import GameFormatter
from panda_werewolf.utils.game_replay import GameReplaySaver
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
    
    def __init__(self, num_players: int = 12):
        """
        初始化游戏引擎
        
        Args:
            num_players: 玩家数量
        """
        self.num_players = num_players
        self.players: List[Player] = []
        self.game_state: GameState = None
        self.ai_players: Dict[int, AIPlayer] = {}
        self.max_rounds = 20  # 最大轮次限制
        
        # 确保复盘文件保存在项目根目录的 replays/ 目录下
        project_root = _get_project_root()
        replay_dir = os.path.join(project_root, "replays")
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
        
        # 创建AI玩家
        self.ai_players = {}
        for player in self.players:
            self.ai_players[player.player_id] = AIPlayer(player)
        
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
        # 标准12人局配置：4狼人，4村民，4神职（预言家、女巫、猎人、白痴）
        if self.num_players == 12:
            roles = [
                get_role("werewolf"),   # 4个狼人
                get_role("werewolf"),
                get_role("werewolf"),
                get_role("werewolf"),
                get_role("villager"),   # 4个村民
                get_role("villager"),
                get_role("villager"),
                get_role("villager"),
                get_role("seer"),       # 预言家
                get_role("witch"),      # 女巫
                get_role("hunter"),     # 猎人
                get_role("idiot"),      # 白痴
            ]
        # 标准9人局配置：3狼人，3村民，3神职（预言家、女巫、猎人）
        elif self.num_players == 9:
            roles = [
                get_role("werewolf"),
                get_role("werewolf"),
                get_role("werewolf"),
                get_role("villager"),
                get_role("villager"),
                get_role("villager"),
                get_role("seer"),
                get_role("witch"),
                get_role("hunter"),
            ]
        else:
            # 自定义配置（简化：至少2狼人，1预言家，其余村民）
            num_werewolves = max(2, self.num_players // 4)
            roles = [get_role("werewolf") for _ in range(num_werewolves)]
            roles.append(get_role("seer"))
            while len(roles) < self.num_players:
                roles.append(get_role("villager"))
        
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
            
            # 夜晚阶段
            night_phase = NightPhase(self.game_state, self.ai_players)
            night_results = await night_phase.execute()
            await night_phase.apply_night_results(night_results)
            
            # 检查游戏是否结束（夜晚后）
            is_end, result = GameEndChecker.check(self.game_state)
            if is_end:
                print(GameFormatter.format_game_result(self.game_state))
                break
            
            # 第一轮特殊流程：公布死讯 -> 遗言 -> 警长竞选
            if self.game_state.round_number == 1:
                # 处理遗言（首夜死亡有遗言）
                from panda_werewolf.phases.last_words_phase import LastWordsPhase
                last_words_phase = LastWordsPhase(self.game_state, self.ai_players, night_results)
                await last_words_phase.execute()
                
                # 警长竞选（第一轮天亮后）
                if not self.game_state.sheriff_election_done:
                    sheriff_phase = SheriffPhase(self.game_state, self.ai_players)
                    sheriff_id = await sheriff_phase.execute()
                    if sheriff_id:
                        sheriff = next((p for p in self.players if p.player_id == sheriff_id), None)
                        if sheriff:
                            print(f"\n警长竞选结果：{sheriff_id}号玩家 ({sheriff.name}) 当选警长\n")
                    print()
            
            # 白天阶段
            day_phase = DayPhase(self.game_state, self.ai_players)
            speeches = await day_phase.execute(night_results)
            
            # 投票阶段
            voting_phase = VotingPhase(self.game_state, self.ai_players)
            voting_result = await voting_phase.execute()
            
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
            "final_state": self.game_state.to_dict()
        }
        
        try:
            # 使用已初始化的复盘保存器保存最终复盘
            json_path = self.replay_saver.save_replay(self.game_state, self.players, game_result)
            txt_path = self.replay_saver.save_replay_text(self.game_state, self.players, game_result)
            print(f"\n游戏复盘已保存：")
            print(f"  JSON格式: {json_path}")
            print(f"  文本格式: {txt_path}")
        except Exception as e:
            logger.error(f"保存游戏复盘失败: {str(e)}", exc_info=True)
            print(f"\n⚠️  保存游戏复盘失败: {str(e)}")
        
        return game_result

