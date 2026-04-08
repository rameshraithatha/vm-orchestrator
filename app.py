from flask import Flask, jsonify
from flask_restful import Api
from api.resources import VMListResource, VMResource, VMActionResource
from utils.logger import get_logger
from config import vm_base_resource, vm_resource, vm_action_resource, healthcheck_resource
from storage.db import Base, engine

app = Flask(__name__)

logger = get_logger("app")

Base.metadata.create_all(bind=engine)

api = Api(app)
api.add_resource(VMListResource, vm_base_resource)
api.add_resource(VMResource, vm_resource)
api.add_resource(VMActionResource, vm_action_resource)

@app.errorhandler(Exception)
def handle_exception(e):
    logger.error("Unhandled exception")
    return jsonify({"error": "Internal Server Error"}), 500

@app.route(healthcheck_resource)
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
