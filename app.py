import os

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

db = SQLAlchemy()


class Server(db.Model):
    __tablename__ = "servers"

    id = db.Column(db.Integer, primary_key=True)
    hostname = db.Column(
        db.String(255),
        nullable=False,
        unique=True
    )
    ip_address = db.Column(
        db.String(45),
        nullable=False
    )
    environment = db.Column(
        db.String(50),
        nullable=False
    )
    status = db.Column(
        db.String(50),
        nullable=False,
        default="active"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "hostname": self.hostname,
            "ip_address": self.ip_address,
            "environment": self.environment,
            "status": self.status
        }


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://cmdb:cmdb@localhost:5432/cmdb"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    @app.get("/")
    def index():
        return jsonify({
            "application": "cmdb-api",
            "version": os.getenv("APP_VERSION", "dev"),
            "environment": os.getenv("APP_ENV", "dev"),
            "commit": os.getenv("GIT_COMMIT", "unknown")
        })

    @app.get("/health")
    def health():
        return jsonify({
            "status": "ok"
        }), 200

    @app.get("/ready")
    def ready():
        try:
            db.session.execute(text("SELECT 1"))

            return jsonify({
                "status": "ready",
                "database": "available"
            }), 200

        except SQLAlchemyError:
            db.session.rollback()

            return jsonify({
                "status": "not ready",
                "database": "unavailable"
            }), 503

    @app.get("/api/servers")
    def get_servers():
        servers = Server.query.order_by(Server.id).all()

        return jsonify([
            server.to_dict()
            for server in servers
        ])

    @app.get("/api/servers/<int:server_id>")
    def get_server(server_id):
        server = db.session.get(Server, server_id)

        if server is None:
            return jsonify({
                "error": "Server not found"
            }), 404

        return jsonify(server.to_dict())

    @app.post("/api/servers")
    def create_server():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Invalid JSON"
            }), 400

        required_fields = [
            "hostname",
            "ip_address",
            "environment"
        ]

        for field in required_fields:
            if not isinstance(data.get(field), str) or not data[field].strip():
                return jsonify({
                    "error": f"Missing or invalid field: {field}"
                }), 400

        server = Server(
            hostname=data["hostname"],
            ip_address=data["ip_address"],
            environment=data["environment"],
            status=data.get("status", "active")
        )

        try:
            db.session.add(server)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()

            return jsonify({
                "error": "Hostname already exists"
            }), 409

        return jsonify(server.to_dict()), 201

    @app.put("/api/servers/<int:server_id>")
    def update_server(server_id):
        server = db.session.get(Server, server_id)

        if server is None:
            return jsonify({
                "error": "Server not found"
            }), 404

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Invalid JSON"
            }), 400

        allowed_fields = [
            "hostname",
            "ip_address",
            "environment",
            "status"
        ]

        for field in allowed_fields:
            if field in data:
                if not isinstance(data[field], str) or not data[field].strip():
                    return jsonify({
                        "error": f"Invalid field: {field}"
                    }), 400

                setattr(server, field, data[field])

        try:
            db.session.commit()

        except IntegrityError:
            db.session.rollback()

            return jsonify({
                "error": "Hostname already exists"
            }), 409

        return jsonify(server.to_dict())

    @app.delete("/api/servers/<int:server_id>")
    def delete_server(server_id):
        server = db.session.get(Server, server_id)

        if server is None:
            return jsonify({
                "error": "Server not found"
            }), 404

        db.session.delete(server)
        db.session.commit()

        return jsonify({
            "message": "Server deleted"
        })

    @app.get("/api/stats")
    def get_stats():
        return jsonify({
            "total": Server.query.count(),
            "active": Server.query.filter_by(
                status="active"
            ).count(),
            "inactive": Server.query.filter_by(
                status="inactive"
            ).count(),
            "production": Server.query.filter_by(
                environment="prod"
            ).count()
        })

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8000
    )