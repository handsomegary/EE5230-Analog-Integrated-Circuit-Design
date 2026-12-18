* TB2: op amp open-loop DC transfer curve -> output swing and gain versus Vout
.lib 'cic018.l' TT
.include 'opamp.sp'
.option post=2 probe nomod measdgt=8
.temp 27
vdd vdd 0 3.3
vcm vcm 0 1.65
vid inn vcm dc 0
xop vcm inn out vdd 0 opamp
cl  out 0 1p
.dc vid -3m 3m 1u
.probe dc v(out)
.meas dc voh max v(out)
.meas dc vol min v(out)
.meas dc vos find v(inn,vcm) when v(out)=1.65
* small-signal gain |dVout/dVid| at the output levels used by the sampler
.meas dc g_065 deriv v(out) when v(out)=0.65
.meas dc g_165 deriv v(out) when v(out)=1.65
.meas dc g_265 deriv v(out) when v(out)=2.65
.meas dc idd  find i(vdd) when v(out)=1.65
.end
