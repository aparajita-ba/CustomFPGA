
#Run the different section based on the Prompt word. Once executed, check if the run passes. In case it fails debug and fix it. Only if it;s a clean pass, print 'Claude confirmed its pass'

#Prompt word:generate_fabric
python3 openfpga_flow/scripts/run_fpga_task.py basic_tests/generate_fabric
#Look at the $OPENFPGA_PATH/openfpga_flow/tasks/basic_tests/generate_fabric/latest/k6_frac_N10_tileable_40nm/and2/MIN_ROUTE_CHAN_WIDTH/SRC and analysis and tell me the total number of LUTs in this design 
How to analyze
1. grep 'grid_clb ' openfpga_flow/tasks/basic_tests/generate_fabric/latest/k6_frac_N10_tileable_40nm/and2/MIN_ROUTE_CHAN_WIDTH/SRC/fpga_top.v  | wc -l -> This will tell how many grids of CLB are there in this FPGA
2. calculate how many FLE are there in each grid_clb:grep 'logical_tile_clb_mode_default__fle ' openfpga_flow/tasks/basic_tests/generate_fabric/latest/k6_frac_N10_tileable_40nm/and2/MIN_ROUTE_CHAN_WIDTH/SRC/lb/logical_tile_clb_mode_clb_.v | wc -l 
3. calculate how many LUTs are there in each FLE: 1 per FLE
Total LUTs: Step 1 output x step 2 output x step 3
