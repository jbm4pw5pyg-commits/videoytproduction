from flight import *
from cockpit import instruments
from hot import section,volcano
def draw(s,n):
    t=n/30
    name=nameat(n)
    if name in ('attention','recoil','relief'):q=passenger(s,t,name)
    elif name in ('engineers','needles','fire','drop','turn','lights','shutdown'):q=instruments(s,t,name)
    elif name in ('cool','free','stick','melt'):q=section(s,t,name)
    elif name=='volcano':q=volcano(s,t)
    else:q=flight(s,t,name)
    q+=haze(u('edge'),.65)+opacity(R(-1,571,542,414,u('deep')),.55)
    q+=words(t)
    return s.composite(q)
