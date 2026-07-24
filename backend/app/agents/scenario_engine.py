"""剧情引擎 - 基于有限状态机的分支剧情管理"""
import re
import time

from app.agents.npc_leader import NPCLeader
from app.agents.npc_colleague import NPCColleague
from app.agents.npc_media import NPCMedia
from app.core.state_machine import StateMachine


class ScenarioEngine:
    """剧情引擎：管理训练场景的状态转换、NPC 触发、知识映射"""

    SCENES = {
        "SCENE_INTRO": {
            "name": "场景导入",
            "transitions": {"start": "SCENE_INSPECT"},
            "timeout_minutes": 5,
            "npc_triggers": [
                {"npc": "leader", "trigger": "on_enter", "message": "intro_pressure"},
            ],
        },
        "SCENE_INSPECT": {
            "name": "系统安全排查",
            "transitions": {"success": "SCENE_FORENSICS", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 45,
            "npc_triggers": [
                {"npc": "leader", "trigger": "timer:30min", "message": "hurry_up"},
                {"npc": "colleague", "trigger": "idle:5min", "message": "hint_inspect"},
            ],
        },
        "SCENE_FORENSICS": {
            "name": "安全溯源取证",
            "transitions": {"success": "SCENE_HARDENING", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 35,
            "npc_triggers": [
                {"npc": "colleague", "trigger": "on_enter", "message": "forensics_guidance"},
            ],
        },
        "SCENE_HARDENING": {
            "name": "系统安全加固",
            "transitions": {"success": "SCENE_REPORT", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 30,
            "npc_triggers": [
                {"npc": "leader", "trigger": "timer:15min", "message": "final_push"},
            ],
        },
        "SCENE_CRISIS": {
            "name": "危机处理",
            "transitions": {"contain": "SCENE_REPORT"},
            "timeout_minutes": 20,
            "npc_triggers": [
                {"npc": "media", "trigger": "on_enter", "message": "crisis_report"},
                {"npc": "leader", "trigger": "on_enter", "message": "crisis_anger"},
            ],
        },
        "SCENE_REPORT": {
            "name": "报告总结",
            "transitions": {"complete": "SCENE_COMPLETE"},
            "timeout_minutes": 5,
        },
        "SCENE_COMPLETE": {
            "name": "训练完成",
            "transitions": {},
        },
    }

    # 勒索软件攻击场景
    RANSOMWARE_SCENES = {
        "SCENE_INTRO": {
            "name": "场景导入 - 勒索软件告警",
            "transitions": {"start": "SCENE_INSPECT"},
            "timeout_minutes": 5,
            "npc_triggers": [
                {"npc": "leader", "trigger": "on_enter", "message": "ransomware_intro"},
            ],
        },
        "SCENE_INSPECT": {
            "name": "感染范围评估",
            "transitions": {"success": "SCENE_FORENSICS", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 40,
            "npc_triggers": [
                {"npc": "colleague", "trigger": "on_enter", "message": "ransomware_inspect_hint"},
                {"npc": "leader", "trigger": "timer:20min", "message": "ransomware_urgency"},
            ],
        },
        "SCENE_FORENSICS": {
            "name": "勒索软件溯源",
            "transitions": {"success": "SCENE_HARDENING", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 30,
            "npc_triggers": [],
        },
        "SCENE_HARDENING": {
            "name": "系统恢复与加固",
            "transitions": {"success": "SCENE_REPORT", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 30,
            "npc_triggers": [
                {"npc": "media", "trigger": "on_enter", "message": "ransomware_media"},
            ],
        },
        "SCENE_CRISIS": {
            "name": "数据泄露危机",
            "transitions": {"contain": "SCENE_REPORT"},
            "timeout_minutes": 20,
            "npc_triggers": [
                {"npc": "media", "trigger": "on_enter", "message": "data_leak_report"},
                {"npc": "leader", "trigger": "on_enter", "message": "crisis_anger"},
            ],
        },
        "SCENE_REPORT": {
            "name": "报告总结",
            "transitions": {"complete": "SCENE_COMPLETE"},
            "timeout_minutes": 5,
        },
        "SCENE_COMPLETE": {
            "name": "训练完成",
            "transitions": {},
        },
    }

    # 数据泄露事件场景
    DATA_BREACH_SCENES = {
        "SCENE_INTRO": {
            "name": "场景导入 - 数据泄露告警",
            "transitions": {"start": "SCENE_INSPECT"},
            "timeout_minutes": 5,
            "npc_triggers": [
                {"npc": "leader", "trigger": "on_enter", "message": "breach_intro"},
                {"npc": "media", "trigger": "on_enter", "message": "breach_media"},
            ],
        },
        "SCENE_INSPECT": {
            "name": "泄露源排查",
            "transitions": {"success": "SCENE_FORENSICS", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 40,
            "npc_triggers": [
                {"npc": "colleague", "trigger": "on_enter", "message": "breach_inspect_hint"},
            ],
        },
        "SCENE_FORENSICS": {
            "name": "数据泄露取证",
            "transitions": {"success": "SCENE_HARDENING", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 30,
            "npc_triggers": [],
        },
        "SCENE_HARDENING": {
            "name": "数据安全加固",
            "transitions": {"success": "SCENE_REPORT", "fail": "SCENE_CRISIS"},
            "timeout_minutes": 30,
            "npc_triggers": [
                {"npc": "leader", "trigger": "timer:15min", "message": "final_push"},
            ],
        },
        "SCENE_CRISIS": {
            "name": "数据泄露危机升级",
            "transitions": {"contain": "SCENE_REPORT"},
            "timeout_minutes": 25,
            "npc_triggers": [
                {"npc": "leader", "trigger": "on_enter", "message": "crisis_anger"},
                {"npc": "media", "trigger": "on_enter", "message": "crisis_report"},
            ],
        },
        "SCENE_REPORT": {
            "name": "报告总结",
            "transitions": {"complete": "SCENE_COMPLETE"},
            "timeout_minutes": 5,
        },
        "SCENE_COMPLETE": {
            "name": "训练完成",
            "transitions": {},
        },
    }

    # 场景完成条件：每场景需执行的关键命令模式
    SCENE_COMPLETION_CRITERIA = {
        "SCENE_INSPECT": {
            "required_patterns": [
                r"find\s+/.*-perm\s+-?4000",       # SUID 排查
                r"ps\s+(-aux|aux|ef)",              # 进程排查
                r"lastb?\b",                         # 登录日志
                r"ss\s+(-tlnp|-tulnp)",              # 网络端口
            ],
            "min_commands": 3,   # 至少匹配 3 条
            "transition": "success",
            "fail_transition": "fail",
            "timeout_minutes": 45,
        },
        "SCENE_FORENSICS": {
            "required_patterns": [
                r"journalctl.*sshd",                 # SSH 日志
                r"cat\s+/etc/passwd",                 # 用户审计
                r"rpm\s+-Va",                         # 文件完整性
                r"auditctl|auditd",                   # 审计框架
            ],
            "min_commands": 2,
            "transition": "success",
            "fail_transition": "fail",
            "timeout_minutes": 35,
        },
        "SCENE_HARDENING": {
            "required_patterns": [
                r"iptables|firewalld",                # 防火墙
                r"semanage|selinux|setenforce|getenforce|sestatus",  # SELinux
                r"chmod\s+[ug]-s",                    # 移除 SUID
                r"usermod\s+-[a-z]",                   # 用户管理
            ],
            "min_commands": 2,
            "transition": "success",
            "fail_transition": "fail",
            "timeout_minutes": 30,
        },
    }

    def __init__(self, scenario_id: str, config: dict | None = None):
        self.scenario_id = scenario_id

        # 根据场景 ID 选择对应的场景配置
        if config is not None:
            self.config = config
        elif scenario_id == "ransomware":
            self.config = self.RANSOMWARE_SCENES
        elif scenario_id == "data_breach":
            self.config = self.DATA_BREACH_SCENES
        else:
            self.config = self.SCENES
        self.state_machine = StateMachine(
            states=list(self.config.keys()),
            initial="SCENE_INTRO",
        )
        self.npc_leader = NPCLeader()
        self.npc_colleague = NPCColleague()
        self.npc_media = NPCMedia()

        # NPC 定时器状态
        self._scene_enter_time: float = time.time()
        self._last_action_time: float = time.time()
        self._fired_triggers: set[str] = set()
        self._command_history: list[str] = []

    async def process_action(self, action: dict) -> dict:
        """处理学员操作，更新剧情状态"""
        scene = self.state_machine.current_state
        scene_config = self.config.get(scene, {})

        result = {
            "new_scene": scene,
            "transition": False,
            "npc_messages": [],
            "knowledge_points": [],
        }

        # 记录命令
        command = action.get("command", "")
        if command:
            self._command_history.append(command)

        # 更新时间戳
        self._last_action_time = time.time()

        # 1. 判断是否应该转换场景（决策驱动）
        action_type = action.get("action_type", "command")
        if action_type == "decision":
            decision = action.get("decision", "")
            transitions = scene_config.get("transitions", {})
            if decision in transitions:
                self.state_machine.transition(transitions[decision])
                result["new_scene"] = self.state_machine.current_state
                result["transition"] = True
                self._on_scene_enter()

        # 2. 基于命令自动判断场景完成度
        if action_type == "command" and command:
            criteria = self.SCENE_COMPLETION_CRITERIA.get(scene)
            if criteria:
                # 计算当前场景中已匹配的关键命令
                matched_patterns = set()
                for cmd in self._command_history:
                    for pattern in criteria["required_patterns"]:
                        if re.search(pattern, cmd, re.IGNORECASE):
                            matched_patterns.add(pattern)

                # 如果达到最低完成数，自动推进
                if len(matched_patterns) >= criteria["min_commands"]:
                    target_scene = criteria["transition"]
                    transitions = scene_config.get("transitions", {})
                    if target_scene in transitions:
                        self.state_machine.transition(transitions[target_scene])
                        result["new_scene"] = self.state_machine.current_state
                        result["transition"] = True
                        self._on_scene_enter()

        return result

    async def check_npc_triggers(self, context: dict) -> list[dict]:
        """检查是否需要触发 NPC 交互"""
        messages = []
        scene = self.state_machine.current_state
        scene_config = self.config.get(scene, {})

        # 计算时间上下文
        elapsed_seconds = int(time.time() - self._scene_enter_time)
        idle_seconds = int(time.time() - self._last_action_time)

        # 构建完整的 NPC 上下文
        npc_context = {
            **context,
            "elapsed_seconds": elapsed_seconds,
            "idle_seconds": idle_seconds,
            "scene_name": scene_config.get("name", scene),
            "remaining_minutes": max(0, scene_config.get("timeout_minutes", 30) - elapsed_seconds // 60),
        }

        for trigger in scene_config.get("npc_triggers", []):
            npc_type = trigger["npc"]
            trigger_cond = trigger["trigger"]
            message_key = trigger.get("message", "")
            trigger_id = f"{scene}_{npc_type}_{trigger_cond}"

            # 跳过已触发的
            if trigger_id in self._fired_triggers:
                continue

            should_fire = False

            if trigger_cond == "on_enter":
                # 场景进入时触发（如已触发过则不再触发）
                if not any(t.startswith(f"{scene}_{npc_type}_on_enter") for t in self._fired_triggers):
                    should_fire = True

            elif trigger_cond.startswith("timer:"):
                # 定时触发：timer:30min → 30 分钟
                match = re.match(r"timer:(\d+)min", trigger_cond)
                if match:
                    threshold = int(match.group(1)) * 60
                    if elapsed_seconds >= threshold:
                        should_fire = True

            elif trigger_cond.startswith("idle:"):
                # 空闲触发：idle:5min → 5 分钟无操作
                match = re.match(r"idle:(\d+)min", trigger_cond)
                if match:
                    threshold = int(match.group(1)) * 60
                    if idle_seconds >= threshold:
                        should_fire = True

            if should_fire:
                self._fired_triggers.add(trigger_id)

                # 使用 message_key 增强 NPC 上下文
                npc_context["trigger"] = message_key or trigger_cond

                if npc_type == "leader":
                    msg = await self.npc_leader.generate_response(npc_context)
                    messages.append({"npc_type": "leader", "message": msg})
                elif npc_type == "colleague":
                    msg = await self.npc_colleague.generate_response(npc_context)
                    messages.append({"npc_type": "colleague", "message": msg})
                elif npc_type == "media":
                    msg = await self.npc_media.generate_response(npc_context)
                    messages.append({"npc_type": "media", "message": msg})

        return messages

    def get_current_scene_name(self) -> str:
        return self.config.get(
            self.state_machine.current_state, {}
        ).get("name", self.state_machine.current_state)

    def _on_scene_enter(self):
        """场景进入时重置计时器"""
        self._scene_enter_time = time.time()
        self._last_action_time = time.time()
        self._fired_triggers = set()
        self._command_history = []  # 清除历史，只统计当前场景命令

    def reset_timer(self):
        """重置 NPC 定时器（手动调用）"""
        self._on_scene_enter()