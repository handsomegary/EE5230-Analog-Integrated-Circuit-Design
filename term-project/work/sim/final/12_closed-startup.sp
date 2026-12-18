* 12_closed-startup.sp : power-on start-up of the closed-loop amplifier (extra check)
* EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
.lib 'cic018.l' TT
.temp 25
.option post ingold=2 numdgt=7 measdgt=6 runlvl=6 accurate delmax=20n
.include 'op.sp'
.param supplyp=0.5    $ positive supply (V)
.param supplyn=0      $ negative supply (V)
.param vocm=0.25      $ output common-mode level (V)
.param comon=0.36     $ op-amp input common-mode level (V)
.param rload=10k cload=10p
* supply ramps 0 -> 0.5 V in 100 us; every node starts from 0 V
vdd  vdd  0 pwl(0 0 100u supplyp)
vss  vss  0 dc supplyn
vocm vocm 0 pwl(0 0 100u vocm)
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
rload1 vop 0 rload
cload1 vop 0 cload
rload2 von 0 rload
cload2 von 0 cload
vt1 test1 0 pwl(0 0 100u incm)
vt2 test2 0 pwl(0 0 100u incm)
.ic v(vop)=0 v(von)=0
.tran 20n 300u uic
.probe tran v(vop) v(von) v(vdd) v(vocm) v(vinp) v(vinn) i(vdd)
.meas tran vop_end find v(vop)  at=299u
.meas tran von_end find v(von)  at=299u
.meas tran vx_end  find v(vinp) at=299u
.meas tran idd_end find i(vdd)  at=299u
.end
