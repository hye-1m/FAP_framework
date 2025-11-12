import pandas as pd
import ast
import numpy as np
import random
import csv, math, ast
from CIR import*
from Greedy import*


def links_data(input_csv, outputfile):
	### links_data: [x1,y1,x2,y2,distance,parentID,parent_level,childID,child_level,trunk]
	df = pd.read_csv(input_csv)
	nodes = {}

	for _, row in df.iterrows():
		uid = int(row["id"])
		pos = ast.literal_eval(row["pos"]) if isinstance(row["pos"], str) else {"x":0, "y":0}
		child_ids = ast.literal_eval(row["childID"]) if isinstance(row["childID"], str) else []
		nodes[uid] = {
			"id": uid,
			"level": int(row["level"]),
			"nodetype": row.get("nodetype", ""),
			"x": float(pos["x"]),
			"y": float(pos["y"]),
			"children": child_ids,
		}

	# get link
	link_rows = []

	for pid in sorted(nodes.keys()):
		parent = nodes[pid]
		for cid in parent["children"]:

			child = nodes[cid]
			x1, y1 = parent["x"], parent["y"]
			x2, y2 = child["x"], child["y"]
			# distance = math.hypot(x2 - x1, y2 - y1)

			# nodetype이 'TL'이면 trunk=1
			trunk = 1 if (parent["nodetype"] == "TL" or child["nodetype"] == "TL") else 0

			link_rows.append(
				[parent['x'], parent['y'],child['x'], child['y'], math.hypot(x2 -x1, y2-y1), pid, parent['level'],cid, child['level'], trunk]
			)

	out_df = pd.DataFrame(link_rows, columns=[
		"x1","y1","x2","y2","distance",
		"parentID","parent_level","childID","child_level","trunk"
	])
	out_df.to_csv(outputfile, index=False)
	print(f"Links in {input_csv} : {len(out_df)} saved → {outputfile}")
	
	return link_rows


### links data (graph)
all_links = []
for i in range (1, 101):
	links = links_data(f'topology_ticn/output_ticn{i}.csv', f'ticn_links/ticn_links{i}.csv')
	links = np.array(links)
	all_links.append(links)

### NFD calculation ###
Input = {
	'f': 7000,  # frequency input - fixed as the smallest
	'P': 30,    # Transmit power = 1W or 2W
	'T': -79.12,  # Receiver Threshold
	'LineLoss': 0
}

# gain_data = pd.read_csv('Parabolic.csv', delim_whitespace=True, skiprows=[1])
# gain_data = gain_data[['Theta', 'Phi']]
# gain = np.zeros(361)
# for index, row in gain_data.iterrows():
# 	angle = int(row['Theta'])
# 	gain[angle+180] = row['Phi'] # 각도 범위 0~360 로 변환

for i in range(1, 101):
	WE = EIL_dumb(Input, all_links[i-1])
	WE_dist = atten(WE)

	CIR = pd.DataFrame(WE)
	CIR.to_csv(f'ticn_cir/cir{i}.csv')
	CIR_dist = pd.DataFrame(WE_dist)
	CIR_dist.to_csv(f'ticn_cir_dist/cir_dist{i}.csv')

# apply algorithm

##########################################
# links = links_data('output_otm.csv', 'links.csv')
# links = np.array(links)

# WE = EIL_dumb(Input, links)
# WE_dist = atten(WE)

# CIR = pd.DataFrame(WE)
# CIR.to_csv('cir.csv')
# CIR_dist = pd.DataFrame(WE_dist)
# CIR_dist.to_csv('cir_dist.csv')