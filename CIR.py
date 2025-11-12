import numpy as np
import numpy as np

def atten(WE):
    MM, NN = WE.shape
    WE_tmp = np.zeros((MM, NN))
    
    # 주파수 이격량 - 신호세기 감쇄량 데이터 입력 (단위: kHz, dB)
    Freq = np.array([0.00, 758.43, 1516.85, 2275.28, 3033.71, 3792.13, 4550.56, 5308.99, 6067.42, 6825.84, 7584.27, 8342.70, 
                     9101.12, 9859.55, 10617.98, 11376.40, 12134.83, 12893.26, 13651.69, 14410.11, 15168.54, 15926.97, 
                     16685.39, 17443.82, 18202.25, 18960.67, 19719.10, 20477.53, 21235.96, 21994.38, 22752.81, 23511.24, 
                     24269.66, 25028.09, 25786.52, 26544.94, 27303.37, 28061.80, 28820.22, 29578.65, 30337.08, 31095.51, 
                     31853.93, 32612.36, 33370.79, 34129.21, 34887.64, 35646.07, 36404.49, 37162.92, 37921.35, 38679.78, 
                     39438.20, 40196.63, 40955.06, 41713.48, 42471.91, 43230.34, 43988.76, 44747.19, 45505.62, 46264.04, 
                     47022.47, 47780.90, 48539.33, 49297.75, 50056.18, 50814.61, 51573.03, 52331.46, 53089.89, 53848.31, 
                     54606.74, 55365.17, 56123.60, 56882.02, 57640.45, 58398.88, 59157.30, 59915.73, 60674.16, 61432.58, 
                     62191.01, 62949.44, 63707.87, 64466.29, 65224.72, 65983.15, 66741.57])
    
    Mask = np.array([0, 0.06, 0.82, 2.05, 4.16, 6.79, 10.57, 23.67, 35.87, 37.31, 37.81, 38.32, 38.82, 39.33, 39.83, 40.34, 
                     40.84, 41.35, 41.86, 42.36, 42.87, 43.37, 43.88, 44.38, 44.89, 45.39, 45.90, 46.41, 46.91, 47.42, 
                     47.92, 48.43, 48.93, 49.44, 49.94, 50.45, 50.96, 51.46, 51.97, 52.47, 52.98, 53.49, 54.33, 55.33, 
                     56.65, 58.61, 61.06, 64.71, 80.24, 89.13, 89.75, 90.37, 90.99, 91.61, 92.24, 92.87, 93.51, 94.15, 
                     94.79, 95.44, 96.09, 96.75, 97.41, 98.08, 98.76, 99.44, 100.13, 100.83, 101.54, 102.26, 102.99, 
                     103.73, 104.48, 105.25, 106.03, 106.84, 107.67, 108.52, 109.40, 110.32, 111.29, 112.30, 113.39, 
                     114.56, 115.86, 117.34, 119.09, 121.36, 140.00])
    
    # 필요한 신호세기 감쇄량에 따른 필요 주파수 이격량 탐색
    for ii in range(MM):
        for jj in range(NN):
            tmp_list = np.where(Mask >= WE[ii, jj])[0]
            # breakpoint()
            # if tmp_list.size == 0:
            #     print(WE[ii,jj], ii, jj)
            tmp = tmp_list[0]
            if tmp > 0:
                tmp_val = (WE[ii, jj] - Mask[tmp - 1]) / (Mask[tmp] - Mask[tmp - 1])
                WE_tmp[ii, jj] = Freq[tmp - 1] + tmp_val * (Freq[tmp] - Freq[tmp - 1])
            else:
                WE_tmp[ii, jj] = Freq[0]
    
    # 주파수 이격량을 200kHz로 양자화 함
    WE_dist = np.ceil(WE_tmp / 200).astype(int)
    
    return WE_dist


# def pol_dumb(deg, antenna_pattern, gain_values=None):
# 	if antenna_pattern =='omni':
# 		return 4.91
# 	elif antenna_pattern == 'parabolic':
# 		phi_deg = int(deg*180/np.pi)%360
# 		return gain_values[phi_deg]

def pol_dumb(deg):
    if deg < np.pi / 6:
        gain = -deg
    elif deg < 5 * np.pi / 6:
        gain = -30
    elif deg < 0.95 * np.pi:
        gain = -40
    else:
        gain = -30
    return gain

def EIL_dumb(Input, links):
	N_link = len(links)
	WE = np.zeros((N_link, N_link))
	
	for ii in range(N_link):
		for jj in range(N_link):
			# 거리계산 (단위: km)
			d_sq = links[ii,4]
			d_sq = ((links[ii,0] - links[jj,2]) ** 2 + 
                    (links[ii,1] - links[jj,3]) ** 2)
			
			# ITU.P525에 따른 Path loss 계산
			if d_sq > 1:
				PL = 32.4 + 20 * np.log10(Input['f']) + 10 * np.log10(d_sq)
			else:
				PL = 32.4 + 20 * np.log10(Input['f'])
				# print('distance 0\n')
			
			# 송신, 수신단의 각도계산
			if links[jj,2] != links[ii,0]:
				tmp1 = (links[jj,3] - links[ii,1]) / (links[jj,2] - links[ii,0])
			else:
				tmp1 = np.nan

			if links[ii,2] != links[ii,0]:
				tmp2 = (links[ii,3] - links[ii,1]) / (links[ii,2] - links[ii,0])
			else:
				tmp2 = np.nan

			if links[jj,2] != links[jj,0]:
				tmp3 = (links[jj,3] - links[jj,1]) / (links[jj,2] - links[jj,0])
			else:
				tmp3 = np.nan
				
			
			# tan값에서 실제 각도 값으로 변환
			deg1 = np.arctan(tmp1) if not np.isnan(tmp1) else 0
			deg2 = np.arctan(tmp2) if not np.isnan(tmp2) else 0
			deg3 = np.arctan(tmp3) if not np.isnan(tmp3) else 0
			
			deg_t = (deg1 != 0) * (deg1 - deg2)
			deg_r = (deg1 != 0) * (deg1 - deg3)
			
			# 안테나 이득 값
			G = 58 + pol_dumb(deg_t) + pol_dumb(deg_r)
			
			# EIL 계산
			EIL_dumb_val = (Input['P'] + G - PL - Input['T'])
			
			# 0보다 작은 값의 EIL은 간섭이 없음을 뜻함
			WE[ii, jj] = max(0, EIL_dumb_val)
		
		# 자가 간섭은 없음
		WE[ii, ii] = 0
	
	return WE

# def EIL_dumb(Input, links, gain_values=None):
# 	N_link = len(links)
# 	WE = np.zeros((N_link, N_link))
	
# 	for ii in range(N_link):
# 		for jj in range(N_link):
# 			# 거리계산 (단위: km)
# 			d_sq = links[ii,4]
			
# 			# ITU.P525에 따른 Path loss 계산
# 			if d_sq > 1:
# 				PL = 32.4 + 20 * np.log10(Input['f']) + 10 * np.log10(d_sq)
# 			else:
# 				PL = 32.4 + 20 * np.log10(Input['f'])
# 				# print('distance 0\n')
			
# 			# 송신, 수신단의 각도계산
# 			if links[jj,2] != links[ii,0]:
# 				tmp1 = (links[jj,3] - links[ii,1]) / (links[jj,2] - links[ii,0])
# 			else:
# 				tmp1 = np.nan

# 			if links[ii,2] != links[ii,0]:
# 				tmp2 = (links[ii,3] - links[ii,1]) / (links[ii,2] - links[ii,0])
# 			else:
# 				tmp2 = np.nan

# 			if links[jj,2] != links[jj,0]:
# 				tmp3 = (links[jj,3] - links[jj,1]) / (links[jj,2] - links[jj,0])
# 			else:
# 				tmp3 = np.nan
				
			
# 			# tan값에서 실제 각도 값으로 변환
# 			deg1 = np.arctan(tmp1) if not np.isnan(tmp1) else 0
# 			deg2 = np.arctan(tmp2) if not np.isnan(tmp2) else 0
# 			deg3 = np.arctan(tmp3) if not np.isnan(tmp3) else 0
			
# 			deg_t = (deg1 != 0) * (deg1 - deg2)
# 			deg_r = (deg1 != 0) * (deg1 - deg3)
			
# 			# if links[ii,7]==1:
# 			# 	antenna_pattern = 'parabolic'
# 			# elif links[ii, 7]==0:
# 			# 	antenna_pattern = 'omni'
# 			antenna_pattern = 'parabolic'

# 			# 안테나 이득 값
# 			G = 58 + pol_dumb(deg_t, antenna_pattern, gain_values) + pol_dumb(deg_r, antenna_pattern, gain_values)
			
# 			# EIL 계산
# 			EIL_dumb_val = (Input['P'] + G - PL - Input['T'])
			
# 			# 0보다 작은 값의 EIL은 간섭이 없음을 뜻함
# 			WE[ii, jj] = max(0, EIL_dumb_val)
		
# 		# 자가 간섭은 없음
# 		WE[ii, ii] = 0
	
# 	return WE