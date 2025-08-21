`include "../packages/core_package.sv";
import core_package::*;

module alu (

    input logic [ 3:0] alu_ctrl,
    input logic [31:0] src1,
    input logic [31:0] src2,

    output logic [31:0] alu_result,
    output logic alu_last,
    output logic zero
);

  logic [4:0] shamt;

  assign shamt = src2[4:0];
  assign alu_last = alu_result[0];

  always_comb begin : logic_block
    case (alu_ctrl)
      // ADD
      ALU_ADD: alu_result = src1 + src2;
      // SUB
      ALU_SUB: alu_result = src1 + (~src2 + 1'b1);
      // AND
      ALU_AND: alu_result = src1 & src2;
      // OR
      ALU_OR: alu_result = src1 | src2;
      // signed lt comparison
      ALU_SLT: alu_result = {31'h0, $signed(src1) < $signed(src2)};
      // unsigned lt comparison
      ALU_SLTU: alu_result = {31'h0, src1 < src2};
      // XOR operation
      ALU_XOR: alu_result = src1 ^ src2;
      // shift right logical
      ALU_SRL: alu_result = src1 >> shamt;
      // shift right arithmetic
      ALU_SRA: alu_result = $signed(src1) >>> shamt;
      // shift left
      ALU_SLL: alu_result = src1 << shamt;
      // default operation
      default: alu_result = 32'h0;
    endcase
  end

  assign zero = alu_result == 32'h0;

endmodule
