`timescale 1ns/1ps
module seq1011 (
    input  logic clk,
    input  logic rst,
    input  logic bit_in,
    output logic hit
);
    typedef enum logic [1:0] {
        S0 = 2'b00, S1 = 2'b01,
        S2 = 2'b10, S3 = 2'b11
    } state_t;
    state_t state, next_state;

    always_comb begin
        next_state = S0;
        case (state)
            S0: if (bit_in) next_state = S1;
                else        next_state = S0;
            S1: if (bit_in) next_state = S1;
                else        next_state = S2;
            S2: if (bit_in) next_state = S3;
                else        next_state = S0;
            S3: if (bit_in) next_state = S1;
                else        next_state = S2;
            default: next_state = S0;
        endcase
    end

    always_ff @(posedge clk) begin
        if (rst) begin
            state <= S0;
            hit   <= 1'b0;
        end else begin
            state <= next_state;
            hit   <= (state == S3) && bit_in;
        end
    end
endmodule
