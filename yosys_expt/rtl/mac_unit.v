// Sample design: MAC unit with logic operations
// Multiply-Accumulate with enable, mask, and overflow detection

module mac_unit (
    input  wire        clk,
    input  wire        rst,
    input  wire        enable,
    input  wire [7:0]  a,
    input  wire [7:0]  b,
    input  wire [7:0]  mask,
    output reg  [15:0] result,
    output wire        overflow
);

    // Multiplication
    wire [15:0] product;
    assign product = a * b;

    // Logic operator 1: AND — apply mask to lower byte of product
    wire [7:0] masked_low;
    assign masked_low = product[7:0] & mask;


    // Logic operator 4: NOT + AND — overflow if upper byte is non-zero and enable is high
    assign overflow = enable & (|product[15:8]);   // reduction OR to detect overflow

    // Sequential: accumulate result on clock edge
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            result <= 16'b0;
        end else if (enable && !overflow) begin
            result <= product;
        end
    end

endmodule
