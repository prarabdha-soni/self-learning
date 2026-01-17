import requests

response = requests.post("http://localhost:8000/api/v1/query", json={
    "query": "What are the latest trends in AI?",
    "use_memory": True,
    "agent_type": "researcher"
})
print(response.json())
