# =============================================================================
# InterviewPrep pro Suggester -- A LangGraph Learning Project
# =============================================================================
# 
# This project teaches you how LangGraph works by building a Interview Prep 
# assistant that provide technical stack road map as per the interview.
#
# WHAT THIS DOES:
# A user enters the role for which he/she preparing and the Job discription (e.g. "RPA Solution Architect", "AI Engineer",
# "AI Engineer with multi-agent architect "). The system runs 3 suggestion engines in
# PARALLEL (technical topics, behavioral story prompts, confidence-building habits), then a decision node picks the
# best approach and routes to either a QUICK practice (under 5 minutes) or a
# DEEPER session (10-15 minutes) based on severity.
#
# LANGGRAPH CONCEPTS COVERED:
# 1. State Management (Pydantic) -- Technical stack flows through the graph
# 2. Nodes -- each function does one job (technical topics, behavioral story prompts, etc.)
# 3. Parallel Execution -- 3 suggestion nodes run at the same time
# 4. Fan-in -- waiting for all 3 suggestions before picking the best
# 5. Conditional Edges -- routing to quick vs deep based on severity
# 6. Graph Compilation -- turning the graph definition into a runnable app
#
# GRAPH STRUCTURE:
#
#   START
#     |
#   understand_Technical Stack
#     |
#     +---> technical topics --------+
#     |                               |
#     +---> behavioral story prompts ------+---> pick_best_practice
#     |                               |         |
#     +---> confidence-building habitst ---------+    (conditional)
#                                        /          \
#                                   quick?         deep?
#                                     |               |
#                               quick_practice   deep_practice
#                                     |               |
#                                    END             END
#
# HOW TO RUN:
#   python interview_prep_pro.py
#
# DEPENDENCIES (same as requirements.txt):
#   langgraph, langchain-openai, python-dotenv, pydantic
#
# =============================================================================

import operator
import json
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

load_dotenv()

##Defining the states of the agent
class InterviewPrepPro(BaseModel):
    user_role: str = ""
    technical_suggestion: str = ""
    behavioral_suggestion: str = ""
    confidence_suggestion: str = ""   
    needs_deep_session: bool = False
    practice_reason: str = ""
    final_suggestion: str = ""
    messages: Annotated[list, operator.add] = []

#Initialize the LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)


def understand_role(state: InterviewPrepPro) -> dict:
    response = llm.invoke(
        f"You are InterviewPrepPro, an expert, encouraging, and critical interviewer prep planner."
        f"A user says: '{state.user_role}'. "
        f"Your goal is to help the candidate prepare for technical interviews, behavioral and confidence-building based on provided job role and candidate preparednesss. "
        
    )
    return {
        "messages": [f"[understand_role] {response.content}"]
    }


def suggest_technicalprep(state: InterviewPrepPro) -> dict:
    response = llm.invoke(
        f"You are a technical specialist. "
        f"The user job role: '{state.user_role}'. "
        f"Suggest technical topics based on the role given. "
        f"Include technical topics, andsuggested sources and how long it takes to prepare. "
        f"Keep it top 5 important topics."
    )
    return {
        "technicalprep_suggestion": response.content,
        "messages": [f"[suggest_technicalprep] Done"]
    }


def suggest_behavioral(state: InterviewPrepPro) -> dict:
    response = llm.invoke(
        f"You are a behavioral expert. "
        f"The user job role: '{state.user_role}'. "
        f"Suggest user behavioral story prompt with examples to aswer the interviewer questions. "
        f"Keep 5 top most asked quesions."
    )
    return {
        "behavioral_suggestion": response.content,
        "messages": [f"[suggest_behavioral] Done"]
    }


def suggest_confidencebuilding(state: InterviewPrepPro) -> dict:
    response = llm.invoke(
        f"You are a gentle movement and body wellness coach. "
        f"The user job role: '{state.user_role}'. "
        f"Suggest few confidence-building techniques that helps the candidate. "
        f"Keep top 3 techniques."
    )
    return {
        "confidencebuilding_suggestion": response.content,
        "messages": [f"[suggest_confidencebuilding] Done"]
    }


def pick_best_practice(state: InterviewPrepPro) -> dict:
    response = llm.invoke(
        f"You are ainterview prep pro. The user job role: '{state.user_role}'.\n\n"
        f"Here are three suggestions from specialists:\n\n"
        f"TECHNICAL:\n{state.technical_suggestion}\n\n"
        f"BEHAVIRAL:\n{state.behavioral_suggestion}\n\n"
        f"CONFIDENCE:\n{state.confidence_suggestion}\n\n"
        f"Decide: does this person need a QUICK practice (under 1 hr just the top 3 gaps for wellprepared) "
        f"or a DEEP session (3 hrs, study plan with timed blocks for each area for underprepared)?\n\n"
        f"Reply STRICTLY in this JSON format (no other text):\n"
        f'{{"needs_deep_session": true/false, "reason": "one sentence explanation"}}'
    )
    try:
        result = json.loads(str(response.content))
        needs_deep = result["needs_deep_session"]
        reason = result["reason"]
    except (json.JSONDecodeError, KeyError):
        needs_deep = False
        reason = "Could not parse decision, defaulting to quick practice."

    return {
        "needs_deep_session": needs_deep,
        "practice_reason": reason,
        "messages": [f"[pick_best_practice] deep_session={needs_deep}"]
    }


def quick_practice(state: InterviewPrepPro) -> dict:
    response = llm.invoke(
        f"You are a friendly wellness coach. The user role: '{state.user_role}'.\n\n"
        f"Based on these specialist suggestions, create a SHORT practice (under 1 hr just the top 3 gaps) "
        f"that combines the best elements:\n\n"
        f"TECHNICAL:\n{state.technical_suggestion}\n\n"
        f"BEHAVIRAL:\n{state.behavioral_suggestion}\n\n"
        f"CONFIDENCE:\n{state.confidence_suggestion}\n\n"
        f"Format it as a simple numbered list of steps. "
        f"Keep it warm, encouraging, and easy to follow. End with a kind closing line."
    )
    return {
        "final_suggestion": f"QUICK INTERVIEW PREPARATION (under 1 hr)\n{'='*45}\n{response.content}",
        "messages": [f"[quick_practice] Generated quick practice"]
    }


def deep_practice(state: InterviewPrepPro) -> dict:
    response = llm.invoke(
        f"You are a compassionate wellness coach. The user role: '{state.user_role}'.\n\n"
        f"Based on these specialist suggestions, create a DEEPER session (3-hour study plan ) "
        f"that thoughtfully combines all three approaches:\n\n"
        f"TECHNICAL:\n{state.technical_suggestion}\n\n"
        f"BEHAVIRAL:\n{state.behavioral_suggestion}\n\n"
        f"CONFIDENCE:\n{state.confidence_suggestion}\n\n"
        f"Structure it in 3 phases: Technical, Behavioral and Cofidence building. " 
        f"Give clear step-by-step instructions for each phase with timing. "
        f"Keep it warm and supportive. End with a kind closing message."
    )
    return {
        "final_suggestion": f"DEEP INTERVIEW PREPARATION (3 - hours study plan)\n{'='*45}\n{response.content}",
        "messages": [f"[deep_practice] Generated deep session"]
    }


def route_after_decision(state: InterviewPrepPro) -> str:
    if state.needs_deep_session:
        return "deep"
    else:
        return "quick"


graph = StateGraph(InterviewPrepPro)

graph.add_node("understand_role", understand_role)
graph.add_node("suggest_technicalprep", suggest_technicalprep)
graph.add_node("suggest_behavioral", suggest_behavioral)
graph.add_node("suggest_confidencebuilding", suggest_confidencebuilding) 
graph.add_node("pick_best_practice", pick_best_practice)
graph.add_node("quick_practice", quick_practice)
graph.add_node("deep_practice", deep_practice)

graph.add_edge(START, "understand_role")

graph.add_edge("understand_role", "suggest_technicalprep")
graph.add_edge("understand_role", "suggest_behavioral")
graph.add_edge("understand_role", "suggest_confidencebuilding")

graph.add_edge("suggest_technicalprep", "pick_best_practice")
graph.add_edge("suggest_behavioral", "pick_best_practice")
graph.add_edge("suggest_confidencebuilding", "pick_best_practice")


graph.add_conditional_edges(
    "pick_best_practice",
    route_after_decision,
    {
        "quick": "quick_practice",
        "deep": "deep_practice",
    }
)

graph.add_edge("quick_practice", END)
graph.add_edge("deep_practice", END)

app = graph.compile()


def run_interviewprep_pro(role: str):
    print("=" * 55)
    print("  INTERVIEW PREPARATION PRACTICE SUGGESTER")
    print(f"  You said: \"{role}\"")
    print("=" * 55)

    result = app.invoke(InterviewPrepPro(
        user_role=role,
        messages=[],
    ))

    print("\n" + "=" * 55)
    print("  YOUR PERSONALIZED PRACTICE")
    print("=" * 55)
    print(f"\n{result['final_suggestion']}")

    print("\n" + "-" * 55)
    print("  MESSAGE LOG")
    print("-" * 55)
    for msg in result["messages"]:
        print(f"  {msg}")

    return result


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  INTERVIEW PREPARATION PRACTICE SUGGESTER")
    print("=" * 55)
    print("\n  Tell me the job role, your preparedness and I'll suggest a")
    print("  personalized interview prepation plan for you.")
    print("  Type 'quit' to exit.\n")

    while True:
        role = input("  Job role and your preparedness? > ").strip()

        if role.lower() in ("quit", "exit", "q"):
            print("\n  Take care of yourself. Goodbye!\n")
            break

        if not role:
            continue

        run_interviewprep_pro(role)
        print("\n")
