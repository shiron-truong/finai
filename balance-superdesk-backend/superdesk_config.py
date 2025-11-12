# Superdesk server configuration overrides
# CORS, Mongo/Redis/Elasticsearch are provided via env, but we reinforce CORS here

from superdesk.default_settings import *  # noqa

ALLOWED_CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8080",
    "https://balance.vn",
]

DEBUG = False
ALLOWED_HOSTS = ["*"]


