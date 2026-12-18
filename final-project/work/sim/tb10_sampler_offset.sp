* TB10: op amp offset cancellation (auto-zero) check
* three samplers; the op amp noninverting input is shifted by -10 mV / 0 / +10 mV to emulate an input offset
* DC input 2.15 V: the held output must stay at Vin in all three cases
.lib 'cic018.l' TT
.include 'opamp.sp'
.include 'sampler.sp'
.option post=0 nomod runlvl=6 accurate delmax=20p measdgt=8
.temp 27
vdd  vdd 0 3.3
vin  vin 0 dc 2.15
vck  ckin 0 pulse(0 3.3 0 1n 1n 499n 1u)
vcm_m vcm_m 0 1.64
vcm_0 vcm_0 0 1.65
vcm_p vcm_p 0 1.66
xm vin o_m x_m y_m vcm_m ckin ck_m ckb_m ckd_m ckdb_m vdd 0 sampler
x0 vin o_0 x_0 y_0 vcm_0 ckin ck_0 ckb_0 ckd_0 ckdb_0 vdd 0 sampler
xp vin o_p x_p y_p vcm_p ckin ck_p ckb_p ckd_p ckdb_p vdd 0 sampler
cl_m o_m 0 1p
cl_0 o_0 0 1p
cl_p o_p 0 1p
.ic v(o_m)=1.64 v(x_m)=1.64 v(o_0)=1.65 v(x_0)=1.65 v(o_p)=1.66 v(x_p)=1.66
.tran 0.1n 5u
* output during the sampling phase (= VCM + offset) and held output error
.meas tran vo_samp_m find v(o_m) at=4.49u
.meas tran vo_samp_0 find v(o_0) at=4.49u
.meas tran vo_samp_p find v(o_p) at=4.49u
.meas tran err_m find v(o_m,vin) at=4.99u
.meas tran err_0 find v(o_0,vin) at=4.99u
.meas tran err_p find v(o_p,vin) at=4.99u
.end
