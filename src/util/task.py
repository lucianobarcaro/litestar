from redis import Redis
from  rq import Queue

queues = {}

parametros_redis = {
    'host': 'localhost',
    'port': 6379,
    'senha': '123123',
    'db': 0,
    'protocolo': 'redis',
    'usuario': 'default',
}

db_redis = Redis.from_url('{protocolo}://{usuario}:{senha}@{host}/{db}'.format(**parametros_redis))


def chama(fnc, *args, **kwargs):
    queue = kwargs.pop('fila', 'default')
    if queue not in queues:
        queues[queue] = Queue(queue, connection=db_redis)

    task = queues[queue].enqueue(fnc, *args, **kwargs)
    return task
