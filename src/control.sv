`include "../packages/core_package.sv";
import core_package::*;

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
      OPCODE_R_TYPE: funct7_buffer = funct7;
      // everything else
      default: funct7_buffer = 7'h0;
    endcase
  end

  always_comb begin : decoder_block
    case (opcode)
      // S-type instruction
      OPCODE_S_TYPE: begin
        alu_op = ALU_OP_LOAD_STORE;
        imm_source = IMMEDIATE_S_TYPE;
        mem_write = 1'b1;
        reg_write = 1'b0;
        alu_source = 1'b1;  // immediate
        write_back_source = 2'b00;  // invalid
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // I-type instruction
      OPCODE_I_TYPE_LOAD: begin
        alu_op = ALU_OP_LOAD_STORE;
        imm_source = IMMEDIATE_I_TYPE;
        mem_write = 1'b0;
        reg_write = 1'b1;
        alu_source = 1'b1;  // immediate
        write_back_source = 2'b01;  // memory
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // ALU I-type instructions
      OPCODE_I_TYPE_ALU: begin
        alu_op = ALU_OP_MATH;
        imm_source = IMMEDIATE_I_TYPE;
        mem_write = 1'b0;
        reg_write = 1'b1;
        alu_source = 1'b1;  // immediate
        write_back_source = 2'b00;  // memory
        branch = 1'b0;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // R-type instruction
      OPCODE_R_TYPE: begin
        alu_op = ALU_OP_MATH;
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
      OPCODE_B_TYPE: begin
        alu_op = ALU_OP_BRANCHES;
        imm_source = IMMEDIATE_B_TYPE;
        mem_write = 1'b0;
        reg_write = 1'b0;
        alu_source = 1'b0;  // reg operation
        write_back_source = 2'b00;  // alu op
        branch = 1'b1;
        jump = 1'b0;
        second_add_source = 2'b0;
      end
      // J-type instruction
      OPCODE_J_TYPE, OPCODE_J_TYPE_JALR: begin
        alu_op = ALU_OP_LOAD_STORE;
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
            imm_source = IMMEDIATE_I_TYPE;
            second_add_source = 2'b10;
          end
          // JAL
          1'b1: begin
            imm_source = IMMEDIATE_J_TYPE;
            second_add_source = 2'b00;
          end
        endcase
      end
      // U-type instructions
      OPCODE_U_TYPE_LUI, OPCODE_U_TYPE_AUIPC: begin
        alu_op = ALU_OP_LOAD_STORE;
        imm_source = IMMEDIATE_U_TYPE;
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
      ALU_OP_LOAD_STORE:   alu_control = ALU_ADD;
      // B-type
      ALU_OP_BRANCHES: begin
        case (funct3)
          // BEQ
          F3_BEQ:  alu_control = ALU_SUB;
          // BNE
          F3_BNE:  alu_control = ALU_SUB;
          // BLT
          F3_BLT:  alu_control = ALU_SLT;
          // BGE
          F3_BGE:  alu_control = ALU_SLT;
          // BLTU
          F3_BLTU:  alu_control = ALU_SLTU;
          // BGEU
          F3_BGEU:  alu_control = ALU_SLTU;
          // default
          default: alu_control = ALU_SRL;
        endcase
      end
      // R-type
      ALU_OP_MATH: begin
        case (funct3)
          F3_ADD_SUB: begin
            case (funct7_buffer)
              // ADD
              F7_ADD: alu_control = ALU_ADD;
              // SUB
              F7_SUB: alu_control = ALU_SUB;
              // Default
              default: alu_control = ALU_ADD;
            endcase
          end
          // SLL
          F3_SLL:  alu_control = ALU_SLL;
          // SLT
          F3_SLT:  alu_control = ALU_SLT;
          // SLTU
          F3_SLTU:  alu_control = ALU_SLTU;
          // XOR
          F3_XOR:  alu_control = ALU_XOR;
          // SR
          F3_SRL_SRA: begin
            case (funct7)
              // SRL
              F7_SLL_SRL: alu_control = ALU_SRL;
              // SRA
              F7_SRA: alu_control = ALU_SRA;
              // default
              default: alu_control = 4'b0110;
            endcase
          end
          // OR
          F3_OR:  alu_control = ALU_OR;
          // AND
          F3_AND:  alu_control = ALU_AND;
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
      F3_BEQ:  assert_branch = branch & alu_zero;
      // BNE
      F3_BNE:  assert_branch = branch & ~alu_zero;
      // BLT
      F3_BLT:  assert_branch = branch & alu_last;
      // BGE
      F3_BGE:  assert_branch = branch & ~alu_last;
      // BLTU
      F3_BLTU:  assert_branch = branch & alu_last;
      // BGEU
      F3_BGEU:  assert_branch = branch & ~alu_last;
      // default case
      default: assert_branch = 1'b0;
    endcase
  end
  assign pc_source = assert_branch | jump;

endmodule
