from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow localhost
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.post("/pipelines/parse")
async def parse_pipeline(request: Request):
    data = await request.json()
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])

    num_nodes = len(nodes)
    num_edges = len(edges)

    # Build adjacency list to check DAG
    adj = {node["id"]: [] for node in nodes}
    for edge in edges:
        source = edge["source"]
        target = edge["target"]
        if source in adj:
            adj[source].append(target)

    # Check if DAG using DFS
    visited = set()
    rec_stack = set()
    cycle_nodes = set()

    def dfs(node_id):
        visited.add(node_id)
        rec_stack.add(node_id)

        for neighbor in adj.get(node_id, []):
            if neighbor not in visited:
                dfs(neighbor)
            elif neighbor in rec_stack:
                # Found a cycle → mark both nodes
                cycle_nodes.add(neighbor)
                cycle_nodes.add(node_id)

        rec_stack.remove(node_id)

    for node in nodes:
        if node["id"] not in visited:
            dfs(node["id"])

    is_dag = len(cycle_nodes) == 0

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": is_dag,
        "cycle_nodes": list(cycle_nodes)
    }
