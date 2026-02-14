from src.database.config import settings as config

broker_url = config.redis_url
result_backend = config.redis_url
broker_conection_retry_on_startup = True
task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']
timezone = 'UTC'
enable_utc = True

FLOWER_UNAUTHENTICATED_API=323