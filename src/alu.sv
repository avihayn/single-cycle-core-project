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
      4'b0000: alu_result = src1 + src2;
      // SUB
      4'b0001: alu_result = src1 + (~src2 + 1'b1);
      // AND
      4'b0010: alu_result = src1 & src2;
      // OR
      4'b0011: alu_result = src1 | src2;
      // signed lt comparison
      4'b0101: alu_result = {31'h0, $signed(src1) < $signed(src2)};
      // unsigned lt comparison
      4'b0111: alu_result = {31'h0, src1 < src2};
      // XOR operation
      4'b1000: alu_result = src1 ^ src2;
      // shift right logical
      4'b1001: alu_result = src1 >> shamt;
      // shift right arithmetic
      4'b1010: alu_result = $signed(src1) >>> shamt;
      // shift left
      4'b1011: alu_result = src1 << shamt;
      // default operation
      default: alu_result = 32'h0;
    endcase
  end

  assign zero = alu_result == 32'h0;

endmodule
