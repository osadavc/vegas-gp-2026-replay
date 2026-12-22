import json
F='/Users/osadavc/Documents/Projects/randoms/f1-explore/research/cars/alpine/spec.json'; s=json.load(open(F))
T10,T43='video_quali_gasly_tcam','video_quali_colapinto_tcam'; FT='vegas_fri_gasly_front_tele'; C3='vegas_thu_gasly_front34_close'; SR='vegas_thu_gasly_side_right'; SL='qatar_fri_gasly_side_left'
s['cockpit']['opening']={'value':{'x_front':944,'x_rear':1700,'half_width':[[952,180],[1023,184],[1120,166],[1240,161],[1430,162],[1700,168]],'rim_z':[[944,674],[1180,672],[1430,662]],'headrest_top_z':742},'tag':'scaled','tol_mm':15,'note':'front end and width fitted to both T-camera pictures; the rear end is hidden by the helmet and follows the regulation template','photos':[T10,T43]}
s['halo']['top_blade']={'value':{'front_lip_z':[[0,895],[97,893],[195,887],[245,879],[279,864]],'hoop_top_in_front_z':[[0,884],[97,880],[195,867],[279,850]],'ends_x':[1318,1362],'note':'raised strip over the hoop: pink upper side with eni and MSC, black front lip about 11 to 20 mm high'},'tag':'scaled','tol_mm':8,'photos':[FT,C3,T10,T43]}
s['halo']['inner_crease']={'value':'light line on the bare inner face, z 845 at x 1100, 844 at x 1300, 798 at x 1385; sponsors sit on the black band below it','tag':'scaled','tol_mm':8,'photos':[T10,T43]}
s['mirrors']['body']={'value':{'x':[985,1050],'y':[488,680],'z':[668,743],'swept_back_outboard':100},'tag':'scaled','tol_mm':12,'note':'rounded box, bare carbon, small light in the front face near the outer end','photos':[FT,C3,T10,T43]}
s['mirrors']['inboard_stay']={'value':{'y':[188,524],'z':[676,708],'chord':64,'note':'flat carbon stay: THE VENETIAN RESORT LAS VEGAS on top, RS TURBO 3E on the front edge'},'tag':'scaled','tol_mm':10,'photos':[FT,T10,T43]}
s['airbox']['tcam_lens']={'value':{'x':1904,'y':104,'z':1098,'pitch_deg':-18.7,'yaw_deg':-.9,'fov_v_deg':51.2},'tag':'scaled','tol_mm':8,'note':'solved from the median of many T-camera stills of both cars; the lens sits on the left end of the bar','photos':[T10,T43]}
s['nose']['aerial']['value'].update(x=674,z_top=922); s['nose']['aerial']['tol_mm']=20
s['front_wing']['endplate']={'value':{'front_edge_xyz':[[-1024,663,141],[-1015,651,189],[-996,621,235],[-967,608,259],[-931,599,286],[-882,595,314],[-833,592,341],[-757,592,373],[-640,606,394],[-578,630,378],[-546,648,362]],'rear_edge_xz':[[-404,100],[-412,154],[-437,214],[-458,285],[-468,367]],'rear_edge_y':[[100,680],[150,652],[194,647],[272,666],[315,671],[367,664]],'lip':'dark, rolled inwards, 9 to 21 mm wide'},'tag':'scaled','tol_mm':8,'note':'S-shaped front edge, triangulated from the front telephoto and the side photo','photos':[SR,FT]}
s['front_wing']['pylons']={'value':{'y':[92,126],'z':[100,214],'thick':13,'note':'thin J-shaped hangers; x -1172 to -1000 is by eye'},'tag':'scaled','tol_mm':10,'photos':[FT]}
s['rear_wing']['endplate']['value']['front_edge_y']=[[914,568],[896,555],[872,550],[851,547],[828,550],[804,557],[776,559],[756,556],[736,549],[721,543],[641,484],[609,461]]; s['rear_wing']['endplate']['photos']=[SR,'vegas_fri_gasly_rear',FT]
s['rear_wing']['corner_brackets']={'value':{'inner_edge_yz':[[531,927],[529,908],[520,893],[503,880],[478,866]],'note':'dark fillet between mainplane, flap and endplate, with white ring stickers'},'tag':'scaled','tol_mm':8,'photos':[FT]}
s['wheels']['front']['value']='dark carbon disc; TWO printed rings: outer radius 157 to 193, inner radius 99 to 138'; s['wheels']['rear']['value']='open wheel with about 7 split spokes; ONE printed ring, radius 157 to 191'
for k in ('front','rear'): s['wheels'][k]['tol_mm']=6
s['cockpit']['headrest_logo']={'value':{'drop_yz':[[178,683],[251,727]],'BWT_z':[664,677]},'tag':'scaled','tol_mm':6,'photos':[FT,'vegas_colapinto_cockpit']}
import re,ast
B=open('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/alpine/build.py').read()
def rows(key,close='],\n'):
    a=B.index(key)+len(key); a=B.index('[',a); d=0
    for k in range(a,len(B)):
        d+=(B[k]=='[')-(B[k]==']')
        if d==0: return ast.literal_eval(B[a:k+1])
OV='vegas_sat_colapinto_top'; R3='vegas_thu_gasly_rear34'; RT='vegas_fri_gasly_rear'
s['nose']['half_width']={'value':[r for r in rows("'half_width':") if r[0]<=600],'tag':'scaled','tol_mm':8,'note':'at mid height; nose tip and front bulkhead widened after the front telephoto and the close three-quarter photo','photos':[FT,C3]}
s['pink_top_half_width']={'value':[[-947,0],[-939,52],[-911,79],[-864,92],[-805,97],[-685,101],[-569,105],[-437,111],[-252,121],[-88,129],[103,138],[314,162],[600,175],[900,217]],'tag':'scaled','tol_mm':6,'photos':[FT,C3]}
s['nose']['blue_cap_outline']={'value':[[-921,97],[-1034,93],[-1123,82],[-1182,68],[-1225,42],[-1233,0]],'tag':'scaled','tol_mm':8,'note':'x and half width; bare carbon in front of it and on both sides','photos':[FT]}
s['nose']['bare_strip']={'value':'bare carbon band about 28 mm wide over the corner between the pink top and the blue side','tag':'scaled','tol_mm':8,'photos':[C3,FT]}
s['nose']['camera_pods']={'value':{'x':[-408,-202],'y':[130,254],'z':[455,485]},'tag':'scaled','tol_mm':15,'photos':[FT,C3]}
s['nose_bottom_profile']={'value':[[-1270,203],[-1112,196],[-1000,200]],'tag':'scaled','tol_mm':10,'photos':[FT]}; s['nose']['underside_z']={'value':196,'tag':'scaled','tol_mm':10,'photos':[FT]}
fw=B[B.index("'front_wing': {"):]; fw=fw[fw.index("'elements': ")+12:]; d=0
for k,ch in enumerate(fw):
    d+=(ch=='[')-(ch==']')
    if d==0: break
FE=ast.literal_eval(fw[:k+1])
for n,e,tol in (('mainplane',FE[0],8),('second_element',FE[1],10),('outer_flap',FE[2],8)): s['front_wing'][n]={'value':{'columns':['y','leading_edge_x','leading_edge_z','chord','angle_deg'],'rows':[r[:5] for r in e]},'tag':'scaled','tol_mm':tol,'note':'heights from the front telephoto, positions along the car from the overhead photo (about 25 mm)','photos':[FT,OV]}
s['front_wing']['slot_brackets']={'value':{'y':[327,369,418,463,509],'height':28},'tag':'scaled','tol_mm':8,'photos':[FT]}
s['front_wing']['diveplane']={'value':{'corners_xy':[[-818,628],[-742,889],[-572,889],[-588,628]],'z':[338,352],'note':'nearly rectangular carbon blade on the outside of the endplate'},'tag':'scaled','tol_mm':25,'photos':[C3,SR,OV]}
rw=B[B.index("'rear_wing': {"):]; rw=rw[rw.index("'elements': ")+12:]; d=0
for k,ch in enumerate(rw):
    d+=(ch=='[')-(ch==']')
    if d==0: break
G=ast.literal_eval(rw[:k+1])
s['rear_wing']['mainplane']={'value':{'columns':['y','leading_edge_x_from_rear_axle','leading_edge_z','chord','angle_deg'],'rows':[r[:5] for r in G[0]]},'tag':'scaled','tol_mm':12,'photos':[C3,FT,RT]}
s['rear_wing']['pylons']={'value':{'count':2,'y_at_top':110,'y_at_z524':70,'front_edge_xz':[[3571,524],[3600,600],[3628,720],[3618,808]],'rear_edge_xz':[[3738,524],[3774,640],[3818,720],[3858,808]],'thick':15},'tag':'scaled','tol_mm':12,'photos':[C3,RT]}
s['rear_wing']['actuator_pod']={'value':{'x':[3586,3931],'half_width':22,'z':[862,994],'note':'deep, narrow pod with a round nose on a short leg'},'tag':'scaled','tol_mm':15,'photos':[C3,RT]}
s['crash_structure']={'value':{'rear_x':4160,'z':[258,440],'half_width':56,'note':'SEALSQ in white on each side, 132 mm wide'},'tag':'scaled','tol_mm':10,'photos':[SR,R3]}
s['rear_light']={'value':{'shape':'upright oval ring on a plate','ring_yz':[84,110],'centre_z':357,'plate_yz':[108,150]},'tag':'scaled','tol_mm':8,'photos':[SR,R3,RT]}
s['sidepod']['max_half_width']={'value':739,'tag':'scaled','tol_mm':15,'note':'at x 1800, z 420; strong undercut between x 1500 and 1950','photos':[C3,OV]}
s['engine_cover']['tail_bulge']={'value':{'half_width_haunch':[[2980,322],[3100,319],[3220,301],[3345,263]],'note':'bare carbon behind the pink band'},'tag':'scaled','tol_mm':20,'photos':[C3,OV]}
s['airbox']['tcam']={'value':{'x':[1901,1979],'half_span':127,'z':[1073,1110],'masts_y':[-47,-23,42],'mast_top_z':1146},'tag':'scaled','tol_mm':10,'photos':[C3,FT,R3]}
c={}
def w(o):
    if isinstance(o,dict):
        if isinstance(o.get('tag'),str): c[o['tag']]=c.get(o['tag'],0)+1
        for v in o.values(): w(v)
    elif isinstance(o,list): [w(v) for v in o]
w(s); print(c); json.dump(s,open(F,'w'),indent=1,ensure_ascii=False)
