import cocotb
import random
from math import log2
from enum import Enum
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

REGS = 32
ADDRESS_LENGTH = int(log2(REGS))

async def reset_regfile(dut):
    
    # Reset all inputs
    dut.rst_n.value = 0
    dut.write_enable.value = 0
    dut.read_address1.value = 0
    dut.read_address2.value = 0
    dut.write_address.value = 0
    dut.write_data.value = 0

    # Disable reset mode
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

"""
test correctness of reset sequence
"""
@cocotb.test()
async def regfile_reset_test(dut):

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    await RisingEdge(dut.clk)

    # Reset memory
    await reset_regfile(dut)

    for address in range(REGS):
        dut.read_address1.value = address
        await Timer(10, units="ns")
        assert dut.read_data1.value == 0

"""
write random values to the register file 
and read them back
"""
@cocotb.test()
async def regfile_write_test(dut):

    reg_map = dict()
    for index in range(REGS):
        reg_map[index] = random.getrandbits(32)
    reg_map[0] = 0

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    await RisingEdge(dut.clk)

    # Reset memory
    await reset_regfile(dut)

    # write values to regfiles
    dut.write_enable.value = 1
    for address in range(REGS):
        # write data into address and read from read terminals
        dut.write_address.value = address
        dut.read_address1.value = address
        dut.read_address2.value = address
        dut.write_data.value = reg_map.get(address)
        
        await Timer(10, units="ns")
        assert dut.read_data1.value == reg_map.get(address)
        assert dut.read_data2.value == reg_map.get(address)

"""
verify register x0 stays hard wired to 32'h0
"""
@cocotb.test()
async def regfile_write_x0_test(dut):

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    await RisingEdge(dut.clk)

    # Reset memory
    await reset_regfile(dut)

    # write values to regfiles
    dut.write_enable.value = 1
    
    # write data into address and read from read terminals
    dut.write_address.value = 0
    dut.read_address1.value = 0
    dut.read_address2.value = 0
    dut.write_data.value = random.getrandbits(32)
        
    await Timer(10, units="ns")
    assert dut.read_data1.value == 0
    assert dut.read_data2.value == 0

"""
test real world accesses into the memory 
of reads and writes
"""
@cocotb.test()
async def regfile_access_test(dut):

    class Access(Enum):
        READ = 1
        WRITE = 2

    reg_map = dict()
    ACCESSES = 1000

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    await RisingEdge(dut.clk)

    # Reset memory
    await reset_regfile(dut)

    # write values to regfiles
    dut.write_enable.value = 1

    for _ in range(ACCESSES):

        read_write = random.choice([Access.READ, Access.WRITE])
        match read_write:

            # write a value to the regfile
            case Access.WRITE:
                write_target = random.getrandbits(ADDRESS_LENGTH)
                write_data = random.getrandbits(32)
                dut.write_address.value = write_target
                dut.write_data.value = write_data
                reg_map[write_target] = write_data
                if (write_target == 0):
                    reg_map[write_target] = 0
                await Timer(10, units="ns")

            # read value(s) from the regfile
            case Access.READ:
                await read_access(dut, reg_map)

async def read_access(dut, reg_map):

    class ReadMode(Enum):
        READ1 = 1
        READ2 = 2
        READ_BOTH = 3

    read_mode = random.choice([
                    ReadMode.READ1,
                    ReadMode.READ2,
                    ReadMode.READ_BOTH
                ])

    if (read_mode == ReadMode.READ1):
        read_target = random.getrandbits(ADDRESS_LENGTH)
        dut.read_address1.value = read_target
        await Timer(10, units="ns")
        assert dut.read_data1.value == reg_map.get(read_target, 0)

    elif (read_mode == ReadMode.READ1):
        read_target = random.getrandbits(ADDRESS_LENGTH)
        dut.read_address2.value = read_target
        await Timer(10, units="ns")
        assert dut.read_data2.value == reg_map.get(read_target, 0)

    else:
        read_target1 = random.getrandbits(ADDRESS_LENGTH)
        read_target2 = random.getrandbits(ADDRESS_LENGTH)
        dut.read_address1.value = read_target1
        dut.read_address2.value = read_target2
        await Timer(10, units="ns")
        assert dut.read_data1.value == reg_map.get(read_target1, 0)
        assert dut.read_data2.value == reg_map.get(read_target2, 0)