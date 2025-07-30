import functools
import cocotb

from enum import IntEnum
from memory_utils import *
        
class Field(IntEnum):
    OPCODE = 0x7F
    RS1 = 0x1F << 15
    RS2 = 0x1F << 20
    RD = 0x1F << 7
    FUNCT3 = 0x7 << 12
    FUNCT7 = 0x7F << 25
    UNORDERED_IMM = (-1) ^ OPCODE

    LOWBITS_STYPE = 0x1F
    
    MSB_M1_BTYPE = 0x1
    HIGHBITS_BTYPE = 0x3F
    LOWBITS_BTYPE = 0xF

    HIGHBITS_JTYPE = 0xFF
    MIDBIT_JTYPE = 0x1
    LOWBITS_JTYPE = 0x3FF

class Shift(IntEnum):
    RS1 = 15
    RS2 = 20
    RD = 7
    FUNCT3 = 12
    FUNCT7 = 25
    UNORDERED_IMMEDIATE = 7

    STYPE = 18
    ITYPE = 13
    UTYPE = 5

    MSB_SHIFT_BTYPE = 24
    HIGHBITS_SHIFT_BTYPE = 18
    LOWBITS_SHIFT_BTYPE = 1
    
    MSB_POSITION_BTYPE = 11
    MSB_M1_POSITION_BTYPE = 10
    HIGHBITS_POSITION_BTYPE = 4
    
    BTYPE_IMM_OFFSET = 1

    MSB_SHIFT_JTYPE = 24
    HIGHBITS_SHIFT_JTYPE = 5
    MIDBIT_SHIFT_JTYPE = 13
    LOWBITS_SHIFT_JTYPE = 14

    MSB_POSITION_JTYPE = 19
    HIGHBITS_POSITION_JTYPE = 11
    MIDBIT_POSITION_JTYPE = 10

    JTYPE_IMM_OFFSET = 1

    UTYPE_POSITION = 12

class CommandType(IntEnum):
    STYPE = 0b0100011
    ITYPE = 0b0000011
    RTYPE = 0b0110011
    BTYPE = 0b1100011
    JTYPE = 0b1101111 
    JALR_TYPE = 0b1100111       
    ALU_I_TYPE = 0b0010011
    UTYPE_LUI = 0b0110111
    UTYPE_AUIPC = 0b0010111

class Funct3(IntEnum):
    ADD_SUB = 0b000
    AND = 0b111
    OR = 0b110
    SLT = 0b010
    SLTU = 0b011
    XOR = 0b100
    SLL = 0b001
    SR = 0b101
    BEQ = 0b000
    BNE = 0b001
    BLT = 0b100
    BGE = 0b101
    BLTU = 0b110
    BGEU = 0b111
    SW = 0b010
    SB = 0b000
    LW = 0b010
    SH = 0b001
    LB = 0b000
    LBU = 0b100
    LH = 0b001
    LHU = 0b101

class Funct7(IntEnum):
    SRL = 0b0000000
    SRA = 0b0100000
    ADD = 0b0000000
    SUB = 0b0100000

class Command:

    def __init__(self, instruction: int):
        
        self.opcode: int
        self.rs1: int
        self.rs2: int
        self.rd: int
        self.immediate: int
        self.funct3: int
        self.funct7: int

        self.split(instruction)
        self.order_immediate()


    def split(self, instruction: int) -> None:

        self.opcode = instruction & Field.OPCODE
        self.rs1 = (instruction & Field.RS1) >> Shift.RS1
        self.rs2 = (instruction & Field.RS2) >> Shift.RS2
        self.rd = (instruction & Field.RD) >> Shift.RD
        self.funct3 = (instruction & Field.FUNCT3) >> Shift.FUNCT3
        self.funct7 = (instruction & Field.FUNCT7) >> Shift.FUNCT7
        self.immediate = (instruction & Field.UNORDERED_IMM) >> Shift.UNORDERED_IMMEDIATE

    def order_immediate(self) -> None:

        convert = BinaryValue(n_bits=12, bigEndian=False)
        
        match self.opcode:

            case CommandType.UTYPE_LUI | CommandType.UTYPE_AUIPC:
                convert = BinaryValue(n_bits=32, bigEndian=False)
                self.immediate >>= Shift.UTYPE
                convert.integer = self.immediate << Shift.UTYPE_POSITION
                self.immediate = convert.signed_integer
            
            case CommandType.ITYPE | CommandType.ALU_I_TYPE | CommandType.JALR_TYPE:
                convert.integer = self.immediate >> Shift.ITYPE
                self.immediate = convert.signed_integer

            case CommandType.STYPE:
                upper = self.immediate >> Shift.STYPE
                lower = self.immediate & Field.LOWBITS_STYPE
                convert.integer = (upper << Field.LOWBITS_STYPE) | lower
                self.immediate = convert.signed_integer

            case CommandType.BTYPE:
                msb = self.immediate >> Shift.MSB_SHIFT_BTYPE
                msb <<= Shift.MSB_POSITION_BTYPE

                msb_m1 = self.immediate & Field.MSB_M1_BTYPE
                msb_m1 <<= Shift.MSB_M1_POSITION_BTYPE
                
                high = self.immediate >> Shift.HIGHBITS_SHIFT_BTYPE
                high &= Field.HIGHBITS_BTYPE
                high <<= Shift.HIGHBITS_POSITION_BTYPE

                low = self.immediate >> Shift.LOWBITS_SHIFT_BTYPE
                low &= Field.LOWBITS_BTYPE

                convert = BinaryValue(n_bits=13, bigEndian=False)
                convert.integer = (msb | msb_m1 | high | low) << Shift.BTYPE_IMM_OFFSET
                self.immediate = convert.signed_integer

            case CommandType.JTYPE:
                msb = self.immediate >> Shift.MSB_SHIFT_JTYPE
                msb <<= Shift.MSB_POSITION_JTYPE

                high_bits = self.immediate >> Shift.HIGHBITS_SHIFT_JTYPE
                high_bits &= Field.HIGHBITS_JTYPE
                high_bits <<= Shift.HIGHBITS_POSITION_JTYPE

                mid_bit = self.immediate >> Shift.MIDBIT_SHIFT_JTYPE
                mid_bit &= Field.MIDBIT_JTYPE
                mid_bit <<= Shift.MIDBIT_POSITION_JTYPE

                low_bits = self.immediate >> Shift.LOWBITS_SHIFT_JTYPE
                low_bits &= Field.LOWBITS_JTYPE

                convert = BinaryValue(n_bits=21, bigEndian=False)
                convert.integer = (msb | high_bits | mid_bit | low_bits) << Shift.JTYPE_IMM_OFFSET
                self.immediate = convert.signed_integer



class CpuState():

    def __init__(self):
        self.pc: int = 0
        self.instructions: Memory = Memory(default=Encode.NOP_CODE)
        self.memory: WriteMemory = WriteMemory()
        self.registers = RegfileMemory()

        self.instructions.load(FilePaths.INSTRUCTIONS_PATH)
        self.memory.load(FilePaths.DATA_PATH)

    
    def cycle(self) -> None:
        instruction = Command(self.instruction())
        self.execute(instruction)
        self.pc += 4

    
    def instruction(self) -> int:
        return self.instructions[self.pc]


    def execute(self, command: Command) -> None:

        match command.opcode:
            case CommandType.STYPE:
                match command.funct3:
                    case Funct3.SW: self.sw(command)
                    case Funct3.SB: self.sb(command)
                    case Funct3.SH: self.sh(command)

            case CommandType.ITYPE:
                match command.funct3:
                    case Funct3.LW: self.lw(command)
                    case Funct3.LB: self.lb(command)
                    case Funct3.LH: self.lh(command)
                    case Funct3.LBU: self.lbu(command)
                    case Funct3.LHU: self.lhu(command)

            case CommandType.RTYPE:
                match command.funct3:
                    case Funct3.AND: self._and(command)
                    case Funct3.OR: self._or(command)
                    case Funct3.SLL: self.sll(command)
                    case Funct3.SLT: self.slt(command)
                    case Funct3.SLTU: self.sltu(command)
                    case Funct3.XOR: self.xor(command)
                    case Funct3.ADD_SUB:
                        match command.funct7:
                            case Funct7.ADD : self.add(command)
                            case Funct7.SUB : self.sub(command)
                    case Funct3.SR:
                        match command.funct7:
                            case Funct7.SRL: self.srl(command)
                            case Funct7.SRA: self.sra(command)
            
            case CommandType.BTYPE:
                match command.funct3:
                    case Funct3.BEQ: self.beq(command)
                    case Funct3.BLT: self.blt(command)
                    case Funct3.BNE: self.bne(command)
                    case Funct3.BGE: self.bge(command)
                    case Funct3.BLTU: self.bltu(command)
                    case Funct3.BGEU: self.bgeu(command)

            case CommandType.JTYPE: self.jal(command)
            case CommandType.JALR_TYPE: self.jalr(command)
            
            case CommandType.ALU_I_TYPE:
                match command.funct3: 
                    case Funct3.AND: self.andi(command)
                    case Funct3.OR: self.ori(command)
                    case Funct3.ADD_SUB: self.addi(command)
                    case Funct3.SLT: self.slti(command)
                    case Funct3.SLTU: self.sltiu(command)
                    case Funct3.XOR: self.xori(command)
                    case Funct3.SLL: self.slli(command)
                    case Funct3.SR:
                        match command.funct7:
                            case Funct7.SRL: self.srli(command)
                            case Funct7.SRA: self.srai(command)

            case CommandType.UTYPE_AUIPC: self.auipc(command)
            case CommandType.UTYPE_LUI: self.lui(command)


    @staticmethod
    def __unsigned(num: int) -> int:
        if (num < 0):
            num += (1 << 32)
        return num
    
    
    @staticmethod
    def __signed(num: int) -> int:
        if (num >= (1 << 31)):
            num -= (1 << 32)
        return num
    
    @staticmethod
    def __signed_byte(num: int) -> int:
        if (num >= (1 << 7)):
            num -= (1 << 8)
        return num
    
    @staticmethod
    def __unsigned_byte(num: int) -> int:
        if (num < 0):
            num += (1 << 8)
        return num
    
    @staticmethod
    def __signed_halfword(num: int) -> int:
        if (num >= (1 << 15)):
            num -= (1 << 16)
        return num
    
    @staticmethod
    def __unsigned_halfword(num: int) -> int:
        if (num < 0):
            num += (1 << 16)
        return num
    
    def lhu(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        offset = source % Size.BYTES_NUM
        if (offset % 2 != 0):
            return
        destination = command.rd
        byte_value = self.memory[source - offset]
        byte_value >>= (offset * Size.BYTE_SIZE)
        self.registers[destination] = byte_value & 0xFFFF
    
    def lbu(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        offset = source % Size.BYTES_NUM
        destination = command.rd
        byte_value = self.memory[source - offset]
        byte_value >>= (offset * Size.BYTE_SIZE)
        self.registers[destination] = byte_value & 0xFF

    def lh(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        offset = source % Size.BYTES_NUM
        if (offset % 2 != 0):
            return
        destination = command.rd
        halfword_value = self.memory[source - offset] >> (offset * Size.BYTE_SIZE)
        if (halfword_value & 0x8000 == 0x8000):
            halfword_value |= 0xFFFF0000
        self.registers[destination] = halfword_value

    def lb(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        offset = source % Size.BYTES_NUM
        destination = command.rd
        byte_value = self.memory[source - offset] >> (offset * Size.BYTE_SIZE)
        if (byte_value & 0x80 == 0x80):
            byte_value |= 0xFFFFFF00
        self.registers[destination] = byte_value

    def sh(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        offset = (source % Size.BYTES_NUM)
        if (offset % 2 != 0):
            return
        shift = offset * 8
        destination = command.rs2
        self.memory[source - offset] = (self.registers[destination] & 0xFFFF) << shift

    def sb(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        offset = (source % Size.BYTES_NUM)
        shift = offset * 8
        destination = command.rs2
        self.memory[source - offset] = (self.registers[destination] & 0xFF) << shift


    def jalr(self, command: Command) -> None:
        self.registers[command.rd] = self.pc + 4
        address = self.registers[command.rs1] + command.immediate
        self.pc = address - 4
    

    def bgeu(self, command: Command) -> None:
        value1 = self.__unsigned(self.registers[command.rs1])
        value2 = self.__unsigned(self.registers[command.rs2])
        if (value1 >= value2):
            self.pc += command.immediate - 4
    

    def bltu(self, command: Command) -> None:
        value1 = self.__unsigned(self.registers[command.rs1])
        value2 = self.__unsigned(self.registers[command.rs2])
        if (value1 < value2):
            self.pc += command.immediate - 4
    

    def bge(self, command: Command) -> None:
        value1 = self.__signed(self.registers[command.rs1])
        value2 = self.__signed(self.registers[command.rs2])
        if (value1 >= value2):
            self.pc += command.immediate - 4
    

    def bne(self, command: Command) -> None:
        value1 = self.__signed(self.registers[command.rs1])
        value2 = self.__signed(self.registers[command.rs2])
        if (value1 != value2):
            self.pc += command.immediate - 4
    

    def blt(self, command: Command) -> None:
        value1 = self.__signed(self.registers[command.rs1])
        value2 = self.__signed(self.registers[command.rs2])
        if (value1 < value2):
            self.pc += command.immediate - 4
    

    def sra(self, command: Command) -> None:
        val = self.__signed(self.registers[command.rs1])
        shift = self.registers[command.rs2] & 0x1F
        self.registers[command.rd] = (val >> shift)
    

    def srl(self, command: Command) -> None:
        val = self.__unsigned(self.registers[command.rs1])
        shift = self.registers[command.rs2]
        self.registers[command.rd] = (val >> shift) & 0xFFFF_FFFF
    

    def xor(self, command: Command) -> None:
        value1 = self.registers[command.rs1]
        value2 = self.registers[command.rs2]
        self.registers[command.rd] = value1 ^ value2
    

    def sltu(self, command: Command) -> None:
        source1 = self.registers[command.rs1]
        source2 = self.registers[command.rs2]
        if (self.__unsigned(source1) < self.__unsigned(source2)):
            self.registers[command.rd] = 1
        else:
            self.registers[command.rd] = 0
    

    def slt(self, command: Command) -> None:
        source1 = self.registers[command.rs1]
        source2 = self.registers[command.rs2]
        if (self.__signed(source1) < self.__signed(source2)):
            self.registers[command.rd] = 1
        else:
            self.registers[command.rd] = 0
    

    def sll(self, command: Command) -> None:
        source1 = self.registers[command.rs1]
        source2 = self.registers[command.rs2]
        destination = source1 << source2
        self.registers[command.rd] = destination & 0xFFFF_FFFF


    def sub(self, command: Command) -> None:
        source1 = self.registers[command.rs1]
        source2 = self.registers[command.rs2]
        destination = source1 - source2
        self.registers[command.rd] = destination


    def srai(self, command: Command) -> None:
        val = self.__signed(self.registers[command.rs1])
        shift = command.immediate & 0x1F
        self.registers[command.rd] = (val >> shift)
    

    def srli(self, command: Command) -> None:
        val = self.__unsigned(self.registers[command.rs1])
        shift = command.immediate
        self.registers[command.rd] = (val >> shift) & 0xFFFF_FFFF


    def slli(self, command: Command) -> None:
        val = self.__unsigned(self.registers[command.rs1])
        shift = command.immediate
        self.registers[command.rd] = (val << shift) & 0xFFFF_FFFF
    

    def ori(self, command: Command) -> None:
        val1 = command.immediate
        val1 = self.__unsigned(val1)

        val2 = self.registers[command.rs1]
        val2 = self.__unsigned(val2)

        self.registers[command.rd] = val1 | val2
    

    def andi(self, command: Command) -> None:
        val1 = command.immediate
        val1 = self.__unsigned(val1)

        val2 = self.registers[command.rs1]
        val2 = self.__unsigned(val2)

        self.registers[command.rd] = val1 & val2


    def xori(self, command: Command) -> None:
        val1 = command.immediate
        val1 = self.__unsigned(val1)

        val2 = self.registers[command.rs1]
        val2 = self.__unsigned(val2)

        self.registers[command.rd] = val1 ^ val2


    def sltiu(self, command: Command) -> None:
        val1 = command.immediate
        val1 = self.__unsigned(val1)

        val2 = self.registers[command.rs1]
        val2 = self.__unsigned(val2)

        if val2 < val1:
            self.registers[command.rd] = 1
        else:
            self.registers[command.rd] = 0


    def slti(self, command: Command) -> None:
        if self.registers[command.rs1] < command.immediate:
            self.registers[command.rd] = 1
        else:
            self.registers[command.rd] = 0
         

    def lui(self, command: Command) -> None:
        self.registers[command.rd] = command.immediate


    def auipc(self, command: Command) -> None:
        self.registers[command.rd] = self.pc + command.immediate


    def addi(self, command: Command) -> None:
        value = self.registers[command.rs1] + command.immediate
        self.registers[command.rd] = value


    def jal(self, command: Command) -> None:
        self.registers[command.rd] = self.pc + 4
        self.pc += command.immediate - 4
        

    def beq(self, command: Command) -> None:
        value1 = self.registers[command.rs1]
        value2 = self.registers[command.rs2]
        if (value1 == value2):
            self.pc += command.immediate - 4


    def _or(self, command: Command) -> None:
        value1 = self.registers[command.rs1]
        value2 = self.registers[command.rs2]
        self.registers[command.rd] = value1 | value2


    def _and(self, command: Command) -> None:
        value1 = self.registers[command.rs1]
        value2 = self.registers[command.rs2]
        self.registers[command.rd] = value1 & value2


    def add(self, command: Command) -> None:
        value1 = self.registers[command.rs1]
        value2 = self.registers[command.rs2]
        self.registers[command.rd] = value1 + value2


    def sw(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        if (source % 4 != 0):
            return
        destination = command.rs2
        self.memory[source] = self.registers[destination]


    def lw(self, command: Command) -> None:
        source = self.registers[command.rs1] + command.immediate
        destination = command.rd
        self.registers[destination] = self.memory[source]

       
def apply_state(task):
    
    @functools.wraps(task)
    async def wrapper(dut):

        logger = cocotb.logging.getLogger(task.__name__)
        logger.setLevel(cocotb.logging.INFO)
        state = CpuState()

        return await task(dut, state, logger)
    
    return wrapper

if __name__ == '__main__':
    command = Command(0)
    command.opcode = CommandType.ALU_I_TYPE
    command.immediate = 13
    # command.order_immediate()
    command.rs1 = 3
    print(command.immediate)