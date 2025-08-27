
import cocotb
from cocotb.triggers import RisingEdge
from cocotb.clock import Clock, Timer
from cocotbext.axi import AxiBus, AxiRam
from enum import IntEnum
import random

# https://github.com/alexforencich/cocotbext-axi

class Axi(IntEnum):

    ARID = 0b0000  # default ID
    ARSIZE = 0b010 # 4 byte chunks
    ARBURST = 0b01 # incremental mode

    AWID = 0b0000  # default ID
    AWBURST = 0b01 # incremental mode
    AWSIZE = 0b010 # 4 byte chunks
    WSTRB = 0b1111 # CPU handles strobing

class Size(IntEnum):

    # Deadlock timeout
    DEADLOCK_THRESHOLD = 10e3

    # Cache and Memory
    MEMORY = 4096 
    CACHE = 128
    BYTE = 8
    WORD = 32

class CacheState(IntEnum):
    IDLE                = 0b000
    SENDING_WRITE_REQ   = 0b001
    SENDING_WRITE_DATA  = 0b010
    WAITING_WRITE_RES   = 0b011
    SENDING_READ_REQ    = 0b100
    RECEIVING_READ_DATA = 0b101

# clock perdiods, if different, make sure AXI_PERIOD >= CPU_PERIOD
class Period(IntEnum):
    AXI = 10
    CPU = 10

def generate_random_bytes(length):
    return bytes(random.choices(range(2 ** Size.BYTE), k=length))

"""
Convert cache data into an array of bits
"""
def read_cache(cache_data, line) -> int:
    
    line = Size.CACHE - line - 1
    low = Size.WORD * line
    high = low + Size.WORD - 1
    return int(str(cache_data.value[low : high]), 2)


def dump_cache(cache_data, line) -> int :

    if line == "*" :
        for line_a in range(Size.CACHE): 
            line = Size.CACHE - line_a - 1
            low = Size.WORD * line
            high = low + Size.WORD - 1
            print(hex(int(str(cache_data.value[low : high]), 2)))
    else :
        low = Size.WORD * line
        high = low + Size.WORD - 1
        print(hex(int(str(cache_data.value[low : high]),2)))

async def edge_and_wait(dut, double_edge=False, clk=None):

    if clk is None:
        clk = dut.aclk

    if double_edge is True:
        await RisingEdge(clk)

    await RisingEdge(clk) 
    await Timer(1, units="ps")

async def set_clocks(dut):
    
    cocotb.start_soon(Clock(dut.clk, Period.CPU, units="ns").start())
    cocotb.start_soon(Clock(dut.aclk, Period.AXI, units="ns").start())

async def wait_axi_valid(dut, valid):

    for attemp in range(Size.DEADLOCK_THRESHOLD):
        await edge_and_wait(dut)
    
        if (valid.value == 1):
            break

        if attemp is (Size.DEADLOCK_THRESHOLD - 1):
            raise TimeoutError("AXI slave did not respond in time")

async def reset(dut):

    await RisingEdge(dut.clk)

    dut.rst_n.value = 0
    dut.cpu_write_enable.value = 0
    dut.cpu_read_enable.value = 0
    dut.cpu_address.value = 0
    dut.cpu_write_data.value = 0
    dut.cpu_byte_enable.value = 0

    for _ in range(dut.cache_system.CACHE_SIZE.value):
        dut.cache_system.cache_data.value = 0
        
    await edge_and_wait(dut, double_edge=True)

    dut.rst_n.value = 1 

async def generate_slave(dut) -> AxiRam:
    return AxiRam(
        AxiBus.from_prefix(dut, "axi"),
        dut.aclk,
        dut.rst_n,
        size=Size.MEMORY,
        reset_active_level=False,
    )

async def reset_system(dut) -> AxiRam:

    # Generate a clock for the DUT and the AXI slave
    await set_clocks(dut)

    # Generate an AXI slave and reset DUT
    axi_ram_slave = await generate_slave(dut)
    await RisingEdge(dut.clk)
    await reset(dut)

    return axi_ram_slave

async def populate_memory(ram: AxiRam) -> list:

    model = list()
    for address in range(0, Size.MEMORY, 4):
        word = generate_random_bytes(4)
        ram.write(address, word)
        model.append(word)
    return model

async def load_cache(dut) -> None:

    # load data into cache
    dut.cpu_address.value = 0x000
    dut.cpu_read_enable.value = 1

    while (not dut.cache_system.state.value == CacheState.RECEIVING_READ_DATA):
        await edge_and_wait(dut)

    # Wait for read valid signal assertion
    await wait_axi_valid(dut, dut.axi_rvalid)

    while (not dut.cache_system.state.value == CacheState.IDLE):
        await edge_and_wait(dut)

    dut.cpu_read_enable.value = 0

    await edge_and_wait(dut)

"""
test initialization sequence
reset the cache and write random values to AXI slave interface
"""
@cocotb.test()
async def init_test(dut):

    # Generate a clock for the DUT and the AXI slave
    await set_clocks(dut)

    # Generate an AXI slave and reset DUT
    axi_ram_slave = await generate_slave(dut)
    await RisingEdge(dut.clk)
    await reset(dut)

    # Assert cache reset
    for cache_line in range(dut.cache_system.CACHE_SIZE.value):
        assert read_cache(dut.cache_system.cache_data, cache_line) == 0

    # Write values to the AXI slave
    model = await populate_memory(axi_ram_slave)

    # Assert values match
    for address in range(0, Size.MEMORY, 4):
        assert model[int(address / 4)] == axi_ram_slave.read(address, 4)


"""
test initialization sequence into IDLE state
"""
@cocotb.test()
async def idle_state_test(dut):

    # reset all units
    await reset_system(dut)

    # Assert initialization into IDLE state
    assert dut.cache_system.state.value == CacheState.IDLE
    assert dut.cache_system.next_state.value == CacheState.IDLE

    dut.cpu_read_enable.value = 0
    dut.cpu_write_enable.value = 0
    await Timer(1, units="ps")

    dut.cpu_address.value = 0
    dut.cpu_read_enable.value = 0
    dut.cpu_write_enable.value = 0
    await Timer(1, units="ps")

    # Test unit remains in IDLE state with no activity
    assert dut.cache_system.cache_stall.value == 0
    assert dut.cache_system.next_state.value == CacheState.IDLE

"""
test read and miss logic
test cache read miss during first attemp
test state transitions
"""
@cocotb.test()
async def read_miss_test(dut):

    # reset all units
    await reset_system(dut)

    # Assert cache is invalid and clean
    assert dut.cache_system.cache_valid.value == 0
    assert dut.cache_system.cache_dirty.value == 0

    # Attemp to read cache after reset, cache is invalid
    dut.cpu_address.value = 0x000
    dut.cpu_read_enable.value = 1
    await Timer(1, units="ps")

    # Assert cache miss
    assert dut.cache_system.hit.value == 0
    assert dut.cpu_cache_stall.value == 1
    assert dut.cache_system.state.value == CacheState.IDLE
    assert dut.cache_system.next_state.value == CacheState.SENDING_READ_REQ

    # Move state
    await edge_and_wait(dut)

    # Verify constant axi signals
    assert dut.cache_system.state.value == CacheState.SENDING_READ_REQ
    assert dut.axi_arid.value == Axi.ARID
    assert dut.axi_araddr.value == 0x000
    assert dut.axi_arlen.value == Size.CACHE - 1
    assert dut.axi_arsize.value == Axi.ARSIZE
    assert dut.axi_arburst.value == Axi.ARBURST
    assert dut.axi_arvalid.value == 1
    assert dut.axi_arready.value == 1

    # Assert transition to receive data state
    assert dut.cache_system.next_state.value == CacheState.RECEIVING_READ_DATA

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.RECEIVING_READ_DATA

    assert dut.axi_arvalid.value == 0
    assert dut.axi_rready.value == 1

    # Wait for read valid signal assertion
    await wait_axi_valid(dut, dut.axi_rvalid)

    for entry in range(Size.CACHE - 1):

        # Check if the handshake is okay
        if((dut.axi_rvalid.value == 1) and (dut.axi_rready.value == 1)) :
            # a word is sent to cache and is store in the cache block
            assert dut.cache_system.set_ptr.value == entry

        assert dut.axi_rlast.value == 0
        assert dut.cache_system.cache_stall.value == 1

        await edge_and_wait(dut)

    # test last entry logic
    assert dut.axi_rvalid.value == 1
    assert dut.axi_rready.value == 1
    assert dut.axi_rlast.value == 1
    assert dut.cache_system.next_state.value == CacheState.IDLE

    # Switch state back to IDLE, let stall propogate
    await edge_and_wait(dut, double_edge=True)

    assert dut.cache_system.state.value == CacheState.IDLE
    assert dut.cache_system.cache_stall.value == 0
    

"""
test cache read with hit logic
read entire cache after memory fetch
test cache miss if trying to read memory not in cache
"""
@cocotb.test()
async def read_hit_test(dut):

    # reset all units
    axi_ram_slave = await reset_system(dut)

    # write random data into the AXI slave
    model = await populate_memory(axi_ram_slave)

    # load data into the cache
    await load_cache(dut)

    dut.cpu_read_enable.value = 1

    for index, address in enumerate(range(0, Size.CACHE, 4)) :
        # Check against memory model
        dut.cpu_address.value = address
        await Timer(1, units="ps")
        assert dut.cache_system.cache_stall == 0
        value = int.from_bytes(model[index], byteorder='little')
        assert dut.cache_system.read_data.value == value
        assert dut.cache_system.set_ptr.value == 0

        await edge_and_wait(dut)

    # Assert cache miss if out of bounds
    dut.cpu_address.value = Size.CACHE * 4
    await Timer(1, units="ps")

    assert dut.cache_system.cache_stall == 1
    assert dut.cache_system.next_state.value == CacheState.SENDING_READ_REQ


"""
test cache read with hit logic
read entire cache after memory fetch
test cache miss if trying to read memory not in cache
"""
@cocotb.test()
async def write_hit_test(dut):

    # reset all units
    axi_ram_slave = await reset_system(dut)

    # write random data into the AXI slave
    model = await populate_memory(axi_ram_slave)

    # load data into the cache
    await load_cache(dut)

    # attemp to write data into the cache location
    dut.cpu_address.value = 0x10
    dut.cpu_byte_enable.value = 0b0011 # We write an halfword to cache
    dut.cpu_write_enable.value = 1
    dut.cpu_read_enable.value = 0
    dut.cpu_write_data.value = 0xEBEBCDCD

    # assert no stall when cache is not evacuated
    await Timer(1, units="ps")
    assert dut.cache_system.cache_stall.value == 0

    address = 0x10
    expected_data = axi_ram_slave.read(address, 4)
    expected_data = int.from_bytes(expected_data, byteorder='little') 
    expected_data &= 0xFFFF0000
    expected_data |= (0xEBEBCDCD & 0x0000FFFF)

    # CPU Writes cache
    await edge_and_wait(dut)

    # Stop writing
    dut.cpu_write_enable.value = 0
    await Timer(1, units="ps")

    assert read_cache(dut.cache_system.cache_data, int(address / 4)) == expected_data
    assert dut.cache_system.cache_dirty.value == 1

    # force cache to flush
    wb_test_addr = 0x200
    dut.cpu_address.value = wb_test_addr 
    dut.cpu_read_enable.value = 1
    await Timer(1, units="ps")

    # Cache miss : The cache should send a write request because it's now dirty
    assert dut.cache_system.next_state.value == CacheState.SENDING_WRITE_REQ

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.SENDING_WRITE_REQ

    assert dut.axi_awvalid.value == 1
    # awaddr writes back the current cached tag, i.e. 0x000
    assert dut.axi_awaddr.value == 0x000

    # check the w channels constants
    assert dut.axi_awid.value == Axi.AWID
    assert dut.axi_awlen.value == Size.CACHE - 1
    assert dut.axi_awsize.value == Axi.AWSIZE
    assert dut.axi_awburst.value == Axi.AWBURST
    assert dut.axi_wstrb.value == Axi.WSTRB

    assert dut.axi_awready.value == 1

    assert dut.cache_system.next_state.value == CacheState.SENDING_WRITE_DATA

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.SENDING_WRITE_DATA

    # Write back transaction
    for index in range(Size.CACHE - 1):
        # Check if the handshake is okay
        if((dut.axi_wvalid.value == 1) and (dut.axi_wready.value == 1)) :
            assert dut.cache_system.set_ptr.value == index
            
            # Update memory model
            model[index] = int(dut.axi_wdata.value).to_bytes(4, 'little')

        assert dut.axi_wlast.value == 0b0
        assert dut.cache_system.cache_stall.value == 0b1

        await edge_and_wait(dut)

    # LAST write
    assert (dut.axi_wvalid.value == 1) and (dut.axi_wready.value == 1)
    assert dut.axi_wlast.value == 1
    assert dut.cache_system.next_state.value == CacheState.WAITING_WRITE_RES

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.WAITING_WRITE_RES
    assert dut.axi_wvalid.value == 0
    assert dut.axi_bready.value == 1

    await wait_axi_valid(dut, dut.axi_bvalid)

    assert dut.axi_bvalid.value == 0b1
    assert dut.axi_bresp.value == 0b00 # OKAY

    # Compare writes with model
    for index, address in enumerate(range(0, Size.MEMORY, 4)):
        assert model[index] == axi_ram_slave.read(address, 4)

    # After write_back is done, we can read
    assert dut.cache_system.next_state.value == CacheState.SENDING_READ_REQ

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.SENDING_READ_REQ

    # assert the handshake is okay
    assert dut.axi_arvalid.value == 1
    assert dut.axi_arready.value == 1
    assert dut.axi_araddr.value == wb_test_addr & 0b111_0000000_00

    assert dut.cache_system.next_state.value == CacheState.RECEIVING_READ_DATA

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.RECEIVING_READ_DATA
    assert dut.axi_rvalid.value == 0

    # prepare for block read
    await wait_axi_valid(dut, dut.axi_rvalid)

    for entry in range(Size.CACHE - 1):
        if((dut.axi_rvalid.value == 1) and (dut.axi_rready.value == 1)) :
            assert dut.cache_system.set_ptr.value == entry

        assert dut.axi_rlast.value == 0
        assert dut.cache_system.cache_stall.value == 1

        await edge_and_wait(dut)

    assert dut.axi_rvalid.value == 1
    assert dut.axi_rready.value == 1
    assert dut.axi_rlast.value == 1
    assert dut.cache_system.next_state.value == CacheState.IDLE

    # Move state
    await edge_and_wait(dut, double_edge=True)

    assert dut.cache_system.state.value == CacheState.IDLE
    assert dut.cache_system.cache_stall.value == 0

"""
test cache read with hit logic
read entire cache after memory fetch
test cache miss if trying to read memory not in cache
"""
@cocotb.test()
async def write_miss_test(dut):

    # reset all units
    axi_ram_slave = await reset_system(dut)

    # write random data into the AXI slave
    model = await populate_memory(axi_ram_slave)

    # load data into the cache
    await load_cache(dut)

    # Cache is clean, no write back 
    assert dut.cache_system.cache_dirty == 0
    
    address = 0x200
    value = 0xFFFFFFFF

    dut.cpu_address.value = address # NOT IN CACHE
    dut.cpu_byte_enable.value = 0b1111
    dut.cpu_write_enable.value = 1
    dut.cpu_read_enable.value = 0
    dut.cpu_write_data.value = value
    await Timer(1, units="ps")

    assert dut.cache_system.next_state.value == CacheState.SENDING_READ_REQ
    assert dut.cpu_cache_stall.value == 1 # miss

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.SENDING_READ_REQ
    assert dut.axi_arvalid.value == 1
    assert dut.axi_arready.value == 1
    assert dut.axi_araddr.value == address

    assert dut.cache_system.next_state.value == CacheState.RECEIVING_READ_DATA

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.RECEIVING_READ_DATA
    assert dut.axi_rvalid.value == 0

    await wait_axi_valid(dut, dut.axi_rvalid)

    for entry in range(Size.CACHE - 1):
        if((dut.axi_rvalid.value == 1) and (dut.axi_rready.value == 1)) :
            assert dut.cache_system.set_ptr.value == entry

        assert dut.axi_rlast.value == 0
        assert dut.cache_system.cache_stall.value == 1
        
        await edge_and_wait(dut)

    assert dut.axi_rvalid.value == 1
    assert dut.axi_rready.value == 1
    assert dut.axi_rlast.value == 1
    assert dut.cache_system.cache_stall.value == 1
    assert dut.cache_system.next_state.value == CacheState.IDLE

    # Move state
    await edge_and_wait(dut)

    assert dut.cache_system.state.value == CacheState.IDLE
    assert dut.cache_system.cache_stall.value == 1

    # check our write signals and data isn't written yet
    assert dut.cpu_address.value == address
    assert dut.cpu_byte_enable.value == 0b1111
    assert dut.cpu_write_enable.value == 1
    assert dut.cpu_read_enable.value == 0
    assert dut.cpu_write_data.value == value
    assert not read_cache(dut.cache_system.cache_data,int((address % Size.CACHE) / 4)) == value

    assert dut.cache_system.next_state.value == CacheState.IDLE

    # write to cache
    await edge_and_wait(dut) 
    
    dut.cpu_write_enable.value = 0
    await Timer(1, units="ps")

    assert dut.cache_system.cache_stall.value == 0
    assert read_cache(dut.cache_system.cache_data,int((address % Size.CACHE) / 4)) == value