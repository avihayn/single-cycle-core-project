module memory #(
    parameter WORDS = 128,
    parameter mem_init = ""
) (
    input logic clk,
    input logic [31:0] address,
    input logic [31:0] write_data,
    input logic [3:0] byte_enable,
    input logic write_enable,
    input logic rst_n,

    output logic [31:0] read_data
);

  reg [31:0] mem[0:WORDS-1];  // 32-bit memory of WORD length 

  // RISC-V misaligned operations not supported to simplify design.

  always @(posedge clk) begin : write_data_block
    if (rst_n == 1'b0) begin
      for (int i = 0; i < WORDS; i++) mem[i] <= 32'h0;
    end else if (write_enable) begin
      // check offset alignment, ignore otherwise
      if (address[1:0] == 2'b0) begin
        for (int i = 0; i < 4; i++) begin
          if (byte_enable[i]) begin
            mem[address>>2][(i*8)+:8] <= write_data[(i*8)+:8];
          end
        end
      end
    end
  end

  always_comb begin : read_data_block
    read_data = mem[address>>2];
  end

  // simulation only
  initial begin
    $readmemh(mem_init, mem);
  end

endmodule
