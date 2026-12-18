* TB6: charge injection / clock feedthrough of S2
* eight samplers side by side: S2 width = 1/2/4/8 um, without (dum=0) and with (dum=1) the half-size dummy
* DC input = VCM, so the held output error is the pedestal only
.lib 'cic018.l' TT
.include 'opamp.sp'
.include 'sampler.sp'
.option post=2 probe nomod measdgt=8 runlvl=6 accurate
.temp 27
vdd  vdd 0 3.3
vcm  vcm 0 1.65
vin  vin 0 dc 1.65
vck  ckin 0 pulse(0 3.3 0 1n 1n 499n 1u)
xw1d0 vin o_w1d0 x_w1d0 y_w1d0 vcm ckin ck_w1d0 ckb_w1d0 ckd_w1d0 ckdb_w1d0 vdd 0 sampler ws2=1u dum=0
cl_w1d0 o_w1d0 0 1p
xw1d1 vin o_w1d1 x_w1d1 y_w1d1 vcm ckin ck_w1d1 ckb_w1d1 ckd_w1d1 ckdb_w1d1 vdd 0 sampler ws2=1u dum=1
cl_w1d1 o_w1d1 0 1p
xw2d0 vin o_w2d0 x_w2d0 y_w2d0 vcm ckin ck_w2d0 ckb_w2d0 ckd_w2d0 ckdb_w2d0 vdd 0 sampler ws2=2u dum=0
cl_w2d0 o_w2d0 0 1p
xw2d1 vin o_w2d1 x_w2d1 y_w2d1 vcm ckin ck_w2d1 ckb_w2d1 ckd_w2d1 ckdb_w2d1 vdd 0 sampler ws2=2u dum=1
cl_w2d1 o_w2d1 0 1p
xw4d0 vin o_w4d0 x_w4d0 y_w4d0 vcm ckin ck_w4d0 ckb_w4d0 ckd_w4d0 ckdb_w4d0 vdd 0 sampler ws2=4u dum=0
cl_w4d0 o_w4d0 0 1p
xw4d1 vin o_w4d1 x_w4d1 y_w4d1 vcm ckin ck_w4d1 ckb_w4d1 ckd_w4d1 ckdb_w4d1 vdd 0 sampler ws2=4u dum=1
cl_w4d1 o_w4d1 0 1p
xw8d0 vin o_w8d0 x_w8d0 y_w8d0 vcm ckin ck_w8d0 ckb_w8d0 ckd_w8d0 ckdb_w8d0 vdd 0 sampler ws2=8u dum=0
cl_w8d0 o_w8d0 0 1p
xw8d1 vin o_w8d1 x_w8d1 y_w8d1 vcm ckin ck_w8d1 ckb_w8d1 ckd_w8d1 ckdb_w8d1 vdd 0 sampler ws2=8u dum=1
cl_w8d1 o_w8d1 0 1p
.ic v(o_w1d0)=1.65 v(x_w1d0)=1.65 v(o_w1d1)=1.65 v(x_w1d1)=1.65 v(o_w2d0)=1.65 v(x_w2d0)=1.65 v(o_w2d1)=1.65 v(x_w2d1)=1.65 v(o_w4d0)=1.65 v(x_w4d0)=1.65 v(o_w4d1)=1.65 v(x_w4d1)=1.65 v(o_w8d0)=1.65 v(x_w8d0)=1.65 v(o_w8d1)=1.65 v(x_w8d1)=1.65
.tran 0.1n 5u
.meas tran ped_w1d0 find v(o_w1d0,vin) at=4.99u
.meas tran ped_w1d1 find v(o_w1d1,vin) at=4.99u
.meas tran ped_w2d0 find v(o_w2d0,vin) at=4.99u
.meas tran ped_w2d1 find v(o_w2d1,vin) at=4.99u
.meas tran ped_w4d0 find v(o_w4d0,vin) at=4.99u
.meas tran ped_w4d1 find v(o_w4d1,vin) at=4.99u
.meas tran ped_w8d0 find v(o_w8d0,vin) at=4.99u
.meas tran ped_w8d1 find v(o_w8d1,vin) at=4.99u
.end
