`timescale 1ns/1ps
module elastic8 (
    input  logic clk, rst,
    input  logic in_valid,
    output logic in_ready,
    input  logic [7:0] in_data,
    output logic out_valid,
    input  logic out_ready,
    output logic [7:0] out_data
);
    logic full;
    assign out_valid = full;
    assign in_ready = !full || out_ready;
    always_ff @(posedge clk) begin
        if (rst) begin
            full <= 1'b0;
            out_data <= 8'b0;
        end else if (in_ready) begin
            full <= in_valid;
            if (in_valid) out_data <= in_data;
        end
    end
endmodule
