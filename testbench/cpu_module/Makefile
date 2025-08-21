# This file is public domain, it can be freely copied without restrictions.
# SPDX-License-Identifier: CC0-1.0

# Makefile

# defaults
SIM ?= verilator
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(PWD)/../../src/cpu.sv \
				   $(PWD)/../../src/alu.sv \
				   $(PWD)/../../src/control.sv \
				   $(PWD)/../../src/memory.sv \
				   $(PWD)/../../src/regfile.sv \
				   $(PWD)/../../src/signext.sv \
				   $(PWD)/../../src/load_store_decoder.sv \
				   $(PWD)/../../src/reader.sv
				   
# use VHDL_SOURCES for VHDL files

# import packages folder at build time
EXTRA_ARGS += -I$(PWD)/../../src \
			  -I$(PWD)/../../packages

# TOPLEVEL is the name of the toplevel module in your Verilog or VHDL file
TOPLEVEL = cpu

# MODULE is the basename of the Python test file
MODULE = test_cpu

# include cocotb's make rules to take care of the simulator setup
include $(shell cocotb-config --makefiles)/Makefile.sim
