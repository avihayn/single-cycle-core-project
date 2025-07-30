import cocotb
import random
from itertools import product
from enum import IntEnum
from cocotb.triggers import Timer

class TestConstants(IntEnum):
    
    OPCODE_RANGE = 7

class IRtype:

    class Funct3(IntEnum):
        ADD_SUB = 0b000
        SLL = 0b001
        SLT = 0b010
        SLTU = 0b011
        XOR = 0b100
        SRL_SRA = 0b101
        OR = 0b110
        AND = 0b111

    class Funct7(IntEnum):
        SRL = 0b0000000
        SRA = 0b0100000
        ADD = 0b0000000
        SUB = 0b0100000

class Btype:
    
    class Funct3(IntEnum):
        BEQ = 0b000
        BNE = 0b001
        BLT = 0b100
        BGE = 0b101
        BLTU = 0b110
        BGEU = 0b111

    class AluZero(IntEnum):
        NOT_ZERO = 0
        ZERO = 1

    class AluLast(IntEnum):
        ZERO = 0
        ONE = 1

class ModeEncoding(IntEnum):

    S_TYPE = 0b0100011
    I_TYPE = 0b0000011
    R_TYPE = 0b0110011
    B_TYPE = 0b1100011
    J_TYPE = 0b1101111
    JALR_TYPE = 0b1100111
    U_TYPE_LUI = 0b0110111
    U_TYPE_AUIPC = 0b0010111
    ALU_I_TYPE = 0b0010011

class ControlUnitState():

    def __init__(self):
        self.alu_control = 0
        self.imm_source = 0
        self.mem_write = 0
        self.reg_write = 0
        self.alu_source = 0
        self.write_back_source = 0
        self.pc_source = 0
        self.second_add_source = 0

    def __eq__(self, other):

        if not isinstance(other, ControlUnitState):
            raise NotImplementedError

        assert self.alu_control == other.alu_control
        assert self.imm_source == other.imm_source
        assert self.mem_write == other.mem_write
        assert self.reg_write == other.reg_write
        assert self.alu_source == other.alu_source
        assert self.write_back_source == other.write_back_source
        assert self.pc_source == other.pc_source
        assert self.second_add_source == other.second_add_source

        return True     


"""
test default behaviour of the decoder
"""
@cocotb.test()
async def invalid_mode_test(dut):

    value = random.getrandbits(TestConstants.OPCODE_RANGE)

    while value in list(ModeEncoding):
        value = random.getrandbits(TestConstants.OPCODE_RANGE)

    # set opcode to invalid state
    dut.opcode.value = value

    # let values propogate
    await Timer(10, units="ns")

    state = ControlUnitState()
    state.alu_control = dut.alu_control.value
    state.imm_source = dut.imm_source.value
    state.mem_write = dut.mem_write.value
    state.reg_write = dut.reg_write.value
    state.alu_source = dut.alu_source.value
    state.write_back_source = dut.write_back_source.value
    state.pc_source = dut.pc_source.value
    state.second_add_source = dut.second_add_source.value

    assert state == ControlUnitState()

"""
test I-type encoding behaviour of the decoder
"""
@cocotb.test()
async def i_type_mode_test(dut):

    value = ModeEncoding.I_TYPE

    # set opcode to I-type encoding
    dut.opcode.value = value

    # let values propogate
    await Timer(10, units="ns")

    state = ControlUnitState()
    state.alu_control = dut.alu_control.value
    state.imm_source = dut.imm_source.value
    state.mem_write = dut.mem_write.value
    state.reg_write = dut.reg_write.value
    state.alu_source = dut.alu_source.value
    state.write_back_source = dut.write_back_source.value
    state.pc_source = dut.pc_source.value
    state.second_add_source = dut.second_add_source.value
    
    valid = ControlUnitState()
    valid.alu_control = 0
    valid.imm_source = 0
    valid.mem_write = 0
    valid.reg_write = 1
    valid.alu_source = 1
    valid.write_back_source = 1
    valid.pc_source = 0
    valid.second_add_source = 0

    assert state == valid

"""
test S-type encoding behaviour of the decoder
"""
@cocotb.test()
async def s_type_mode_test(dut):

    value = ModeEncoding.S_TYPE

    # set opcode to S-type encoding
    dut.opcode.value = value

    # let values propogate
    await Timer(10, units="ns")

    state = ControlUnitState()
    state.alu_control = dut.alu_control.value
    state.imm_source = dut.imm_source.value
    state.mem_write = dut.mem_write.value
    state.reg_write = dut.reg_write.value
    state.alu_source = dut.alu_source.value
    state.write_back_source = dut.write_back_source.value
    state.pc_source = dut.pc_source.value
    state.second_add_source = dut.second_add_source.value

    valid = ControlUnitState()
    valid.alu_control = 0
    valid.imm_source = 1
    valid.mem_write = 1
    valid.reg_write = 0
    valid.alu_source = 1
    valid.write_back_source = 0
    valid.pc_source = 0
    valid.second_add_source = 0

    assert state == valid

"""
test R-type encoding behaviour of the decoder
"""
@cocotb.test()
async def r_type_mode_test(dut):

    value = ModeEncoding.R_TYPE
    Funct3 = IRtype.Funct3
    Funct7 = IRtype.Funct7

    # set opcode to R-type encoding
    dut.opcode.value = value

    valid = ControlUnitState()
    valid.imm_source = 0
    valid.mem_write = 0
    valid.reg_write = 1
    valid.write_back_source = 0
    valid.alu_source = 0
    valid.pc_source = 0
    valid.second_add_source = 0

    for (funct3, funct7) in product(Funct3, Funct7):
        dut.funct3.value = funct3
        dut.funct7.value = funct7
        
        match (funct3):
            case Funct3.ADD_SUB:
                match (funct7):
                    case Funct7.ADD:
                        valid.alu_control = 0b0000
                    case Funct7.SUB:
                        valid.alu_control = 0b0001
            
            case Funct3.SRL_SRA:
                match (funct7):
                    case Funct7.SRL:
                        valid.alu_control = 0b1001
                    case Funct7.SRA:
                        valid.alu_control = 0b1010

            case Funct3.SLL: valid.alu_control = 0b1011
            case Funct3.AND: valid.alu_control = 0b0010
            case Funct3.OR: valid.alu_control = 0b0011
            case Funct3.SLT: valid.alu_control = 0b0101
            case Funct3.SLTU: valid.alu_control = 0b0111
            case Funct3.XOR: valid.alu_control = 0b1000
            
            case _: valid.alu_control = 0b0110

        # let values propogate
        await Timer(10, units="ns")

        state = ControlUnitState()
        state.alu_control = dut.alu_control.value
        state.imm_source = dut.imm_source.value
        state.mem_write = dut.mem_write.value
        state.reg_write = dut.reg_write.value
        state.alu_source = dut.alu_source.value
        state.write_back_source = dut.write_back_source.value
        state.pc_source = dut.pc_source.value
        state.second_add_source = dut.second_add_source.value
        
        assert state == valid

"""
test B-type encoding behaviour of the decoder
"""
@cocotb.test()
async def b_type_mode_test(dut):

    value = ModeEncoding.B_TYPE
    Funct3 = Btype.Funct3
    AluZero = Btype.AluZero
    AluLast = Btype.AluLast

    # set opcode to R-type encoding
    dut.opcode.value = value

    # init value states
    valid = ControlUnitState()
    valid.imm_source = 2
    valid.mem_write = 0
    valid.reg_write = 0
    valid.write_back_source = 0
    valid.alu_source = 0
    valid.second_add_source = 0

    for (funct3, zero, last) in product(Funct3, AluZero, AluLast):
        
        dut.funct3.value = funct3

        match (funct3):

            case Funct3.BEQ:
                dut.alu_zero.value = zero
                valid.alu_control = 0b0001

                match zero:
                    case AluZero.NOT_ZERO:
                        valid.pc_source = 0
                    case AluZero.ZERO:
                        valid.pc_source = 1

            case Funct3.BNE:
                dut.alu_zero.value = zero
                valid.alu_control = 0b0001

                match zero:
                    case AluZero.NOT_ZERO:
                        valid.pc_source = 1
                    case AluZero.ZERO:
                        valid.pc_source = 0
            
            case Funct3.BLT:
                dut.alu_last.value = last
                valid.alu_control = 0b0101

                match last:
                    case AluLast.ZERO:
                        valid.pc_source = 0
                    case AluLast.ONE:
                        valid.pc_source = 1

            case Funct3.BGE:
                dut.alu_last.value = last
                valid.alu_control = 0b0101

                match last:
                    case AluLast.ZERO:
                        valid.pc_source = 1
                    case AluLast.ONE:
                        valid.pc_source = 0

            case Funct3.BLTU:
                dut.alu_last.value = last
                valid.alu_control = 0b0111

                match last:
                    case AluLast.ZERO:
                        valid.pc_source = 0
                    case AluLast.ONE:
                        valid.pc_source = 1

            case Funct3.BGEU:
                dut.alu_last.value = last
                valid.alu_control = 0b0111

                match last:
                    case AluLast.ZERO:
                        valid.pc_source = 1
                    case AluLast.ONE:
                        valid.pc_source = 0

        # let values propogate
        await Timer(10, units="ns")

        state = ControlUnitState()
        state.alu_control = dut.alu_control.value
        state.imm_source = dut.imm_source.value
        state.mem_write = dut.mem_write.value
        state.reg_write = dut.reg_write.value
        state.alu_source = dut.alu_source.value
        state.write_back_source = dut.write_back_source.value
        state.pc_source = dut.pc_source.value
        state.second_add_source = dut.second_add_source.value

        assert valid == state

"""
test J-type encoding behaviour of the decoder
"""
@cocotb.test()
async def j_type_mode_test(dut):

    # set opcode to invalid state
    dut.opcode.value = ModeEncoding.J_TYPE

    # let values propogate
    await Timer(10, units="ns")

    state = ControlUnitState()
    state.alu_control = dut.alu_control.value
    state.imm_source = dut.imm_source.value
    state.mem_write = dut.mem_write.value
    state.reg_write = dut.reg_write.value
    state.alu_source = dut.alu_source.value
    state.write_back_source = dut.write_back_source.value
    state.pc_source = dut.pc_source.value
    state.second_add_source = dut.second_add_source.value

    valid = ControlUnitState()
    valid.alu_control = 0
    valid.imm_source = 3
    valid.mem_write = 0
    valid.reg_write = 1
    valid.alu_source = 0
    valid.write_back_source = 2
    valid.pc_source = 1
    valid.second_add_source = 0

    assert valid == state

"""
test ALU I-type encoding behaviour of the decoder
"""
@cocotb.test()
async def alu_i_type_mode_test(dut):

    value = ModeEncoding.ALU_I_TYPE
    Funct3 = IRtype.Funct3
    Funct7 = IRtype.Funct7

    # set opcode to I-type encoding
    dut.opcode.value = value

    # let values propogate
    await Timer(10, units="ns")
    
    valid = ControlUnitState()
    valid.imm_source = 0
    valid.mem_write = 0
    valid.reg_write = 1
    valid.alu_source = 1
    valid.write_back_source = 0
    valid.pc_source = 0
    valid.second_add_source = 0


    for (funct3, funct7) in product(Funct3, Funct7):
        dut.funct3.value = funct3
        dut.funct7.value = funct7
        
        match (funct3):
            case Funct3.ADD_SUB:
                match (funct7):
                    case Funct7.ADD:
                        valid.alu_control = 0b0000
                    case Funct7.SUB:
                        valid.alu_control = 0b0000
            
            case Funct3.SRL_SRA:
                match (funct7):
                    case Funct7.SRL:
                        valid.alu_control = 0b1001
                    case Funct7.SRA:
                        valid.alu_control = 0b1010

            case Funct3.SLL: valid.alu_control = 0b1011
            case Funct3.AND: valid.alu_control = 0b0010
            case Funct3.OR: valid.alu_control = 0b0011
            case Funct3.SLT: valid.alu_control = 0b0101
            case Funct3.SLTU: valid.alu_control = 0b0111
            case Funct3.XOR: valid.alu_control = 0b1000
            
            case _: valid.alu_control = 0b0110

        # let values propogate
        await Timer(10, units="ns")

        state = ControlUnitState()
        state.alu_control = dut.alu_control.value
        state.imm_source = dut.imm_source.value
        state.mem_write = dut.mem_write.value
        state.reg_write = dut.reg_write.value
        state.alu_source = dut.alu_source.value
        state.write_back_source = dut.write_back_source.value
        state.pc_source = dut.pc_source.value
        state.second_add_source = dut.second_add_source.value
        
        assert state == valid

"""
test U-type encoding behaviour of the decoder
"""
@cocotb.test()
async def u_type_mode_test(dut):

    value = ModeEncoding.U_TYPE_AUIPC

    # set opcode to U-type encoding
    dut.opcode.value = value

    # let values propogate
    await Timer(10, units="ns")
    
    valid = ControlUnitState()
    valid.imm_source = 4
    valid.mem_write = 0
    valid.reg_write = 1
    valid.alu_source = 0
    valid.write_back_source = 3
    valid.pc_source = 0
    valid.second_add_source = 0

    state = ControlUnitState()
    state.alu_control = dut.alu_control.value
    state.imm_source = dut.imm_source.value
    state.mem_write = dut.mem_write.value
    state.reg_write = dut.reg_write.value
    state.alu_source = dut.alu_source.value
    state.write_back_source = dut.write_back_source.value
    state.pc_source = dut.pc_source.value
    state.second_add_source = dut.second_add_source.value

    # let values propogate
    await Timer(10, units="ns")
    assert state == valid

    # set opcode to U-type encoding
    value = ModeEncoding.U_TYPE_LUI
    valid.second_add_source = 1

    dut.opcode.value = value

    # let values propogate
    await Timer(10, units="ns")

    state = ControlUnitState()
    state.alu_control = dut.alu_control.value
    state.imm_source = dut.imm_source.value
    state.mem_write = dut.mem_write.value
    state.reg_write = dut.reg_write.value
    state.alu_source = dut.alu_source.value
    state.write_back_source = dut.write_back_source.value
    state.pc_source = dut.pc_source.value
    state.second_add_source = dut.second_add_source.value
    
    assert state == valid

"""
test JALR encoding behaviour of the decoder
"""
@cocotb.test()
async def jalr_type_mode_test(dut):

    # set opcode to invalid state
    dut.opcode.value = ModeEncoding.JALR_TYPE

    # let values propogate
    await Timer(10, units="ns")

    state = ControlUnitState()
    state.alu_control = dut.alu_control.value
    state.imm_source = dut.imm_source.value
    state.mem_write = dut.mem_write.value
    state.reg_write = dut.reg_write.value
    state.alu_source = dut.alu_source.value
    state.write_back_source = dut.write_back_source.value
    state.pc_source = dut.pc_source.value
    state.second_add_source = dut.second_add_source.value

    valid = ControlUnitState()
    valid.alu_control = 0
    valid.imm_source = 0
    valid.mem_write = 0
    valid.reg_write = 1
    valid.alu_source = 0
    valid.write_back_source = 2
    valid.pc_source = 1
    valid.second_add_source = 2

    assert valid == state