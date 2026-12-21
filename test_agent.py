
from agents.graph import agent

response = agent.invoke({
    "question": "Explain my RFP assessment project",
    "context": "",
    "answer": ""
})

print("\nAI Agent Response:")
print(response["answer"])
