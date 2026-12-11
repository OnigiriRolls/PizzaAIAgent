from .base import BaseController
from flask import Response, request
from prometheus_flask_exporter.multiprocess import UWsgiPrometheusMetrics

class MetricsController(BaseController):
    def __init__(self):
        self.metrics = UWsgiPrometheusMetrics.for_app_factory(group_by='endpoint', export_defaults=False)

    def register(self, app, *args):
       
        with app.app_context():
            self.metrics.init_app(app)
            self.metrics.register_default(
               self.metrics.histogram('http_request_duration_seconds', 'duration histogram of http responses labeled with: status_code, method, path',
                    labels={
                        'status_code': lambda r: r.status_code, 
                        'method': lambda: request.method, 
                        'path': lambda: request.path,
                        'api_key': lambda: request.headers.get('x-api-key', '')
                        })
            )
            # static information as metric
            self.metrics.info('app_info', 'Application info', version='1.0.0')

        @app.route('/metrics')
        def metrics():
            generated_content, content_type = self.metrics.generate_metrics()
            return Response(generated_content, mimetype=content_type)