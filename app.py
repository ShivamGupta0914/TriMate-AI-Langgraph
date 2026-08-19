from fastapi import FastAPI

from chatbot.agent.workflow import graph
from apis.routes.chat_routes import router


app = FastAPI(
    title="Trip Planner API",
    version="1.0.0",
)

# Make graph available to your controllers
app.state.graph = graph

# Register API routes
app.include_router(router)


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }