"""Agent 测试"""


def test_state_machine():
    from app.core.state_machine import StateMachine

    sm = StateMachine(states=["A", "B", "C"], initial="A")
    assert sm.current_state == "A"

    sm.transition("B")
    assert sm.current_state == "B"

    sm.transition("C")
    assert sm.current_state == "C"


def test_knowledge_mapper():
    from app.agents.knowledge_mapper import KnowledgeMapper

    mapper = KnowledgeMapper()
    result = mapper.map_operation("find / -perm -4000")
    assert result is not None
    assert result["data"]["title"] == "SUID 权限提权检测"


def test_scenario_engine():
    from app.agents.scenario_engine import ScenarioEngine

    engine = ScenarioEngine("test_scenario")
    assert engine.state_machine.current_state == "SCENE_INTRO"