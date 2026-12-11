from flask import Flask
import datetime
import atexit

from src.module.repository.thread_repository import ThreadRepository
from src.module.service.async_runner import AsyncRunner
from src.module.service.database_service import DatabaseService
from src.module.service.thread_service import ThreadService
from src.controller.thread import ThreadController
from src.module.service.pending_action_service import PendingActionService
from src.controller.conversation import ConversationController
from src.controller.llm import LlmController
from src.controller.text import TextController
from src.module.dtos.response import DefaultResponse
from src.controller.health import HealthController
from src.controller.metrics import MetricsController
from src.controller.swagger import SwaggerController
from src.controller.demo import DemoController
from src.controller.agent import AgentController
from src.controller.agent_graph import AgentGraphController
from src.module.service.agent_graph_service import AgentGraphService
from src.module.service.pizza_graph_service import PizzaGraphService
from src.controller.pizza_agent import PizzaAgentController

app = Flask(__name__)

metricsController = MetricsController()
metrics = metricsController.metrics
agent_graph_service = AgentGraphService()
pending_action_service = PendingActionService()
async_runner = AsyncRunner()
database_service = DatabaseService()

async_runner.run(database_service.initialize(), timeout=30)
thread_repository = ThreadRepository(database_service.connection)
thread_service = ThreadService(
    async_runner=async_runner,
    thread_repository=thread_repository,
    checkpointer=database_service.checkpointer,
)
pizza_graph_service = PizzaGraphService(
    async_runner=async_runner,
    checkpointer=database_service.checkpointer,
    thread_service=thread_service,
)


def shutdown():
    log("Shutting down application...")
    try:
        async_runner.run(database_service.close(), timeout=10)
    except Exception as e:
        log(f"Error closing database: {e}", "ERROR")
    finally:
        async_runner.stop()
    log("Application shutdown complete.")


atexit.register(shutdown)

# Register controllers
for controller in [
    HealthController(),
    SwaggerController(),
    DemoController(),
    TextController(),
    LlmController(),
    AgentController(),
    ConversationController(),
    AgentGraphController(agent_graph_service),
    PizzaAgentController(pizza_graph_service, pending_action_service),
    ThreadController(thread_service=thread_service),
]:
    controller.register(app, metrics)

# register metrics last
metricsController.register(app)


def log(value, verbosity_level="INFO"):
    time = datetime.datetime.utcnow().isoformat() + "Z"
    print("[%s] [%s] %s" % (time, verbosity_level, value), flush=True)


log("started")


# General error handler
@app.errorhandler(Exception)
def handle_exception(error):
    """Handle all application errors"""

    status_code = getattr(error, "code", 500)
    response_wrapper = DefaultResponse()
    log(error, "ERROR")

    # Prepare the response body
    response_body = str(response_wrapper.set("error", str(error)))

    headers = {"Content-Type": "application/json"}

    # Return the response with headers
    return response_body, status_code, headers


# start the web server
if __name__ == "__main__":
    app.run(debug=True)
