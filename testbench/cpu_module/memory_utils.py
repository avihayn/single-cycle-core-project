from enum import Enum, StrEnum, IntEnum
from cocotb.binary import BinaryValue, BinaryRepresentation

class FilePaths(StrEnum):

    INSTRUCTIONS_PATH =  "./binaries/test_instruction_memory.hex"
    DATA_PATH =  "./binaries/test_data_memory.hex"


class Size(IntEnum):
        
    HEX = 16
    BYTES_NUM = 4
    BYTE_SIZE = 8
    

class Encode(IntEnum):
    NOP_CODE = 0x13


class StrSlice(StrEnum):
    HEX_PREFIX = "0x"


class Format(Enum):

    INTEGER = 0,
    HEXSTR = 1,
    BINSTR = 2

class FormatPair():

    def __init__(self):
        self.address: Format = Format.INTEGER
        self.value: Format = Format.INTEGER
      

class Memory():

    def __init__(self, default: int = 0):
        self.__default = default
        self._memory = dict()
        self.iteration_format = Format.INTEGER

    class MemoryIndex():

        def __init__(self, address: int | str):
            self.address = address
            self.format = FormatPair()

        def __index__(self) -> int:
            return self.address
        
    @staticmethod
    def __unsignedint(number: int) -> int:
        if (number < 0):
            number += (1 << 32)

        return number

    def _format_memory_input(self, item: int | str, format: Format) -> int:

        convert = BinaryHexValue()
        item = self.__unsignedint(item)
        
        match format:
            case Format.INTEGER:
                convert.integer = item
            
            case Format.HEXSTR:
                convert.hexstr = item

            case Format.BINSTR:
                convert.binstr = item

        return convert.signed_integer
    

    def _format_memory_output(self, item: int, format: Format) -> (int | str):

        convert = BinaryHexValue()
        item = self.__unsignedint(item)
        convert.integer = item

        match format:
            case Format.INTEGER:
                return convert.integer
            
            case Format.HEXSTR:
                return convert.hexstr

            case Format.BINSTR:
                return convert.binstr
        

    def __repr__(self) -> str:
        return self._memory.__repr__()
    

    def __getitem__(self, index: MemoryIndex | int) -> (int | str):

        if isinstance(index, int):
            index = Memory.MemoryIndex(index)

        address = self._format_memory_input(index.address, index.format.address)
        value = self._memory.get(address, self.__default)

        return self._format_memory_output(value, index.format.value)
    

    def __setitem__(self, key, value) -> None:
        raise TypeError("Memory type is declared as read-only")
    
    def __iter__(self) -> iter:

        keys = self._memory.keys()

        def generator(item):
            item = Memory.MemoryIndex(item)
            item.format.value = self.iteration_format
            return item

        return iter(map(generator, keys))


    def entries(self, form: FormatPair = None) -> dict:

        if form == None:
            form = FormatPair()
        
        keys = self._memory.keys()
        values = self._memory.values()

        mapper = self._format_memory_output

        keys = list(
            map(lambda key: mapper(key, form.address),
                keys))
        
        values = list(
            map(lambda value: mapper(value, form.value), 
                values))
    
        return dict(zip(keys, values))
    

    def load(self, file_path) -> None:

        with open(file_path, "r") as handler:
            lines = map(
                    lambda x: 
                        (x[0] * Size.BYTES_NUM, 
                         int(x[1].strip('\n').replace(" ", "").split('//')[0], Size.HEX)),
                    enumerate(handler.readlines())
                )
            lines = filter(lambda x: x[1] != self.__default, lines)
            
            self._memory = dict(lines)
    

class WriteMemory(Memory):

    def __init__(self, default=0x0):
        super().__init__(default=default)

    
    def __setitem__(self, key: Memory.MemoryIndex | int, value: int | str) -> None:

        if isinstance(key, int):
            key = Memory.MemoryIndex(key)
            
        address = self._format_memory_input(key.address, format=key.format.address)
        data = self._format_memory_input(value, format=key.format.value)

        self._memory[address] = data
        

class RegfileMemory(WriteMemory):

    def __init__(self, default = 0x0):
        super().__init__(default=default)

    def __setitem__(self, key, value) -> None:

        address = key
        if isinstance(key, Memory.MemoryIndex):
            address = key.address

        if (address == 0x0):
            return
        
        super().__setitem__(key, value)


class BinaryHexValue(BinaryValue):

    def __init__(self, value=None, n_bits=32, bigEndian=False, binaryRepresentation=BinaryRepresentation.UNSIGNED, bits=None):
        super().__init__(value, n_bits, bigEndian, binaryRepresentation, bits)

    @property
    def hexstr(self):
        return hex(self.integer).lstrip(StrSlice.HEX_PREFIX).zfill(Size.BYTE_SIZE).upper()

    @hexstr.setter
    def hexstr(self, string):

        try:
            self.integer = int(string, Size.HEX)

        except ValueError:
            raise ValueError