"""
LangGraph workflow orchestrating the 3 agents
"""

from langgraph.graph import StateGraph, END
from models.schemas import ApplicationState
from agents.analyzer import analyze_job
from agents.matcher import match_resume
from agents.generator import generate_application


def create_application_workflow():
    """
    Create and compile the LangGraph workflow

    Flow:
    START → analyze_job → match_resume → generate_application → END
    """

    # Create the state graph
    workflow = StateGraph(ApplicationState)

    # Add the 3 agent nodes
    workflow.add_node("analyze_job", analyze_job)
    workflow.add_node("match_resume", match_resume)
    workflow.add_node("generate_application", generate_application)

    # Define the flow
    workflow.set_entry_point("analyze_job")

    # Connect agents sequentially
    workflow.add_edge("analyze_job", "match_resume")
    workflow.add_edge("match_resume", "generate_application")
    workflow.add_edge("generate_application", END)

    # Compile the workflow
    app = workflow.compile()

    print("✅ LangGraph workflow compiled successfully")
    return app


# Create a singleton instance
application_agent = create_application_workflow()
