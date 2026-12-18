rejection quick check
.lib 'cic018.l' TT
.temp 25
.option post=0 ingold=2 numdgt=6 measdgt=6
.include 'op.sp'
.param supplyp=0.5 supplyn=0 comon=0.36 vocm=0.25 rload=10k cload=10p
.param acm=0 avd=0 avs=0 adm=0
vdd vdd 0 dc supplyp ac avd
vss vss 0 dc supplyn ac avs
vocm vocm 0 vocm
vinp vinp 0 dc comon ac 'acm+adm/2' 0
vinn vinn 0 dc comon ac 'acm-adm/2' 0
xop vinp vinn vdd vss vop von vocm my_op
rl1 vop 0 rload
cl1 vop 0 cload
rl2 von 0 rload
cl2 von 0 cload
.ac dec 10 1 100meg sweep data=d
.meas ac g1 find vdb(vop) at=1
.meas ac g1k find vdb(vop) at=1k
.meas ac g100k find vdb(vop) at=100k
.meas ac g1m find vdb(vop) at=1meg
.meas ac gpk max vdb(vop)
.data d acm avd avs adm
+ 1 0 0 0
+ 0 1 0 0
+ 0 0 1 0
+ 0 0 0 1
.enddata
.end
