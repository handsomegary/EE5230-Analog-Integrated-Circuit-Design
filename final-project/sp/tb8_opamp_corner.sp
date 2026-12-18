* TB8: op amp open-loop AC response at the five process corners
* load = 2 pF (CL 1 pF + CH 1 pF seen in the sampling phase)
.lib 'cic018.l' TT
.include 'opamp.sp'
.option post=0 nomod
.temp 27
.param cl=2p
vdd vdd 0 3.3
vcm vcm 0 1.65
xop inp inn out vdd 0 opamp
vin inp vcm dc 0 ac 1
* dc unity feedback through 1 GH, ac open loop
lfb out inn 1g
cfb inn 0 1g
cl  out 0 cl
.op
.ac dec 50 1 1g
.meas ac a0_db   find vdb(out) at=1
.meas ac gbw     when vdb(out)=0
.meas ac ph_gbw  find vp(out) when vdb(out)=0
.meas ac pm      param='180+ph_gbw'
.meas ac f3db    when vdb(out)='a0_db-3'

.alter corner SS
.del lib 'cic018.l' TT
.lib 'cic018.l' SS

.alter corner FF
.del lib 'cic018.l' TT
.lib 'cic018.l' FF

.alter corner SF
.del lib 'cic018.l' TT
.lib 'cic018.l' SF

.alter corner FS
.del lib 'cic018.l' TT
.lib 'cic018.l' FS
.end
