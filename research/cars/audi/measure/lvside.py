import sys; sys.path.insert(0,'/private/tmp/claude-501/s/322996098258/scratchpad/audi/tools')
from pnp import *
WH=(4961,3307); nan=float('nan')
obs={'nutF_L':(1551,2904),'nutR_L':(2511,2925),'tfB_L':(nan,3009),'tfT_L':(nan,2802),'trT_L':(nan,2818),'trB_L':(nan,3039),'rodTop':(1731,2743),'dome':(1766,2803),
'TC_LF':(2123,2697),'TC_LB':(2173,2697),'finT':(2501,2767),'E1_L':(2752,2752),'E3_L':(2751,2803),'redFT':(2168,2814),'redFB':(2143,2967)}
P['tfT_R']=[-770,0,705]
obs['tfT_R']=(nan,2792)
for k in ('E1_L','E3_L','redFT','redFB'): obs.pop(k)
c=solve(obs,WH,(9000,2500,1500),(0,1700,300),9000)
json.dump({'cam':c,'WH':WH,'file':'lv_134301.jpg'},open('/private/tmp/claude-501/s/322996098258/scratchpad/audi/cam_lvside.json','w'))
