* 7_closed-swing.sp : closed-loop DC transfer / output swing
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
* inverting-type feedback network, R1 = R2 = 20k
.param incm=0.35      $ common-mode level of the input signal sources (V)
.param rfb=20k
.param rlvl=23.3k     $ Ra/Rb to VDD: shifts the virtual-ground CM up to 0.36 V
rtest1 test2 vinn rfb
rtest2 test1 vinp rfb
rtest3 vinn  vop  rfb
rtest4 vinp  von  rfb
ra     vinn  vdd  rlvl
rb     vinp  vdd  rlvl
xop vinp vinn vdd vss vop von vocm my_op
.nodeset v(vop)=vocm v(von)=vocm
rload1 vop 0 rload
cload1 vop 0 cload
rload2 von 0 rload
cload2 von 0 cload
.param sweepv=0
vt1 test1 0 dc 'incm+sweepv'
vt2 test2 0 dc 'incm-sweepv'
* test1: 0.10 -> 0.60 V, test2: 0.60 -> 0.10 V  (differential input -0.5 -> +0.5 V)
.dc sweepv -0.25 0.25 1m
.probe dc v(vop) v(von) v(vop,von) v(test1) v(test2) v(test1,test2)
.meas dc vomax    max  v(vop)
.meas dc vomin    min  v(vop)
.meas dc vodmax   max  v(vop,von)
.meas dc vodmin   min  v(vop,von)
* outputs at the +/-0.3*VDD differential-input points (single-ended swing = 60% VDD)
.meas dc vop_hi   find v(vop) at=0.15
.meas dc vop_lo   find v(vop) at=-0.15
.meas dc vod_hi   find v(vop,von) at=0.15
.meas dc vod_lo   find v(vop,von) at=-0.15
.end
