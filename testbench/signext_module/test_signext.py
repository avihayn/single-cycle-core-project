import random
import cocotb
from enum import IntEnum
from cocotb.triggers import Timer
from cocotb.types import LogicArray
from cocotb.binary import BinaryValue

class ConstantsTypeS(IntEnum):
    BITS_TO_GENERATE = 12
    NUM_LOWER_BITS = 5
    SHIFT_HIGH_IMM = 18
    LOW_BITS_MASK = 0x1F

class ConstantsTypeB(IntEnum):
    BITS_TO_GENERATE = 12

    MSB_POSITION = 24
    HIGH_BITS_POSITION = 18
    LOW_BITS_POSITION = 1
    
    # NUM_LOW_BITS = 4
    MSB_M1_MASK = 0x1
    HIGH_BITS_MASK = 0x3F
    LOW_BITS_MASK = 0xF

    MSB_SHIFT = 11
    MSB_M1_SHIFT = 10
    HIGH_BITS_SHIFT = 4
    

class ConstantsTypeJ(IntEnum):
    BITS_TO_GENERATE = 20
    
    MID_BIT_MASK = 0x1
    HIGH_BITS_MASK = 0xFF
    LOW_BITS_MASK = 0x3FF

    MSB_SHIFT = 19
    HIGH_BITS_SHIFT = 11
    MID_BIT_SHIFT = 10

    MSB_POSITION = 24
    HIGH_BITS_POSITION = 5
    MID_BIT_POSITION = 13
    LOW_BITS_POSITION = 14

class ConstantsTypeInvalid(IntEnum):
    BITS_TO_GENERATE = 25

class ConstantsTypeI(IntEnum):
    BITS_TO_GENERATE = 12
    SHIFT_AMOUNT = 13

class ConstantsTypeU(IntEnum):
    BITS_TO_GENERATE = 20
    SHIFT_AMOUNT = 5
    IMMEDIATE_OFFSET = 12
    IMMEDIATE_LENGTH = 32

class ImmediateSource(IntEnum):
    ITYPE = 0b000
    STYPE = 0b001
    BTYPE = 0b010
    JTYPE = 0b011
    UTYPE = 0b100
    INVALID = 0b111
    

"""
Test invalid format yields zero vector.
"""
@cocotb.test()
async def invalid_type_mode_test(dut):
    
    dut.imm_source.value = ImmediateSource.INVALID

    for _ in range(1000):

        # Generate 12 bit number
        value = random.getrandbits(ConstantsTypeInvalid.BITS_TO_GENERATE)

        dut.input_imm.value = value
        
        # let value propogate in system
        await Timer(10, units="ns")

        assert dut.immediate.value == 0

"""
Verify proper conversion of an S-type immediate instuctions.
"""
@cocotb.test()
async def s_type_mode_test(dut):
    
    dut.imm_source.value = ImmediateSource.STYPE
    convert = BinaryValue(n_bits=ConstantsTypeS.BITS_TO_GENERATE, bigEndian=False)

    for _ in range(1000):

        # Generate 12 bit number
        value = random.getrandbits(ConstantsTypeS.BITS_TO_GENERATE)
        convert.integer = value

        # Convert into S-type format
        high_bits = (value >> ConstantsTypeS.NUM_LOWER_BITS) << ConstantsTypeS.SHIFT_HIGH_IMM
        low_bits = value & ConstantsTypeS.LOW_BITS_MASK

        dut.input_imm.value = high_bits | low_bits
        
        # let value propogate in system
        await Timer(10, units="ns")

        assert LogicArray(dut.immediate.value).signed_integer == convert.signed_integer

"""
Verify proper conversion of an I-type immediate instuctions.
"""
@cocotb.test()
async def i_type_mode_test(dut):
    
    dut.imm_source.value = ImmediateSource.ITYPE
    convert = BinaryValue(n_bits=ConstantsTypeI.BITS_TO_GENERATE, bigEndian=False)

    for _ in range(1000):

        # Generate 12 bit number
        value = random.getrandbits(ConstantsTypeI.BITS_TO_GENERATE)
        convert.integer = value

        dut.input_imm.value = value << ConstantsTypeI.SHIFT_AMOUNT
        
        # let value propogate in system
        await Timer(10, units="ns")

        assert LogicArray(dut.immediate.value).signed_integer == convert.signed_integer


"""
Verify proper conversion of an B-type immediate instuctions.
"""
@cocotb.test()
async def b_type_mode_test(dut):
    
    const = ConstantsTypeB
    dut.imm_source.value = ImmediateSource.BTYPE
    convert = BinaryValue(n_bits=const.BITS_TO_GENERATE + 1, bigEndian=False)

    for _ in range(1000):

        # Generate 12 bit number
        value = random.getrandbits(const.BITS_TO_GENERATE)
        convert.integer = value

        # Convert into B-type format
        MSB_bit = value >> const.MSB_SHIFT
        MSB_bit <<= const.MSB_POSITION

        MSB_minus_one = value >> const.MSB_M1_SHIFT
        MSB_minus_one &= const.MSB_M1_MASK

        high_bits = (value >> const.HIGH_BITS_SHIFT) & const.HIGH_BITS_MASK
        high_bits <<= const.HIGH_BITS_POSITION

        low_bits = value & const.LOW_BITS_MASK 
        low_bits <<= const.LOW_BITS_POSITION
        

        dut.input_imm.value = MSB_bit | high_bits | low_bits | MSB_minus_one
        
        # let value propogate in system
        await Timer(10, units="ns")

        convert.integer = value << 1
        assert LogicArray(dut.immediate.value).signed_integer == convert.signed_integer


"""
Verify proper conversion of an J-type immediate instuctions.
"""
@cocotb.test()
async def j_type_mode_test(dut):
    
    const = ConstantsTypeJ
    dut.imm_source.value = ImmediateSource.JTYPE
    convert = BinaryValue(n_bits=const.BITS_TO_GENERATE + 1, bigEndian=False)

    for _ in range(1000):

        # Generate 20 bit number
        value = random.getrandbits(const.BITS_TO_GENERATE)
        convert.integer = value

        # Convert into J-type format
        MSB_bit = value >> (const.MSB_SHIFT) 
        MSB_bit <<= const.MSB_POSITION

        high_bits = (value >> const.HIGH_BITS_SHIFT) & const.HIGH_BITS_MASK
        high_bits <<= const.HIGH_BITS_POSITION

        mid_bit = (value >> const.MID_BIT_SHIFT) & const.MID_BIT_MASK
        mid_bit <<= const.MID_BIT_POSITION

        low_bits = value & const.LOW_BITS_MASK
        low_bits <<= const.LOW_BITS_POSITION

        dut.input_imm.value = MSB_bit | high_bits | mid_bit | low_bits
        
        # let value propogate in system
        await Timer(10, units="ns")

        convert.integer = value << 1
        assert LogicArray(dut.immediate.value).signed_integer == convert.signed_integer

"""
Verify proper conversion of an I-type immediate instuctions.
"""
@cocotb.test()
async def u_type_mode_test(dut):
    
    dut.imm_source.value = ImmediateSource.UTYPE
    convert = BinaryValue(n_bits=ConstantsTypeU.IMMEDIATE_LENGTH, bigEndian=False)

    for _ in range(1000):

        # Generate 20 bit number
        value = random.getrandbits(ConstantsTypeU.BITS_TO_GENERATE)
        
        dut.input_imm.value = value << ConstantsTypeU.SHIFT_AMOUNT
        
        # let value propogate in system
        await Timer(10, units="ns")

        convert.integer = value << ConstantsTypeU.IMMEDIATE_OFFSET
        assert LogicArray(dut.immediate.value).signed_integer == convert.signed_integer