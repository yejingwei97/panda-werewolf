"""
上帝角色模块
负责生成游戏事件的描述信息，根据角色特性生成差异化的信息，并分发到消息总线
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.core.info_permission import (
    GameInfo, InfoVisibility, create_info
)
from panda_werewolf.core.message_bus import (
    MessageBus, Message, MessageType, MessagePriority, create_message
)
from panda_werewolf.models.player import Player
from panda_werewolf.models.role import Team
from panda_common.logger_config import logger


class GodRole:
    """上帝角色 - 信息生成和分发"""
    
    def __init__(self, info_manager, message_bus: MessageBus):
        """
        初始化上帝角色
        
        Args:
            info_manager: 信息管理器实例（保留用于向后兼容）
            message_bus: 消息总线实例（主要使用）
        """
        self.info_manager = info_manager
        self.message_bus = message_bus
        self.game_state = info_manager.game_state
    
    def announce_game_start(self, players: List[Player]):
        """
        公布游戏开始
        
        Args:
            players: 玩家列表
        """
        # 通过消息总线发布：游戏开始（公开信息）
        msg = create_message(
            message_type=MessageType.GAME_START,
            round_number=0,
            phase="init",
            content={
                "total_players": len(players),
                "message": "游戏开始！"
            },
            visibility="public",
            source="god"
        )
        self.message_bus.publish(msg)
        
        # 为每个玩家发送角色分配信息（私有）
        for player in players:
            msg = create_message(
                message_type=MessageType.ROLE_ASSIGNMENT,
                round_number=0,
                phase="init",
                content={
                    "role_name": player.role.name,
                    "role_description": player.role.description,
                    "team": player.role.team.value
                },
                visibility="private",
                target_player_ids=[player.player_id],
                source="god"
            )
            self.message_bus.publish(msg)
        
        # 狼人阵营信息：告知队友
        werewolves = [p for p in players if p.role.team == Team.EVIL]
        if werewolves:
            werewolf_ids = [w.player_id for w in werewolves]
            msg = create_message(
                message_type=MessageType.WEREWOLF_DISCUSSION,
                round_number=0,
                phase="init",
                content={
                    "teammates": werewolf_ids,
                    "message": f"你的狼队友是：{', '.join([f'{id}号玩家' for id in werewolf_ids])}"
                },
                visibility="team",
                team="evil",
                source="god"
            )
            self.message_bus.publish(msg)
        
        # 向后兼容：同时添加到信息管理器
        info = create_info(
            info_type="game_start",
            round_number=0,
            phase="init",
            content={
                "total_players": len(players),
                "message": "游戏开始！"
            }
        )
        self.info_manager.add_info(info)
        
        logger.info("游戏开始信息已通过消息总线分发")
    
    def announce_round_start(self, round_number: int):
        """
        公布轮次开始
        
        Args:
            round_number: 轮次号
        """
        msg = create_message(
            message_type=MessageType.ROUND_START,
            round_number=round_number,
            phase="round_start",
            content={
                "message": f"第 {round_number} 轮开始"
            },
            visibility="public",
            source="god"
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="round_start",
            round_number=round_number,
            phase="round_start",
            content={
                "message": f"第 {round_number} 轮开始"
            }
        )
        self.info_manager.add_info(info)
    
    def announce_night_result(self, night_results: Dict[str, Any]):
        """
        公布夜晚结果，生成差异化信息
        
        Args:
            night_results: 夜晚结果字典
        """
        round_number = self.game_state.round_number
        
        # 上帝视角：完整的夜晚记录
        god_view_info = create_info(
            info_type="night_complete_record",
            round_number=round_number,
            phase="night",
            content=night_results,
            visibility=InfoVisibility.GOD_ONLY
        )
        self.info_manager.add_info(god_view_info)
        
        # 提取关键信息
        deaths = night_results.get("deaths", [])
        werewolf_target = night_results.get("werewolf_target")
        saved_player = night_results.get("saved_player")
        poisoned_player = night_results.get("poisoned_player")
        seer_results = night_results.get("seer_results", {})
        
        # 通过消息总线发布：死亡公告（公开信息）
        if deaths:
            msg = create_message(
                message_type=MessageType.DEATH_ANNOUNCEMENT,
                round_number=round_number,
                phase="night",
                content={
                    "player_ids": deaths,
                    "message": f"昨夜，{', '.join([f'{pid}号玩家' for pid in deaths])} 死亡"
                },
                visibility="public",
                source="god"
            )
            self.message_bus.publish(msg)
        else:
            # 平安夜
            msg = create_message(
                message_type=MessageType.DEATH_ANNOUNCEMENT,
                round_number=round_number,
                phase="night",
                content={
                    "player_ids": [],
                    "message": "昨夜是平安夜"
                },
                visibility="public",
                source="god"
            )
            self.message_bus.publish(msg)
        
        # 女巫专属：刀口信息（角色专属）
        # ⚠️ 重要：只有女巫能看到刀口信息，被救的玩家不会收到任何通知
        # 这是游戏规则：被救的玩家不知道自己被救了，只有女巫知道
        if werewolf_target:
            witch_players = [p for p in self.game_state.alive_players 
                           if p.role.name == "女巫"]
            for witch in witch_players:
                msg = create_message(
                    message_type=MessageType.WITCH_DEATH_INFO,
                    round_number=round_number,
                    phase="night",
                    content={
                        "werewolf_target": werewolf_target,
                        "was_saved": saved_player == werewolf_target,
                        "message": f"狼人攻击了 {werewolf_target}号玩家"
                    },
                    visibility="role",
                    allowed_roles=["女巫"],  # ⚠️ 只有女巫能看到此消息
                    source="god"
                )
                self.message_bus.publish(msg)
        
        # ⚠️ 注意：这里没有向被救的玩家发送任何通知消息
        # 被救的玩家不会知道自己被救了，这是游戏规则的一部分
        
        # 预言家专属：验人结果（私有信息）
        for player_id, result in seer_results.items():
            msg = create_message(
                message_type=MessageType.SEER_RESULT,
                round_number=round_number,
                phase="night",
                content={
                    "target_id": result["target_id"],
                    "result": result["result"],
                    "message": f"你验证了 {result['target_id']}号玩家，结果是：{result['result']}"
                },
                visibility="private",
                target_player_ids=[player_id],
                source="god"
            )
            self.message_bus.publish(msg)
        
        # 向后兼容：同时添加到信息管理器
        if deaths:
            death_info = create_info(
                info_type="death_announcement",
                round_number=round_number,
                phase="night",
                content={
                    "player_ids": deaths,
                    "message": f"昨夜，{', '.join([f'{pid}号玩家' for pid in deaths])} 死亡"
                }
            )
            self.info_manager.add_info(death_info)
        else:
            safe_night_info = create_info(
                info_type="death_announcement",
                round_number=round_number,
                phase="night",
                content={
                    "player_ids": [],
                    "message": "昨夜是平安夜"
                }
            )
            self.info_manager.add_info(safe_night_info)
        
        if werewolf_target:
            witch_players = [p for p in self.game_state.alive_players 
                           if p.role.name == "女巫"]
            for witch in witch_players:
                witch_info = create_info(
                    info_type="witch_death_info",
                    round_number=round_number,
                    phase="night",
                    content={
                        "werewolf_target": werewolf_target,
                        "was_saved": saved_player == werewolf_target,
                        "message": f"狼人攻击了 {werewolf_target}号玩家"
                    },
                    visibility=InfoVisibility.ROLE_SPECIFIC,
                    allowed_roles=["女巫"]
                )
                self.info_manager.add_info(witch_info)
        
        for player_id, result in seer_results.items():
            seer_info = create_info(
                info_type="seer_result",
                round_number=round_number,
                phase="night",
                content={
                    "target_id": result["target_id"],
                    "result": result["result"],
                    "message": f"你验证了 {result['target_id']}号玩家，结果是：{result['result']}"
                },
                visibility=InfoVisibility.PRIVATE,
                target_ids=[player_id]
            )
            self.info_manager.add_info(seer_info)
        
        logger.info(f"夜晚结果已分发 (轮次: {round_number})")
    
    def announce_werewolf_discussion(self, 
                                    round_number: int,
                                    discussion: str,
                                    votes: Dict[int, int]):
        """
        记录狼人讨论（狼人阵营可见）
        
        Args:
            round_number: 轮次
            discussion: 讨论内容
            votes: 投票结果 {werewolf_id: target_id}
        """
        info = create_info(
            info_type="werewolf_discussion",
            round_number=round_number,
            phase="night",
            content={
                "discussion": discussion,
                "votes": votes
            },
            visibility=InfoVisibility.TEAM_WEREWOLF
        )
        self.info_manager.add_info(info)
    
    def broadcast_public_event(self, 
                              event_type: str,
                              round_number: int,
                              phase: str,
                              content: Dict[str, Any]):
        """
        广播公开事件（所有人可见）
        
        Args:
            event_type: 事件类型
            round_number: 轮次
            phase: 阶段
            content: 内容
        """
        info = create_info(
            info_type=event_type,
            round_number=round_number,
            phase=phase,
            content=content,
            visibility=InfoVisibility.PUBLIC
        )
        self.info_manager.add_info(info)
    
    def send_private_info(self,
                         player_id: int,
                         info_type: str,
                         round_number: int,
                         phase: str,
                         content: Dict[str, Any]):
        """
        发送私有信息给特定玩家
        
        Args:
            player_id: 玩家ID
            info_type: 信息类型
            round_number: 轮次
            phase: 阶段
            content: 内容
        """
        info = create_info(
            info_type=info_type,
            round_number=round_number,
            phase=phase,
            content=content,
            visibility=InfoVisibility.PRIVATE,
            target_ids=[player_id]
        )
        self.info_manager.add_info(info)
    
    def send_team_info(self,
                      team: Team,
                      info_type: str,
                      round_number: int,
                      phase: str,
                      content: Dict[str, Any]):
        """
        发送阵营信息（同阵营可见）
        
        Args:
            team: 阵营
            info_type: 信息类型
            round_number: 轮次
            phase: 阶段
            content: 内容
        """
        visibility = (InfoVisibility.TEAM_WEREWOLF if team == Team.EVIL 
                     else InfoVisibility.TEAM_GOOD)
        
        info = create_info(
            info_type=info_type,
            round_number=round_number,
            phase=phase,
            content=content,
            visibility=visibility
        )
        self.info_manager.add_info(info)
    
    def announce_speech(self,
                       player_id: int,
                       speech: str,
                       round_number: int,
                       speech_order: int):
        """
        公布玩家发言
        
        Args:
            player_id: 玩家ID
            speech: 发言内容
            round_number: 轮次
            speech_order: 发言顺序
        """
        msg = create_message(
            message_type=MessageType.SPEECH,
            round_number=round_number,
            phase="day",
            content={
                "player_id": player_id,
                "speech": speech,
                "speech_order": speech_order
            },
            visibility="public",
            source="player",
            source_player_id=player_id,
            speech_order=speech_order
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="speech",
            round_number=round_number,
            phase="day",
            content={
                "player_id": player_id,
                "speech": speech,
                "speech_order": speech_order
            }
        )
        self.info_manager.add_info(info)
    
    def announce_vote(self,
                     voter_id: int,
                     target_id: int,
                     round_number: int):
        """
        公布投票
        
        Args:
            voter_id: 投票者ID
            target_id: 目标ID
            round_number: 轮次
        """
        msg = create_message(
            message_type=MessageType.VOTE,
            round_number=round_number,
            phase="voting",
            content={
                "voter_id": voter_id,
                "target_id": target_id
            },
            visibility="public",
            source="player",
            source_player_id=voter_id
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="vote",
            round_number=round_number,
            phase="voting",
            content={
                "voter_id": voter_id,
                "target_id": target_id
            }
        )
        self.info_manager.add_info(info)
    
    def announce_vote_result(self,
                            eliminated_id: Optional[int],
                            vote_counts: Dict[int, int],
                            round_number: int):
        """
        公布投票结果
        
        Args:
            eliminated_id: 被淘汰者ID（None表示平票）
            vote_counts: 票数统计 {player_id: vote_count}
            round_number: 轮次
        """
        content = {
            "eliminated_id": eliminated_id,
            "vote_counts": vote_counts
        }
        
        if eliminated_id:
            content["message"] = f"{eliminated_id}号玩家被投票淘汰"
        else:
            content["message"] = "本轮投票平票，无人被淘汰"
        
        msg = create_message(
            message_type=MessageType.VOTE_RESULT,
            round_number=round_number,
            phase="voting",
            content=content,
            visibility="public",
            source="god"
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="vote_result",
            round_number=round_number,
            phase="voting",
            content=content
        )
        self.info_manager.add_info(info)
    
    def announce_death_info(self,
                           player_id: int,
                           player_name: str,
                           role_name: str,
                           votes_received: str,
                           round_number: int):
        """
        广播死亡信息（投票淘汰等详细信息）
        
        Args:
            player_id: 死亡玩家ID
            player_name: 死亡玩家姓名
            role_name: 死亡玩家身份
            votes_received: 获得的票数
            round_number: 轮次
        """
        content = {
            "player_id": player_id,
            "player_name": player_name,
            "role_name": role_name,
            "votes_received": votes_received,
            "message": f"{player_id}号玩家 ({player_name}) ({role_name}) 被投票淘汰（获得{votes_received}票）"
        }
        
        msg = create_message(
            message_type=MessageType.DEATH_INFO,
            round_number=round_number,
            phase="voting",
            content=content,
            visibility="public",
            source="god"
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="death_info",
            round_number=round_number,
            phase="voting",
            content=content,
            visibility=InfoVisibility.PUBLIC
        )
        self.info_manager.add_info(info)
    
    def announce_last_words(self,
                           player_id: int,
                           player_name: str,
                           role_name: str,
                           last_words: str,
                           round_number: int,
                           phase: str = "voting"):
        """
        广播遗言信息
        
        Args:
            player_id: 遗言玩家ID
            player_name: 遗言玩家姓名
            role_name: 遗言玩家身份
            last_words: 遗言内容
            round_number: 轮次
            phase: 阶段（voting或last_words）
        """
        content = {
            "player_id": player_id,
            "player_name": player_name,
            "role_name": role_name,
            "last_words": last_words,
            "message": f"{player_id}号玩家 ({player_name}) ({role_name}) 的遗言：\"{last_words}\""
        }
        
        msg = create_message(
            message_type=MessageType.LAST_WORDS,
            round_number=round_number,
            phase=phase,
            content=content,
            visibility="public",
            source="god"
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="last_words",
            round_number=round_number,
            phase=phase,
            content=content,
            visibility=InfoVisibility.PUBLIC
        )
        self.info_manager.add_info(info)
    
    def announce_sheriff_election(self,
                                 sheriff_id: Optional[int],
                                 candidates: List[int],
                                 round_number: int):
        """
        公布警长竞选结果
        
        Args:
            sheriff_id: 当选警长ID
            candidates: 候选人列表
            round_number: 轮次
        """
        content = {
            "sheriff_id": sheriff_id,
            "candidates": candidates
        }
        
        if sheriff_id:
            content["message"] = f"{sheriff_id}号玩家当选警长"
        else:
            content["message"] = "本轮无人当选警长"
        
        msg = create_message(
            message_type=MessageType.SHERIFF_ELECTION,
            round_number=round_number,
            phase="sheriff",
            content=content,
            visibility="public",
            source="god"
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="sheriff_election",
            round_number=round_number,
            phase="sheriff",
            content=content
        )
        self.info_manager.add_info(info)
    
    def generate_role_specific_info(self,
                                   player: Player,
                                   event_type: str,
                                   event_data: Dict[str, Any]) -> GameInfo:
        """
        为特定角色生成专属信息
        
        Args:
            player: 玩家对象
            event_type: 事件类型
            event_data: 事件数据
        
        Returns:
            生成的信息对象
        """
        round_number = self.game_state.round_number
        
        # 根据角色类型生成不同的信息
        if player.role.name == "预言家" and event_type == "check_result":
            return create_info(
                info_type="seer_result",
                round_number=round_number,
                phase="night",
                content=event_data,
                visibility=InfoVisibility.PRIVATE,
                target_ids=[player.player_id]
            )
        
        elif player.role.name == "女巫" and event_type == "death_info":
            return create_info(
                info_type="witch_death_info",
                round_number=round_number,
                phase="night",
                content=event_data,
                visibility=InfoVisibility.ROLE_SPECIFIC,
                allowed_roles=["女巫"]
            )
        
        elif player.role.name == "猎人" and event_type == "can_shoot":
            return create_info(
                info_type="hunter_shoot_available",
                round_number=round_number,
                phase="day",
                content=event_data,
                visibility=InfoVisibility.PRIVATE,
                target_ids=[player.player_id]
            )
        
        # 默认：私有信息
        return create_info(
            info_type=event_type,
            round_number=round_number,
            phase="unknown",
            content=event_data,
            visibility=InfoVisibility.PRIVATE,
            target_ids=[player.player_id]
        )

    def announce_hunter_shot(self, hunter_id: int, target_id: int, round_number: int):
        """
        公布猎人开枪
        
        Args:
            hunter_id: 猎人玩家ID
            target_id: 目标玩家ID
            round_number: 轮次号
        """
        msg = create_message(
            message_type=MessageType.SPEECH,  # 使用SPEECH类型，因为是公开事件
            round_number=round_number,
            phase="voting",
            content={
                "player_id": hunter_id,
                "action": "hunter_shot",
                "target_id": target_id,
                "message": f"{hunter_id}号玩家（猎人）开枪带走了 {target_id}号玩家"
            },
            visibility="public",
            source="god",
            source_player_id=hunter_id
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="hunter_shot",
            round_number=round_number,
            phase="voting",
            content={
                "hunter_id": hunter_id,
                "target_id": target_id,
                "message": f"{hunter_id}号玩家（猎人）开枪带走了 {target_id}号玩家"
            }
        )
        self.info_manager.add_info(info)
        
        logger.info(f"猎人 {hunter_id}号 开枪事件已分发")
    
    def announce_wolf_king_shot(self, wolf_king_id: int, target_id: int, round_number: int):
        """
        公布狼王开枪
        
        Args:
            wolf_king_id: 狼王玩家ID
            target_id: 目标玩家ID
            round_number: 轮次号
        """
        msg = create_message(
            message_type=MessageType.SPEECH,  # 使用SPEECH类型，因为是公开事件
            round_number=round_number,
            phase="voting",
            content={
                "player_id": wolf_king_id,
                "action": "wolf_king_shot",
                "target_id": target_id,
                "message": f"{wolf_king_id}号玩家（狼王）开枪带走了 {target_id}号玩家"
            },
            visibility="public",
            source="god",
            source_player_id=wolf_king_id
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="wolf_king_shot",
            round_number=round_number,
            phase="voting",
            content={
                "wolf_king_id": wolf_king_id,
                "target_id": target_id,
                "message": f"{wolf_king_id}号玩家（狼王）开枪带走了 {target_id}号玩家"
            }
        )
        self.info_manager.add_info(info)
        
        logger.info(f"狼王 {wolf_king_id}号 开枪事件已分发")
    
    def announce_idiot_revealed(self, idiot_id: int, round_number: int):
        """
        公布白痴翻牌
        
        Args:
            idiot_id: 白痴玩家ID
            round_number: 轮次号
        """
        msg = create_message(
            message_type=MessageType.SPEECH,  # 使用SPEECH类型，因为是公开事件
            round_number=round_number,
            phase="voting",
            content={
                "player_id": idiot_id,
                "action": "idiot_revealed",
                "message": f"{idiot_id}号玩家翻牌，身份是白痴，免于死亡但失去投票权"
            },
            visibility="public",
            source="god",
            source_player_id=idiot_id
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="idiot_revealed",
            round_number=round_number,
            phase="voting",
            content={
                "idiot_id": idiot_id,
                "message": f"{idiot_id}号玩家翻牌，身份是白痴，免于死亡但失去投票权"
            }
        )
        self.info_manager.add_info(info)
        
        logger.info(f"白痴 {idiot_id}号 翻牌事件已分发")
    
    def announce_suicide(self, player_id: int, round_number: int, phase: str):
        """
        公布狼人自爆
        
        Args:
            player_id: 自爆玩家ID
            round_number: 轮次号
            phase: 阶段（sheriff/day/voting）
        """
        msg = create_message(
            message_type=MessageType.SPEECH,
            round_number=round_number,
            phase=phase,
            content={
                "player_id": player_id,
                "action": "suicide",
                "message": f"{player_id}号玩家（狼人）自爆，游戏立即进入黑夜"
            },
            visibility="public",
            source="god",
            source_player_id=player_id
        )
        self.message_bus.publish(msg)
        
        # 向后兼容
        info = create_info(
            info_type="suicide",
            round_number=round_number,
            phase=phase,
            content={
                "player_id": player_id,
                "message": f"{player_id}号玩家（狼人）自爆，游戏立即进入黑夜"
            }
        )
        self.info_manager.add_info(info)
        
        logger.info(f"狼人 {player_id}号 自爆事件已分发")

