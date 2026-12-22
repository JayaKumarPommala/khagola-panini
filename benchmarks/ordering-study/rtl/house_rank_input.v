module house_rank_input(input wire [3:0] x, output wire [8:0] y);
assign y[0] = (x < 12) && ((x >= 4'd2) && (x <= 4'd5));
assign y[1] = (x < 12) && ((x >= 4'd0) && (x <= 4'd2));
assign y[2] = (x < 12) && ((x >= 4'd8) && (x <= 4'd10));
assign y[3] = (x < 12) && ((x >= 4'd6) && (x <= 4'd8));
assign y[4] = (x < 12) && ((x >= 4'd0) && (x <= 4'd5));
assign y[5] = (x < 12) && ((x >= 4'd3) && (x <= 4'd5));
assign y[6] = (x < 12) && ((x >= 4'd0) && (x <= 4'd1));
assign y[7] = (x < 12) && ((x >= 4'd0) && (x <= 4'd6));
assign y[8] = (x < 12) && ((x >= 4'd6) && (x <= 4'd6));
endmodule
