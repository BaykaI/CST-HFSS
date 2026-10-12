' Dual-mode (Faraday) latching ferrite phase shifter, metallized Li-ferrite rod 3.2x3.2, 14.3 GHz
' Run in CST 2024: new empty MWS project, Macros -> Run, then Frequency Domain solver.
' State: mlev = abs(M)/Mr (0..1), msign = +1/-1; ports 1/2 = TE10 of 10x5 guide eps 2.55.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "Hin", "1.0"
  StoreParameter "L1", "4.45"
  StoreParameter "L2", "2.9"
  StoreParameter "Lcw", "8.0"
  StoreParameter "Lf", "35.0"
  StoreParameter "Lh", "6.0"
  StoreParameter "Lin", "5.0"
  StoreParameter "Lq", "23.0"
  StoreParameter "Lt", "7.0"
  StoreParameter "Lwt", "10.0"
  StoreParameter "M4pi", "2200.0"
  StoreParameter "a", "10.0"
  StoreParameter "a1", "6.4"
  StoreParameter "a2", "4.4"
  StoreParameter "b", "5.0"
  StoreParameter "bs", "s"
  StoreParameter "dHf", "20.0"
  StoreParameter "e1", "4.4"
  StoreParameter "e2", "9.0"
  StoreParameter "eps_f", "15.0"
  StoreParameter "eps_s", "40.0"
  StoreParameter "eps_w", "2.55"
  StoreParameter "gL", "2.0"
  StoreParameter "mlev", "1.0"
  StoreParameter "msign", "-1.0"
  StoreParameter "s", "3.2"
  StoreParameter "ts", "0.2"
  StoreParameter "wf", "s"
  s = ""
  s = s & "With Units" & vbLf
  s = s & ".Geometry ""mm""" & vbLf
  s = s & ".Frequency ""GHz""" & vbLf
  s = s & ".Time ""ns""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "001 units", s
  s = ""
  s = s & "MakeSureParameterExists ""a"", ""10.0""" & vbLf
  s = s & "MakeSureParameterExists ""b"", ""5.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_w"", ""2.55""" & vbLf
  s = s & "MakeSureParameterExists ""s"", ""3.2""" & vbLf
  s = s & "MakeSureParameterExists ""Lh"", ""6.0""" & vbLf
  s = s & "MakeSureParameterExists ""a1"", ""6.4""" & vbLf
  s = s & "MakeSureParameterExists ""e1"", ""4.4""" & vbLf
  s = s & "MakeSureParameterExists ""L1"", ""4.45""" & vbLf
  s = s & "MakeSureParameterExists ""a2"", ""4.4""" & vbLf
  s = s & "MakeSureParameterExists ""e2"", ""9.0""" & vbLf
  s = s & "MakeSureParameterExists ""L2"", ""2.9""" & vbLf
  s = s & "MakeSureParameterExists ""Lcw"", ""8.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lwt"", ""10.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lq"", ""23.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lt"", ""7.0""" & vbLf
  s = s & "MakeSureParameterExists ""ts"", ""0.2""" & vbLf
  s = s & "MakeSureParameterExists ""eps_s"", ""40.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lf"", ""35.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lin"", ""5.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_f"", ""15.0""" & vbLf
  s = s & "MakeSureParameterExists ""gL"", ""2.0""" & vbLf
  s = s & "MakeSureParameterExists ""M4pi"", ""2200.0""" & vbLf
  s = s & "MakeSureParameterExists ""dHf"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Hin"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""bs"", ""s""" & vbLf
  s = s & "MakeSureParameterExists ""wf"", ""s""" & vbLf
  AddToHistory "002 params", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fill""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_w""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0005""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.8"", ""0.9"", ""1.0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""d1""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""e1""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.6"", ""0.8"", ""1.0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""d2""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""e2""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.6"", ""0.8"", ""1.0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""ferdiel""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.5"", ""0.35"", ""0.35""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""slotmat""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_s""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.95"", ""0.95"", ""0.95""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""ferz1""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""msign*Hin""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "003 materials", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""0"", ""2*(Lin+Lh+L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "004 guide", s
  s = ""
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wT1_p""" & vbLf
  s = s & " .Curve ""wT1_c""" & vbLf
  s = s & " .Point ""-a/2"", ""b/2"", ""Lin""" & vbLf
  s = s & " .Point ""-a/2"", ""b/2"", ""Lin+Lh""" & vbLf
  s = s & " .Point ""-a/2"", ""bs/2"", ""Lin+Lh""" & vbLf
  s = s & " .Point ""-a/2"", ""b/2"", ""Lin""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wT1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""wT1_c:wT1_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wB1_p""" & vbLf
  s = s & " .Curve ""wB1_c""" & vbLf
  s = s & " .Point ""-a/2"", ""-b/2"", ""Lin""" & vbLf
  s = s & " .Point ""-a/2"", ""-bs/2"", ""Lin+Lh""" & vbLf
  s = s & " .Point ""-a/2"", ""-b/2"", ""Lin+Lh""" & vbLf
  s = s & " .Point ""-a/2"", ""-b/2"", ""Lin""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wB1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""wB1_c:wB1_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wT2_p""" & vbLf
  s = s & " .Curve ""wT2_c""" & vbLf
  s = s & " .Point ""-a/2"", ""b/2"", ""Lin+2*Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Point ""-a/2"", ""bs/2"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Point ""-a/2"", ""b/2"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Point ""-a/2"", ""b/2"", ""Lin+2*Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wT2""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""wT2_c:wT2_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wB2_p""" & vbLf
  s = s & " .Curve ""wB2_c""" & vbLf
  s = s & " .Point ""-a/2"", ""-b/2"", ""Lin+2*Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Point ""-a/2"", ""-b/2"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Point ""-a/2"", ""-bs/2"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Point ""-a/2"", ""-b/2"", ""Lin+2*Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wB2""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""wB2_c:wB2_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""pT""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""s/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""pB""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""c1a""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""d1""" & vbLf
  s = s & " .Xrange ""-a1/2"", ""a1/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh"", ""Lin+Lh+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""l1a""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-a/2"", ""-a1/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh"", ""Lin+Lh+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""r1a""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""a1/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh"", ""Lin+Lh+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""c2a""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""d2""" & vbLf
  s = s & " .Xrange ""-a2/2"", ""a2/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1"", ""Lin+Lh+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""l2a""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-a/2"", ""-a2/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1"", ""Lin+Lh+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""r2a""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""a2/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1"", ""Lin+Lh+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""c2b""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""d2""" & vbLf
  s = s & " .Xrange ""-a2/2"", ""a2/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2+2*Lq+Lf"", ""Lin+Lh+L1+2*L2+2*Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""l2b""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-a/2"", ""-a2/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2+2*Lq+Lf"", ""Lin+Lh+L1+2*L2+2*Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""r2b""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""a2/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2+2*Lq+Lf"", ""Lin+Lh+L1+2*L2+2*Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""c1b""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""d1""" & vbLf
  s = s & " .Xrange ""-a1/2"", ""a1/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+2*L2+2*Lq+Lf"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""l1b""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-a/2"", ""-a1/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+2*L2+2*Lq+Lf"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""r1b""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""a1/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+2*L2+2*Lq+Lf"", ""Lin+Lh+2*(L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""polA""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""ferdiel""" & vbLf
  s = s & " .Xrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2"", ""Lin+Lh+L1+L2+Lq""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rod""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""ferz1""" & vbLf
  s = s & " .Xrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2+Lq"", ""Lin+Lh+L1+L2+Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""polB""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""ferdiel""" & vbLf
  s = s & " .Xrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2+Lq+Lf"", ""Lin+Lh+L1+L2+2*Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""sL""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-a/2"", ""-s/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2"", ""Lin+Lh+L1+L2+2*Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""sR""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""s/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2"", ""Lin+Lh+L1+L2+2*Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "005 structure", s
  s = ""
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""slA_p""" & vbLf
  s = s & " .Curve ""slA_c""" & vbLf
  s = s & " .Point ""-s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2)+Lt""" & vbLf
  s = s & " .Point ""-s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2+Lq)-Lt""" & vbLf
  s = s & " .Point ""0"", ""-ts/2"", ""Lin+Lh+L1+L2+Lq""" & vbLf
  s = s & " .Point ""s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2+Lq)-Lt""" & vbLf
  s = s & " .Point ""s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2)+Lt""" & vbLf
  s = s & " .Point ""0"", ""-ts/2"", ""Lin+Lh+L1+L2""" & vbLf
  s = s & " .Point ""-s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2)+Lt""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""slA""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""slotmat""" & vbLf
  s = s & " .Thickness ""ts""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""slA_c:slA_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Transform" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""ps:slA""" & vbLf
  s = s & " .Origin ""Free""" & vbLf
  s = s & " .Center ""0"", ""0"", ""0""" & vbLf
  s = s & " .Angle ""0"", ""0"", ""45""" & vbLf
  s = s & " .MultipleObjects ""False""" & vbLf
  s = s & " .GroupObjects ""False""" & vbLf
  s = s & " .Repetitions ""1""" & vbLf
  s = s & " .MultipleSelection ""False""" & vbLf
  s = s & " .Transform ""Shape"", ""Rotate""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""slAclip""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""slotmat""" & vbLf
  s = s & " .Xrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2"", ""Lin+Lh+L1+L2+Lq""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Intersect ""ps:slA"", ""ps:slAclip""" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""slB_p""" & vbLf
  s = s & " .Curve ""slB_c""" & vbLf
  s = s & " .Point ""-s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2+Lq+Lf)+Lt""" & vbLf
  s = s & " .Point ""-s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2+2*Lq+Lf)-Lt""" & vbLf
  s = s & " .Point ""0"", ""-ts/2"", ""Lin+Lh+L1+L2+2*Lq+Lf""" & vbLf
  s = s & " .Point ""s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2+2*Lq+Lf)-Lt""" & vbLf
  s = s & " .Point ""s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2+Lq+Lf)+Lt""" & vbLf
  s = s & " .Point ""0"", ""-ts/2"", ""Lin+Lh+L1+L2+Lq+Lf""" & vbLf
  s = s & " .Point ""-s*0.7071068"", ""-ts/2"", ""(Lin+Lh+L1+L2+Lq+Lf)+Lt""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""slB""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""slotmat""" & vbLf
  s = s & " .Thickness ""ts""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""slB_c:slB_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Transform" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""ps:slB""" & vbLf
  s = s & " .Origin ""Free""" & vbLf
  s = s & " .Center ""0"", ""0"", ""0""" & vbLf
  s = s & " .Angle ""0"", ""0"", ""-45""" & vbLf
  s = s & " .MultipleObjects ""False""" & vbLf
  s = s & " .GroupObjects ""False""" & vbLf
  s = s & " .Repetitions ""1""" & vbLf
  s = s & " .MultipleSelection ""False""" & vbLf
  s = s & " .Transform ""Shape"", ""Rotate""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""slBclip""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""slotmat""" & vbLf
  s = s & " .Xrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Yrange ""-s/2"", ""s/2""" & vbLf
  s = s & " .Zrange ""Lin+Lh+L1+L2+Lq+Lf"", ""Lin+Lh+L1+L2+2*Lq+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Intersect ""ps:slB"", ""ps:slBclip""" & vbLf
  s = s & "Solid.Insert ""ps:polA"", ""ps:slA""" & vbLf
  s = s & "Solid.Insert ""ps:polB"", ""ps:slB""" & vbLf
  AddToHistory "006 polarizer plates", s
  s = ""
  s = s & "Solid.Insert ""ps:wg"", ""ps:wT1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:wB1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:wT2""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:wB2""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:pT""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:pB""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:c1a""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:l1a""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:r1a""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:c2a""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:l2a""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:r2a""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:c2b""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:l2b""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:r2b""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:c1b""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:l1b""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:r1b""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:polA""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:slA""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:rod""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:polB""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:slB""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:sL""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:sR""" & vbLf
  AddToHistory "007 insert", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & " .Xmin ""electric""" & vbLf
  s = s & " .Xmax ""electric""" & vbLf
  s = s & " .Ymin ""electric""" & vbLf
  s = s & " .Ymax ""electric""" & vbLf
  s = s & " .Zmin ""electric""" & vbLf
  s = s & " .Zmax ""electric""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "008 boundaries", s
  s = ""
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""1""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Full""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""0"", ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "009 port1", s
  s = ""
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""2""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Full""" & vbLf
  s = s & " .Orientation ""zmax""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""2*(Lin+Lh+L1+L2+Lq)+Lf"", ""2*(Lin+Lh+L1+L2+Lq)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "010 port2", s
  s = ""
  s = s & "Solver.FrequencyRange ""12.5"", ""16""" & vbLf
  s = s & "ChangeSolverType ""HF Time Domain""" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & " .SetMeshType ""Hex""" & vbLf
  s = s & " .Set ""Version"", 1%" & vbLf
  s = s & " .Set ""StepsPerWaveNear"", ""20""" & vbLf
  s = s & " .Set ""StepsPerWaveFar"", ""20""" & vbLf
  s = s & " .Set ""StepsPerBoxNear"", ""10""" & vbLf
  s = s & " .Set ""StepsPerBoxFar"", ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Solver" & vbLf
  s = s & " .Method ""Hexahedral""" & vbLf
  s = s & " .SteadyStateLimit ""-45""" & vbLf
  s = s & " .StimulationPort ""1""" & vbLf
  s = s & " .StimulationMode ""1""" & vbLf
  s = s & " .AutoNormImpedance ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "011 solver", s
  s = ""
  s = s & "Solver.StimulationPort ""1""" & vbLf
  AddToHistory "stimulation", s
  s = ""
  s = s & "Discretizer.PBAVersion ""2023101624""" & vbLf
  AddToHistory "set PBA version", s
  Plot.ZoomToStructure
End Sub
