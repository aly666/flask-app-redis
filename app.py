from flask import Flask, jsonify, request
from redis.sentinel import Sentinel
import os

app = Flask(__name__)

# Konfigurasi dari environment variable
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "admin")
SENTINEL_SERVICE = os.getenv("SENTINEL_SERVICE", "sentinel.default.svc.cluster.local")
SENTINEL_PORT = int(os.getenv("SENTINEL_PORT", "26379"))
MASTER_NAME = os.getenv("MASTER_NAME", "mymaster")

# Connect ke Redis Sentinel
sentinel = Sentinel(
    [(SENTINEL_SERVICE, SENTINEL_PORT)],
    socket_timeout=0.5,
    password=REDIS_PASSWORD
)

# Dapatkan koneksi ke master Redis
redis_master = sentinel.master_for(MASTER_NAME, password=REDIS_PASSWORD, socket_timeout=0.5)
redis_slave = sentinel.slave_for(MASTER_NAME, password=REDIS_PASSWORD, socket_timeout=0.5)

@app.route("/")
def index():
    return jsonify({"message": "Flask + Redis Sentinel OK"}), 200

@app.route("/set", methods=["POST"])
def set_value():
    data = request.get_json()
    key = data.get("key")
    value = data.get("value")
    redis_master.set(key, value)
    return jsonify({"status": "stored", "key": key, "value": value}), 200

@app.route("/get/<key>", methods=["GET"])
def get_value(key):
    value = redis_slave.get(key)
    if value:
        return jsonify({"key": key, "value": value.decode()}), 200
    return jsonify({"error": "not found"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

