from meas import *; m=M(); np.set_printoptions(suppress=True,precision=0,linewidth=170)
F=lambda X,Y:(2440+X/3,540+Y/3)
for z in (740,800,860): print('helmet centre / front edge at z',z, m.plane('over',[F(85,165),F(190,165),F(95,68),F(90,268)],z=z)[:,:2].round().astype(int).tolist())
# halo hoop: front outer edge in several views, using the centreline (y=0)
print('hoop front outer, centreline', m.plane('over',[F(556,128),F(545,110)],z=865)[:,:2].round().astype(int).tolist())
print('hoop inner front', m.plane('over',[F(400,100),F(385,160)],z=865)[:,:2].round().astype(int).tolist())
# where would library landmarks fall in the photo, for three xc
for xc in (1680,1720,1780):
    P=np.array([[-1000,0,668],[-868,0,776],[-750,0,861],[-681,0,861],[-612,184,854],[-545,238,842],[-370,289,806],[-612,-184,854],[-545,-238,842],[-370,-289,806]])+[xc,0,0]
    q=m.proj('over',P); print(xc,'crop px',((q-[2440,540])*3).round().astype(int).tolist()); print('   side',m.proj('side',P[:7]).round().astype(int).tolist())
