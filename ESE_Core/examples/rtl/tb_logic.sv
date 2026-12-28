`timescale 1ns/1ps
module tb_logic;
    logic clk=0;
    always #5 clk=~clk;

    logic rst_d=1, bit_in=0, hit;
    seq1011 detector(clk,rst_d,bit_in,hit);

    logic [7:0] a=0, b=0, y;
    sat_add8 saturate(a,b,y);

    logic rst_f=1, fv=0, fr, ovf, orf=0;
    logic [7:0] fd=0, ofd;
    fifo4x8 fifo(clk,rst_f,fv,fr,fd,ovf,orf,ofd);

    logic rst_e=1, ev=0, er, ove, ore=0;
    logic [7:0] ed=0, oed;
    elastic8 elastic(clk,rst_e,ev,er,ed,ove,ore,oed);

    integer seq_cases=0, sat_cases=0, fifo_cycles=0, elastic_cycles=0;
    integer f_count=0, e_count=0;
    logic [7:0] expected_q [0:3];
    logic [7:0] expected_e;
    logic [31:0] rng=32'h12345678;
    function automatic logic [31:0] next_rng(input logic [31:0] x);
        logic [31:0] t;
        begin
            t=x^(x<<13); t=t^(t>>17); next_rng=t^(t<<5);
        end
    endfunction

    // Drive on falling edge; sample before and after next rising edge.
    task automatic f_step(
        input logic reset_now, offer, take,
        input logic [7:0] data
    );
        logic push_expected, pop_expected;
        begin
            @(negedge clk);
            rst_f=reset_now; fv=offer; orf=take; fd=data;
            #1;
            push_expected=offer && (f_count<4);
            pop_expected=take && (f_count>0);
            if (!reset_now) begin
                if (fr !== (f_count<4) || ovf !== (f_count>0))
                    $fatal(1,"FIFO flag mismatch");
                if (f_count>0 && ofd !== expected_q[0])
                    $fatal(1,"FIFO data mismatch");
            end
            @(posedge clk);
            if (reset_now) f_count=0;
            else begin
                if (pop_expected) begin
                    for (integer k=0;k<3;k=k+1)
                        expected_q[k]=expected_q[k+1];
                    f_count=f_count-1;
                end
                if (push_expected) begin
                    expected_q[f_count]=data;
                    f_count=f_count+1;
                end
            end
            #1;
            if (fr !== (f_count<4) || ovf !== (f_count>0))
                $fatal(1,"FIFO next flags");
            if (f_count>0 && ofd !== expected_q[0])
                $fatal(1,"FIFO next data");
            fifo_cycles=fifo_cycles+1;
        end
    endtask

    task automatic e_step(
        input logic reset_now, offer, take,
        input logic [7:0] data
    );
        logic push_expected, pop_expected;
        begin
            @(negedge clk);
            rst_e=reset_now; ev=offer; ore=take; ed=data;
            #1;
            push_expected=offer && ((e_count==0) || take);
            pop_expected=take && (e_count>0);
            if (!reset_now) begin
                if (er !== ((e_count==0)||take) || ove !== (e_count>0))
                    $fatal(1,"Elastic flags");
                if (e_count>0 && oed !== expected_e)
                    $fatal(1,"Elastic data");
            end
            @(posedge clk);
            if (reset_now) e_count=0;
            else begin
                if (pop_expected) e_count=0;
                if (push_expected) begin
                    expected_e=data; e_count=1;
                end
            end
            #1;
            if (ove !== (e_count>0)) $fatal(1,"Elastic next valid");
            if (e_count>0 && oed !== expected_e) $fatal(1,"Elastic next data");
            elastic_cycles=elastic_cycles+1;
        end
    endtask

    initial begin : run
        integer sum, history, consumed;
        logic expected_hit, pending;
        logic [7:0] payload;
        logic take, accepted;

        // All ordered unsigned 8-bit operand pairs.
        for (integer i=0;i<256;i=i+1)
            for (integer j=0;j<256;j=j+1) begin
                a=i[7:0]; b=j[7:0]; #1;
                sum=i+j; if (sum>255) sum=255;
                if (y !== sum[7:0]) $fatal(1,"Saturation error");
                sat_cases=sat_cases+1;
            end

        // All binary sequences of lengths zero through twelve.
        for (integer len=0;len<=12;len=len+1)
            for (integer word=0;word<(1<<len);word=word+1) begin
                @(negedge clk); rst_d=1;
                @(posedge clk); #1;
                if (hit !== 1'b0) $fatal(1,"Detector reset");
                history=0; consumed=0;
                for (integer k=len-1;k>=0;k=k-1) begin
                    @(negedge clk); rst_d=0; bit_in=word[k];
                    history=((history<<1)|(bit_in ? 1:0))&15;
                    consumed=consumed+1;
                    expected_hit=(consumed>=4 && history==11);
                    @(posedge clk); #1;
                    if (hit !== expected_hit) $fatal(1,"Detector mismatch");
                end
                seq_cases=seq_cases+1;
            end

        // Fill, stall, drain, then randomized source with stable pending data.
        f_step(1,0,0,0);
        for (integer i=0;i<4;i=i+1) f_step(0,1,0,i[7:0]);
        f_step(0,1,0,8'h55);
        f_step(0,1,1,8'h55); // full before edge: pop only
        f_step(0,1,1,8'h55); // now accepted, simultaneous pop
        for (integer i=0;i<4;i=i+1) f_step(0,0,1,0);
        pending=0; payload=0;
        for (integer i=0;i<2000;i=i+1) begin
            rng=next_rng(rng);
            if (!pending) begin pending=rng[0]; payload=rng[15:8]; end
            take=rng[1]; accepted=pending && (f_count<4);
            f_step(0,pending,take,payload);
            if (accepted) pending=0;
        end
        if (pending) begin
            if (f_count==4) f_step(0,1,1,payload);
            f_step(0,1,1,payload);
        end
        for (integer i=0;i<4;i=i+1) f_step(0,0,1,0);
        f_step(0,1,0,8'ha5); f_step(1,0,0,0);

        e_step(1,0,0,0);
        e_step(0,1,0,8'h11);
        e_step(0,1,0,8'h22); // pending while full and stalled
        e_step(0,1,1,8'h22); // consume and replace
        e_step(0,0,1,0);
        pending=0; payload=0;
        for (integer i=0;i<2000;i=i+1) begin
            rng=next_rng(rng);
            if (!pending) begin pending=rng[0]; payload=rng[23:16]; end
            take=rng[1]; accepted=pending && ((e_count==0)||take);
            e_step(0,pending,take,payload);
            if (accepted) pending=0;
        end
        if (pending) e_step(0,1,1,payload);
        e_step(0,0,1,0);
        e_step(0,1,0,8'h37); e_step(1,0,0,0);

        $display("PASS: %0d additions; %0d detector streams; %0d FIFO cycles; %0d elastic cycles",
            sat_cases,seq_cases,fifo_cycles,elastic_cycles);
        $finish;
    end
endmodule
