import pandas as pd
import ast
import math
from typing import Dict, Any, List
from topo_ticn import param, plotUnit
import matplotlib.pyplot as plt

# ---------- 1) CSV -> unitList 복원 ----------
def csv_to_unitlist(input_csv: str, reconstruct_children: bool = True) -> Dict[str, Any]:
    """
    CSV(columns):
      id,level,maxSubUnit,type,nodetype,trunk_opt,comAbility,parentID,childCount,baseCount,childID,pos
    Returns:
      unitList = {
        'n': int,
        'nBaseNode': int,      # CSV만으로는 확실치 않으므로 0으로 두고 필요 시 재계산
        'nCombat': int,        # 동일
        'unit_list': [unit dicts ...] (id 오름차순)
      }
    """
    df = pd.read_csv(input_csv).sort_values("id")

    def _parse_pos(s):
        if pd.isna(s): return {"x":0.0, "y":0.0}
        if isinstance(s, dict): return s
        try: return ast.literal_eval(s)
        except Exception: return {"x":0.0, "y":0.0}

    def _parse_list(s):
        if pd.isna(s): return []
        if isinstance(s, list): return s
        try:
            v = ast.literal_eval(s)
            return list(v) if isinstance(v, (list, tuple)) else []
        except Exception:
            return []

    def _parse_dict(s):
        if pd.isna(s): return {}
        if isinstance(s, dict): return s
        try:
            v = ast.literal_eval(s)
            return dict(v) if isinstance(v, dict) else {}
        except Exception:
            return {}

    units_by_id: Dict[int, Dict[str, Any]] = {}
    for _, row in df.iterrows():
        uid = int(row["id"])
        unit = {
            "id": uid,
            "level": int(row["level"]),
            "maxSubUnit": int(row["maxSubUnit"]),
            "type": str(row["type"]),
            "nodetype": ("" if pd.isna(row["nodetype"]) else str(row["nodetype"])),
            "pos": _parse_pos(row["pos"]),
            "comAbility": ("" if pd.isna(row["comAbility"]) else str(row["comAbility"])),
            "trunk_opt": _parse_dict(row["trunk_opt"]),
            "parentID": int(row["parentID"]) if not pd.isna(row["parentID"]) else 0,
            "childID": _parse_list(row["childID"]),
            "childCount": int(row["childCount"]) if not pd.isna(row["childCount"]) else 0,
            "baseCount": int(row["baseCount"]) if not pd.isna(row["baseCount"]) else 0,
        }
        # 좌표 보정(float)
        unit["pos"]["x"] = float(unit["pos"].get("x", 0.0))
        unit["pos"]["y"] = float(unit["pos"].get("y", 0.0))
        # childID 정수화
        unit["childID"] = [int(c) for c in unit["childID"]]
        units_by_id[uid] = unit

    # 필요시 parentID로 childID/childCount 재구성 (CSV 내 일관성 보장)
    if reconstruct_children:
        for u in units_by_id.values():
            u["childID"] = []
            u["childCount"] = 0
            u["baseCount"] = u.get("baseCount", 0)
        for uid, u in units_by_id.items():
            pid = u["parentID"]
            if pid in units_by_id and uid != pid:
                units_by_id[pid]["childID"].append(uid)
                units_by_id[pid]["childCount"] += 1

    # unit_list는 id 오름차순
    unit_list = [units_by_id[k] for k in sorted(units_by_id.keys())]
    unitList = {
        "n": len(unit_list),
        "nBaseNode": 0,  # 필요 시 규칙(예: level==0 카운트)으로 다시 세도 됨
        "nCombat": 0,    # 동일
        "unit_list": unit_list
    }
    return unitList

# ---------- 2) unitList -> 링크(DataFrame) 추출 (방향성 parent→child) ----------
def unitlist_to_links(unitList: Dict[str, Any],
                      trunk_by: str = "nodetype",
                      trunk_values: List[str] = ("HCTRS","LCTRS")) -> pd.DataFrame:
    """
    links 컬럼:
      x1,y1,x2,y2,distance,parentID,parent_level,childID,child_level,trunk
    trunk 규칙:
      - trunk_by="nodetype": parent/child nodetype 중 하나가 trunk_values에 속하면 trunk=1
      - trunk_by="level": parent.level<=3 (Corps/Division/Brigade) 등이면 trunk=1 같은 규칙으로 바꿔 쓸 수 있음
    """
    nodes = {u["id"]: u for u in unitList["unit_list"]}
    rows = []
    for parent in unitList["unit_list"]:
        pid = parent["id"]
        for cid in parent["childID"]:
            if cid not in nodes:
                # 데이터 불일치 시 건너뛰기
                continue
            child = nodes[cid]
            x1, y1 = parent["pos"]["x"], parent["pos"]["y"]
            x2, y2 = child["pos"]["x"], child["pos"]["y"]
            dist = math.hypot(x2 - x1, y2 - y1)

            # trunk 판정
            if trunk_by == "nodetype":
                p_nt = (parent.get("nodetype") or "").upper()
                c_nt = (child.get("nodetype") or "").upper()
                trunk = 1 if (p_nt in [v.upper() for v in trunk_values] or
                              c_nt in [v.upper() for v in trunk_values]) else 0
            elif trunk_by == "level":
                trunk = 1 if parent["level"] <= 3 else 0
            else:
                trunk = 0

            rows.append({
                "x1": x1, "y1": y1, "x2": x2, "y2": y2, "distance": dist,
                "parentID": pid, "parent_level": parent["level"],
                "childID": cid, "child_level": child["level"],
                "trunk": trunk
            })
    return pd.DataFrame(rows, columns=[
        "x1","y1","x2","y2","distance","parentID","parent_level","childID","child_level","trunk"
    ])

# ---------- 3) 예시 사용 ----------
ul = csv_to_unitlist("topology_ticn/output_ticn1.csv", reconstruct_children=True)
para = param()
plotUnit(para, ul)
plt.show()
# links_df = unitlist_to_links(ul, trunk_by="nodetype", trunk_values=("HCTRS","LCTRS"))
# links_df.to_csv("links_from_output_ticn1.csv", index=False)
