"""有限状态机 - 驱动剧情状态转换"""


class StateMachine:
    """通用有限状态机"""

    def __init__(self, states: list[str], initial: str):
        if initial not in states:
            raise ValueError(f"Initial state {initial} not in states list")
        self.states = states
        self.current_state = initial
        self.history: list[str] = [initial]

    def transition(self, target_state: str) -> str:
        """转换到目标状态"""
        if target_state not in self.states:
            raise ValueError(f"Target state {target_state} not in states list")
        self.history.append(target_state)
        self.current_state = target_state
        return target_state

    def can_transition_to(self, target_state: str) -> bool:
        """检查是否可以转换到目标状态"""
        return target_state in self.states

    def reset(self, initial: str | None = None):
        """重置状态机"""
        initial = initial or self.history[0]
        self.current_state = initial
        self.history = [initial]

    def get_history(self) -> list[str]:
        """获取状态转换历史"""
        return list(self.history)