"""
遗言阶段
"""
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.ai.ai_player import AIPlayer
from panda_werewolf.ai.prompt_builder import PromptBuilder
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class LastWordsPhase:
    """遗言阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer], 
                 night_results: Dict[str, Any]):
        self.game_state = game_state
        self.ai_players = ai_players
        self.night_results = night_results
    
    async def execute(self):
        """
        执行遗言阶段
        首夜死亡的玩家可以发表遗言
        """
        logger.info("========== 遗言阶段 ==========")
        
        # 收集首夜死亡的玩家
        dead_players = []
        
        # 检查被狼人攻击但没被救的玩家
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
        
        # 检查被女巫毒死的玩家
        poisons = self.night_results.get("poisons", [])
        for poison in poisons:
            player = next((p for p in self.game_state.players 
                          if p.player_id == poison["target_id"]), None)
            if player and not player.alive:
                dead_players.append(player)
        
        # 首夜死亡的玩家发表遗言
        if dead_players:
            logger.info(f"首夜死亡玩家：{', '.join([f'Player {p.player_id} ({p.name})' for p in dead_players])}")
            
            for dead_player in dead_players:
                ai_player = self.ai_players[dead_player.player_id]
                
                try:
                    # 生成遗言
                    prompt = PromptBuilder.build_last_words_prompt(dead_player, self.game_state)
                    messages = [{"role": "user", "content": prompt}]
                    response = await ai_player.llm_service.generate_text(messages, temperature=0.7)
                    
                    last_words = response.strip()
                    # 限制长度（上限500字，但AI应自主控制发言长度）
                    if len(last_words) > 500:
                        last_words = last_words[:500] + "..."
                    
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
                    
                except Exception as e:
                    logger.error(f"{format_player_id(dead_player.player_id)} 生成遗言失败: {str(e)}")
                    logger.info(f"{format_player_id(dead_player.player_id)} ({dead_player.name}) 的遗言：\"我是{dead_player.role.name}，希望大家能找出真正的狼人。\"")
        else:
            logger.info("首夜无人死亡，跳过遗言环节")

