`timescale 1ns/1ps
module fifo4x8 (
    input  logic clk, rst,
    input  logic in_valid,
    output logic in_ready,
    input  logic [7:0] in_data,
    output logic out_valid,
    input  logic out_ready,
    output logic [7:0] out_data
);
    logic [7:0] mem [0:3];
    logic [1:0] wr_ptr, rd_ptr;
    logic [2:0] count;
    logic push, pop;
    assign in_ready = (count < 3'd4);
    assign out_valid = (count != 3'd0);
    assign push = in_valid && in_ready;
    assign pop = out_valid && out_ready;
    assign out_data = mem[rd_ptr];
    always_ff @(posedge clk) begin
        if (rst) begin
            wr_ptr <= 2'd0;
            rd_ptr <= 2'd0;
            count <= 3'd0;
        end else begin
            if (push) begin
                mem[wr_ptr] <= in_data;
                wr_ptr <= wr_ptr + 2'd1;
            end
            if (pop) rd_ptr <= rd_ptr + 2'd1;
            case ({push, pop})
                2'b10: count <= count + 3'd1;
                2'b01: count <= count - 3'd1;
                default: count <= count;
            endcase
        end
    end
endmodule
