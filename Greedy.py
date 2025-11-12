import numpy as np 
import pandas as pd
import random

def baseline_random(WE_dist, N_freq, curr_assignment):
	# random order, assignment
	
	N_link = curr_assignment.shape[0]
	order = np.random.permutation(N_link)

	for link in order:
		if curr_assignment[link] != 0:
			continue

		candidate = np.arange(1, N_freq+1)

		# 기존 할당과 WE_dist 제약 반영
		for j in range(N_link):
			if curr_assignment[j] == 0 or j == link:
				continue

			tmp_dist = max(WE_dist[j, link], WE_dist[link, j])
			if tmp_dist > 0:
				f = curr_assignment[j]  # 1 ~ N_freq
				lo = max(1, f - tmp_dist)
				hi = min(N_freq, f + tmp_dist - 1)
				# 파이썬 인덱스로 변환해서 invalid 처리
				candidate[lo-1:hi] = 2 * N_freq

		valid_freqs = np.where(candidate<= N_freq)[0] + 1  

		if len(valid_freqs) == 0:
			# 제약 신경 안 쓰고 완전 랜덤 (진짜 멍청한 baseline)
			curr_assignment[link] = np.random.randint(1, N_freq + 1)

		else:
			# 유효 집합 중 랜덤 선택
			curr_assignment[link] = np.random.choice(valid_freqs)

	return curr_assignment


def freq_assign_greedy(WE_dist, N_freq, curr_assignment):
	# N_freq = 40000 
	N_link = curr_assignment.shape[0]
	
	degree = np.sum(WE_dist > 0, axis=1)
	sum_we = np.sum(WE_dist, axis=1)
	
	while np.sum(curr_assignment == 0) > 0:
		Candidate = np.arange(1, N_freq + 1)
		
		unassigned = np.where(curr_assignment == 0)[0]
		
		list2 = unassigned[np.where(degree[unassigned] == np.max(degree[unassigned]))]
		
		list3 = list2[np.where(sum_we[list2] == np.max(sum_we[list2]))]
		
		turn = list3[0]
		
		set_freq = np.unique(curr_assignment)
		
		for ii in range(N_link):
			tmp_dist = max(WE_dist[ii, turn], WE_dist[turn, ii])
			if tmp_dist > 0 and curr_assignment[ii] != 0:
				Candidate[max(0, curr_assignment[ii] - tmp_dist): min(curr_assignment[ii] + tmp_dist - 1, N_freq)] = 2 * N_freq
		
		if np.sum(set_freq) == 0:
			curr_assignment[turn] = np.min(Candidate)
		else:
			freq_tmp = np.intersect1d(set_freq, Candidate)
			if freq_tmp.size == 0:
				curr_assignment[turn] = np.min(Candidate)
			else:
				curr_assignment[turn] = np.min(freq_tmp)
	
	return curr_assignment


def freq_assign_color_based(WE_dist, N_freq, curr_assignment, ratio):
	# N_freq = 40000
	
	# 통신링크의 개수
	N_link = curr_assignment.shape[0]
	
	# 양자화 된 필요 주파수 이격량
	# WE_dist = atten(WE)
	
	# 각 링크에 색깔을 배정 (색=1,2,3,4,...)
	Freq_00 = coloring(WE_dist, N_freq, np.zeros(N_link))
	
	# 주파수 배정, 미지정된 링크 수가 ratio보다 작아질 때까지
	# ratio=0이면 COG 알고리즘이 된다.
	while np.sum(curr_assignment == 0) > ratio:
		Candidate = np.arange(1, N_freq + 1)
		
		unassigned = np.where(curr_assignment == 0)[0]
		list2 = np.where(Freq_00[unassigned] == np.min(Freq_00[unassigned]))[0]
		turn = unassigned[list2]

		set_freq = np.unique(curr_assignment)

		for jj in range(len(turn)):
			this_link = turn[jj]
			Candidate = np.arange(1, N_freq + 1)  # 개별 링크마다 새로 초기화

			for ii in range(N_link):
				tmp_dist = max(WE_dist[ii, this_link], WE_dist[this_link, ii])
				if tmp_dist > 0 and curr_assignment[ii] != 0:
					# 유효하지 않은 주파수 후보를 제거 (큰 수로 마킹)
					Candidate[max(0, curr_assignment[ii] - tmp_dist):min(curr_assignment[ii] + tmp_dist - 1, N_freq)] = 2 * N_freq

			set_freq = np.unique(curr_assignment)

			if len(np.nonzero(set_freq)[0]) == 0:
				curr_assignment[this_link] = np.min(Candidate)
			else:
				freq_tmp = np.intersect1d(set_freq, Candidate)
				if len(freq_tmp) == 0:
					curr_assignment[this_link] = np.min(Candidate)
				else:
					curr_assignment[this_link] = np.min(freq_tmp)

	return curr_assignment


def freq_assign_hybrid(WE_dist, curr_assignment, num_colorbased):
	N_link = curr_assignment.shape[0]
	
	tmp_freq = freq_assign_color_based(WE_dist, curr_assignment, N_link - num_colorbased)
	curr_assignment = freq_assign_greedy(WE_dist, tmp_freq)
	
	return curr_assignment 


def coloring(WE_dist, N_freq, curr_assignment):
	# N_freq = 40000
	N_link = curr_assignment.size
	
	degree = np.sum(WE_dist > 0, axis=1)
	sum_we = np.sum(WE_dist, axis=1)

	while np.sum(curr_assignment == 0) > 0:
		Candidate = np.arange(1, N_freq + 1)
		rem = np.sum(curr_assignment == 0)
		
		unassigned = np.where(curr_assignment == 0)[0]
		list2 = np.where(degree[unassigned] == np.max(degree[unassigned]))[0]
		list3 = np.where(sum_we[list2] == np.max(sum_we[list2]))[0]
		turn = unassigned[list2[list3[0]]]
		set_freq = np.unique(curr_assignment)
		
		for ii in range(N_link):
			tmp_dist = max(WE_dist[ii, turn], WE_dist[turn, ii])
			if tmp_dist > 0:
				if curr_assignment[ii] != 0:
					Candidate[max(0, int(curr_assignment[ii] - tmp_dist)):min(int(curr_assignment[ii] + tmp_dist)-1, N_freq)] = 2 * N_freq
		
		if np.count_nonzero(set_freq) == 0:
			curr_assignment[turn] = np.min(Candidate)
		else:
			freq_tmp = np.intersect1d(set_freq, Candidate)
			if freq_tmp.size == 0:
				curr_assignment[turn] = np.min(Candidate)
			else:
				curr_assignment[unassigned[list2[list3[0]]]] = np.min(freq_tmp)
	
	return curr_assignment


def apply_algorithm(algorithm, data, *args):
	ret = []
	R_list, Ord_list = [], []
	for cir in data:
		N_link = len(cir)
		current_assignment = np.zeros(N_link, dtype=int)
		result = algorithm(cir, current_assignment, *args)
		ret.append(result)
		# R, Ord = measure(ret)
		# R_list.append(R)
		# Ord_list.append(Ord)
  
	return ret # R_list, Ord_list

# if __name__ == "__main__":
# 	data = []
# 	for i in range(1,101):
# 		filepath = f'random_cir/random_cir{i}.csv'
# 		df = pd.read_csv(filepath, header=None)
# 		cir = df.iloc[1:, 1:].values
		
# 		data.append(cir)
# 	print(len(data))
 
# 	ret = []
# 	R_list, Ord_list = [], []
# 	for cir in data:
# 		N_link = len(cir)
# 		current_assignment = np.zeros(N_link, dtype=int)
# 		result = downgrade_freq_assign_greedy(cir, current_assignment)
# 		ret.append(result)
 
# 	result = pd.DataFrame(ret)
# 	result.to_csv('downgrade_greedy200.csv')
 