# test_runner.py

import os
from pathlib import Path

from cocotb.runner import get_runner


def test_my_design_runner():
    sim = os.getenv("SIM", "verilator")

    proj_path = Path(__file__).resolve().parent

    sources = [
        proj_path / "../../src/cpu.sv",
        proj_path / "../../src/alu.sv",
        proj_path / "../../src/control.sv",
        proj_path / "../../src/memory.sv",
        proj_path / "../../src/regfile.sv",
        proj_path / "../../src/signext.sv"             
    ]

    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="cpu",
    )

    runner.test(hdl_toplevel="cpu", test_module="test_cpu")


if __name__ == "__main__":

    test_my_design_runner()