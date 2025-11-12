from checkresult import*
import pandas as pd
import numpy as np

# Graph Data 가져오기 
datalist = []
num_trained_graph = 100
num_episodes = 1

Num_node = 0
for i in range(1,num_trained_graph+1):
	files = f'ticn_cir_dist/cir_dist{i}.csv'
	datas = GetData(files, yes_header=True, show=False)
	datalist.append(datas.data)
	Num_node += datas.num_nodes

# check fail/success
G = datalist
print(f'NUMBER OF EDGEs : {G[0].edge_index.size(1)/2}') 
print(f'NUMBER OF AVERAGE NODES : {Num_node/num_trained_graph}')


####################################
# Graph Assignment Result
####################################
filepath = 'greedy_baseline.csv'

results = pd.read_csv(filepath, header=None)
results = results.iloc[1:,1:].values

# results = results.T

Success = np.zeros((num_trained_graph, num_episodes))
for index, result in enumerate(results):
	b = index % num_trained_graph
	a = index // num_trained_graph
	check, failed_edges = checkresult(G[b], result)
	if len(failed_edges) == 0:
		# print(f'for {index} th graph : is communication interference_free? -> Yes. Success')
		Success[b,a] = 1
	else :
		print(f'for {index} th graph : is communication interference-free? -> {check} failed')
  
	# outputfile=f'result{index}.png'
	# draw_graph_with_frequencies(G[0], predicted_colors=result,show=True, output_file=outputfile)


num_training_graph = num_trained_graph
num_episodes = num_episodes
num_tot_graphs = results.shape[0]
print(type(results))
print(f'result for {num_training_graph} graphs * episode {num_episodes} => Total__{num_tot_graphs}__ Graphs')

### R, Ord, and Averages of the Result ###
R, Ord, avg_R, avg_Ord = avg_result(num_tot_graphs, num_trained_graph, num_episodes, results)
# print('R', R[0], 'Ord', Ord[0], R.shape)
print(f'Avg Range:{avg_R}, Avg Order:{avg_Ord}')

for i in range(len(R)):
	print(f'Graph{i} minimum span, order : {min(R[i])}, {min(Ord[i])}')

### Print Only Successed Results ###
SuccResult = []
num_success = 0
for i in range (num_tot_graphs):
	b = i % num_trained_graph
	a = i // num_trained_graph
	if Success[b,a] == 1 : 
		SuccResult.append(results[i])
		num_success += 1
	else :
		SuccResult.append([0])

# s_R, s_Ord = [], []
# for i, result in enumerate(SuccResult):
#	R, Ord = measure(result)
#	s_R.append(R)
#	s_Ord.append(Ord)
print(f'Successed results {num_success} out of {num_tot_graphs}')
s_R, s_Ord, s_avgR, s_avgOrd = avg_result(num_success, num_trained_graph, num_episodes, SuccResult)

print(min(s_R), s_Ord[np.where(min(s_R))])
# print(s_R, s_Ord)
print(f'"{filepath}": Avg Range: {s_avgR}, Avg Order: {s_avgOrd}')