FROM python:3.9.16-bullseye

WORKDIR /app

COPY . /app
    
SHELL ["/bin/bash", "-c"]

RUN python -m pip install uwsgi

RUN useradd uwsgiuser

RUN chown -R uwsgiuser:uwsgiuser /app
RUN chmod -R u+rwX /app

#set permissions to home folder of the user
RUN mkdir -p /home/uwsgiuser
RUN chown -R uwsgiuser:uwsgiuser /home/uwsgiuser
RUN chmod -R u+rwX /home/uwsgiuser

ENV PATH="${PATH}:/app/bin"

USER uwsgiuser
ENV PYTHONUSERBASE=/app
RUN python -m pip install -r requirements.txt

RUN mkdir -p .metrics_dir
RUN chown -R uwsgiuser:uwsgiuser .metrics_dir
ENV PROMETHEUS_MULTIPROC_DIR=.metrics_dir
USER root

EXPOSE 5000
CMD ["/bin/bash", "-c", "source /root/.bashrc && python -m flask run --host=0.0.0.0"]
# CMD ["/bin/bash", "-c", "source /root/.bashrc && cd /app && uwsgi --listen 256 --http :5000 --master --wsgi-file src/app.py --callable app --threads 2 --workers 4 --buffer-size 65536 --uid uwsgiuser --gid uwsgiuser --worker-reload-mercy 120 --log-format '%(addr) - %(user) [%(ltime)] \"%(method) %(uri) %(proto)\" %(status) %(size)' --cache2 name=mycache,items=1000,blocksize=64000,readonly=0"]
