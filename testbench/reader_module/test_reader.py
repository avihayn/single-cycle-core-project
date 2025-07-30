import cocotb
from cocotb.triggers import Timer
from cocotb.binary import BinaryValue
from enum import IntEnum
import random

class Encoding(IntEnum):
    LW = 0b010
    LB = 0b000
    LBU = 0b100
    LH = 0b001
    LHU = 0b101

class LhMask(IntEnum):
    OFFSET0 = 0b0011
    OFFSET1 = 0b1100

class LbMask(IntEnum):
    OFFSET0 = 0b0001
    OFFSET1 = 0b0010
    OFFSET2 = 0b0100
    OFFSET3 = 0b1000

class LwMask(IntEnum):
    WORD = 0b1111

"""
Test valid flag
"""
@cocotb.test()
async def valid_test(dut):

    dut.funct3.value = random.choice(list(Encoding))

    for _ in range(10000):

        mask = random.getrandbits(4)
        dut.be_mask.value = mask

        await Timer(1, units="ns")

        if (mask == 0):
            assert dut.valid.value == 0
        else:
            assert dut.valid.value == 1

"""
Test load word function of the reader module
"""
@cocotb.test()
async def load_word_test(dut):

    dut.funct3.value = Encoding.LW
    dut.be_mask.value = LwMask.WORD

    for _ in range(1000):
        
        write = random.getrandbits(32)
        dut.mem_data.value = write

        await Timer(1, units="ns")

        assert dut.valid.value == 1
        assert dut.wb_data.value == write

"""
Test load byte unsigned function of the reader module
"""
@cocotb.test()
async def load_byte_unsigned_test(dut):

    dut.funct3.value = Encoding.LBU

    for _ in range(1000):
        
        write = random.getrandbits(32)
        mask = random.choice(list(LbMask))

        dut.mem_data.value = write
        dut.be_mask.value = mask

        match mask:
            case LbMask.OFFSET0: valid = write & 0xFF
            case LbMask.OFFSET1: valid = (write >> 8) & 0xFF
            case LbMask.OFFSET2: valid = (write >> 16) & 0xFF
            case LbMask.OFFSET3: valid = (write >> 24) & 0xFF

        await Timer(1, units="ns")

        assert dut.valid.value == 1
        assert dut.wb_data.value == valid

"""
Test load half unsigned function of the reader module
"""
@cocotb.test()
async def load_half_unsigned_test(dut):

    dut.funct3.value = Encoding.LHU

    for _ in range(1000):
        
        write = random.getrandbits(32)
        mask = random.choice(list(LhMask))

        dut.mem_data.value = write
        dut.be_mask.value = mask

        match mask:
            case LhMask.OFFSET0: valid = write & 0xFFFF
            case LhMask.OFFSET1: valid = (write >> 16) & 0xFFFF

        await Timer(1, units="ns")

        assert dut.valid.value == 1
        assert dut.wb_data.value == valid

"""
Test load signed byte function of the reader module
"""
@cocotb.test()
async def load_byte_test(dut):

    dut.funct3.value = Encoding.LB

    for _ in range(1000):
        
        write = random.getrandbits(32)
        convert = BinaryValue(n_bits=8, bigEndian=False)
        mask = random.choice(list(LbMask))

        dut.mem_data.value = write
        dut.be_mask.value = mask

        match mask:
            case LbMask.OFFSET0: valid = write & 0xFF
            case LbMask.OFFSET1: valid = (write >> 8) & 0xFF
            case LbMask.OFFSET2: valid = (write >> 16) & 0xFF
            case LbMask.OFFSET3: valid = (write >> 24) & 0xFF

        convert.integer = valid

        await Timer(1, units="ns")

        assert dut.valid.value == 1
        assert dut.wb_data.value.signed_integer == convert.signed_integer

"""
Test load signed byte function of the reader module
"""
@cocotb.test()
async def load_half_test(dut):

    dut.funct3.value = Encoding.LH

    for _ in range(1000):
        
        write = random.getrandbits(32)
        convert = BinaryValue(n_bits=16, bigEndian=False)
        mask = random.choice(list(LhMask))

        dut.mem_data.value = write
        dut.be_mask.value = mask

        match mask:
            case LhMask.OFFSET0: valid = write & 0xFFFF
            case LhMask.OFFSET1: valid = (write >> 16) & 0xFFFF

        convert.integer = valid

        await Timer(1, units="ns")

        assert dut.valid.value == 1
        assert dut.wb_data.value.signed_integer == convert.signed_integer