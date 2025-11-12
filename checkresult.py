import numpy as np
import torch
import pickle
import networkx as nx
import pandas as pd
import os
import matplotlib.pyplot as plt
from torch_geometric.utils import from_networkx

class GetData:
	def __init__(self, filename, yes_header, show=False):
		# 데이터가 이미 저장되어 있는지 확인하고 로드하거나 새로 생성
		self.data, self.num_nodes = self.load_or_create_graph(filename, yes_header)
		if show:
			self.draw_graph()

	def load_or_create_graph(self, filename, yes_header):
		# pickle 파일 이름 (csv 파일명에 기반하여 생성)
		pickle_file = filename.replace('.csv', '.pkl')
		
		if os.path.exists(pickle_file):
			# 이미 변환된 데이터가 있으면 불러오기
			with open(pickle_file, 'rb') as f:
				data, num_nodes = pickle.load(f)
			# print(f'로드 완료: {pickle_file}')
		else:
			# 변환된 데이터가 없으면 새로 생성하고 저장
			G, num_nodes = self.getGraphDataSet(filename, yes_header)
			data = self.convert_to_pyg_data(G)
			with open(pickle_file, 'wb') as f:
				pickle.dump((data, num_nodes), f)
			print(f'변환 완료 및 저장됨: {pickle_file}')
		
		return data, num_nodes

	def getGraphDataSet(self, filename, yes_header):
		cir_df = pd.read_csv(filename, header=None)
		if yes_header:
			cir_data = cir_df.iloc[1:,1:].values
		else:
			cir_data = cir_df.values

		G = nx.Graph()
		num_nodes = cir_data.shape[0]
		print(f'{filename}| 노드 개수: {num_nodes}')

		G.add_nodes_from(range(num_nodes))
		for i in range(num_nodes):
			for j in range(i + 1, num_nodes):  # 중복된 엣지를 피함
				distance = cir_data[i, j]
				if distance > 0:  # 0은 연결이 없음을 의미한다고 가정
					G.add_edge(i, j, weight=distance)
		return G, num_nodes

	def convert_to_pyg_data(self, G):
		for u, v, data in G.edges(data=True):
			data['edge_weight'] = data.get('weight', 1.0)
		data = from_networkx(G)
		if 'edge_weight' in data:
			data.edge_attr = data.edge_weight.unsqueeze(1).float()
		else:
			data.edge_attr = torch.ones((data.edge_index.size(1), 1), dtype=torch.float)
		return data

	def draw_graph(self):
		pos = nx.spring_layout(self.G)
		nx.draw(self.G, pos, with_labels=True)
		labels = nx.get_edge_attributes(self.G, 'weight')
		nx.draw_networkx_edge_labels(self.G, pos, edge_labels=labels)
		
		plt.show()


def measure(ret):
	freq = np.unique(ret)
	freq = freq[~np.isnan(freq)]
	R = 0.20 * (freq[-1] - freq[0]+1)
	Ord = np.size(freq,0)
	
	# print(f'Frequency Span:{R:.2f}\nFrequency Order:{Ord}')
	return R, Ord


def avg_result(num_tot_graphs, num_trained_graph, num_episodes, results):
	R, Ord = np.zeros((num_trained_graph, num_episodes)), np.zeros((num_trained_graph, num_episodes))
	tot_R, tot_Ord = 0, 0

	for i, result in enumerate(results):
		# breakpoint()
		b = i % num_trained_graph
		a = i //num_trained_graph
		if isinstance(result, np.ndarray) and result.shape[0] > 1:
			R[b,a], Ord[b,a] = measure(result)
			if not np.isnan(R[b,a]):
				tot_R += R[b,a]
				tot_Ord += Ord[b,a]
		else:
			R[b,a], Ord[b,a] = np.nan, np.nan
  
	return R, Ord, tot_R/num_tot_graphs, tot_Ord/num_tot_graphs

def apply_algorithm(algorithm, N_freq, data, *args):
	ret = []
	R_list, Ord_list = [], []
	for cir in data:
		N_link = len(cir)
		current_assignment = np.zeros(N_link, dtype=int)
		result = algorithm(cir, N_freq, current_assignment, *args)
		ret.append(result)
		# R, Ord = measure(ret)
		# R_list.append(R)
		# Ord_list.append(Ord)
  
	return ret # R_list, Ord_list

def checkresult(data, predicted_colors):
	# PyTorch Geometric의 Data 객체에서 edge_index와 edge_weight 사용
	edge_index = data.edge_index
	edge_weight = data.weight if hasattr(data, 'weight') else torch.ones(edge_index.size(1))

	failed_edges = []
	i = 0
	for idx in range(edge_index.size(1)):  # 엣지 수만큼 반복
		u = edge_index[0, idx].item()  # 엣지 시작 노드
		v = edge_index[1, idx].item()  # 엣지 끝 노드
		weight = edge_weight[idx].item()  # 엣지 가중치
		
		freq_diff = abs(predicted_colors[u] - predicted_colors[v])

		if freq_diff < weight:  # 가중치보다 차이가 작으면 통신 실패로 간주
			# print(f'failed communication {i}: node {u} - node {v} : {freq_diff} at interference {weight}')
			failed_edges.append((u, v, freq_diff, weight))
		i += 1

	result = len(failed_edges)   # 실패한 엣지가 없으면 통신 성공
	return result, failed_edges

def torch_check(data, predicted_colors):
	# Convert predicted_colors from numpy array to PyTorch tensor if necessary

	predicted_colors = torch.tensor(predicted_colors)

	edge_index = data.edge_index
	# edge_weight = data.edge_attr.view(-1) if hasattr(data, 'edge_attr') else torch.ones(edge_index.size(1))
	edge_weight = data.weight.view(-1) if hasattr(data, 'weight') else torch.ones(edge_index.size(1))

	# Gather colors for both ends of each edge
	u_colors = predicted_colors[edge_index[0]]
	v_colors = predicted_colors[edge_index[1]]

	# Compute frequency differences
	freq_diff = torch.abs(u_colors - v_colors)

	# Check if frequency difference is less than edge weights (interference condition)
	failed_mask = freq_diff < edge_weight
	failed_edges = torch.nonzero(failed_mask, as_tuple=False)

	# Collect failed edge information
	failed_edge_details = [
		(edge_index[0][i].item(), edge_index[1][i].item(), freq_diff[i].item(), edge_weight[i].item())
		for i in failed_edges
	]

	return failed_edges.size(0), failed_edge_details  # Return number of failed edges and the details