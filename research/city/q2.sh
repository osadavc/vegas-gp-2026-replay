#!/bin/bash
# one polite worker
python3 pick.py c_f126:0,1,2,5,6 c_stripn:0,7,8,18,19,20,37,42,39 c_views:5,6,7,8,14,19,21,36,38 c_venetian:3 c_casroy:0,15,7,14 c_mgm:1 c_aerial:22,23,11 c_crystals:0,1 c_ph:0 c_harmon:0
python3 commons_list.py <<'Q'
x_caesars|Category:Exterior of Caesars Palace (Las Vegas)
x_caesign|Category:Signs at Caesars Palace (Las Vegas)
x_forum|Category:The Forum Shops (Las Vegas)
x_palazzo|Category:The Palazzo (Las Vegas)
x_campanile|Category:The Campanile Tower at The Venetian
x_venetian|Category:The Venetian (Las Vegas)
x_bellagio|Category:Exterior of the Bellagio Hotel & Casino
x_paris|Category:Exterior of Paris Las Vegas
x_parisn|Category:Paris - Eiffel Tower, Paris Las Vegas at night
x_augustus|Category:Augustus Tower (Caesars Palace)
x_omnia|Category:Omnia Nightclub Las Vegas
x_miragen|Category:Exterior of the Mirage at night
Q
echo LISTDONE
