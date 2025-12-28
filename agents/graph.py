from langgraph.graph import StateGraph, END
from agents.analyzer import analyze
from agents.decision import decide
from agents.generator import generate_headline


def build_graph():
    """
    Builds the agentic A/B testing workflow using LangGraph
    """

    graph = StateGraph(dict)

    # -------- NODES --------

    def analyze_node(state):
        return {
            "performance": analyze(state["headlines"])
        }

    def decide_node(state):
        return {
            "decision": decide(state["performance"])
        }

    def generate_node(state):
        return {
            "new_headline": generate_headline(
                state["decision"]["winner"]
            )
        }

    graph.add_node("analyze", analyze_node)
    graph.add_node("decide", decide_node)
    graph.add_node("generate", generate_node)

    # -------- FLOW --------

    graph.set_entry_point("analyze")
    graph.add_edge("analyze", "decide")

    # CONDITIONAL EDGES MUST POINT TO VALID NODES OR END
    graph.add_conditional_edges(
        "decide",
        lambda state: state["decision"]["action"],
        {
            "generate_new": "generate",
            "wait": END
        }
    )

    graph.add_edge("generate", END)

    return graph.compile()
