from ortho import *
a,me=ortho('side','side_left_vegas_thu.webp',1,1950,3300,640,1040,1.0); b,_=ortho('rear34L','rear34_left_vegas_quali_hadjar.webp',1,1950,3300,640,1040,1.0)
for n,o in (('a',a),('b',b)):
    Image.fromarray(o).save(f'{OUT}/bull_{n}.png'); grid(o,me,50,1.3).save(f'{OUT}/bull_{n}_grid.jpg',quality=92)
