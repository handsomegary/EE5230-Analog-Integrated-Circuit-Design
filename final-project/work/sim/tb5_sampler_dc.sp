* TB5: static accuracy, DC input swept 0.05 V - 3.25 V (33 points, 0.1 V step)
* held output compared with the DC input: gain error and offset (pedestal)
.lib 'cic018.l' TT
.include 'opamp.sp'
.include 'sampler.sp'
.option post=0 nomod runlvl=6 accurate delmax=20p measdgt=8
.temp 27
vdd  vdd 0 3.3
vcm  vcm 0 1.65
.param vdc=1.65
vin  vin 0 dc vdc
vck  ckin 0 pulse(0 3.3 0 1n 1n 499n 1u)
xs   vin vout x y vcm ckin ck ckb ckd ckdb vdd 0 sampler
cl   vout 0 1p
.ic v(vout)=1.65 v(x)=1.65
.data dcin vdc
+ 0.05
+ 0.15
+ 0.25
+ 0.35
+ 0.45
+ 0.55
+ 0.65
+ 0.75
+ 0.85
+ 0.95
+ 1.05
+ 1.15
+ 1.25
+ 1.35
+ 1.45
+ 1.55
+ 1.65
+ 1.75
+ 1.85
+ 1.95
+ 2.05
+ 2.15
+ 2.25
+ 2.35
+ 2.45
+ 2.55
+ 2.65
+ 2.75
+ 2.85
+ 2.95
+ 3.05
+ 3.15
+ 3.25
.enddata
.tran 0.1n 5u sweep data=dcin
.meas tran vo_hold find v(vout) at=4.99u
.meas tran vx_hold find v(x) at=4.99u
.meas tran vx_samp find v(x) at=4.49u
.meas tran err     param='vo_hold-vdc'
.end
