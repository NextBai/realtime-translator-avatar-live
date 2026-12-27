from flask import Flask, session
from flask_socketio import SocketIO


def test_session_survives_two_socket_events():
    app = Flask(__name__)
    socket = SocketIO(app, async_mode="threading")

    @socket.on("increment")
    def increment():
        session["count"] = session.get("count", 0) + 1
        return session["count"]

    client = socket.test_client(app)
    try:
        assert client.emit("increment", callback=True) == 1
        assert client.emit("increment", callback=True) == 2
    finally:
        client.disconnect()
