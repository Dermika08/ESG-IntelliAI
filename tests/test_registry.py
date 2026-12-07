from agents.registry import AGENT_REGISTRY
def test_all_twelve_agents_registered():
    assert len(AGENT_REGISTRY)==12
    assert len({a["id"] for a in AGENT_REGISTRY})==12
