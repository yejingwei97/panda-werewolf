"""
决策制定器
"""
import json
import re
from typing import Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState


class DecisionMaker:
    """决策制定器 - 解析LLM响应并提取决策"""
    
    @staticmethod
    def parse_json_response(response: str) -> Optional[Dict[str, Any]]:
        """
        从响应中解析JSON
        
        Args:
            response: LLM响应文本
        
        Returns:
            解析后的字典，如果解析失败返回None
        """
        try:
            # 尝试直接解析
            return json.loads(response)
        except json.JSONDecodeError:
            # 尝试提取JSON部分
            json_match = re.search(r'\{[^{}]*"target_id"[^{}]*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group(0))
                except:
                    pass
            
            # 尝试提取target_id数字
            target_id_match = re.search(r'"target_id"\s*:\s*(\d+)', response)
            if target_id_match:
                return {"target_id": int(target_id_match.group(1))}
        
        return None
    
    @staticmethod
    def parse_vote(response: str, game_state: GameState) -> Optional[int]:
        """
        解析投票响应
        
        Args:
            response: LLM响应
            game_state: 游戏状态
        
        Returns:
            目标玩家ID，如果解析失败返回None
        """
        decision = DecisionMaker.parse_json_response(response)
        if decision and "target_id" in decision:
            target_id = decision["target_id"]
            # 验证目标是否有效
            if any(p.player_id == target_id and p.alive 
                  for p in game_state.alive_players):
                return target_id
        
        # 如果JSON解析失败，尝试从文本中提取数字
        numbers = re.findall(r'\b(\d+)\b', response)
        for num in numbers:
            target_id = int(num)
            if any(p.player_id == target_id and p.alive 
                  for p in game_state.alive_players):
                return target_id
        
        return None
    
    @staticmethod
    def parse_night_action(response: str, game_state: GameState, 
                          action_type: str) -> Optional[int]:
        """
        解析夜晚行动响应
        
        Args:
            response: LLM响应
            game_state: 游戏状态
            action_type: 行动类型
        
        Returns:
            目标玩家ID，如果解析失败返回None
        """
        decision = DecisionMaker.parse_json_response(response)
        if decision and "target_id" in decision:
            target_id = decision["target_id"]
            # 验证目标是否有效
            alive_targets = [p for p in game_state.alive_players 
                           if p.player_id != decision.get("player_id")]
            if any(p.player_id == target_id for p in alive_targets):
                return target_id
        
        # 如果JSON解析失败，尝试从文本中提取数字
        numbers = re.findall(r'\b(\d+)\b', response)
        for num in numbers:
            target_id = int(num)
            alive_targets = [p for p in game_state.alive_players]
            if any(p.player_id == target_id and p.alive for p in alive_targets):
                return target_id
        
        return None

    @staticmethod
    def parse_speech_order_decision(response: str) -> Dict[str, str]:
        """
        解析警长发言顺序决策响应
        
        Args:
            response: LLM响应
            
        Returns:
            包含 start_from 和 direction 的字典，如果解析失败返回默认值
        """
        decision = DecisionMaker.parse_json_response(response)
        if decision:
            start_from = decision.get("start_from", "right")
            direction = decision.get("direction", "clockwise")
            # 验证值是否有效
            if start_from not in ["left", "right"]:
                start_from = "right"
            if direction not in ["clockwise", "counterclockwise"]:
                direction = "clockwise"
            return {
                "start_from": start_from,
                "direction": direction,
                "reason": decision.get("reason", "")
            }
        
        # 如果JSON解析失败，尝试从文本中提取
        response_lower = response.lower()
        start_from = "right"  # 默认从右边开始
        direction = "clockwise"  # 默认顺时针
        
        # 检测 start_from
        if "left" in response_lower or "左边" in response_lower or "警左" in response_lower:
            start_from = "left"
        elif "right" in response_lower or "右边" in response_lower or "警右" in response_lower:
            start_from = "right"
        
        # 检测 direction
        if "counterclockwise" in response_lower or "逆时针" in response_lower or "逆" in response_lower:
            direction = "counterclockwise"
        elif "clockwise" in response_lower or "顺时针" in response_lower or "顺" in response_lower:
            direction = "clockwise"
        
        return {
            "start_from": start_from,
            "direction": direction,
            "reason": ""
        }

