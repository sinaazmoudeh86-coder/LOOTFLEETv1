import sys;sys.path.insert(0,'/home/claude/gfx/ships')
from kit import *
reset(11)
# a strike carrier built around an open launch spine: two long prows with the deck running out between them
for a in(1,):
    p=loft([[2.05,-.03,.3,.025,.03],[1.75,-.02,.31,.07,.07],[1.1,0,.34,.12,.105],[.3,.01,.38,.16,.14],[-.6,.015,.4,.19,.165],[-1.35,.01,.37,.17,.15],[-1.7,0,.33,.12,.11]],'Armor','dart',True)
# deck, recessed, with a guide line down the middle
box(.15,-.035,0,3.0,.05,.46,'Dark');box(-.75,-.1,0,1.9,.16,.62,'Hull',taper=.06);loft([[1.62,-.09,0,.03,.03],[1.2,-.1,0,.16,.05],[.1,-.12,0,.22,.07],[-1.2,-.12,0,.26,.09],[-1.6,-.08,0,.18,.07]],'Hull','slab')
for i in range(11):box(1.45-i*.2,-.005,0,.1,.008,.014,'Circuit')
for i in range(7):strip(1.35-i*.3,1.29-i*.3,-.004,.17,.01,.006)
for i in range(6):box(1.1-i*.36,-.004,0,.018,.008,.42,'Hull')
# flank sponsons: three launch bays each side, mouths forward
for i,(x,z,s) in enumerate([(.42,.66,.9),(-.18,.76,1),(-.82,.8,1.06)]):
    loft([[x+.24*s,0,z,.1*s,.085*s],[x+.2*s,0,z+.005,.125*s,.105*s],[x-.2*s,0,z+.01,.125*s,.105*s],[x-.36*s,0,z-.03,.05*s,.05*s]],'Armor','slab',True)
    loft([[x+.246*s,0,z,.08*s,.066*s],[x+.1*s,0,z,.07*s,.056*s]],'Dark','slab',True);strip(x+.248*s,x+.24*s,-.045*s,z,.13*s,.008)
    wing([[x+.1*s,x-.28*s,.01,z-.34,.05],[x+.06*s,x-.24*s,.01,z-.06,.045]],'Hull')
    box(x-.02*s,.108*s,z+.01,.26*s,.02,.09*s,'Hull',True,taper=.15)
# bridge island on the starboard prow, swept and narrow
loft([[-.28,.14,.42,.03,.02],[-.42,.2,.42,.075,.09],[-.85,.22,.42,.09,.12],[-1.12,.18,.42,.05,.07]],'Armor','slab')
loft([[-.46,.31,.42,.03,.02],[-.52,.34,.42,.058,.045],[-.78,.35,.42,.062,.055],[-.92,.33,.42,.03,.03]],'Hull','slab');box(-.475,.335,.42,.012,.022,.085,'Circuit')
wing([[-.72,-.95,.38,.42,.012,(0,1)],[-.9,-1.0,.64,.42,.006,(0,1)]],'Armor',False);lathe([(-.86,.005),(-.52,.005)],.43,.42,'Dark',6)
for z in(.39,.45):box(-.74,.44,z,.01,.12,.01,'Dark')
# dorsal fairing with the ship's colour on the port side to balance the island
loft([[-.2,.14,-.42,.03,.02],[-.5,.16,-.42,.08,.05],[-1.1,.16,-.42,.08,.055],[-1.35,.13,-.42,.03,.03]],'Hull','slab')
for z in(1,-1):box(-.15,.158,.4*z,.5,.012,.05,'Paint')
wing([[1.5,1.15,.045,.3,.02],[1.5,1.15,.05,.36,.02]],'Paint')
turret(.95,.09,.34,.62);turret(.5,.115,.36,.7);turret(.05,.14,.375,.7);turret(-1.45,.13,-.38,.7,False,1)
# stern: four engines in two stacked pairs, and low tail fins
engine(-1.95,.0,.36,.135,.5);engine(-1.8,-.06,.12,.095,.36)
wing([[-1.2,-1.72,-.02,.5,.03],[-1.62,-1.95,-.16,.98,.012]],'Armor');wing([[-1.5,-1.74,-.05,.7,.018],[-1.68,-1.97,-.165,.99,.014]],'Paint')
greeble(26,-1.5,1.0,.25,.28,lambda x,z:.0,.03);greeble(26,-1.4,.2,.34,.5,lambda x,z:.15,.032);greeble(16,-1.3,-.2,.02,.2,lambda x,z:-.01,.03)
import lux;lux.LUX['hive']()
finish('hive',(.03,.46,.85),{'hull':(.1,.11,.13),'armor':(.27,.295,.33),'dark':(.022,.025,.032),'paint':.965,'plate':6.2},sys.argv[1])
