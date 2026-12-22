"""Plan lateral motion through two visibility landmarks. No external libraries."""
from math import isfinite

def fraction_at(eye, z, side, boxes, wall):
    """Continuous area estimate using the union of the projected box bounds.

    One full-height wall and an unclipped level camera. Depth positivity is
    validated by the caller. Normalized image space, independent of focal.
    """
    edge = wall[0]*side + wall[3]/2
    cut = max((edge-eye)/(z-wall[2]+k*wall[5]/2) for k in (-1,1))
    rects = []
    for x,y,bz,w,h,d in boxes:
        zs = (z-bz-d/2,z-bz+d/2)
        def bounds(center, size):
            return (min((center-size/2)/a for a in zs),
                    max((center+size/2)/a for a in zs))
        rects.append((*bounds(side*x-eye,w), *bounds(y-1.45,h)))
    knots = sorted({v for rect in rects for v in rect[2:]})
    area = visible = 0
    for lo,hi in zip(knots,knots[1:]):
        cursor = -float('inf')
        for left,right in sorted((a,b) for a,b,c,d in rects if c<=lo and hi<=d):
            left=max(cursor,left)
            if right<=left: continue
            area+=(right-left)*(hi-lo)
            visible+=max(0,right-max(left,cut))*(hi-lo)
            cursor=right
    return visible/area

def plan(start,end,depth,duration,event,expose,threshold):
    boxes,wall,first=event
    fraction,offset=expose
    if not (0<fraction<1 and offset>0 and float(offset).is_integer()):
        raise ValueError('expected a fraction and positive integral frame offset')
    last=len(depth)-1
    second=int(first+offset)
    if second>last:raise ValueError('exposure outside shot')
    side=1 if end>start else -1
    z=(depth[second-1]+depth[second])/2
    lo,hi=threshold*side,end*side
    if fraction_at(hi,z,side,boxes,wall)<fraction:
        raise ValueError('insufficient travel for desired exposure')
    for _ in range(30):
        mid=(lo+hi)/2
        if fraction_at(mid,z,side,boxes,wall)<fraction:lo=mid
        else:hi=mid
    x1,x2=threshold,side*(lo+hi)/2
    t1,t2=first-.5,second-.5
    speed=(x2-x1)/offset
    if not isfinite(speed) or speed*side<=0:raise ValueError('incompatible exposure targets')
    # Linear across the reveal; cubic approach and landing match its velocity.
    # Tend to the requested duration while keeping each end monotone.
    span=max(0,duration-offset)
    left=min(t1,2.4*(x1-start)/speed,max(span/2,1.6*(x1-start)/speed))
    right=min(last-t2,2.4*(end-x2)/speed,max(span/2,1.6*(end-x2)/speed))
    def ramp(a,b,length,time):
        if length<=0: raise ValueError('insufficient approach or landing')
        u=max(0,min(1,time/length))
        return a+(b-a)*u*u*(3-2*u)+speed*length*u*u*(u-1)
    def at(i):
        if i<t1:return ramp(start,x1,left,i-t1+left)
        if i>t2:return -ramp(-end,-x2,right,t2+right-i)
        return x1+speed*(i-t1)
    return [at(i) for i in range(last+1)]
