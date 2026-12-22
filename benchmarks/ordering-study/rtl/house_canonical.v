module house_canonical(input wire [3:0] x, output wire [8:0] y);
assign y[0] = (x < 12) && ((12'h249 >> x) & 12'd1);
assign y[1] = (x < 12) && ((12'h111 >> x) & 12'd1);
assign y[2] = (x < 12) && ((12'h424 >> x) & 12'd1);
assign y[3] = (x < 12) && ((12'h8a0 >> x) & 12'd1);
assign y[4] = (x < 12) && ((12'h359 >> x) & 12'd1);
assign y[5] = (x < 12) && ((12'h248 >> x) & 12'd1);
assign y[6] = (x < 12) && ((12'h110 >> x) & 12'd1);
assign y[7] = (x < 12) && ((12'h3d9 >> x) & 12'd1);
assign y[8] = (x < 12) && ((x >= 4'd7) && (x <= 4'd7));
endmodule
