"""
角色特定知识和策略模板（统一入口）
所有角色的策略和误区已分散到各角色的 prompt 文件中，这里只提供统一调用接口
"""
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class RolePromptKnowledge:
    """角色特定知识管理类（统一入口，调用各角色的方法）"""
    
    @staticmethod
    def build_role_strategy_text(player: Player, game_state: GameState) -> str:
        """生成角色与警长的基础/进阶策略文本"""
        role_name = player.role.name
        parts = []
        
        # 调用各角色的 get_basic_strategy() 方法
        if role_name == "预言家":
            from .prophet_prompts import ProphetPrompts
            parts.append(ProphetPrompts.get_basic_strategy())
        elif role_name == "女巫":
            from .witch_prompts import WitchPrompts
            parts.append(WitchPrompts.get_basic_strategy())
        elif role_name == "猎人":
            from .hunter_prompts import HunterPrompts
            parts.append(HunterPrompts.get_basic_strategy())
        elif role_name == "狼王":
            from .wolf_king_prompts import WolfKingPrompts
            parts.append(WolfKingPrompts.get_basic_strategy())
        elif role_name == "狼人":
            from .werewolf_prompts import WerewolfPrompts
            parts.append(WerewolfPrompts.get_basic_strategy())
        elif role_name == "白痴":
            from .common_prompts import CommonPrompts
            parts.append(CommonPrompts.get_idiot_basic_strategy())
        elif role_name == "村民":
            from .common_prompts import CommonPrompts
            parts.append(CommonPrompts.get_villager_basic_strategy())
        
        # 警长附加策略
        if getattr(player, "is_sheriff", False) or game_state.sheriff_id == player.player_id:
            parts.append(
                "\n⭐ 警长职责与进阶：\n"
                "- 基本：归票、报警徽流、合理使用1.5票、必要时移交警徽\n"
                "- 进阶：\n"
                "  * 归票要可执行：给出主票与备选，并说明放逐/保全的胜负线逻辑\n"
                "  * 报警徽流时明确优先级与原因，避免空泛指令\n"
                "  * 若你阵亡，提前声明警徽去向与下一天发言队列\n"
            )
        
        return "".join(parts)
    
    @staticmethod
    def build_role_pitfalls_text(player: Player) -> str:
        """生成角色常见误区与反例文本"""
        role_name = player.role.name
        
        # 调用各角色的 get_pitfalls() 方法
        if role_name == "预言家":
            from .prophet_prompts import ProphetPrompts
            return ProphetPrompts.get_pitfalls()
        elif role_name == "女巫":
            from .witch_prompts import WitchPrompts
            return WitchPrompts.get_pitfalls()
        elif role_name == "猎人":
            from .hunter_prompts import HunterPrompts
            return HunterPrompts.get_pitfalls()
        elif role_name == "狼王":
            from .wolf_king_prompts import WolfKingPrompts
            return WolfKingPrompts.get_pitfalls()
        elif role_name == "狼人":
            from .werewolf_prompts import WerewolfPrompts
            return WerewolfPrompts.get_pitfalls()
        elif role_name == "白痴":
            from .common_prompts import CommonPrompts
            return CommonPrompts.get_idiot_pitfalls()
        elif role_name == "村民":
            from .common_prompts import CommonPrompts
            return CommonPrompts.get_villager_pitfalls()
        
        return ""
    
    @staticmethod
    def build_speech_style_by_order(speech_order: int) -> str:
        """根据发言顺序动态调整风格与长度要求"""
        if speech_order == 1:
            return (
                "\n🎙️ 发言顺序提示（首置位）：\n"
                "- 信息最少，保守建模：'可能/大概/倾向于'\n"
                "- 不给过硬结论，多留讨论空间\n"
                "- 长度 180-240 字，口语化、直给观点\n"
            )
        if speech_order <= 3:
            return (
                "\n🎙️ 发言顺序提示（前置位）：\n"
                "- 基于已有信息给轻度判断\n"
                "- 避免大段复述，突出新增视角\n"
                "- 长度 200-260 字\n"
            )
        if speech_order >= 9:
            return (
                "\n🎙️ 发言顺序提示（末置位）：\n"
                "- 做归纳与收束，给可执行票流\n"
                "- 回应关键矛盾点，避免泛泛总结\n"
                "- 长度 240-320 字，直达执行\n"
            )
        return (
            "\n🎙️ 发言顺序提示（中置位）：\n"
            "- 连接前后信息，不抢结论\n"
            "- 补充关键遗漏点\n"
            "- 长度 200-280 字\n"
        )

    @staticmethod
    def get_role_knowledge(role_name: str) -> str:
        """
        获取角色特定知识（兼容旧接口）
        
        这个方法调用 core/base_rules.py 中的 RolePromptKnowledge 类
        以保持向后兼容性
        """
        from ..core.base_rules import RolePromptKnowledge as BaseRolePromptKnowledge
        return BaseRolePromptKnowledge.get_role_knowledge(role_name)

