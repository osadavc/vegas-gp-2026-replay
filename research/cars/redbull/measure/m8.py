"""Airbox surround and headrest marks, from the overhead photo (crop 2180,520, scale 2.355)."""
from meas import *; m=M(); F=lambda X,Y:(2180+X/2.355,520+Y/2.355)
def at(n,pts,z): print(n.ljust(30),m.plane('over',[F(*q) for q in pts],z=z)[:,:2].round().astype(int).tolist(),'z',z)
at('VISA R box',[(560,262),(670,262),(560,298),(670,298)],775); at('INFINITE R',[(598,305),(666,305)],775); at('VISA L box',[(576,48),(674,48),(576,84),(674,84)],775)
at('yellow strip front (helmet)',[(585,120),(590,262)],790); at('yellow lower edge',[(520,262),(470,300),(350,325),(280,318),(215,285)],700); at('yellow edge L at airbox',[(580,95),(520,60),(480,50)],760)
at('E circle',[(345,285),(308,285),(382,285)],712); at('black triangle vent',[(398,200),(470,208),(438,232)],800); at('small square',[(330,150),(378,137),(378,178),(330,170)],880)
at('T-cam block',[(388,0),(488,0),(488,130),(415,135)],1094)
