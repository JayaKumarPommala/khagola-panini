module graha_rank_lookup(input wire [3:0] x, output wire [10:0] y);
reg [3:0] rank_x;
always @* begin
  rank_x = 4'd0;
  case (x)
    4'd0: rank_x = 4'd7;
    4'd1: rank_x = 4'd8;
    4'd2: rank_x = 4'd6;
    4'd3: rank_x = 4'd2;
    4'd4: rank_x = 4'd0;
    4'd5: rank_x = 4'd1;
    4'd6: rank_x = 4'd5;
    4'd7: rank_x = 4'd4;
    4'd8: rank_x = 4'd3;
    default: rank_x = 0;
  endcase
end
assign y[0] = (x < 9) && ((rank_x >= 4'd0) && (rank_x <= 4'd1));
assign y[1] = (x < 9) && ((rank_x >= 4'd3) && (rank_x <= 4'd7));
assign y[2] = (x < 9) && ((rank_x >= 4'd8) && (rank_x <= 4'd8));
assign y[3] = (x < 9) && ((rank_x >= 4'd2) && (rank_x <= 4'd2));
assign y[4] = (x < 9) && ((rank_x >= 4'd0) && (rank_x <= 4'd8));
assign y[5] = (x < 9) && ((rank_x >= 4'd4) && (rank_x <= 4'd7));
assign y[6] = (x < 9) && ((rank_x >= 4'd0) && (rank_x <= 4'd2));
assign y[7] = (x < 9) && ((rank_x >= 4'd2) && (rank_x <= 4'd7));
assign y[8] = (x < 9) && ((rank_x >= 4'd1) && (rank_x <= 4'd8));
assign y[9] = (x < 9) && ((rank_x >= 4'd3) && (rank_x <= 4'd4));
assign y[10] = (x < 9) && ((9'h1e7 >> rank_x) & 9'd1);
endmodule
