import pytest

from models.vm import VM, VMStatus
from services.vm_service import create_vm, get_vm, perform_action
from storage.db import SessionLocal
from models.vm_model import VMModel


# Test VM creation
def test_create_vm():
    vm = create_vm({
        "name": "test-vm",
        "image": "ubuntu",
        "flavor": "small"
    })

    assert vm is not None
    assert vm.status == VMStatus.CREATING
    assert vm.name == "test-vm"


# Test state machine (valid transition)
def test_valid_transition():
    vm = VM("1", "test", "img", "small", VMStatus.CREATING)

    vm.transition(VMStatus.ACTIVE)

    assert vm.status == VMStatus.ACTIVE


# Test state machine (invalid transition)
def test_invalid_transition():
    vm = VM("1", "test", "img", "small", VMStatus.CREATING)

    with pytest.raises(ValueError):
        vm.transition(VMStatus.STOPPED)


# Test VM action flow
def test_vm_action_flow():
    vm = create_vm({
        "name": "test-action",
        "image": "ubuntu",
        "flavor": "small"
    })

    vm_id = vm.id

    db = SessionLocal()
    db_vm = db.query(VMModel).filter(VMModel.id == vm_id).first()
    db_vm.status = VMStatus.ACTIVE.value
    db.commit()
    db.close()

    vm, err = perform_action(vm_id, "STOP")
    assert err is None
    assert vm.status == VMStatus.STOPPED

    vm, err = perform_action(vm_id, "START")
    assert err is None
    assert vm.status == VMStatus.ACTIVE


# Test GET non-existent VM
def test_get_non_existent_vm():
    vm = get_vm("non-existent-id")
    assert vm is None
