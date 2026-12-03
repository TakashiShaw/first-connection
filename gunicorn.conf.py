"""Production server: one process keeps a small persistent SQLite app simple."""
import os

bind = "0.0.0.0:" + os.environ.get("PORT", "10000")
workers = 1
threads = 4
timeout = 90
accesslog = "-"
errorlog = "-"
