# %%
import math
import numpy as np
import matplotlib.pyplot as plt
import csv

def param():
    para = dict(
        topUnitLevel = 1,
        bottomUnitLevel = 6,
        comm = {
            'distTL':50 # 임의값
        },
        AOR = [
            {'x':150,'y':100}, # 기반노드 (0)
            {'x':75,'y':50}, # 군단 (1)
            {'x':50,'y':25}, # 사단 (2)
            {'x':25,'y':15}, # 여단 (3)
            {'x':15,'y':10}, # 대대 (4)
            {'x':15,'y':10}, # 중대 (5)
            {'x':15,'y':10} # 소대 (6)
        ],
        nodeDist_min = 15, # 기반노드 간 최소 거리
        TrialCnt = 100 # 무한루프 방지
    )
    return para

def getDistance(posA, posB): # calculate distance between A and B
    # pos['x'], pos['y'] in km
    posDistance = math.sqrt( math.pow((posA['x'] - posB['x']),2) + math.pow((posA['y'] - posB['y']),2) )
    return posDistance

def chkDistance(parentPOS, POS, dist_min, dist_max):
    tmpDistance = getDistance(parentPOS, POS)
    if((tmpDistance > dist_min) & (tmpDistance < dist_max)):
        res = 1
    else :
        res = 0
    return res

def genRandomPos(region): # min,max 주고 위치(x,y) 뽑기
    POS = dict(
        x = np.random.uniform(low=region['x_min'],high=region['x_max']),
        y = np.random.uniform(low=region['y_min'],high=region['y_max'])
    )
    return POS

def getUnitType(unitLevel):
    # AOR: Area of Responsibility
    if (unitLevel == 0):
        unitType = "BaseNode" # 기반노드
    elif (unitLevel == 1):
        unitType = "Corps" # 군단
    elif (unitLevel == 2):
        unitType = "Division" # 사단
    elif (unitLevel == 3):
        unitType = "Brigade" # 여단
    elif (unitLevel == 4):
        unitType = "Battalion" # 대대
    elif (unitLevel == 5):
        unitType = "Company" # 중대
    elif (unitLevel == 6):
        unitType = "Platoon" # 소대
    else:
        unitType = "Not Valid"
    return unitType

def getTrunkOpt(): # Trunk 링크용 대역폭, 전송속도 뽑기 -> 기동형은 제원 정보 없음 ㅠ
    HCTRS_set = { # 임시로 HCTRS 정보 활용
        1:{
            'BW':14.5,
            'dataRate':45
        },
        2:{
            'BW':12,
            'dataRate':45
        },
        3:{
            'BW':6,
            'dataRate':16
        },
        4:{
            'BW':4.5,
            'dataRate':16
        },
        5:{
            'BW':4.5,
            'dataRate':4
        },
        6:{
            'BW':3,
            'dataRate':8
        },
        7:{
            'BW':0.2,
            'dataRate':0.064
        }
    }

    trunk_opt = HCTRS_set[np.random.randint(1,8)]
        
    return trunk_opt

def getAccessType(comAbility):
    if (comAbility == 1):
        comAbility = "Ground5G"
    else:
        comAbility = "Aero5G"
    return comAbility

def genUnit(id, parentID, level, maxSubUnit):
    # unit structure
    unit = dict(
        id = id, # unit ID
        level = level, # unit echelon level: 1(Corps) ~ 7(Squad)
        maxSubUnit = maxSubUnit, # max # of sub division unit
        type = getUnitType(level),
        pos = {'x':0, 'y':0},
        comAbility = getAccessType(np.random.randint(1,3)), # (1:지상5G, 2:공중5G)
        parentID = parentID,
        childID = [],
        childCount = 0
    )
    return unit

def genUnit_Trunk(id, parentID, level, maxSubUnit, nodetype):
    # unit structure
    unit = dict(
        id = id, # unit ID
        level = level, # unit echelon level: 1(Corps) ~ 7(Squad)
        maxSubUnit = maxSubUnit, # max # of sub division unit
        type = getUnitType(level),
        nodetype = nodetype,
        pos = {'x':0, 'y':0},
        comAbility = getAccessType(np.random.randint(1,3)), # (1:지상5G, 2:공중5G)
        trunk_opt = getTrunkOpt(),
        parentID = parentID,
        childID = [],
        childCount = 0,
        baseCount = 0
    )   
    return unit

def addUnitList(unitList, unit):
    unitList['n'] = unitList['n'] + 1
    unitList['unit_list'].append(unit)
    
    # add child id on parent list record
    if(unit['level'] == 0): # 기반 노드는 부모 없음
        None
    elif(unit['id'] > 1): # if it is not the top level echolone
        unitList['unit_list'][unit['parentID']-1]['childID'].append(unit['id']) # set child node id
        unitList['unit_list'][unit['parentID']-1]['childCount'] = unitList['unit_list'][unit['parentID']-1]['childCount'] + 1 # set child count'
    return unitList

# %%
def getCandidateRegion(currentLevel, parentChildCnt, parentPos, para):
    outerAOR = para['AOR'][para['topUnitLevel']-1] # 상위 제대 AOR
    parentAOR = para['AOR'][currentLevel-1]
    # if(currentLevel <= 3):
    #     parentAOR = outerAOR

    # regionVar = 0.3

    rngX = parentAOR['x']
    rngY = parentAOR['y']

    region = dict( # return할 범위: 이 안에 자식 노드 생성
        x_min=0,
        x_max=0,
        y_min=0,
        y_max=0
    )

    posX = parentPos['x']
    posY = parentPos['y']

    # Division ~ Brigade
    if(currentLevel <= 3):
        # left top
        if(parentChildCnt == 1):
            region['x_min'] = posX - rngX/2
            region['x_max'] = posX - rngX/6

            region['y_min'] = posY + rngY/2*0.6
            region['y_max'] = posY + rngY/2

        # center bottom
        elif(parentChildCnt == 2):
            region['x_min'] = posX - rngX/6
            region['x_max'] = posX + rngX/6
            region['y_min'] = posY - rngY/6
            region['y_max'] = posY + rngY/2*0.6

            # region['x_min'] = posX - rngX/6*0.2
            # region['x_max'] = posX + rngX/6*0.2
            # region['y_min'] = posY + rngY/2*0.3
            # region['y_max'] = posY + rngY/2*0.6

        # right top
        else:        
            region['x_min'] = posX + rngX/6
            region['x_max'] = posX + rngX/2

            region['y_min'] = posY + rngY/2*0.6
            region['y_max'] = posY + rngY/2

    else: # 대대 이하
        region['x_min'] = posX - rngX/2
        region['x_max'] = posX + rngX/2
        region['y_min'] = posY - rngY/2
        region['y_max'] = posY + rngY/2
        
    # exceptional handling for top level echelone outer region...
    if(region['x_min'] < 0):
        region['x_min'] = 0

    if(region['x_max']> outerAOR['x']):
        region['x_max'] = outerAOR['x']

    if(region['y_min'] < 0):
        region['y_min'] = 0

    if(region['y_max'] > outerAOR['y']):
        region['y_max'] = outerAOR['y']

    return region

def findNextUnit(unitList): # 붙을 상위 제대 찾기 (기반노드 X)
    for i in range(unitList['n']):
        if(unitList['unit_list'][i]['childCount'] < unitList['unit_list'][i]['maxSubUnit']):
            parentID = unitList['unit_list'][i]['id']
            parentLevel = unitList['unit_list'][i]['level']
            parentPOS = unitList['unit_list'][i]['pos']
            parentChildCnt = unitList['unit_list'][i]['childCount'] + 1
            break
    return parentID, parentLevel, parentPOS, parentChildCnt

def deployCombatUnit(para):
    unitList = dict(
        n = 0,
        nBaseNode = 0,
        nCombat = 0,
        unit_list = []
    )

    id = unitList['n'] + 1
    topLevel = para['topUnitLevel']
    AOR = para['AOR'][topLevel-1]
    parentID = 0 # 최상위제대 <-> 기반노드는 나중에 다른 함수로 붙임
    topPos = dict(
        x = AOR['x']/2,
        y = AOR['y']/6
    )

    # 최상위제대 생성
    if(para['topUnitLevel'] < 4): # 군단(1), 사단(2), 여단(3)
        unit = genUnit_Trunk(id, parentID, topLevel, 3, "TL")
    else:
        unit = genUnit(id, parentID, topLevel, 3) # id, parentID, level(최상위제대), maxSubUnit
    unit['pos'] = topPos
    unitList = addUnitList(unitList, unit)

    id = id + 1
    # generate Division(사단,2) ~ Brigade(여단,3) %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    while(1):
        parentID, parentLevel, parentPOS, parentChildCnt = findNextUnit(unitList)
        currentLevel = parentLevel + 1

        if(parentLevel >= para['bottomUnitLevel']):
            break
        if(currentLevel >= 4):
            break
        region = getCandidateRegion(currentLevel, parentChildCnt, parentPOS, para)
        dist_max = para['comm']['distTL'] # 기반노드에 붙는 건 전송장비 통달거리 적용

        tmpPOS = genRandomPos(region)

        unit = genUnit_Trunk(id, parentID, currentLevel, 3, "TL")
        unit['pos'] = tmpPOS
        unitList = addUnitList(unitList, unit)
        id = id + 1


    # generate below brigade(여단,3)
    while(1):
        # find next unit
        parentID, parentLevel, parentPOS, parentChildCnt = findNextUnit(unitList)
        if(parentLevel >= para['bottomUnitLevel']):
            break

        currentLevel = parentLevel + 1

        # generate unit
        unit = genUnit(id, parentID, currentLevel, 3) # 대대 이하부터는 Trunk 링크 없음
        id = id + 1

        # set unit position
        region = getCandidateRegion(currentLevel, parentChildCnt, parentPOS, para)
        if(currentLevel == 3): # 여단-대대 전송장비
            dist_max = para['comm']['distTL']
        else: # TICN: 백홀 링크(IAB) 통달거리(5), 기동형은 위성으로 붙어서 제한 없음
            dist_max = para['comm']['distTL'] # 임의값 입력
        
        dist_min = 0
        res = 0
        trialCnt = 0
        while(res == 0):
            tmpPOS = genRandomPos(region)
            res = chkDistance(parentPOS, tmpPOS, dist_min, dist_max)
            trialCnt = trialCnt + 1
            if(trialCnt > para['TrialCnt']): # 상위 노드랑 멀면 실패
                print(id, "error: 상위 노드랑 너무 멀어서 생성 실패")
                return unitList
            
        unit['pos'] = tmpPOS

        # add unit list
        unitList = addUnitList(unitList, unit)

    unitList['nCombat'] = unitList['n']

    return unitList

# %%
def deployBaseNode(para, unitList): # 기반노드 배치
    AOR = {'x':150,'y':40} # 기반노드 (0)

    id = unitList['n']+1
    unit = genUnit_Trunk(id, 0, 0, 8, "TL") # id, parentID(없음), level(기반노드), maxSubUnit, nodetype
    unit['pos'] = genRandomPos(dict(
        x_min = AOR['x']*0.05,
        x_max = AOR['x']*0.25,
        y_min = AOR['y']*0.1,
        y_max = AOR['y']*0.9
    ))
    unitList = addUnitList(unitList, unit)
    id = id + 1

    while(1): 
        pos = genRandomPos(dict(
            x_min = unit['pos']['x'] + para['nodeDist_min'],
            x_max = unit['pos']['x'] + para['comm']['distTL'],
            y_min = AOR['y']*0.1,
            y_max = AOR['y']*0.9
        ))
        if(pos['x'] > 150): break # x_max => 150 닿을 때까지 거리 32km 이내로 점 찍기
        if(chkDistance(unit['pos'],pos, para['nodeDist_min'], para['comm']['distTL'])):
            unit = genUnit_Trunk(id, 0, 0, 8, "TL")
            unit['pos'] = pos
            unitList = addUnitList(unitList, unit)
            
            # 기반노드끼리 잇기
            unitList['unit_list'][id-1]['baseCount'] = unitList['unit_list'][id-1]['baseCount'] + 1
            unitList['unit_list'][id-1]['childID'].append(id-1)

            unitList['unit_list'][id-2]['baseCount'] = unitList['unit_list'][id-2]['baseCount'] + 1
            unitList['unit_list'][id-2]['childID'].append(id)

            id = id + 1

    unitList['nBaseNode'] = unitList['n'] - unitList['nCombat']

    return unitList

def findParentNode(unitList, para): # 군단,사단,여단 <-> 기반노드 붙이기
    for i in range(unitList['n'] - unitList['nBaseNode']): # 붙을 노드
        parentID = -1
        dist_min = 150
        if(unitList['unit_list'][i]['level'] > 3):
            break
        pos = unitList['unit_list'][i]['pos']
        for j in range(unitList['n'] - unitList['nBaseNode'], unitList['n']): # 기반노드
            if(unitList['unit_list'][j]['childCount'] >= 4): # 기반노드에는 최대 4개 붙음
                continue
            bpos = unitList['unit_list'][j]['pos'] # 기반노드 위치
            tmpDist = getDistance(bpos, pos)

            if(tmpDist < para['comm']['distTL']): # 통달거리 이내
                if(tmpDist < dist_min): # 가장 가까운 기반노드 찾기
                    parentID = j + 1
                    dist_min = tmpDist
        
        if(parentID < 0): # 붙을 기반 노드가 없을 때 기반노드 새로 생성
            id = unitList['n']+1
            trialCnt = 0
            while(chkDistance(pos,bpos, 5, para['comm']['distTL']) == 0):
                bpos = genRandomPos(dict(
                    x_min = max(pos['x']-para['nodeDist_min'],0),
                    x_max = min(pos['x']+para['nodeDist_min'],150),
                    y_min = max(5, pos['y']-para['comm']['distTL']),
                    y_max = min(pos['y'], 36)
                ))

                trialCnt = trialCnt + 1
                if(trialCnt > para['TrialCnt']):
                    print(i+1, "error: 제대가 붙을 기반 노드 없음")
                    return unitList

            unit = genUnit_Trunk(id, 0, 0, 8, "TL")
            unit['pos'] = bpos
            unitList = addUnitList(unitList, unit)
            parentID = id

            # 다른 기반 노드랑 잇기
            res = 0
            for k in range(unitList['nCombat'], unitList['n']-1):
                if(unitList['unit_list'][k]['baseCount'] < 4): # 기반노드에는 최대 8개 붙음
                    if(chkDistance(unitList['unit_list'][k]['pos'],bpos, 0, para['comm']['distTL'])):
                        unitList['unit_list'][k]['baseCount'] = unitList['unit_list'][k]['baseCount'] + 1
                        unitList['unit_list'][k]['childID'].append(id)

                        unitList['unit_list'][id-1]['baseCount'] = unitList['unit_list'][id-1]['baseCount'] + 1
                        unitList['unit_list'][id-1]['childID'].append(k+1)
                        res = 1
            if(res == 0):
                print(id, "error: 새로 생성한 기반노드가 다른 기반노드와 연결 실패")

        #기반노드랑 붙이기
        # 상위제대 차일드 없애기
        if(unitList['unit_list'][i]['level'] > 1):
            unitList['unit_list'][unitList['unit_list'][i]['parentID']-1]['childCount'] = unitList['unit_list'][unitList['unit_list'][i]['parentID']-1]['childCount']-1
            unitList['unit_list'][unitList['unit_list'][i]['parentID']-1]['childID'].remove(i+1)
        
        # 기반노드로 부모 바꾸기
        unitList['unit_list'][i]['parentID'] = parentID

        # 기반노드에 자식 붙이기
        unitList['unit_list'][parentID-1]['childCount'] = unitList['unit_list'][parentID-1]['childCount'] + 1
        unitList['unit_list'][parentID-1]['childID'].append(i+1)

    unitList['nBaseNode'] = unitList['n'] - unitList['nCombat']

    return unitList

# %%
def plotUnit(para, unitList):
    node_list = []

    for i in range(8):
        node_list.append([])
        for j in range(2):
            node_list[i].append([])

    for i in range(unitList['n']):
        for j in range(8): # 제대 별로 출력
            if(unitList['unit_list'][i]['level'] == j):
                node_list[j][0].append(unitList['unit_list'][i]['pos']['x'])
                node_list[j][1].append(unitList['unit_list'][i]['pos']['y'])

    plt.xlim(0, para['AOR'][para['topUnitLevel']-1]['x']) # x축 최상위제대 기준으로 지정
    plt.ylim(0, para['AOR'][para['topUnitLevel']-1]['y']) # y축 최상위제대 기준으로 지정

    if(para['topUnitLevel'] < 4):
        plt.scatter(node_list[0][0],node_list[0][1], alpha = 0.4, s=(8)*10, label= getUnitType(0)) # 기반노드 그리기
    for i in range(para['topUnitLevel'],para['bottomUnitLevel']+1):
        plt.scatter(node_list[i][0],node_list[i][1], alpha = 0.4, s=(8-i)*10, label= getUnitType(i))
    
# 링크 그리기
    link_list_x = []
    link_list_y = []

    for i in range(unitList['n']-unitList['nBaseNode']):
        for j in range(len(unitList['unit_list'][i]['childID'])): # 붙어 있는 애들만큼 선 그리기
            temp_linewidth=(8-unitList['unit_list'][i]['level'])*0.1
            link_list_x.append(unitList['unit_list'][i]['pos']['x'])
            link_list_x.append(unitList['unit_list'][unitList['unit_list'][i]['childID'][j]-1]['pos']['x'])
            link_list_y.append(unitList['unit_list'][i]['pos']['y'])
            link_list_y.append(unitList['unit_list'][unitList['unit_list'][i]['childID'][j]-1]['pos']['y'])
            plt.plot(link_list_x,link_list_y, color='black',linewidth=temp_linewidth)
            link_list_x.clear()
            link_list_y.clear()

    # 기반노드 링크 잇기
    for i in range(unitList['n'] - unitList['nBaseNode'], unitList['n']):
        for j in range(len(unitList['unit_list'][i]['childID'])): # 붙어 있는 애들만큼 선 그리기
            temp_linewidth=(8-unitList['unit_list'][i]['level'])*0.1
            link_list_x.append(unitList['unit_list'][i]['pos']['x'])
            link_list_x.append(unitList['unit_list'][unitList['unit_list'][i]['childID'][j]-1]['pos']['x'])
            link_list_y.append(unitList['unit_list'][i]['pos']['y'])
            link_list_y.append(unitList['unit_list'][unitList['unit_list'][i]['childID'][j]-1]['pos']['y'])
            plt.plot(link_list_x,link_list_y, color='black',linewidth=temp_linewidth)
            link_list_x.clear()
            link_list_y.clear()

# plot x[node1 x 좌표, node2 x 좌표],y[node1 y좌표, node2 y 좌표]
    plt.grid(True)
    plt.legend()

# %%
def get_topology(unitList): # 엑셀 추출 코드
    with open("output_otm.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "level", "maxSubUnit","type", "nodetype","trunk_opt","comAbility",'parentID', 'childCount', 'baseCount', 'childID', 'pos'])
        writer.writeheader()
        writer.writerows(unitList['unit_list'])

# %%
para = param()

# deploy combat units
unitList = deployCombatUnit(para)
# deploy baseNode
unitList = deployBaseNode(para, unitList)
# # 상위 제대 기반 노드에 붙이기
unitList = findParentNode(unitList, para)

plotUnit(para, unitList)
get_topology(unitList)

plt.show()
