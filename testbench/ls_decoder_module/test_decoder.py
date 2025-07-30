import cocotb
from cocotb.triggers import Timer
from enum import IntEnum
import random

class SW(IntEnum):
    VALID = 0b1111
    INVALID = 0b0000

class SB(IntEnum):
    OFFSET0 = 0b0001
    OFFSET1 = 0b0010
    OFFSET2 = 0b0100
    OFFSET3 = 0b1000

class SH(IntEnum):
    OFFSET0 = 0b0011
    OFFSET1 = 0b1100

"""
Test store byte mode of the decoder
"""
@cocotb.test()
async def store_half_test(dut):

    # set funct3 to SB mode
    dut.funct3.value = 0b001

    for _ in range(1000):

        offset = random.choice([0, 2])
        dut.alu_result_address.value = offset
        value = random.getrandbits(16)
        dut.reg_read.value = value

        match offset:
            case 0:
                valid = SH.OFFSET0
                value <<= 0

            case 2:
                valid = SH.OFFSET1
                value <<= 16

        await Timer(1, units="ns")

        assert dut.byte_enable.value == valid
        assert dut.data.value == value

"""
Test store byte mode of the decoder
"""
@cocotb.test()
async def store_byte_test(dut):

    # set funct3 to SB mode
    dut.funct3.value = 0b000

    for _ in range(1000):

        offset = random.randint(0, 3)
        dut.alu_result_address.value = offset
        value = random.getrandbits(8)
        dut.reg_read.value = value

        match offset:
            case 0:
                valid = SB.OFFSET0
                value <<= 0
            case 1:
                valid = SB.OFFSET1
                value <<= 8
            case 2:
                valid = SB.OFFSET2
                value <<= 16
            case 3:
                valid = SB.OFFSET3
                value <<= 24

        await Timer(1, units="ns")

        assert dut.byte_enable.value == valid
        assert dut.data.value == value

"""
Test store word mode of the decoder
"""
@cocotb.test()
async def store_word_test(dut):

    # set funct3 to SW mode
    dut.funct3.value = 0b010

    dut.alu_result_address.value = 0
    
    await Timer(1, units="ns")
    assert dut.byte_enable.value == SW.VALID
    
    dut.alu_result_address.value = 1
    
    await Timer(1, units="ns")
    assert dut.byte_enable.value == SW.INVALID