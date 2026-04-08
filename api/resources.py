from flask import request
from flask_restful import Resource
from services.vm_service import create_vm, get_vm, list_vms, perform_action
from utils.logger import get_logger


logger = get_logger("api")

class VMListResource(Resource):
    def post(self):
        logger.info("create_vm_request")
        data = request.get_json()
        vm = create_vm(data)
        return vm.to_dict(), 201

    def get(self):
        logger.info("list_vms_request")
        vms = list_vms()
        return {k: v.to_dict() for k, v in vms.items()}


class VMResource(Resource):
    def get(self, vm_id):
        logger.info("get_vm_request", extra={"vm_id": vm_id})
        vm = get_vm(vm_id)
        if not vm:
            return {"error": "VM not found"}, 404
        return vm.to_dict()


class VMActionResource(Resource):
    def post(self, vm_id):
        data = request.get_json()
        logger.info("vm_action_request",
                    extra={"vm_id": vm_id, "operation": data.get("action")})
        vm, err = perform_action(vm_id, data.get("action"))

        if not vm:
            return {"error": "VM not found"}, 404

        if err:
            return {"error": err}, 400

        return vm.to_dict()