module control (
    // control unit input signals
    input logic [6:0] opcode,
    input logic alu_zero,
    input logic alu_last,
    input logic [2:0] funct3,
    input logic [6:0] funct7,

    // contol unit output signals
    output logic [3:0] alu_control,
    output logic [2:0] imm_source,
    output logic mem_write,
    output logic reg_write,
    output logic alu_source,
    output logic [1:0] write_back_source,
    output logic pc_source,
    output logic [1:0] second_add_source
);

  // opcode decoder block
  logic [1:0] alu_op;
  logic [6:0] funct7_buffer;
  logic branch;
  logic jump;

  always_comb begin : funct7_buffer_block
    case (opcode)
      // R-type instructions
      7'b0110011: funct7_buffer = funct7;
      // everything else
      default: funct7_buffer = 7'h0;
    endcase
  end

  always_comb begin : decoder_block
    case (opcode)
      // S-type instruction
      7'b0100011: begin
        alu_op = 2'b0;
        imm_source = 3'b1;
        mem_write = 1'b1;
        reg_write = 1'b0;
        alu_source = 1'b1;  // immediate
        write_back_source = 2'b00;  // invalid
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // I-type instruction
      7'b0000011: begin
        alu_op = 2'b0;
        imm_source = 3'b0;
        mem_write = 1'b0;
        reg_write = 1'b1;
        alu_source = 1'b1;  // immediate
        write_back_source = 2'b01;  // memory
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // ALU I-type instructions
      7'b0010011: begin
        alu_op = 2'b10;
        imm_source = 3'b0;
        mem_write = 1'b0;
        reg_write = 1'b1;
        alu_source = 1'b1;  // immediate
        write_back_source = 2'b00;  // memory
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // R-type instruction
      7'b0110011: begin
        alu_op = 2'b10;
        imm_source = 3'b0;
        mem_write = 1'b0;
        reg_write = 1'b1;
        alu_source = 1'b0;  // reg operation
        write_back_source = 2'b00;  // alu op
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // B-type instruction
      7'b1100011: begin
        alu_op = 2'b01;
        imm_source = 3'b10;
        mem_write = 1'b0;
        reg_write = 1'b0;
        alu_source = 1'b0;  // reg operation
        write_back_source = 2'b00;  // alu op
        branch = 1'b1;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // J-type instruction
      7'b1101111, 7'b1100111: begin
        alu_op = 2'b0;
        // imm_source = 3'b11;
        mem_write = 1'b0;
        reg_write = 1'b1;
        alu_source = 1'b0;
        write_back_source = 2'b10;
        branch = 1'b0;
        jump = 1'b1;
        // second_add_source = 1'b0;
        case (opcode[3])
          // JALR
          1'b0: begin
            imm_source = 3'b000;
            second_add_source = 2'b10;
          end
          // JAL
          1'b1: begin
            imm_source = 3'b011;
            second_add_source = 2'b00;
          end
        endcase
      end
      // U-type instructions
      7'b0110111, 7'b0010111: begin
        alu_op = 2'b0;
        imm_source = 3'b100;
        mem_write = 1'b0;
        reg_write = 1'b1;
        alu_source = 1'b0;
        write_back_source = 2'b11;
        branch = 1'b0;
        jump = 1'b0;
        case (opcode[5])
          1'b0: second_add_source = 2'b0;  // auipc
          1'b1: second_add_source = 2'b1;  // lui
        endcase
      end
      default: begin
        alu_op = 2'b0;
        imm_source = 3'b0;
        mem_write = 1'b0;
        reg_write = 1'b0;
        alu_source = 1'b0;
        write_back_source = 2'b00;
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
    endcase
  end

  // ALU decoder block
  always_comb begin : ALU_decoder_block
    case (alu_op)
      // LW, SW
      2'b00:   alu_control = 4'b0000;
      // B-type
      2'b01: begin
        case (funct3)
          // BEQ
          3'b000:  alu_control = 4'b0001;
          // BNE
          3'b001:  alu_control = 4'b0001;
          // BLT
          3'b100:  alu_control = 4'b0101;
          // BGE
          3'b101:  alu_control = 4'b0101;
          // BLTU
          3'b110:  alu_control = 4'b0111;
          // BGEU
          3'b111:  alu_control = 4'b0111;
          // default
          default: alu_control = 4'b0110;
        endcase
      end
      // R-type
      2'b10: begin
        case (funct3)
          3'b000: begin
            case (funct7_buffer[5])
              // ADD
              1'b0: alu_control = 4'b0000;
              // SUB
              1'b1: alu_control = 4'b0001;
            endcase
          end
          // SLL
          3'b001:  alu_control = 4'b1011;
          // SLT
          3'b010:  alu_control = 4'b0101;
          // SLTU
          3'b011:  alu_control = 4'b0111;
          // XOR
          3'b100:  alu_control = 4'b1000;
          // SR
          3'b101: begin
            case (funct7[5])
              // SRL
              1'b0: alu_control = 4'b1001;
              // SRA
              1'b1: alu_control = 4'b1010;
            endcase
          end
          // OR
          3'b110:  alu_control = 4'b0011;
          // AND
          3'b111:  alu_control = 4'b0010;
          // Default case
          default: alu_control = 4'b0110;
        endcase
      end
      // Default case
      default: alu_control = 4'b0110;
    endcase
  end

  /*
  PC SOURCE
  */
  logic assert_branch;

  always_comb begin : pcSourceSelect
    case (funct3)
      // BEQ
      3'b000:  assert_branch = branch & alu_zero;
      // BNE
      3'b001:  assert_branch = branch & ~alu_zero;
      // BLT
      3'b100:  assert_branch = branch & alu_last;
      // BGE
      3'b101:  assert_branch = branch & ~alu_last;
      // BLTU
      3'b110:  assert_branch = branch & alu_last;
      // BGEU
      3'b111:  assert_branch = branch & ~alu_last;
      default: assert_branch = 1'b0;
    endcase
  end
  assign pc_source = assert_branch | jump;

endmodule
