import redis

# Подключаемся к Redis
r = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True,
    socket_timeout=5,
)


def init_visits():
    """При старте: убедиться, что ключ существует и равен 0, если его нет."""
    if r.get("server:visits_count") is None:
        r.set("server:visits_count", 0)


def increment_visit():
    """Инкрементировать счётчик и вернуть новое значение."""
    return r.incr("server:visits_count")


def get_visits():
    """Получить текущее значение счётчика."""
    count = r.get("server:visits_count")
    return int(count) if count is not None else 0