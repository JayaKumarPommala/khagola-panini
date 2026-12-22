module sign_rank_lookup(input wire [3:0] x, output wire [30:0] y);
reg [3:0] rank_x;
always @* begin
  rank_x = 4'd0;
  case (x)
    4'd0: rank_x = 4'd11;
    4'd1: rank_x = 4'd5;
    4'd2: rank_x = 4'd8;
    4'd3: rank_x = 4'd2;
    4'd4: rank_x = 4'd10;
    4'd5: rank_x = 4'd4;
    4'd6: rank_x = 4'd7;
    4'd7: rank_x = 4'd1;
    4'd8: rank_x = 4'd9;
    4'd9: rank_x = 4'd3;
    4'd10: rank_x = 4'd6;
    4'd11: rank_x = 4'd0;
    default: rank_x = 0;
  endcase
end
assign y[0] = (x < 12) && ((12'h88c >> rank_x) & 12'd1);
assign y[1] = (x < 12) && ((12'h462 >> rank_x) & 12'd1);
assign y[2] = (x < 12) && ((12'h311 >> rank_x) & 12'd1);
assign y[3] = (x < 12) && ((rank_x >= 4'd9) && (rank_x <= 4'd11));
assign y[4] = (x < 12) && ((rank_x >= 4'd3) && (rank_x <= 4'd5));
assign y[5] = (x < 12) && ((rank_x >= 4'd6) && (rank_x <= 4'd8));
assign y[6] = (x < 12) && ((rank_x >= 4'd0) && (rank_x <= 4'd2));
assign y[7] = (x < 12) && ((12'h150 >> rank_x) & 12'd1);
assign y[8] = (x < 12) && ((12'h85 >> rank_x) & 12'd1);
assign y[9] = (x < 12) && ((12'hc02 >> rank_x) & 12'd1);
assign y[10] = (x < 12) && ((12'h230 >> rank_x) & 12'd1);
assign y[11] = (x < 12) && ((12'h188 >> rank_x) & 12'd1);
assign y[12] = (x < 12) && ((12'h46 >> rank_x) & 12'd1);
assign y[13] = (x < 12) && ((12'h601 >> rank_x) & 12'd1);
assign y[14] = (x < 12) && ((12'h818 >> rank_x) & 12'd1);
assign y[15] = (x < 12) && ((rank_x >= 4'd5) && (rank_x <= 4'd7));
assign y[16] = (x < 12) && ((12'h103 >> rank_x) & 12'd1);
assign y[17] = (x < 12) && ((12'ha04 >> rank_x) & 12'd1);
assign y[18] = (x < 12) && ((12'h428 >> rank_x) & 12'd1);
assign y[19] = (x < 12) && ((12'h13 >> rank_x) & 12'd1);
assign y[20] = (x < 12) && ((12'ha80 >> rank_x) & 12'd1);
assign y[21] = (x < 12) && ((12'h2a >> rank_x) & 12'd1);
assign y[22] = (x < 12) && ((12'h340 >> rank_x) & 12'd1);
assign y[23] = (x < 12) && ((12'hd >> rank_x) & 12'd1);
assign y[24] = (x < 12) && ((12'hc40 >> rank_x) & 12'd1);
assign y[25] = (x < 12) && ((12'h31 >> rank_x) & 12'd1);
assign y[26] = (x < 12) && ((12'h980 >> rank_x) & 12'd1);
assign y[27] = (x < 12) && ((12'h26 >> rank_x) & 12'd1);
assign y[28] = (x < 12) && ((rank_x >= 4'd8) && (rank_x <= 4'd10));
assign y[29] = (x < 12) && ((rank_x >= 4'd2) && (rank_x <= 4'd4));
assign y[30] = (x < 12) && ((12'h4c0 >> rank_x) & 12'd1);
endmodule
