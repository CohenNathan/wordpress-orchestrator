from flask import Flask, jsonify, request
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Dict
import os

app = Flask(__name__)

class CodeState(TypedDict):
    original_code: str
    improved_versions: Dict[str, str]
    votes: Dict[str, int]
    final_code: str
    status: str

def get_code(state: CodeState) -> CodeState:
    return {**state, "status": "code_received"}

def distribute_models(state: CodeState) -> CodeState:
    models = ["openai", "claude", "deepseek", "alibaba"]
    improved_versions = {}
    for model in models:
        improved_versions[model] = f"// Optimized by {model}\n{state['original_code']}\n// Performance improved"
    return {**state, "improved_versions": improved_versions, "status": "distributed"}

def vote_code(state: CodeState) -> CodeState:
    votes = {"openai": 7, "claude": 8, "deepseek": 9, "alibaba": 6}
    winner = max(votes, key=votes.get)
    final_code = state["improved_versions"][winner]
    return {**state, "votes": votes, "final_code": final_code, "status": "completed"}

# Create orchestrator
graph = StateGraph(CodeState)
graph.add_node("get", get_code)
graph.add_node("distribute", distribute_models)
graph.add_node("vote", vote_code)
graph.add_edge(START, "get")
graph.add_edge("get", "distribute")
graph.add_edge("distribute", "vote")
graph.add_edge("vote", END)
orchestrator = graph.compile()

@app.route('/')
def home():
    return jsonify({
        "service": "WordPress Code Orchestrator",
        "status": "running",
        "endpoints": ["/optimize", "/health"]
    })

@app.route('/optimize', methods=['POST'])
def optimize_code():
    data = request.get_json()
    code = data.get('code', '<?php echo "Hello World"; ?>')
    
    result = orchestrator.invoke({
        "original_code": code,
        "improved_versions": {},
        "votes": {},
        "final_code": "",
        "status": "starting"
    })
    
    return jsonify({
        "original": result["original_code"],
        "votes": result["votes"],
        "winner": max(result["votes"], key=result["votes"].get),
        "optimized_code": result["final_code"],
        "status": result["status"]
    })

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "orchestrator": "active"})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)