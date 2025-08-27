`include "../packages/core_package.sv"
`include "../packages/axi_interface.sv"

import core_package::*;

module cache #(parameter CACHE_SIZE = 128)(
    // Clocks and resets
    input clk,
    input axi_clk,
    input rst_n,

    // Interface for CPU
    input logic [31:0] address,
    input logic [31:0] write_data,
    input logic read_enable,
    input logic write_enable,
    input logic [3:0] byte_enable,
    // input logic cch_state,

    output logic [31:0] read_data,
    output logic cache_stall,

    // AXI interface
    axi_interface.master axi
);

    // Cache line description:
    // | DIRTY | VALID | BLOCK TAG | INDEX/SET | OFFSET | DATA |
    // |     FLAGS     |      ADDRESS INFORMATION       | DATA |

    logic [CACHE_SIZE - 1:0][31:0] cache_data;
    logic [31:9] cache_block_tag;
    logic cache_valid;
    logic cache_dirty;
    logic next_cache_valid;
    logic next_cache_dirty;

    // Cache requests

    logic [31:9] req_block_tag;
    logic [8:2] req_index;

    // temp
    logic [6:0] set_ptr;
    logic [6:0] next_set_ptr;
    logic actual_write_enable;
    cache_state_t cache_state;
    
    assign actual_write_enable = write_enable & |byte_enable;
    assign req_block_tag = address[31:9];
    assign req_index = address[8:2];

    wire [31:0] byte_enable_mask = {
        {8{byte_enable[3]}},
        {8{byte_enable[2]}},
        {8{byte_enable[1]}},
        {8{byte_enable[0]}}
    };

    // Cache hit logic

    logic hit;
    logic seq_stall;
    logic comb_stall;

    assign hit = (req_block_tag == cache_block_tag) & cache_valid;
    assign comb_stall = (next_state != IDLE) | (~hit & (read_enable | actual_write_enable));
    assign cache_stall = comb_stall | seq_stall;

    /*
       Cache logic
    */
    cache_state_t state, next_state;
    always_ff @( posedge clk ) begin : cacheLogic
        if (~rst_n) begin
            cache_valid <= 1'b0;
            cache_dirty <= 1'b0;
            seq_stall <= 1'b0;
        end
        else begin
            cache_valid <= next_cache_valid;
            cache_dirty <= next_cache_dirty;
            seq_stall <= comb_stall;

            if (hit & write_enable & (state == IDLE)) begin
                cache_data[req_index] <= (cache_data[req_index] & ~byte_enable_mask) | (write_data & byte_enable_mask);
                cache_dirty <= 1'b1;
            end

            else if (axi.rvalid & axi.rready & (state == RECEIVING_READ_DATA)) begin
                cache_data[set_ptr] <= axi.rdata;

                // lasy burst logic
                if (axi.rready & axi.rlast) begin
                    cache_block_tag <= req_block_tag;
                    cache_dirty <= 1'b0;
                end
            end
        end
    end 

    always_comb begin

        next_state = state;
        next_cache_valid = cache_valid;
        next_cache_dirty = cache_dirty;

        axi.wlast = 1'b0;

        axi.wdata = cache_data[set_ptr];
        cache_state = state;
        next_set_ptr = set_ptr;

        case (state)
            IDLE: begin

                // in idle mode, interract with cache alone
                if(read_enable && write_enable) begin
                    $display("E : CAN'T READ/WRITE AT THE SAME TIME");
                end

                else if(hit && read_enable) begin
                    // async reads
                    read_data = cache_data[req_index];
                end

                else if(~hit && (read_enable ^ actual_write_enable)) begin
                    // switch state to handle the MISS, if data is dirty, we have to write first
                    case(cache_dirty)
                        1'b1 : next_state = SENDING_WRITE_REQ;
                        1'b0 : next_state = SENDING_READ_REQ;
                    endcase
                end

                /*
                 AXI signals
                 no read or writes during IDLE state
                */

                // AXI read
                axi.arvalid = 1'b0;
                axi.rready = 1'b0;

                // AXI write
                axi.awvalid = 1'b0;
                axi.wvalid = 1'b0;
                axi.bready = 1'b0;

                // reset counting cycle
                next_set_ptr = 7'h0;

            end

            SENDING_WRITE_REQ: begin

                /*
                 handing MISS with a dirty cache:
                 Update main memory first
                 when we send a write-back request, we write the CURRENT cache data
                */
                axi.awaddr = {cache_block_tag, 7'b0000000, 2'b00}; // tag, set, offset

                if(axi.awready) next_state = SENDING_WRITE_DATA;

                /*
                 SENDING_WRITE_REQ AXI SIGNALS :
                 requesting address
                 no read or write during SENDING_WRITE_REQ state
                */

                // AXI read
                axi.arvalid = 1'b0;
                axi.rready = 1'b0;
                 
                // AXI write
                axi.awvalid = 1'b1;
                axi.wvalid = 1'b0;
                axi.bready = 1'b0;
            end

            SENDING_WRITE_DATA : begin

                if(axi.wready) begin
                    next_set_ptr = set_ptr + 1;
                end

                if(set_ptr == 7'd127) begin
                    axi.wlast = 1'b1;
                    if(axi.wready) begin
                        next_state = WAITING_WRITE_RES;
                    end
                end

                /*
                 SENDING_WRITE_DATA AXI SIGNALS :
                 sending data
                 writing data to AXI during SENDING_WRITE_DATA state
                */
                
                // AXI read
                axi.arvalid = 1'b0;
                axi.rready = 1'b0;
                
                // AXI write
                axi.awvalid = 1'b0;
                axi.wvalid = 1'b1;
                axi.bready = 1'b0;
                
            end

            WAITING_WRITE_RES: begin

                if(axi.bvalid && (axi.bresp == 2'b00)) begin
                    // OKAY response
                    next_state = SENDING_READ_REQ;
                end

                else if(axi.bvalid && (axi.bresp != 2'b00)) begin
                    $display("ERROR WRTING TO MAIN MEMORY !");
                end

                /*
                 WAITING_WRITE_RES AXI SIGNALS :
                 waiting for response
                 no read or write during WAITING_WRITE_RES state
                 awaiting write response
                */
                
                // AXI read
                axi.arvalid = 1'b0;
                axi.rready = 1'b0;

                // AXI write
                axi.awvalid = 1'b0;
                axi.wvalid = 1'b0;
                axi.bready = 1'b1;
                
            end

            SENDING_READ_REQ : begin
                // HANDLE MISS : Read
                axi.araddr = {req_block_tag, 7'b0000000, 2'b00}; // tag, set, offset

                if(axi.arready) begin
                    next_state = RECEIVING_READ_DATA;
                end

                /*
                 SENDING_READ_REQ AXI SIGNALS :
                 sending read request
                 no read or write during SENDING_READ_REQ state
                 set address to valid
                */

                // AXI read
                axi.arvalid = 1'b1;
                axi.rready = 1'b0;

                // AXI write
                axi.awvalid = 1'b0;
                axi.wvalid = 1'b0;
                axi.bready = 1'b0;
                
            end

            RECEIVING_READ_DATA: begin

                if (axi.rvalid) begin
                    // Increment pointer on valid data
                    next_set_ptr = set_ptr + 1;

                    if (axi.rlast) begin
                        // Transition to IDLE on the last beat
                        next_state = IDLE;
                        next_cache_valid = 1'b1;
                    end
                end

                /*
                 RECEIVING_READ_DATA AXI SIGNALS :
                 receiving data
                 reading data from AXI during RECEIVING_READ_DATA state
                */

                // AXI read
                axi.arvalid = 1'b0;
                axi.rready = 1'b1;

                // AXI write
                axi.awvalid = 1'b0;
                axi.wvalid = 1'b0;
                axi.bready = 1'b0;
                
            end

            default : begin
                $display("CACHE FSM SATETE ERROR");
            end

      endcase
    end

    always_ff @(posedge axi_clk) begin
        if (~rst_n) begin
            state <= IDLE;
            set_ptr <= 7'd0;
        end else begin
            state <= next_state;
            set_ptr <= next_set_ptr;
        end
    end

    /*
     Invariant AXI Signals
     ADDRESS CHANNELS
    */

    // WRITE Burst sizes are fixed type & len
    assign axi.awlen = CACHE_SIZE-1; // full cache reloaded each time
    assign axi.awsize = 3'b010; // 2^<awsize> = 2^2 = 4 Bytes
    assign axi.awburst = 2'b01; // Increment mode

    // READ Burst sizes are fixed type & len
    assign axi.arlen = CACHE_SIZE-1; // full cache reloaded each time
    assign axi.arsize = 3'b010; // 2^<arsize> = 2^2 = 4 Bytes
    assign axi.arburst = 2'b01; // Increment mode

    // W/R ids are always 0 (TODO maybe not)
    assign axi.awid = 4'b0000;
    assign axi.arid = 4'b0000;

    /*
     Invariant AXI Signals
     DATA CHANNELS
    */

    // Write data
    assign axi.wstrb = 4'b1111; // We handle data masking in cache itself

endmodule