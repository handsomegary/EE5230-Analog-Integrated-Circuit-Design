final op.sp sanity check: open-loop ac + op
.lib 'cic018.l' TT
.temp 25
.option post=0 ingold=2 numdgt=6 measdgt=6
.include 'op.sp'
.param supplyp=0.5 supplyn=0 comon=0.36 vocm=0.25 rload=10k cload=10p
vdd vdd 0 supplyp
vss vss 0 supplyn
vocm vocm 0 vocm
vinp vinp 0 dc comon ac 0.5 0
vinn vinn 0 dc comon ac 0.5 180
xop vinp vinn vdd vss vop von vocm my_op
rl1 vop 0 rload
cl1 vop 0 cload
rl2 von 0 rload
cl2 von 0 cload
.op
.ac dec 50 1 1g
.meas ac gain_db find vdb(vop,von) at=1
.meas ac ugf when vdb(vop,von)=0 cross=1
.meas ac ph find vp(vop,von) when vdb(vop,von)=0 cross=1
.meas ac pm param='180+ph'
.end
