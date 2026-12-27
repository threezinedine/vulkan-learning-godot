## SoftwareBuilder: the program's hand on one GPU. Creating it creates the
## logical device; later its create_* methods make things through that device
## (command pools, buffers, ...), each returning the object it made.
##
##     var hardware := HardwareBuilder.default_hardware()
##     var gpu: PhysicalDevice = hardware.find_all(PhysicalDevice)[0]
##     var device := SoftwareBuilder.new(hardware, gpu)
##     # later: var pool := device.create_command_pool(...)
##     var sim := device.build()
##
## The LogicalDevice data object stays pure data; the functions live here.
class_name SoftwareBuilder
extends RefCounted

## The logical device this builder created and works through.
var logical_device: LogicalDevice

## The simulator being filled in, with its hardware already in place.
var _sim: Simulator


## Creates the logical device on physical_device, which must belong to hardware.
func _init(hardware: Simulator, physical_device: PhysicalDevice) -> void:
	_sim = hardware
	if hardware.get_object(physical_device.id) != physical_device:
		push_error("SoftwareBuilder: physical_device is not part of this hardware")
	logical_device = LogicalDevice.new()
	logical_device.physical_device_id = physical_device.id
	_sim.add(logical_device)


## Hands out the finished simulator.
func build() -> Simulator:
	return _sim
