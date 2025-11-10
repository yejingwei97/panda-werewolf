"""
遗言阶段
"""
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.ai.ai_player import AIPlayer
from panda_werewolf.ai.prompts import PromptBuilder
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class LastWordsPhase:
    """遗言阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer], 
                 night_results: Dict[str, Any], info_manager=None):
        self.game_state = game_state
        self.ai_players = ai_players
        self.night_results = night_results
        self.info_manager = info_manager
    
    async def execute(self):
        """
        执行遗言阶段
        规则：
        - 首夜被狼人击杀（且未被救）有遗言
        - 被女巫毒杀无遗言
        - 后续夜晚死亡无遗言
        """
        logger.info("========== 遗言阶段 ==========")
        
        # 收集首夜死亡且有遗言资格的玩家
        dead_players = []
        
        # 检查被狼人攻击但没被救的玩家（有遗言）
        attacks = self.night_results.get("attacks", [])
        saves = self.night_results.get("saves", [])
        saved_ids = {s["target_id"] for s in saves}
        
        for attack in attacks:
            target_id = attack["target_id"]
            if target_id not in saved_ids:
                player = next((p for p in self.game_state.players 
                              if p.player_id == target_id), None)
                if player and not player.alive:
                    dead_players.append(player)
        
        # 被女巫毒死的玩家无遗言（规则要求）
        # poisons = self.night_results.get("poisons", [])
        # 不添加被毒死的玩家到遗言列表
        
        # 首夜死亡的玩家发表遗言
        if dead_players:
            logger.info(f"首夜死亡玩家：{', '.join([f'Player {p.player_id} ({p.name})' for p in dead_players])}")
            
            for dead_player in dead_players:
                ai_player = self.ai_players[dead_player.player_id]
                
                try:
                    # 生成遗言
                    prompt = PromptBuilder.build_last_words_prompt(dead_player, self.game_state)
                    messages = [{"role": "user", "content": prompt}]
                    from panda_werewolf.config import get_config
                    config = get_config()
                    response = await ai_player.llm_service.generate_text(messages, temperature=config.game.ai_temperature_general)
                    
                    last_words = response.strip()
                    # 限制长度（上限100字）
                    if len(last_words) > 100:
                        last_words = last_words[:100] + "..."
                    
                    logger.info(f"{format_player_id(dead_player.player_id)} ({dead_player.name}) 的遗言：\"{last_words}\"")
                    
                    # 记录遗言事件
                    event = GameEvent(
                        event_type="last_words",
                        round_number=self.game_state.round_number,
                        phase="last_words",
                        player_id=dead_player.player_id,
                        content=last_words
                    )
                    self.game_state.add_event(event)
                    
                    # 广播遗言信息给所有玩家（公共信息）
                    if self.info_manager:
                        self.info_manager.god_role.announce_last_words(
                            player_id=dead_player.player_id,
                            player_name=dead_player.name,
                            role_name=dead_player.role.name,
                            last_words=last_words,
                            round_number=self.game_state.round_number,
                            phase="last_words"
                        )
                    
                except Exception as e:
                    logger.error(f"{format_player_id(dead_player.player_id)} 生成遗言失败: {str(e)}")
                    logger.info(f"{format_player_id(dead_player.player_id)} ({dead_player.name}) 的遗言：\"我是{dead_player.role.name}，希望大家能找出真正的狼人。\"")
        else:
            logger.info("首夜无人死亡，跳过遗言环节")

