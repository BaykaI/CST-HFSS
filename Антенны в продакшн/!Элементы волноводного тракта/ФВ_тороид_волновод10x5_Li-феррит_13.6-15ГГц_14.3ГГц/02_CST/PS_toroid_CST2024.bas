' Latching ferrite phase shifter: rectangular Li-ferrite toroid in 10x5 guide eps 2.55, 14.3 GHz (non-reciprocal)
' Run in CST 2024: new empty MWS project, Macros -> Run, then Frequency Domain solver.
' State: mlev = abs(M)/Mr (0..1), msign = +1/-1 (circulating remanence).
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "Hin", "1.0"
  StoreParameter "L1", "3.2"
  StoreParameter "L2", "1.8"
  StoreParameter "Lf", "48.0"
  StoreParameter "Lin", "6.0"
  StoreParameter "M4pi", "2200.0"
  StoreParameter "a", "10.0"
  StoreParameter "b", "5.0"
  StoreParameter "dHf", "20.0"
  StoreParameter "dx", "12.0"
  StoreParameter "dy", "12.0"
  StoreParameter "eps_c", "20.0"
  StoreParameter "eps_f", "15.0"
  StoreParameter "eps_t1", "4.0"
  StoreParameter "eps_t2", "11.0"
  StoreParameter "eps_w", "2.55"
  StoreParameter "gL", "2.0"
  StoreParameter "mlev", "0.8"
  StoreParameter "msign", "-1.0"
  StoreParameter "th", "0.8"
  StoreParameter "tw", "1.2"
  StoreParameter "wt", "5.0"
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
  s = s & "MakeSureParameterExists ""dx"", ""12.0""" & vbLf
  s = s & "MakeSureParameterExists ""dy"", ""12.0""" & vbLf
  s = s & "MakeSureParameterExists ""wt"", ""5.0""" & vbLf
  s = s & "MakeSureParameterExists ""tw"", ""1.2""" & vbLf
  s = s & "MakeSureParameterExists ""th"", ""0.8""" & vbLf
  s = s & "MakeSureParameterExists ""Lf"", ""48.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_f"", ""15.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_c"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""L1"", ""3.2""" & vbLf
  s = s & "MakeSureParameterExists ""eps_t1"", ""4.0""" & vbLf
  s = s & "MakeSureParameterExists ""L2"", ""1.8""" & vbLf
  s = s & "MakeSureParameterExists ""eps_t2"", ""11.0""" & vbLf
  s = s & "MakeSureParameterExists ""gL"", ""2.0""" & vbLf
  s = s & "MakeSureParameterExists ""M4pi"", ""2200.0""" & vbLf
  s = s & "MakeSureParameterExists ""dHf"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Hin"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lin"", ""6.0""" & vbLf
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
  s = s & " .Name ""win""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_c""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.9"", ""0.9"", ""0.5""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_t1""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.6"", ""0.6"", ""0.9""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_t2""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.4"", ""0.4"", ""0.8""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_L""" & vbLf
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
  s = s & " .DispCoeff4MuY ""(msign)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_R""" & vbLf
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
  s = s & " .DispCoeff4MuY ""-(msign)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_T""" & vbLf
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
  s = s & " .DispCoeff4MuX ""(msign)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_B""" & vbLf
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
  s = s & " .DispCoeff4MuX ""-(msign)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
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
  s = s & " .Zrange ""0"", ""2*Lin+(2*(L1+L2)+Lf)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "004 waveguide fill", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""(0)-wt/2"", ""(0)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(Lin)"", ""(Lin)+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""(0)-wt/2"", ""(0)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(Lin)+L1"", ""(Lin)+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""(0)-wt/2"", ""(0)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(Lin)+L1+L2+Lf"", ""(Lin)+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""(0)-wt/2"", ""(0)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(Lin)+L1+2*L2+Lf"", ""(Lin)+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""fer1_L""" & vbLf
  s = s & " .Xrange ""(0)-wt/2"", ""(0)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(Lin)+L1+L2"", ""(Lin)+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""fer1_R""" & vbLf
  s = s & " .Xrange ""(0)+wt/2-tw"", ""(0)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(Lin)+L1+L2"", ""(Lin)+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""fer1_T""" & vbLf
  s = s & " .Xrange ""(0)-wt/2+tw"", ""(0)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(Lin)+L1+L2"", ""(Lin)+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""fer1_B""" & vbLf
  s = s & " .Xrange ""(0)-wt/2+tw"", ""(0)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(Lin)+L1+L2"", ""(Lin)+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win1""" & vbLf
  s = s & " .Component ""ps""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""(0)-wt/2+tw"", ""(0)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(Lin)+L1+L2"", ""(Lin)+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "005 phase shifter", s
  s = ""
  s = s & "Solid.Insert ""ps:wg"", ""ps:tr1a1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:tr2a1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:tr2b1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:tr1b1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:torL1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:torR1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:torT1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:torB1""" & vbLf
  s = s & "Solid.Insert ""ps:wg"", ""ps:win1""" & vbLf
  AddToHistory "006 insert", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & " .Xmin ""electric""" & vbLf
  s = s & " .Xmax ""electric""" & vbLf
  s = s & " .Ymin ""electric""" & vbLf
  s = s & " .Ymax ""electric""" & vbLf
  s = s & " .Zmin ""electric""" & vbLf
  s = s & " .Zmax ""electric""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "007 boundaries", s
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
  AddToHistory "008 port1", s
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
  s = s & " .Zrange ""2*Lin+(2*(L1+L2)+Lf)"", ""2*Lin+(2*(L1+L2)+Lf)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "009 port2", s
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
  AddToHistory "010 solver", s
  s = ""
  s = s & "Solver.StimulationPort ""All""" & vbLf
  AddToHistory "stimulation all", s
  s = ""
  s = s & "Discretizer.PBAVersion ""2023101624""" & vbLf
  AddToHistory "set PBA version", s
  s = ""
  s = s & "Solver.StimulationPort ""1""" & vbLf
  AddToHistory "stimulation port 1", s
  Plot.ZoomToStructure
End Sub
