import math
def jd(y,m,d,h):
    if m<=2: y-=1; m+=12
    A=y//100; B=2-A+A//4
    return int(365.25*(y+4716))+int(30.6001*(m+1))+d+B-1524.5+h/24
def moon(J):
    T=(J-2451545.0)/36525
    r=math.radians
    Lp=218.3164477+481267.88123421*T
    D=297.8501921+445267.1114034*T
    M=357.5291092+35999.0502909*T
    Mp=134.9633964+477198.8675055*T
    F=93.2720950+483202.0175233*T
    lon=Lp+6.289*math.sin(r(Mp))+1.274*math.sin(r(2*D-Mp))+0.658*math.sin(r(2*D))+0.214*math.sin(r(2*Mp))-0.186*math.sin(r(M))-0.114*math.sin(r(2*F))
    lat=5.128*math.sin(r(F))+0.281*math.sin(r(Mp+F))+0.278*math.sin(r(Mp-F))+0.173*math.sin(r(2*D-F))
    return lon%360,lat,D%360
def sunlon(J):
    T=(J-2451545.0)/36525
    L0=280.46646+36000.76983*T; M=357.52911+35999.05029*T
    C=1.914602*math.sin(math.radians(M))+0.019993*math.sin(math.radians(2*M))
    return (L0+C)%360
def altaz(J,lat,lon_e):
    r=math.radians
    T=(J-2451545.0)/36525
    lam,beta,D=moon(J)
    eps=23.4393-0.013*T
    ra=math.degrees(math.atan2(math.sin(r(lam))*math.cos(r(eps))-math.tan(r(beta))*math.sin(r(eps)),math.cos(r(lam))))%360
    dec=math.degrees(math.asin(math.sin(r(beta))*math.cos(r(eps))+math.cos(r(beta))*math.sin(r(eps))*math.sin(r(lam))))
    gst=(280.46061837+360.98564736629*(J-2451545.0))%360
    H=(gst+lon_e-ra)%360
    alt=math.degrees(math.asin(math.sin(r(lat))*math.sin(r(dec))+math.cos(r(lat))*math.cos(r(dec))*math.cos(r(H))))
    az=math.degrees(math.atan2(-math.sin(r(H)),math.tan(r(dec))*math.cos(r(lat))-math.sin(r(lat))*math.cos(r(H))))%360
    return alt,az,ra,dec,lam,D
lat,lon=35.14,-78.98
for hh,mm in [(3,0),(3,30),(4,0),(4,5),(4,15),(4,30),(5,0)]:
    J=jd(1958,6,21,hh+mm/60)
    alt,az,ra,dec,lam,D=altaz(J,lat,lon)
    elong=(lam-sunlon(J))%360
    ill=(1-math.cos(math.radians(elong)))/2
    print(f"{hh:02d}:{mm:02d}Z alt {alt:6.1f} az {az:6.1f} elong {elong:6.1f} illum {ill:.2f}")
