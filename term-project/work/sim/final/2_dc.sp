* 2_dc.sp : open-loop DC transfer curve / output range
* EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
.lib 'cic018.l' TT
.temp 25
.option post ingold=2 numdgt=7 measdgt=6
.include 'op.sp'
.param supplyp=0.5    $ positive supply (V)
.param supplyn=0      $ negative supply (V)
.param vocm=0.25      $ output common-mode level (V)
.param comon=0.36     $ op-amp input common-mode level (V)
.param rload=10k cload=10p
vdd  vdd  0 dc supplyp
vss  vss  0 dc supplyn
vocm vocm 0 dc vocm
.param sweepv=0
vinp vinp 0 dc 'comon+sweepv'
vinn vinn 0 dc 'comon-sweepv'
xop vinp vinn vdd vss vop von vocm my_op
rload1 vop 0 rload
cload1 vop 0 cload
rload2 von 0 rload
cload2 von 0 cload
* wide sweep: vinp 0.26 -> 0.46 V, vinn 0.46 -> 0.26 V
.dc sweepv -0.1 0.1 0.5m
* zoom around the crossing point (vinp = vinn = comon)
.dc sweepv -40u 40u 0.2u
.probe dc v(vop) v(von) v(vop,von) v(vinp) v(vinn)
.meas dc vomax  max v(vop)
.meas dc vomin  min v(vop)
.meas dc vodmax max v(vop,von)
.meas dc vodmin min v(vop,von)
.end
