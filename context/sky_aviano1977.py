import math
def jd(y,m,d,h):
    if m<=2: y-=1;m+=12
    A=y//100;B=2-A+A//4
    return int(365.25*(y+4716))+int(30.6001*(m+1))+d+h/24+B-1524.5
r=math.radians
def moon(J):
    T=(J-2451545)/36525
    Lp=218.3164477+481267.88123421*T
    D=297.8501921+445267.1114034*T
    M=357.5291092+35999.0502909*T
    Mp=134.9633964+477198.8675055*T
    F=93.2720950+483202.0175233*T
    E=1-0.002516*T
    lon=[(0,0,1,0,6288774),(2,0,-1,0,1274027),(2,0,0,0,658314),(0,0,2,0,213618),(0,1,0,0,-185116),(0,0,0,2,-114332),(2,0,-2,0,58793),(2,-1,-1,0,57066),(2,0,1,0,53322),(2,-1,0,0,45758),(0,1,-1,0,-40923),(1,0,0,0,-34720),(0,1,1,0,-30383),(2,0,0,-2,15327),(0,0,1,2,-12528),(0,0,1,-2,10980),(4,0,-1,0,10675),(0,0,3,0,10034),(4,0,-2,0,8548),(2,1,-1,0,-7888),(2,1,0,0,-6766),(1,0,-1,0,-5163),(1,1,0,0,4987),(2,-1,1,0,4036),(2,0,2,0,3994),(4,0,0,0,3861),(2,0,-3,0,3665)]
    S=0
    for d,m,mp,f,c in lon:
        S+=c*(E**abs(m))*math.sin(r(d*D+m*M+mp*Mp+f*F))
    lat=[(0,0,0,1,5128122),(0,0,1,1,280602),(0,0,1,-1,277693),(2,0,0,-1,173237),(2,0,-1,1,55413),(2,0,-1,-1,46271),(2,0,0,1,32573),(0,0,2,1,17198),(2,0,1,-1,9266),(0,0,2,-1,8822),(2,-1,0,-1,8216),(2,0,-2,-1,4324)]
    B=sum(c*(E**abs(m))*math.sin(r(d*D+m*M+mp*Mp+f*F)) for d,m,mp,f,c in lat)
    dist=[(0,0,1,0,-20905355),(2,0,-1,0,-3699111),(2,0,0,0,-2955968),(0,0,2,0,-569925)]
    lam=(Lp+S/1e6)%360; beta=B/1e6
    om=125.04-1934.136*T; lam-=0.00478*math.sin(r(om))
    eps=23.4392911-0.0130042*T
    l,b,e=r(lam),r(beta),r(eps)
    ra=math.atan2(math.sin(l)*math.cos(e)-math.tan(b)*math.sin(e),math.cos(l))
    dec=math.asin(math.sin(b)*math.cos(e)+math.cos(b)*math.sin(e)*math.sin(l))
    return ra,dec,lam,T
def sun_lon(J):
    T=(J-2451545)/36525
    L0=280.46646+36000.76983*T; M=r(357.52911+35999.05029*T)
    return (L0+(1.914602-0.004817*T)*math.sin(M)+0.019993*math.sin(2*M))%360
def altaz(J,lat,lon):
    ra,dec,lam,T=moon(J)
    th=280.46061837+360.98564736629*(J-2451545)+0.000387933*T*T
    H=r(th+lon)-ra
    la=r(lat)
    alt=math.asin(math.sin(la)*math.sin(dec)+math.cos(la)*math.cos(dec)*math.cos(H))
    az=math.atan2(math.sin(H),math.cos(H)*math.sin(la)-math.tan(dec)*math.cos(la))
    # parallax ~0.95 deg*cos(alt)
    alt_t=math.degrees(alt)-0.95*math.cos(alt)
    return alt_t,(math.degrees(az)+180)%360,(lam-sun_lon(J))%360
lat,lon=46.03,12.60
for h,mi in [(1,0),(2,0),(2,30),(3,0)]:
    print('UTC',h,mi,'local CEST',h+1,mi,[round(x,1) for x in altaz(jd(1977,7,1,h+mi/60),lat,lon)])
for h in range(0,6):
    for mi in (0,30):
        a=altaz(jd(1977,7,1,h+mi/60),lat,lon)
        print(h,mi,round(a[0],1),round(a[1]))
