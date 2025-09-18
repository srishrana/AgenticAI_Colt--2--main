from smart_agent import initialize_smart_agents

orch = initialize_smart_agents()
resp = orch.route_query("leakage analysis for ORG001 (json)")
print(resp[:2000])