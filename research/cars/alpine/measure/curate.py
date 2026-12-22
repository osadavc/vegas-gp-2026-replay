"""curate.py <scratch folder>: copies the chosen reference pictures into ../photos and writes photos.csv."""
import csv,os,shutil,sys
S=sys.argv[1]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photos'); os.makedirs(D,exist_ok=True)
LA='https://lesalpinistes.com/images/lesalpinistes.com/2026/11/BWT-Alpine-Formula-One-Team-Alpine-A526-Pierre-Gasly-Franco-Colapinto-Grand-Prix-'
V=LA+'de-Las-Vegas-'; J=lambda n:V+f'Jeudi-Essai-2026-{n}.jpg/w2560'; F=lambda n:V+f'Vendredi-Qualifications-2026-{n}.jpg.jpg/w2560'; A=lambda n:V+f'Samedi-Course-2026-{n}.jpg/w2560'; Q=lambda n:LA+f'du-Qarar-Vendredi-Essai-2026-{n}.jpg/w2560'
L='Les Alpinistes'; R='RaceFans'; RF='https://www.racefans.net/wp-content/uploads/2026/11/racefansdotnet-24-11-17-16-'; VI='broadcast still, shared video '
P=[
('vegas_thu_gasly_side_right.jpg','lg/thu4.jpg',J(4),L,'Las Vegas practice, 19 Nov 2026','right side','#10 full car: main source for livery positions, wheel rings and rear wing'),
('vegas_thu_gasly_front34_close.jpg','lg/thu2.jpg',J(2),L,'Las Vegas practice, 19 Nov 2026','front three-quarter, close','#10 halo, helmet, mirror, sidepod, endplate, rear wing pod'),
('vegas_thu_gasly_front34.jpg','lg/thu1.jpg',J(1),L,'Las Vegas practice, 19 Nov 2026','front three-quarter','#10 on wet tyres'),
('vegas_thu_gasly_rear34.jpg','lg/thu3.jpg',J(3),L,'Las Vegas practice, 19 Nov 2026','rear three-quarter','#10 cover, pink band, rear wing, diffuser side'),
('vegas_fri_gasly_rear.jpg','lg/fri2.jpg',F(2),L,'Las Vegas qualifying, 20 Nov 2026','rear','#10 pure rear: ALPINE on the flap, endplate slant, light, pylons'),
('vegas_fri_gasly_front34_inlet.jpg','lg/fri3.jpg',F(3),L,'Las Vegas qualifying, 20 Nov 2026','front three-quarter','#10 sidepod inlet and front wing'),
('vegas_fri_colapinto_front34.jpg','lg/fri5.jpg',F(5),L,'Las Vegas qualifying, 20 Nov 2026','front three-quarter','#43 front wing and nose'),
('vegas_sat_colapinto_side_right_straight_mode.jpg','lg/sat5.jpg',A(5),L,'Las Vegas race, 21 Nov 2026','right side','#43 with the flaps open: rear flap trailing edge down'),
('vegas_fri_gasly_front_tele.jpg','lg/gpe_gas.jpg','https://grandepremio.com/en/wp-content/uploads/2026/11/f1-2026-estados-unidos-las-vegas-classificacao-alpine-pierre-gasly-02.jpg','Grande Premio','Las Vegas qualifying, 20 Nov 2026','front, long lens','#10 best front view: nose marks, airbox vanes, wing curves'),
('vegas_sat_colapinto_top.jpg','lv/rf_col1.jpg','https://www.racefans.net/2026/11/22/2026-las-vegas-grand-prix-in-pictures/',R,'Las Vegas race, 21 Nov 2026','overhead','#43 from above with the flaps open'),
('vegas_sat_gasly.jpg','lv/rf_gas1.jpg','https://www.racefans.net/2026/11/22/2026-las-vegas-grand-prix-in-pictures/',R,'Las Vegas race, 21 Nov 2026','track action','#10 in the race'),
('vegas_colapinto_cockpit.webp','lv/as_col1.webp','https://cdn-1.motorsport.com/images/mgl/0Zq8mwo6/s1100/franco-colapinto-alpine.webp','Autosport','Las Vegas 2026','cockpit','Colapinto in the car: helmet, halo, cockpit side'),
('studio_vegas_side_left.jpg','dl/rf_side.jpg',RF+'41-16-1-VEGAS-16_9-SIDE.jpeg.jpg',R+' (team images)','Las Vegas livery release, 16 Nov 2026','left side, studio','#43 livery artwork; bodywork is the OLD sidepod and fin'),
('studio_vegas_front34.jpg','dl/gp1.jpg','https://grandepremio.com/wp-content/uploads/2026/11/Alpine-A526-2026-rosa-scaled.jpg','Grande Premio (team images)','Las Vegas livery release, Nov 2026','front three-quarter, studio','#43 MSC, Adobe and nose artwork; OLD bodywork'),
('studio_vegas_rear34_wide.jpg','dl/msw2.jpg','https://www.motorsportweek.com/wp-content/uploads/2026/11/WhatsApp-Image-2026-11-17-at-17.03.04-1.jpeg','Motorsport Week (team images)','Las Vegas livery release, Nov 2026','rear three-quarter, studio','eni and dog artwork; OLD bodywork'),
('qatar_fri_gasly_side_left.jpg','lg/qat_fri1.jpg',Q(1),L,'Qatar practice, 27 Nov 2026','left side','#10 same bodywork and livery; pink wheel rings, Valvoline and another wing pod differ from Las Vegas'),
('qatar_fri_colapinto_rear34_left.jpg','lg/qat_fri7.jpg',Q(7),L,'Qatar practice, 27 Nov 2026','left rear three-quarter','#43 cover, ramp and floor edge; same differences as above'),
('launch_front_wing_top.jpg','la/Alpine-A526-Official-reveal-2026-MSC-2.jpg','https://lesalpinistes.com/images/lesalpinistes.com/2026/01/Alpine-A526-Official-reveal-2026-MSC-2.jpg/w2560',L+' (team images)','A526 launch, 23 Jan 2026','front wing from above','element layout only; livery and wing details changed later'),
('launch_rear_wing_top.jpg','la/Alpine-A526-Official-reveal-2026-MSC-4.jpg','https://lesalpinistes.com/images/lesalpinistes.com/2026/01/Alpine-A526-Official-reveal-2026-MSC-4.jpg/w2560',L+' (team images)','A526 launch, 23 Jan 2026','rear wing from above','three elements and artwork across them; launch livery'),
('helmet_colapinto_right.jpg','hel/col_cuest.jpg','https://cuestionentrerriana.com.ar/wp-content/uploads/2026/10/foto-automatica-463.jpg','Cuestion Entrerriana','Americas special helmet, Oct 2026','helmet, right side','#43 helmet'),
('helmet_gasly_right.jpg','hel/gas_ah.jpg','https://www.autohebdo.fr/wp-content/uploads/2026/01/2026-helmet-my-favorite-one-so-far-%F0%9F%A9%B5-e1769089333766.jpg','Autohebdo','2026 helmet reveal, Jan 2026','helmet, right side','#10 helmet'),
('video_race_gasly_left_1.jpg','v/tsn_280.72.jpg',VI+'race2026_tsn_extended at 280.72 s','docs/VIDEO.md','Las Vegas race, 21 Nov 2026, lap 16','left side, on track','#10 left side in the race'),
('video_race_gasly_left_2.jpg','v/tsn_280.4.jpg',VI+'race2026_tsn_extended at 280.40 s','docs/VIDEO.md','Las Vegas race, 21 Nov 2026, lap 16','left front three-quarter, on track','#10 race colours'),
('video_quali_gasly_tcam.jpg','v/hi_50.0.jpg',VI+'quali2026_highlights at 50 s','docs/VIDEO.md','Las Vegas qualifying, 20 Nov 2026','T-camera','#10 halo rear face, cockpit rim, nose top'),
('video_quali_colapinto_tcam.jpg','v/hi_424.4.jpg',VI+'quali2026_highlights at 424.4 s','docs/VIDEO.md','Las Vegas qualifying, 20 Nov 2026','T-camera','#43 halo rear face, cockpit rim'),
]
rows=[]
for f,src,u,s,d,v,w in P:
    q=os.path.join(S,src)
    if not os.path.exists(q): print('MISSING',src); continue
    shutil.copyfile(q,os.path.join(D,f)); rows.append((f,u,s,d,v,w))
with open(os.path.join(D,'photos.csv'),'w',newline='') as h: c=csv.writer(h); c.writerow(['file','url','source','date/event','view','what it shows']); c.writerows(rows)
print(len(rows),'photos')
