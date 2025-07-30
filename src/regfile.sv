module regfile (

    // Control and reset
    input logic clk,
    input logic rst_n,

    // Read logic
    input  logic [ 4:0] read_address1,
    input  logic [ 4:0] read_address2,
    output logic [31:0] read_data1,
    output logic [31:0] read_data2,

    // Write logic
    input logic write_enable,
    input logic [31:0] write_data,
    input logic [4:0] write_address
);

  // 32-bit general purpose 32 long register map
  reg [31:0] registers[0:31];

  // asynchronous read from register map
  always_comb begin : read_block
    read_data1 = registers[read_address1];
    read_data2 = registers[read_address2];
  end

  // syncrnous write to register file
  always @(posedge clk) begin
    // reset logic
    if (!rst_n) for (int i = 0; i < 32; i++) registers[i] <= 32'h0;
    else begin
      if (write_enable && write_address != 5'h0) registers[write_address] <= write_data;
    end
  end

endmodule
