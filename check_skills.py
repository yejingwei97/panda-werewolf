"""
检查所有特殊技能是否生效的测试脚本
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from panda_werewolf.replays.replay_20251102_165001_utc_8 import read_replay_json

def check_skills():
    """检查特殊技能是否生效"""
    # 读取最新的复盘文件
    import glob
    replay_files = glob.glob("replays/replay_*.json")
    if not replay_files:
        print("❌ 没有找到复盘文件")
        return
    
    latest_replay = max(replay_files, key=os.path.getctime)
    print(f"📄 检查复盘文件: {latest_replay}")
    
    import json
    with open(latest_replay, 'r', encoding='utf-8') as f:
        replay_data = json.load(f)
    
    rounds = replay_data.get("rounds", [])
    
    print("\n" + "="*60)
    print("特殊技能生效检查")
    print("="*60)
    
    for round_num, round_data in enumerate(rounds, 1):
        print(f"\n【第 {round_num} 轮】")
        phases = round_data.get("phases", {})
        
        # 检查夜晚阶段
        night_events = phases.get("night", [])
        print("\n  🦉 夜晚阶段:")
        
        # 1. 狼人攻击
        attacks = []
        for event in night_events:
            if event.get("event_type") == "night_action":
                content = event.get("content", {})
                if content.get("action_type") == "attack":
                    target_id = content.get("target_id")
                    attacks.append(target_id)
                    print(f"    ✅ 狼人攻击了 {target_id}号玩家")
        
        # 2. 女巫解药
        saves = []
        for event in night_events:
            if event.get("event_type") == "night_action":
                content = event.get("content", {})
                if content.get("action_type") == "save":
                    target_id = content.get("target_id")
                    saves.append(target_id)
                    print(f"    ✅ 女巫使用解药救了 {target_id}号玩家")
        
        # 3. 女巫毒药
        poisons = []
        for event in night_events:
            if event.get("event_type") == "night_action":
                content = event.get("content", {})
                if content.get("action_type") == "poison":
                    target_id = content.get("target_id")
                    poisons.append(target_id)
                    print(f"    ✅ 女巫使用毒药毒了 {target_id}号玩家")
        
        # 4. 预言家查验
        checks = []
        for event in night_events:
            if event.get("event_type") == "night_action":
                content = event.get("content", {})
                if content.get("action_type") == "check":
                    target_id = content.get("target_id")
                    result = content.get("result")
                    checks.append((target_id, result))
                    print(f"    ✅ 预言家查验了 {target_id}号玩家，结果: {result}")
        
        # 5. 检查死亡
        night_deaths = []
        for event in night_events:
            if event.get("event_type") == "death":
                player_id = event.get("player_id")
                content = event.get("content", "")
                night_deaths.append((player_id, content))
                print(f"    💀 {player_id}号玩家在夜晚死亡: {content}")
        
        # 验证逻辑
        print("\n  🔍 逻辑验证:")
        saved_ids = set(saves)
        for attack_id in attacks:
            if attack_id in saved_ids:
                print(f"    ✅ {attack_id}号玩家被攻击但被救，应该存活")
            else:
                if any(death[0] == attack_id for death in night_deaths):
                    print(f"    ✅ {attack_id}号玩家被攻击且未被救，正确死亡")
                else:
                    print(f"    ⚠️  {attack_id}号玩家被攻击但未被救，但没有死亡记录！")
        
        for poison_id in poisons:
            if any(death[0] == poison_id for death in night_deaths):
                print(f"    ✅ {poison_id}号玩家被毒，正确死亡")
            else:
                print(f"    ⚠️  {poison_id}号玩家被毒，但没有死亡记录！")
        
        # 检查投票阶段
        voting_events = phases.get("voting", [])
        if voting_events:
            print("\n  🗳️  投票阶段:")
            
            # 白痴技能
            for event in voting_events:
                if event.get("event_type") == "idiot_revealed":
                    player_id = event.get("player_id")
                    print(f"    ✅ 白痴 {player_id}号玩家被投票但发动技能不死")
            
            # 猎人开枪
            for event in voting_events:
                if event.get("event_type") == "hunter_shot":
                    player_id = event.get("player_id")
                    content = event.get("content", "")
                    print(f"    ✅ 猎人 {player_id}号玩家: {content}")
            
            # 投票死亡
            for event in voting_events:
                if event.get("event_type") == "death" and event.get("phase") == "voting":
                    player_id = event.get("player_id")
                    content = event.get("content", "")
                    print(f"    💀 {player_id}号玩家被投票淘汰: {content}")

if __name__ == "__main__":
    check_skills()
