import cocotb
import random
from cocotb.triggers import Timer
from cocotb.binary import BinaryValue

"""
test simple additions
"""
@cocotb.test()
async def addition_test(dut):

    # setup ALU to addition
    dut.alu_ctrl.value = 0

    # repeat additons 
    for _ in range(100):
        dut.src1.value = random.getrandbits(32)
        dut.src2.value = random.getrandbits(32)

        # let values propogate
        await Timer(10, units="ns")

        # ignore overflow cases
        result = (dut.src1.value + dut.src2.value) & 0xFFFF_FFFF
        assert result == dut.alu_result.value & 0xFFFF_FFFF


"""
test logical AND operations
"""
@cocotb.test()
async def logical_and_test(dut):

    # setup ALU to logical AND
    dut.alu_ctrl.value = 0b010

    # repeat additons 
    for _ in range(100):
        dut.src1.value = random.getrandbits(32)
        dut.src2.value = random.getrandbits(32)

        # let values propogate
        await Timer(10, units="ns")

        # ignore overflow cases
        result = (dut.src1.value & dut.src2.value)
        assert result == dut.alu_result.value


"""
test logical OR operations
"""
@cocotb.test()
async def logical_or_test(dut):

    # setup ALU to logical AND
    dut.alu_ctrl.value = 0b011

    # repeat additons 
    for _ in range(100):
        dut.src1.value = random.getrandbits(32)
        dut.src2.value = random.getrandbits(32)

        # let values propogate
        await Timer(10, units="ns")

        # ignore overflow cases
        result = (dut.src1.value | dut.src2.value)
        assert result == dut.alu_result.value


"""
test zero wire is asserted when alu result is zero
"""
@cocotb.test()
async def zero_output_test(dut):

    # setup ALU to addition
    dut.alu_ctrl.value = 0

    for _ in range(1000):

        # add numbers with opposite signs
        val = random.getrandbits(31)
        dut.src1.value =  val
        dut.src2.value = -val

        # let values propogate
        await Timer(10, units="ns")

        # validate zero asserted
        assert dut.zero.value == 1


"""
test zero wire is deasserted when alu result is non zero
"""
@cocotb.test()
async def not_zero_output_test(dut):

    # setup ALU to addition
    dut.alu_ctrl.value = 0

    for _ in range(1000):

        # add numbers with opposite signs
        val = random.getrandbits(31)
        dut.src1.value = val
        dut.src2.value = val + 1

        # let values propogate
        await Timer(10, units="ns")

        # validate zero deasserted
        assert dut.zero.value == 0

    

"""
assert ALU does not respond to incorrect control values
"""
@cocotb.test()
async def control_test(dut):

    # setup ALU to invalid value
    dut.alu_ctrl.value = 0b110

    # change inputs
    dut.src1.value = 2
    dut.src2.value = 83

    # let values propogate
    await Timer(10, units="ns")

    # assert default result is outputed
    assert dut.alu_result.value == 0

"""
test subtraction operation of the ALU
"""
@cocotb.test()
async def subtraction_test(dut):

    # setup ALU to subtraction
    dut.alu_ctrl.value = 0b001

    for _ in range(1000):

        # select random numbers
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32)
        
        dut.src1.value = val1
        dut.src2.value = val2

        # let values propogate
        await Timer(10, units="ns")

        # validate subtraction result (overflow neglected)
        assert dut.alu_result.value == (val1 - val2) & 0xFFFFFFFF

"""
test signed less than operation of the ALU
"""
@cocotb.test()
async def slt_test(dut):

    # setup ALU to slt
    dut.alu_ctrl.value = 0b101

    convert1 = BinaryValue(n_bits=32, bigEndian=False)
    convert2 = BinaryValue(n_bits=32, bigEndian=False)

    for _ in range(1000):

        # select random numbers
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32)
        
        dut.src1.value = val1
        dut.src2.value = val2

        convert1.integer = val1
        convert2.integer = val2

        # let values propogate
        await Timer(10, units="ns")

        if (convert1.signed_integer < convert2.signed_integer):
            value = 1
        else:
            value = 0

        # validate condition result
        assert dut.alu_result.value == value

"""
test unsigned less than operation of the ALU
"""
@cocotb.test()
async def sltu_test(dut):

    # setup ALU to sltu
    dut.alu_ctrl.value = 0b111

    convert1 = BinaryValue(n_bits=32, bigEndian=False)
    convert2 = BinaryValue(n_bits=32, bigEndian=False)

    for _ in range(1000):

        # select random numbers
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32)
        
        dut.src1.value = val1
        dut.src2.value = val2

        convert1.integer = val1
        convert2.integer = val2

        # let values propogate
        await Timer(10, units="ns")

        if (convert1.integer < convert2.integer):
            value = 1
        else:
            value = 0

        # validate condition result
        assert dut.alu_result.value == value

"""
test XOR operation of the ALU
"""
@cocotb.test()
async def xor_test(dut):

    # setup ALU to XOR
    dut.alu_ctrl.value = 0b1000

    for _ in range(1000):

        # select random numbers
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32)
        
        dut.src1.value = val1
        dut.src2.value = val2

        # let values propogate
        await Timer(10, units="ns")

        # validate XOR result
        assert dut.alu_result.value == val1 ^ val2

"""
test shift left operation of the ALU
"""
@cocotb.test()
async def sll_test(dut):

    # setup ALU to SLL
    dut.alu_ctrl.value = 0b1011

    for _ in range(1000):

        # select random numbers
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32) & 0x1F
        
        dut.src1.value = val1
        dut.src2.value = val2

        # let values propogate
        await Timer(10, units="ns")

        # validate SLL result
        assert dut.alu_result.value == (val1 << val2) & 0xFFFF_FFFF

"""
test shift right logical operation of the ALU
"""
@cocotb.test()
async def srl_test(dut):

    # setup ALU to SRL
    dut.alu_ctrl.value = 0b1001

    for _ in range(1000):

        # select random numbers
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32) & 0x1F
        
        dut.src1.value = val1
        dut.src2.value = val2

        # let values propogate
        await Timer(10, units="ns")

        # validate SRL result
        assert dut.alu_result.value == (val1 >> val2)

"""
test shift right arithmetic operation of the ALU
"""
@cocotb.test()
async def sra_test(dut):

    # setup ALU to SR
    dut.alu_ctrl.value = 0b1010
    convert = BinaryValue(n_bits=32, bigEndian=False)

    for _ in range(1000):

        # select random numbers and apply funct7 field to 0b1
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32) & 0x1F

        dut.src1.value = val1
        dut.src2.value = val2

        # let values propogate
        await Timer(10, units="ns")

        convert.integer = val1
        shift = val2
        result = convert.signed_integer >> shift

        # validate SRA result
        assert dut.alu_result.value.signed_integer == result

"""
test shift right arithmetic operation of the ALU
"""
@cocotb.test()
async def last_bit_test(dut):

    # setup ALU to SR
    dut.alu_ctrl.value = 0b0000

    for _ in range(1000):

        # select random numbers
        val1 = random.getrandbits(32)
        val2 = random.getrandbits(32)

        dut.src1.value = val1
        dut.src2.value = val2

        # let values propogate
        await Timer(10, units="ns")

        result = (val1 + val2) & 0xFFFF_FFFF
        result %= 2

        # validate last bit result
        assert dut.alu_last.value == result