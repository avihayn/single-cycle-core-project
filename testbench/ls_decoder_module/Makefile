# This file is public domain, it can be freely copied without restrictions.
# SPDX-License-Identifier: CC0-1.0

# Makefile

# defaults
SIM ?= verilator
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(PWD)/../../src/load_store_decoder.sv
# use VHDL_SOURCES for VHDL files

# import packages folder at build time
EXTRA_ARGS += -I$(PWD)/../../src \
			  -I$(PWD)/../../packages

# TOPLEVEL is the name of the toplevel module in your Verilog or VHDL file
TOPLEVEL = load_store_decoder

# MODULE is the basename of the Python test file
MODULE = test_decoder

# include cocotb's make rules to take care of the simulator setup
include $(shell cocotb-config --makefiles)/Makefile.sim
