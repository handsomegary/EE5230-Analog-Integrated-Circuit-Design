* 1_ac.sp : open-loop differential gain, unity-gain frequency, phase margin
* EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
.lib 'cic018.l' FF
.temp 25
.option post=0 ingold=2 numdgt=7 measdgt=6
.include 'op.sp'
.param supplyp=0.5    $ positive supply (V)
.param supplyn=0      $ negative supply (V)
.param vocm=0.25      $ output common-mode level (V)
.param comon=0.36     $ op-amp input common-mode level (V)
.param rload=10k cload=10p
vdd  vdd  0 dc supplyp
vss  vss  0 dc supplyn
vocm vocm 0 dc vocm
vinp vinp 0 dc comon ac 0.5 0
vinn vinn 0 dc comon ac 0.5 180
xop vinp vinn vdd vss vop von vocm my_op
rload1 vop 0 rload
cload1 vop 0 cload
rload2 von 0 rload
cload2 von 0 cload
.op
.ac dec 100 1 1g
.probe ac vdb(vop,von) vp(vop,von) v(vop) v(von)
.meas ac dcgain_in_db    find vdb(vop,von) at=1
.meas ac dcgain          find vm(vop,von)  at=1
.meas ac unity_frequency when vdb(vop,von)=0 cross=1
.meas ac phase           find vp(vop,von) when vdb(vop,von)=0 cross=1
.meas ac phase_margin    param='180+phase'
.meas ac gain_1k_in_db   find vdb(vop,von) at=1k
.meas ac gain_at_m175deg find vdb(vop,von) when vp(vop,von)=-175 cross=1
.end
