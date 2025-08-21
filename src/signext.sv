`include "../packages/core_package.sv";
import core_package::*;

module signext (
    // 25-bit opcode stripped instruction
    input logic [24:0] input_imm,
    input logic [ 2:0] imm_source,

    output logic [31:0] immediate
);
  
  always_comb begin : immediate_reorder
    case (imm_source)
      // I-type instructions 3'b000
      IMMEDIATE_I_TYPE: begin
        immediate[11:0]  = input_imm[24:13];
        immediate[31:12] = {20{input_imm[24]}};
      end
      // S-type instructions 3'b001
      IMMEDIATE_S_TYPE: begin
        immediate[4:0]   = input_imm[4:0];
        immediate[11:5]  = input_imm[24:18];
        immediate[31:12] = {20{input_imm[24]}};
      end
      // B-type instructions 3'b010
      IMMEDIATE_B_TYPE: begin
        immediate[0] = 1'b0;
        immediate[4:1] = input_imm[4:1];
        immediate[10:5] = input_imm[23:18];
        immediate[11] = input_imm[0];
        immediate[31:12] = {20{input_imm[24]}};
      end
      // J-type instructions 3'b011
      IMMEDIATE_J_TYPE: begin
        immediate[0] = 1'b0;
        immediate[10:1] = input_imm[23:14];
        immediate[11] = input_imm[13];
        immediate[19:12] = input_imm[12:5];
        immediate[31:20] = {12{input_imm[24]}};
      end
      // U-type instructions 3'b100
      IMMEDIATE_U_TYPE: begin
        immediate[31:12] = input_imm[24:5];
        immediate[11:0]  = 12'h0;
      end
      default: immediate = 32'h0;
    endcase
  end

endmodule
