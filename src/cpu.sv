module cpu (
    input logic clk,
    input logic rst_n
);

  /**
  program counter
  **/

  logic [31:0] pc;
  logic [31:0] pc_next;
  logic [31:0] pc_plus_four;
  logic [31:0] pc_plus_second_add;

  assign pc_plus_four = pc + 32'h4;

  always_comb begin : pcSelect
    case (pc_source)
      1'b0: pc_next = pc_plus_four;
      1'b1: pc_next = pc_plus_second_add;
    endcase
  end

  always_comb begin : second_add_select
    case (second_add_source)
      2'b00:   pc_plus_second_add = pc + immediate;
      2'b01:   pc_plus_second_add = immediate;
      2'b10:   pc_plus_second_add = immediate + read_data1;
      default: pc_plus_second_add = pc + immediate;
    endcase
  end

  // advance program counter
  always @(posedge clk) begin
    if (!rst_n) pc <= 32'h0;
    else pc <= pc_next;
  end

  /**
  Instruction ROM memory
  **/

  wire [31:0] instruction;

  memory #(
      .mem_init("./binaries/test_instruction_memory.hex")
  ) instruction_memory (
      // inputs
      .clk(clk),
      .rst_n(1'b1),
      .write_data(32'b0),
      .write_enable(1'b0),
      .byte_enable(4'b1111),
      .address(pc),

      // memory instructions
      .read_data(instruction)
  );

  /**
  Control unit
  **/

  // control unit inputs
  logic [6:0] opcode;
  logic [2:0] funct3;
  logic [6:0] funct7;
  wire alu_zero;

  // convert instruction
  assign opcode = instruction[6:0];
  assign funct3 = instruction[14:12];
  assign funct7 = instruction[31:25];

  // control unit outputs
  wire [3:0] alu_control;
  wire [2:0] imm_source;
  wire alu_last;
  wire mem_write;
  wire reg_write;
  wire alu_source;
  wire [1:0] write_back_source;
  wire pc_source;
  wire [1:0] second_add_source;

  control control_unit (
      // inputs
      .alu_last(alu_last),
      .opcode  (opcode),
      .funct7  (funct7),
      .alu_zero(alu_zero),
      .funct3  (funct3),

      // outputs
      .alu_control(alu_control),
      .imm_source (imm_source),
      .mem_write  (mem_write),
      .reg_write  (reg_write),
      .pc_source  (pc_source),

      // MUX control
      .alu_source(alu_source),
      .write_back_source(write_back_source),
      .second_add_source(second_add_source)
  );

  /**
  Regfile
  **/

  // regfile inputs
  logic [4:0] rs1;
  logic [4:0] rs2;
  logic [4:0] rd;
  logic [31:0] regfile_write_data;
  logic wb_valid;
  logic reg_write_buffer;

  // convert instruction
  assign rs1 = instruction[19:15];
  assign rs2 = instruction[24:20];
  assign rd = instruction[11:7];
  assign reg_write_buffer = wb_valid & reg_write;

  // regfile outputs
  wire [31:0] read_data1;
  wire [31:0] read_data2;

  always_comb begin : wbSelect
    case (write_back_source)
      2'b00: begin
        regfile_write_data = alu_result;
        wb_valid = 1'b1;
      end
      2'b01: begin
        regfile_write_data = mem_read_write_back_data;
        wb_valid = mem_read_write_back_valid;
      end
      2'b10: begin
        regfile_write_data = pc_plus_four;
        wb_valid = 1'b1;
      end
      2'b11: begin
        regfile_write_data = pc_plus_second_add;
        wb_valid = 1'b1;
      end
      default: regfile_write_data = 32'h0;
    endcase
  end

  regfile reg_file (
      // control and reset signals
      .clk  (clk),
      .rst_n(rst_n),

      // read logic
      .read_address1(rs1),
      .read_address2(rs2),
      .read_data1(read_data1),
      .read_data2(read_data2),

      // write logic
      .write_enable(reg_write_buffer),
      .write_address(rd),
      .write_data(regfile_write_data)
  );

  /**
  Sign extension
  **/

  // input raw immediate
  logic [24:0] raw_imm;

  // convert instruction
  assign raw_imm = instruction[31:7];

  // output immediate
  wire [31:0] immediate;

  signext sign_extender (
      // inputs
      .input_imm (raw_imm),
      .imm_source(imm_source),

      // outputs
      .immediate(immediate)
  );

  /**
  ALU unit
  **/

  // ALU outputs
  wire  [31:0] alu_result;
  logic [31:0] alu_src2;

  always_comb begin : src2Select
    case (alu_source)
      1'b0: alu_src2 = read_data2;
      1'b1: alu_src2 = immediate;
    endcase
  end

  alu alu_inst (
      // ALU inputs
      .src1(read_data1),
      .src2(alu_src2),
      .alu_ctrl(alu_control),

      // ALU outputs
      .zero(alu_zero),
      .alu_last(alu_last),
      .alu_result(alu_result)
  );

  /**
  Load store decoder
  **/

  wire [ 3:0] mem_byte_enable;
  wire [31:0] mem_write_data;

  load_store_decoder ls_decoder (
      // inputs
      .alu_result_address(alu_result),
      .funct3(funct3),
      .reg_read(read_data2),

      // outputs
      .byte_enable(mem_byte_enable),
      .data(mem_write_data)
  );

  /**
  Data memory 
  **/

  wire [31:0] mem_read;

  memory #(
      .mem_init("./binaries/test_data_memory.hex")
  ) data_memory (
      // control and reset
      .clk(clk),
      .rst_n(1'b1),
      .write_enable(mem_write),

      // inputs
      .byte_enable(mem_byte_enable),
      .address({alu_result[31:2], 2'b00}),
      .write_data(mem_write_data),

      // outputs
      .read_data(mem_read)

  );

  /**
  Reader
  **/

  wire [31:0] mem_read_write_back_data;
  wire mem_read_write_back_valid;

  reader reader_inst (
      // inputs
      .mem_data(mem_read),
      .be_mask (mem_byte_enable),
      .funct3  (funct3),

      // outputs
      .wb_data(mem_read_write_back_data),
      .valid  (mem_read_write_back_valid)
  );

endmodule
