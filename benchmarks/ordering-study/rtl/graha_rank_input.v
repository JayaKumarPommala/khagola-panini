module graha_rank_input(input wire [3:0] x, output wire [10:0] y);
assign y[0] = (x < 9) && ((x >= 4'd0) && (x <= 4'd1));
assign y[1] = (x < 9) && ((x >= 4'd3) && (x <= 4'd7));
assign y[2] = (x < 9) && ((x >= 4'd8) && (x <= 4'd8));
assign y[3] = (x < 9) && ((x >= 4'd2) && (x <= 4'd2));
assign y[4] = (x < 9) && ((x >= 4'd0) && (x <= 4'd8));
assign y[5] = (x < 9) && ((x >= 4'd4) && (x <= 4'd7));
assign y[6] = (x < 9) && ((x >= 4'd0) && (x <= 4'd2));
assign y[7] = (x < 9) && ((x >= 4'd2) && (x <= 4'd7));
assign y[8] = (x < 9) && ((x >= 4'd1) && (x <= 4'd8));
assign y[9] = (x < 9) && ((x >= 4'd3) && (x <= 4'd4));
assign y[10] = (x < 9) && ((9'h1e7 >> x) & 9'd1);
endmodule
