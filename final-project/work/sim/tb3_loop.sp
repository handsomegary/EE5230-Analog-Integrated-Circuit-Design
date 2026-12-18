* TB3: loop gain of the sampler in the sampling phase and in the hold phase
* switches are forced on/off statically; the loop is opened at the op amp inverting gate
* (1 GH in series, ac injected through 1 GF), T(jw) = -v(x)/v(g) with v(g) = 1
.lib 'cic018.l' TT
.include 'opamp.sp'
.option post=2 probe nomod
.temp 27
.param ws2=2u ws1n=10u ws1p=30u
vdd  vdd 0 3.3
vcm  vcm 0 1.65
vin  vin 0 1.65
vh   hi  0 3.3
* ---- sampling phase: ck = ckd = 3.3 V, ckb = ckdb = 0 ----
MS1N ya hi  vin 0   N_33 w=ws1n l=0.35u
MS1P ya 0   vin vdd P_33 w=ws1p l=0.35u
MS2  xa hi  oa  0   N_33 w=ws2 l=0.35u
MS2D xa 0   xa  0   N_33 w='ws2/2' l=0.35u
MS3N ya 0   oa  0   N_33 w=4u  l=0.35u
MS3P ya hi  oa  vdd P_33 w=12u l=0.35u
CHa  ya xa  1p
XOPa vcm ga oa vdd 0 opamp
La   xa ga  1g
Ca   ga ina 1g
* replica of the op amp input capacitance removed from node X by the break
Crepa xa 0 50f
via  ina 0 dc 0 ac 1
cla  oa 0 1p
* ---- hold phase: ck = ckd = 0, ckb = ckdb = 3.3 V ----
MS1Nb yb 0   vin 0   N_33 w=ws1n l=0.35u
MS1Pb yb hi  vin vdd P_33 w=ws1p l=0.35u
MS2b  xb 0   ob  0   N_33 w=ws2 l=0.35u
MS2Db xb hi  xb  0   N_33 w='ws2/2' l=0.35u
MS3Nb yb hi  ob  0   N_33 w=4u  l=0.35u
MS3Pb yb 0   ob  vdd P_33 w=12u l=0.35u
CHb  yb xb  1p
XOPb vcm gb ob vdd 0 opamp
Lb   xb gb  1g
Cb   gb inb 1g
Crepb xb 0 50f
* dc bias path for the floating node X in the hold phase (open for ac)
Ldc  xb ob 1e12
vib  inb 0 dc 0 ac 1
clb  ob 0 1p
.op
.ac dec 50 100 3g
.probe ac vdb(xa) vp(xa) vdb(xb) vp(xb)
.meas ac t0s_db find vdb(xa) at=100
.meas ac fu_s   when vdb(xa)=0
.meas ac pm_s   find vp(xa) when vdb(xa)=0
.meas ac t0h_db find vdb(xb) at=100
.meas ac fu_h   when vdb(xb)=0
.meas ac pm_h   find vp(xb) when vdb(xb)=0
.end
