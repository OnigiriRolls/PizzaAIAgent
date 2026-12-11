from .base import BaseController
from src.module.dtos.response import DefaultResponse
import psutil

class HealthController(BaseController):
    def register(self, app, *args):
        
        @app.route('/health')
        def health():
            memory = psutil.virtual_memory()

            result = {
                "status": "healthy",
                "memory_usage": {
                    "total": memory.total,
                    "available": memory.available,
                    "percent": memory.percent,
                    "used": memory.used,
                    "free": memory.free
                }
            }
            response = DefaultResponse()
            return str(response.set('OK', result)), 200
