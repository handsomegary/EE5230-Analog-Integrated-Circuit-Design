* Unity-gain sampler/buffer core (Fig. 1): switches S1-S3, CH, clock generator
* requires opamp.sp
.subckt inv in out vdd vss wn=1u wp=3u ln=0.35u lp=0.35u
MN out in vss vss N_33 w=wn l=ln
MP out in vdd vdd P_33 w=wp l=lp
.ends inv

* clock generator (Fig. 1 inverter chain):
* ckin -> I1 -> I2 -> ck  (S2) -> I3(slow) -> I4 -> ckd (S1) -> I5 -> ckdb (S3)
*                      ck -> I6 -> ckb (dummy of S2)
.subckt clkgen ckin ck ckb ckd ckdb vdd vss
XI1 ckin c1   vdd vss inv wn=1u wp=3u
XI2 c1   ck   vdd vss inv wn=2u wp=6u
XI3 ck   d1   vdd vss inv wn=1u wp=3u ln=2u lp=2u
XI4 d1   ckd  vdd vss inv wn=2u wp=6u
XI5 ckd  ckdb vdd vss inv wn=2u wp=6u
XI6 ck   ckb  vdd vss inv wn=1u wp=3u
.ends clkgen

* switches + CH + op amp; clocks supplied from outside (so static tests can force them)
.subckt sc_core vin vout x y vcm ck ckb ckd ckdb vdd vss ws2=2u dum=1 ws1n=10u ws1p=30u
* S1: transmission gate, Vin -> Y (on when ckd = high)
MS1N y  ckd  vin  vss N_33 w=ws1n l=0.35u
MS1P y  ckdb vin  vdd P_33 w=ws1p l=0.35u
* S2: NMOS, X <-> Vout (on when ck = high); turns off first (bottom-plate sampling)
MS2  x  ck   vout vss N_33 w=ws2 l=0.35u
* half-size dummy on node X (source = drain = X), driven by ckb
.if (dum == 1)
MS2D x  ckb  x    vss N_33 w='ws2/2' l=0.35u
.endif
* S3: transmission gate, Y <-> Vout (on when ckdb = high)
MS3N y  ckdb vout vss N_33 w=4u  l=0.35u
MS3P y  ckd  vout vdd P_33 w=12u l=0.35u
CH   y  x    1p
XOP  vcm x vout vdd vss opamp
.ends sc_core

.subckt sampler vin vout x y vcm ckin ck ckb ckd ckdb vdd vss ws2=2u dum=1 ws1n=10u ws1p=30u
XCK  ckin ck ckb ckd ckdb vdd vss clkgen
XSC  vin vout x y vcm ck ckb ckd ckdb vdd vss sc_core ws2=ws2 dum=dum ws1n=ws1n ws1p=ws1p
.ends sampler
