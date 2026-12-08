import time


def soma(a, b):
    return a + b


def soma_lenta(a, b, atraso=5):
    time.sleep(atraso)
    return a + b
