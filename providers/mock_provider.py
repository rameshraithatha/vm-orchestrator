import time
from models.vm import VMStatus


class MockOpenStackProvider:
    def create_vm(self, vm):
        time.sleep(2)
        vm.transition(VMStatus.ACTIVE)

    def start_vm(self, vm):
        vm.transition(VMStatus.ACTIVE)

    def stop_vm(self, vm):
        vm.transition(VMStatus.STOPPED)

    def delete_vm(self, vm):
        vm.transition(VMStatus.DELETED)
