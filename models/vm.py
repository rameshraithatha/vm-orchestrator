# Domain model representing a Virtual Machine and its lifecycle

from enum import Enum


class VMStatus(str, Enum):
    # Possible states of a VM
    CREATING = "CREATING"
    ACTIVE = "ACTIVE"
    STOPPED = "STOPPED"
    DELETED = "DELETED"


# Defines allowed state transitions (state machine)
VALID_TRANSITIONS = {
    VMStatus.CREATING: [VMStatus.ACTIVE, VMStatus.DELETED],
    VMStatus.ACTIVE: [VMStatus.STOPPED, VMStatus.DELETED],
    VMStatus.STOPPED: [VMStatus.ACTIVE, VMStatus.DELETED],
    VMStatus.DELETED: [],
}


class VM:
    # Core attributes of VM (domain entity)
    def __init__(self, vm_id, name, image, flavor, status):
        self.id = vm_id
        self.name = name
        self.image = image
        self.flavor = flavor
        self.status = status

    def transition(self, new_status):
        # Enforce valid state transitions using the state machine
        if new_status not in VALID_TRANSITIONS[self.status]:
            raise ValueError(f"Invalid transition {self.status} -> {new_status}")
        self.status = new_status

    def to_dict(self):
        # Convert domain object to dictionary (used for persistence/API)
        return {
            "id": self.id,
            "name": self.name,
            "image": self.image,
            "flavor": self.flavor,
            "status": self.status,
        }