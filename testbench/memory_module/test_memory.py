import cocotb
import random
from enum import IntEnum
import math
from itertools import combinations
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

class Const(IntEnum):
    BYTE = 8

class ByteField(IntEnum):
    ZERO = 0b0001
    ONE = 0b0010
    TWO = 0b0100
    THREE = 0b1000

async def reset_memory(dut):

    await RisingEdge(dut.clk)

    # Reset all inputs
    dut.rst_n.value = 0
    dut.write_enable.value = 0
    dut.address.value = 0
    dut.write_data.value = 0

    # Disable reset mode
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)


"""
test reset logic operating correctly
"""
@cocotb.test()
async def memory_reset_test(dut):

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    # Reset memory
    await reset_memory(dut)

    for address in range(dut.WORDS.value):
        dut.address.value = address
        await Timer(10, units="ns")
        assert dut.read_data.value == 0

"""
test write logic working correctly
"""
@cocotb.test()
async def memory_write_values_test(dut):

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    # Reset memory
    await reset_memory(dut)
    dut.byte_enable.value = 0b1111

    write_values = []
    for i in range(5):
        write_values.append(
            (random.randint(0, dut.WORDS.value)<<2, random.getrandbits(32))
        )

    for address, data_out in write_values:
        # write data to memory
        dut.address.value = address
        dut.write_enable.value = 1
        dut.write_data.value = data_out
        await RisingEdge(dut.clk)

        # remove write_enable signal
        dut.write_enable.value = 0
        await RisingEdge(dut.clk)

        # Verify write
        assert dut.read_data.value == data_out

"""
write multiple values into the memory
and test all values are stored correctly
"""
@cocotb.test()
async def write_multiple_test(dut):

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    # Reset memory
    await reset_memory(dut)

    dut.write_enable.value = 1
    dut.byte_enable.value = 0b1111

    for address in range(dut.WORDS.value):

        dut.address.value = address << 2
        dut.write_data.value = address
        await RisingEdge(dut.clk)

    dut.write_enable.value = 0
    await RisingEdge(dut.clk)

    for address in range(dut.WORDS.value):

        dut.address.value = address << 2
        await RisingEdge(dut.clk)
        assert dut.read_data.value == address

"""
verify writing values into memory during write disable
does not affect stored values
"""
@cocotb.test()
async def write_during_disable_test(dut):

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    
    # Reset memory
    await reset_memory(dut)
    dut.byte_enable.value = 0b1111

    # move write to disable mode
    dut.write_enable.value = 0
    await RisingEdge(dut.clk)

    for address in range(dut.WORDS.value):

        # verify no change on write
        dut.address.value = address
        dut.write_data.value = random.getrandbits(32)

        await RisingEdge(dut.clk)
        assert dut.read_data.value == 0

"""
Test selective byte write operations for the memory.
"""
@cocotb.test()
async def write_bytes_test(dut):

    # Generate 10ns period clock and wait to rising edge
    cocotb.start_soon(Clock(signal=dut.clk, period=10, units="ns").start())
    
    # Reset memory
    await reset_memory(dut)

    # move write to enable mode
    dut.write_enable.value = 1
    

    await RisingEdge(dut.clk)

    for combs in range(len(ByteField)):
        for fields in list(combinations(ByteField, combs + 1)):

            for address in range(dut.WORDS.value):

                dut.address.value = address
                dut.byte_enable.value = 0b1111
                dut.write_data.value = 0

                # reset data buffer
                await RisingEdge(dut.clk)
                
                value = 0
                mask = 0

                for field in fields:
                    mask |= field
                    value |= 0xFF << (int(math.log2(field)) * Const.BYTE)

                dut.byte_enable.value = mask
                dut.write_data.value = 0xFFFF_FFFF

                # write values to memory
                await RisingEdge(dut.clk)
                
                # let values propogate in the system
                await Timer(1, units="ns")
                
                assert dut.read_data.value == value