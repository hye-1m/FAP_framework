import pandas as pd
import numpy as np
import csv
from CIR import*
from Greedy import*
from datetime import datetime
from checkresult import*

### Edge Data & Links Data ###
def load_Edge(filename):
	df = pd.read_csv(filename, header=None)
	WE = df.iloc[1:,1:].values
	# WE_dist = atten(WE)
	# WE_dist = np.array(WE_dist)

	# breakpoint()
	return WE

Num_Graph = 100
Graph_data = []

# links = pd.read_csv('links-from_csv.csv')
# data_WE_dist = load_Edge('cir_dist.csv')
filename = 'ticn_cir_dist'
links = []
data_WE_dist = []
for i in range(1,Num_Graph+1):
	# link_data = pd.read_csv(f'ticn_links/ticn_links{i}.csv')
	data_WE_dist.append(load_Edge(filename+f'/cir_dist{i}.csv'))
	# print('number of links:',len(links_data))
	
	data = GetData(filename+f'/cir_dist{i}.csv', yes_header=True, show=False)
	Graph_data.append(data.data)

breakpoint()

### Greedy Algorithm ###
N_freq = 2000
###### Apply Greedy Algorithm ######
####################################
# Greedy (Minimum Span) result
####################################
start_t = datetime.now()
ret_ms_list = apply_algorithm(freq_assign_greedy, N_freq, data_WE_dist)
end_t = datetime.now()
t_ms = end_t-start_t
print(f'execution time:{t_ms}')

colors = np.asarray(ret_ms_list[0]).squeeze()
check, failed_edges = torch_check(Graph_data[0], colors)
if len(failed_edges) == 0: 
	print('Success')
else :
	print(f'is communication interference-free? -> {check} failed')
 
check, failed_edges = checkresult(Graph_data[0], colors)
if len(failed_edges) == 0: 
	print('Success')
else :
	print(f'is communication interference-free? -> {check} failed')

# R, ord = measure(colors)
# print(f'range: {R}, order: {ord}')
R, ord = measure(ret_ms_list[-1])
print(f'range: {R}, order: {ord}')

filename = 'greedy_ms.csv'
# filename = f'greedy_ms_{t_ms}.csv'
MSresult = pd.DataFrame(ret_ms_list)
MSresult.to_csv(filename)
print('<Greedy Minimum Span> : result generated.')

####################################
# Greedy (Minimum Order) result
####################################
start_t = datetime.now()
ret_mo_list = apply_algorithm(freq_assign_color_based, N_freq, data_WE_dist, 0)
end_t = datetime.now()
t_mo = end_t-start_t
print(f'execution time:{t_mo}')

filename = 'greedy_mo.csv'
# filename = f'greedy_mo_{t_mo}.csv'
MOresult = pd.DataFrame(ret_mo_list)
MOresult.to_csv(filename)
print('<Greedy Minimum Order> : result generated.')
R, ord = measure(ret_mo_list[-1])
print(f'range: {R}, order: {ord}')

####################################
# Baseline (Random) result
####################################
start_t = datetime.now()
ret_base_list = apply_algorithm(baseline_random, N_freq, data_WE_dist)
end_t = datetime.now()
t_base = end_t-start_t
print(f'execution time:{t_base}')

filename = 'greedy_baseline.csv'
# filename = f'greedy_mo_{t_base}.csv'
MOresult = pd.DataFrame(ret_base_list)
MOresult.to_csv(filename)
print('<Random-Baseline> : result generated.')
R, ord = measure(ret_base_list[-1])
print(f'range: {R}, order: {ord}')