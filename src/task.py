import os

from rq import Queue
from redis import Redis


redis_parameters = {
    'host': 'localhost',
    'port': 6379,
    'db': 0,
    'password': '123123',
    'username': 'default'
}

# RQ_REDIS_URL é a mesma variável lida pelo `rq worker`. Sem ela, usa o Redis local.
redis_url = os.getenv('RQ_REDIS_URL') or 'redis://{username}:{password}@{host}:{port}/{db}'.format(**redis_parameters)
redis_connection = Redis.from_url(redis_url)

queue_list = {}


def call(fnc, *args, **kwargs):
    queue = kwargs.pop('queue', 'default')
    if queue not in queue_list:
        queue_list[queue] = Queue(queue, connection=redis_connection)
    task_id = queue_list[queue].enqueue(fnc, *args, **kwargs)

    return task_id