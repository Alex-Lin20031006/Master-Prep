`timescale 1ns/1ps
module sat_add8 (
    input  logic [7:0] a, b,
    output logic [7:0] y
);
    logic [8:0] full_sum;
    assign full_sum = {1'b0, a} + {1'b0, b};
    assign y = full_sum[8] ? 8'hff : full_sum[7:0];
endmodule
