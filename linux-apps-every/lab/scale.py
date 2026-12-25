import sys
from gi.repository import Gio, GLib
b=Gio.bus_get_sync(Gio.BusType.SESSION)
def c(m,a=None): return b.call_sync('org.cinnamon.Muffin.DisplayConfig','/org/cinnamon/Muffin/DisplayConfig','org.cinnamon.Muffin.DisplayConfig',m,a,None,0,-1,None)
s=c('GetCurrentState').unpack(); mode=s[1][0][1][0][0]
c('ApplyMonitorsConfig',GLib.Variant('(uua(iiduba(ssa{sv}))a{sv})',(s[0],1,[(0,0,float(sys.argv[1]),0,True,[(s[1][0][0][0],mode,{})])],{})))
print('scaled')
