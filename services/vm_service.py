# Service layer containing business logic for VM lifecycle operations

import uuid
import threading

from models.vm import VM, VMStatus
from models.vm_model import VMModel
from storage.db import SessionLocal
from providers.mock_provider import MockOpenStackProvider
from utils.logger import get_logger

logger = get_logger("vm-service")
provider = MockOpenStackProvider()


def create_vm(data):
    db = SessionLocal()
    
    # Generate unique VM ID
    vm_id = str(uuid.uuid4())

    # Create domain object
    vm = VM(vm_id, data["name"], data["image"], data["flavor"], VMStatus.CREATING)

    # Persist VM to database
    db_vm = VMModel(**vm.to_dict())
    db.add(db_vm)
    db.commit()
    db.close()

    logger.info("vm_creating", extra={"vm_id": vm_id})

    # Background async provisioning
    def async_create():
        try:
            provider.create_vm(vm)

            db = SessionLocal()
            db_vm = db.query(VMModel).filter(VMModel.id == vm_id).first()

            if db_vm is None:
                logger.error("vm_not_found_in_db", extra={"vm_id": vm_id})
                db.close()
                return
            
            # Update DB after provisioning completes
            db_vm.status = vm.status
            db.commit()
            db.close()

            logger.info("vm_active", extra={"vm_id": vm_id})

        except Exception:
            logger.exception("vm_creation_failed", extra={"vm_id": vm_id})

    threading.Thread(target=async_create, daemon=True).start()

    return vm


def get_vm(vm_id):
    db = SessionLocal()
    db_vm = db.query(VMModel).filter(VMModel.id == vm_id).first()
    db.close()

    if not db_vm:
        return None

    # Convert DB model → domain model
    return VM(db_vm.id, db_vm.name, db_vm.image, db_vm.flavor, db_vm.status)


def list_vms():
    db = SessionLocal()
    vms = db.query(VMModel).all()
    db.close()

    return {
        vm.id: VM(vm.id, vm.name, vm.image, vm.flavor, vm.status)
        for vm in vms
    }


def perform_action(vm_id, action):
    vm = get_vm(vm_id)
    if not vm:
        return None, "VM not found"

    try:
        # Map actions to provider operations
        if action == "START":
            provider.start_vm(vm)
        elif action == "STOP":
            provider.stop_vm(vm)
        elif action == "DELETE":
            provider.delete_vm(vm)
        else:
            return None, "Invalid action"

        # Persist updated state
        db = SessionLocal()
        db_vm = db.query(VMModel).filter(VMModel.id == vm_id).first()
        db_vm.status = vm.status
        db.commit()
        db.close()

        logger.info("vm_action", extra={"vm_id": vm_id, "operation": action})

    except ValueError as e:
        return None, str(e)

    return vm, None