import cocotb
from cocotb.clock import Clock, Timer
from enum import IntEnum
from cocotb.triggers import RisingEdge

from cpu_utils import *

class Size(IntEnum):
    NUM_REGS = 32
    BYTES = 4

class Address(IntEnum):
    LOAD_STORE_TEST = 0
    ADD_TEST = 0x8
    AND_TEST = 0x14
    OR_TEST = 0x20
    BEQ_TEST = 0x2C
    JAL_TEST = 0x40
    ADDI_TEST = 0x4C
    LUI_TEST = 0x54
    AUIPC_TEST = 0x58
    SLTI_TEST = 0x5C
    SLTIU_TEST = 0x64
    XORI_TEST = 0x70
    ANDI_TEST = 0x7C
    ORI_TEST = 0x88
    SLLI_TEST = 0x94
    SRLI_TEST = 0x9C
    SRAI_TEST = 0xA4
    SUB_TEST = 0xAC
    SLL_TEST = 0xB8
    SLT_TEST = 0xC4
    SLTU_TEST = 0xD8
    XOR_TEST = 0xEC
    SRL_TEST = 0xF8
    SRA_TEST = 0x104
    BLT_TEST = 0x110
    BNE_TEST = 0x120
    BGE_TEST = 0x130
    BLTU_TEST = 0x140
    BGEU_TEST = 0x150
    JALR_TEST = 0x160
    SB_TEST = 0x168
    SH_TEST = 0x170
    LB_TEST = 0x17C
    LH_TEST = 0x184
    LBU_TEST = 0x190
    LHU_TEST = 0x198

# CPU reset sequence
async def cpu_reset(dut, state):
    
    dut.rst_n.value = 0
    await RisingEdge(dut.clk)
    
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    await memory_init(dut, state)


async def memory_init(dut, state):

    for index in range(dut.data_memory.WORDS.value):
        dut.data_memory.mem[index].setimmediatevalue(state.memory[index * Size.BYTES])


async def skip(dut, state: CpuState, address: int):

    dut.pc.setimmediatevalue(address)
    state.pc = address


async def assert_state(dut, state: CpuState):

    for index in range(Size.NUM_REGS):
        assert dut.reg_file.registers[index].value == state.registers[index]

    for index in range(dut.data_memory.WORDS.value):
        assert dut.data_memory.mem[index].value == state.memory[index * Size.BYTES]

    assert dut.pc.value == state.pc


"""
Validate proper CPU reset
"""
@cocotb.test()
@apply_state
async def reset_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # assert all registers are reseted
    await assert_state(dut, state)


"""
loads a value into a register in a defined register and store
it back into the memory.
"""
@cocotb.test()
@apply_state
async def load_store_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.LOAD_STORE_TEST)

    # load value from memory address 0x8 to register x18
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"x18 = {hex(dut.reg_file.registers[18].value)}")

    # store it back into address 0xC
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"memory[0xC] = {hex(dut.data_memory.mem[(0xC / Size.BYTES)].value)}")


"""
test addition of two registers.
load values into registers x3 and x4 and write it into register x5
"""
@cocotb.test()
@apply_state
async def add_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.ADD_TEST)

    # load value from memory address 0x10 to register x3
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"load value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # load value from memory address 0x14 to register x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"load value: x4 = {hex(dut.reg_file.registers[4].value)}")

    # add registers content back into x5
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"add result: x5 = {hex(dut.reg_file.registers[5].value)}")

"""
test logical AND of two registers.
load values into registers x3 and x4 and write it into register x5
"""
@cocotb.test()
@apply_state
async def and_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.AND_TEST)

    # load value from memory address 0x10 to register x3
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"load value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # load value from memory address 0x14 to register x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"load value: x4 = {hex(dut.reg_file.registers[4].value)}")

    # logical AND registers content back into x5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"and result: x5 = {hex(dut.reg_file.registers[5].value)}")
    await assert_state(dut, state)

"""
test logical OR of two registers.
load values into registers x3 and x4 and write it into register x5
"""
@cocotb.test()
@apply_state
async def or_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.OR_TEST)

    # load value from memory address 0x10 to register x3
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"load value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # load value from memory address 0x14 to register x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"load value: x4 = {hex(dut.reg_file.registers[4].value)}")

    # logical OR registers content back into x5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"or result: x5 = {hex(dut.reg_file.registers[5].value)}")
    await assert_state(dut, state)


"""
test branch equal logic.
test fail branch, positive offset branch and negative offset branch.
"""
@cocotb.test()
@apply_state
async def beq_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.BEQ_TEST)

    # load value from memory address 0x10 to register x3
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"load value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # branch not taken
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch fail : pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)

    # branch taken, should move to offset +0x8
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch success : pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)
    
    # branch taken, should move to offset -0x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch success: pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)

"""
test jump and link logic.
test jump to positive and negative offsets and proper linking.
"""
@cocotb.test()
@apply_state
async def jal_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.JAL_TEST)
    logger.info(f"initial address : pc = {hex(dut.pc.value)}")

    # jump to address +0x8 offset
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"pc = {hex(dut.pc.value)}, x1 = {hex(dut.reg_file.registers[1].value)}")
    await assert_state(dut, state)

    # jump to address -0x4 offset
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"pc = {hex(dut.pc.value)}, x1 = {hex(dut.reg_file.registers[1].value)}")
    await assert_state(dut, state)

"""
test immediate addition.
"""
@cocotb.test()
@apply_state
async def addi_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.ADDI_TEST)

    # add positive immediate value of 6 to x0(=0) and store result into x2
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"addi value: x2 = {hex(dut.reg_file.registers[2].value)}")
    await assert_state(dut, state)

    # add negative immediate value of -10 to x2(=6) and store result into x2
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"addi value: x2 = {hex(dut.reg_file.registers[2].value)}")
    await assert_state(dut, state)

"""
test load upper immediate test.
load 0x500 value shifted by 12 bits to register x7
"""
@cocotb.test()
@apply_state
async def lui_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.LUI_TEST)

    # load positive immediate value of 0x500 and store result into x7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"lui value: x7 = {hex(dut.reg_file.registers[7].value)}")
    await assert_state(dut, state)

"""
test load upper immediate test.
load 0x500 value shifted by 12 bits and add it with pc value.
store result to register x7
"""
@cocotb.test()
@apply_state
async def auipc_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.AUIPC_TEST)

    # add positive immediate value of 0x500 to pc and store result into x7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"auipc value: x7 = {hex(dut.reg_file.registers[7].value)}")
    await assert_state(dut, state)


"""
test set less than immediate conditions
"""
@cocotb.test()
@apply_state
async def slti_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SLTI_TEST)

    # test x0 is smaller than immediate 30 (true), store result in x6
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"slti value: x6 = {hex(dut.reg_file.registers[6].value)}")
    await assert_state(dut, state)

    # test x0 is smaller than immediate -5 (false), store result in x6
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"slti value: x6 = {hex(dut.reg_file.registers[6].value)}")
    await assert_state(dut, state)

"""
test set less than immediate unsigned conditions
"""
@cocotb.test()
@apply_state
async def sltiu_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SLTIU_TEST)

    # set x2 to value 6
    await RisingEdge(dut.clk)
    state.cycle()

    # test x2 is smaller than immediate 9 (true), store result in x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"sltiu value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

    # test x0 is smaller than immediate 2 (false), store result in x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"sltiu value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test XORI conditions
"""
@cocotb.test()
@apply_state
async def xori_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.XORI_TEST)

    # set x2 to value 6
    await RisingEdge(dut.clk)
    state.cycle()

    # perform xor between 110 and 010, should result with 0x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"xori value: x3 = {hex(dut.reg_file.registers[3].value)}")
    await assert_state(dut, state)

    # perform xor between 110 and 0xFFFFFFFF should result in 0xFFFFFFF9
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"xori value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test ANDI conditions
"""
@cocotb.test()
@apply_state
async def andi_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.ANDI_TEST)

    # set x2 to value 6
    await RisingEdge(dut.clk)
    state.cycle()

    # perform xor between 110 and 100, should result with 0x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"andi value: x3 = {hex(dut.reg_file.registers[3].value)}")
    await assert_state(dut, state)

    # perform xor between 110 and 0xFFFFFFFF should result in 0x6
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"andi value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test ORI conditions
"""
@cocotb.test()
@apply_state
async def ori_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.ORI_TEST)

    # set x2 to value 6
    await RisingEdge(dut.clk)
    state.cycle()

    # perform xor between 0110 and 1000, should result with 0xE
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"ori value: x3 = {hex(dut.reg_file.registers[3].value)}")
    await assert_state(dut, state)

    # perform xor between 110 and 0xFFFFFFFE should result in 0xFFFFFFFE
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"ori value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test shift left logical conditions
"""
@cocotb.test()
@apply_state
async def slli_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SLLI_TEST)

    # set x18 to value 0xDEADBEEF
    await RisingEdge(dut.clk)
    state.cycle()

    # shift value left by 8 positions, should result with 0xadbeef00
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"slli value: x3 = {hex(dut.reg_file.registers[3].value)}")
    await assert_state(dut, state)

"""
test shift left logical conditions
"""
@cocotb.test()
@apply_state
async def srli_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SRLI_TEST)

    # set x18 to value 0xDEADBEEF
    await RisingEdge(dut.clk)
    state.cycle()

    # shift value right by 8 positions, should result with 0x00DEADBE
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"srli value: x3 = {hex(dut.reg_file.registers[3].value)}")
    await assert_state(dut, state)

"""
test shift right arithmetic conditions
"""
@cocotb.test()
@apply_state
async def srai_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SRAI_TEST)

    # set x18 to value 0xDEADBEEF
    await RisingEdge(dut.clk)
    state.cycle()

    # shift value right by 8 positions and maintain sign, should result with 0xFFDEADBE
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"srai value: x3 = {hex(dut.reg_file.registers[3].value)}")
    await assert_state(dut, state)

"""
test subtraction operation
"""
@cocotb.test()
@apply_state
async def sub_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SUB_TEST)

    # set x2 to value 20(0x14)
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")

    # set x3 to value 15(0xf)
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # subtract x3 from x2, place result in x5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"sub value: x5 = {hex(dut.reg_file.registers[5].value)}")
    await assert_state(dut, state)

"""
test shift left logical register operation
"""
@cocotb.test()
@apply_state
async def sll_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SLL_TEST)

    # set x2 to value 7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")

    # set x3 to value 4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # shift x2 by x3 bits left, place result in x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"sll value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test set less than register operation
"""
@cocotb.test()
@apply_state
async def slt_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SLT_TEST)

    # set x2 to value 7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")

    # set x3 to value 9
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # set x4 to value -6
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x4 = {hex(dut.reg_file.registers[4].value)}")

    # set x2 less than x3 (=1), place result in x5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"slt value: x5 = {hex(dut.reg_file.registers[5].value)}")
    await assert_state(dut, state)

    # set x3 less than x4 (=0), place result in x5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"slt value: x5 = {hex(dut.reg_file.registers[5].value)}")
    await assert_state(dut, state)

"""
test set less than unsigned register operation
"""
@cocotb.test()
@apply_state
async def sltu_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SLTU_TEST)

    # set x2 to value 7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")

    # set x3 to value 9
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # set x4 to value -6 (unsigned 0xFFFFFFFA)
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x4 = {hex(dut.reg_file.registers[4].value)}")

    # set x2 less than x3 (=0), place result in x5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"sltu value: x5 = {hex(dut.reg_file.registers[5].value)}")
    await assert_state(dut, state)

    # set x2 less than x4 (=1), place result in x5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"sltu value: x5 = {hex(dut.reg_file.registers[5].value)}")
    await assert_state(dut, state)

"""
test XOR register operation
"""
@cocotb.test()
@apply_state
async def xor_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.XOR_TEST)

    # set x2 to value 7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")

    # set x3 to value 5
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # set x4 to xor result of x2 and x4, should result with 0x2
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"xor value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test shift right logical register operation
"""
@cocotb.test()
@apply_state
async def srl_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SRL_TEST)

    # set x18 to value 0xdeadbeef
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x18 = {hex(dut.reg_file.registers[18].value)}")

    # set x3 to value 4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # set x4 to srl result of x18 and x3, should result with 0x0deadbee
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"srl value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test shift right arithmetic register operation
"""
@cocotb.test()
@apply_state
async def sra_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SRA_TEST)

    # set x18 to value 0xdeadbeef
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x18 = {hex(dut.reg_file.registers[18].value)}")

    # set x3 to value 4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")

    # set x4 to srl result of x18 and x3, should result with 0xfdeadbee
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"sra value: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
test branch less than operation
"""
@cocotb.test()
@apply_state
async def blt_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.BLT_TEST)

    # set x2 to value 7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")
    logger.info(f"pc value: pc = {hex(dut.pc.value)}")

    # branch x0 < x2 (true), move to address +0x8
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch success: pc = {hex(dut.pc.value)}")

    # branch x2 < x0 (false), branch fail
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch fail: pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)

"""
test branch not equal operation
"""
@cocotb.test()
@apply_state
async def bne_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.BNE_TEST)

    # set x2 to value 7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")
    logger.info(f"pc value: pc = {hex(dut.pc.value)}")

    # branch x0 != x2 (true), move to address +0x8
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch success: pc = {hex(dut.pc.value)}")

    # branch x0 != x0 (false), branch fail
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch fail: pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)

"""
test branch greater equal operation
"""
@cocotb.test()
@apply_state
async def bge_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.BGE_TEST)

    # set x2 to value 7
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")
    logger.info(f"pc value: pc = {hex(dut.pc.value)}")

    # branch x2 >= x0 (true), move to address +0x8
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch success: pc = {hex(dut.pc.value)}")

    # branch x0 >= x2 (false), branch fail
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch fail: pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)

"""
test branch less than unsigned operation
"""
@cocotb.test()
@apply_state
async def bltu_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.BLTU_TEST)

    # set x2 to value -1 (0xFFFFFFFF)
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")
    logger.info(f"pc value: pc = {hex(dut.pc.value)}")

    # branch unsigned x0 < x2 (true), move to address +0x8
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch success: pc = {hex(dut.pc.value)}")

    # branch unsigned x2 < x0 (false), branch fail
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch fail: pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)

"""
test branch greater equal unsigned operation
"""
@cocotb.test()
@apply_state
async def bgeu_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.BGEU_TEST)

    # set x2 to value -1 (0xFFFFFFFF)
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x2 = {hex(dut.reg_file.registers[2].value)}")
    logger.info(f"pc value: pc = {hex(dut.pc.value)}")

    # branch unsigned x2 >= x0 (true), move to address +0x8
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch success: pc = {hex(dut.pc.value)}")

    # branch unsigned x0 >= x2 (false), branch fail
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"branch fail: pc = {hex(dut.pc.value)}")
    await assert_state(dut, state)

"""
test jump and link register operation
"""
@cocotb.test()
@apply_state
async def jalr_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.JALR_TEST)

    # set x3 to current pc value
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"set value: x3 = {hex(dut.reg_file.registers[3].value)}")
    logger.info(f"pc value: pc = {hex(dut.pc.value)}")

    # jump to address (x3 + 0xC) = +0x8 and save return address (pc + 4) to x4
    await RisingEdge(dut.clk)
    state.cycle()
    logger.info(f"jalr: pc = {hex(dut.pc.value)}")
    logger.info(f"return address: x4 = {hex(dut.reg_file.registers[4].value)}")
    await assert_state(dut, state)

"""
loads a value into a register in a defined register and store
it back as byte into the memory.
"""
@cocotb.test()
@apply_state
async def sb_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SB_TEST)

    # load value from memory address 0x8 to register x18
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load x18 = {hex(dut.reg_file.registers[18].value)}")

    # store it back into address 0x5 (address 0x4 with offset 1)
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"memory[0x4] = {hex(dut.data_memory.mem[(0x4 / Size.BYTES)].value)}")

"""
loads a value into a register in a defined register and store
it back as half word into the memory.
"""
@cocotb.test()
@apply_state
async def sh_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.SH_TEST)

    # load value from memory address 0x8 to register x18
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load x18 = {hex(dut.reg_file.registers[18].value)}")

    # try to store it back into address 0x5 (address 0x4 with offset 1), should fail
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"memory[0x4] = {hex(dut.data_memory.mem[(0x4 / Size.BYTES)].value)}")

    # store it back into address 0x6 (address 0x4 with offset 2)
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"memory[0x4] = {hex(dut.data_memory.mem[(0x4 / Size.BYTES)].value)}")

"""
test load byte function
"""
@cocotb.test()
@apply_state
async def lb_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.LB_TEST)

    # load value from memory address 0x8 to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0x8, x6 = {hex(dut.reg_file.registers[6].value)}")

    # load value from memory address 0x9 to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0x9, x6 = {hex(dut.reg_file.registers[6].value)}")

"""
test load halfword function
"""
@cocotb.test()
@apply_state
async def lh_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.LH_TEST)

    # load value from memory address 0x8 to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    # await assert_state(dut, state)
    logger.info(f"load address 0x8, x6 = {hex(dut.reg_file.registers[6].value)}")

    # load value from memory address 0x9 to register x6, should fail
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0x9, x6 = {hex(dut.reg_file.registers[6].value)} [no change]")

    # load value from memory address 0xA to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0xA, x6 = {hex(dut.reg_file.registers[6].value)}")

"""
test load byte function
"""
@cocotb.test()
@apply_state
async def lbu_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.LBU_TEST)

    # load value from memory address 0x8 to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0x8, x6 = {hex(dut.reg_file.registers[6].value)}")

    # load value from memory address 0x9 to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0x9, x6 = {hex(dut.reg_file.registers[6].value)}")

"""
test load halfword function
"""
@cocotb.test()
@apply_state
async def lhu_test(dut, state: CpuState, logger: cocotb.logging.Logger):

    # Generate 1ns period clock
    cocotb.start_soon(Clock(dut.clk, 1, units="ns").start())
    await RisingEdge(dut.clk)

    # reset CPU
    await cpu_reset(dut, state)

    # go to code block
    await skip(dut, state, Address.LHU_TEST)

    # load value from memory address 0x8 to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    # await assert_state(dut, state)
    logger.info(f"load address 0x8, x6 = {hex(dut.reg_file.registers[6].value)}")

    # load value from memory address 0x9 to register x6, should fail
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0x9, x6 = {hex(dut.reg_file.registers[6].value)} [no change]")

    # load value from memory address 0xA to register x6
    await RisingEdge(dut.clk)
    state.cycle()
    await assert_state(dut, state)
    logger.info(f"load address 0xA, x6 = {hex(dut.reg_file.registers[6].value)}")