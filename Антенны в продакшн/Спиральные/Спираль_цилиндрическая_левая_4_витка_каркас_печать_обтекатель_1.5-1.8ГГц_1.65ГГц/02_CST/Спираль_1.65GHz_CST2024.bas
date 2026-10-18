' Helix antenna 1.5-1.8 GHz (reverse model), left-hand winding, Kraus feed in sealant, radome.
' Run in CST 2024: new empty MWS project, Macros -> Run, then start the Time Domain solver.
Option Explicit

Sub Main()
  Dim s As String
  s = ""
  s = s & "With Units" & vbLf
  s = s & ".Geometry ""mm""" & vbLf
  s = s & ".Frequency ""GHz""" & vbLf
  s = s & ".Time ""ns""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "units", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Former""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""2.7""" & vbLf
  s = s & ".Mue ""1""" & vbLf
  s = s & ".TanD ""0.01""" & vbLf
  s = s & ".TanDFreq ""1.65""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".Colour ""0.95"",""0.93"",""0.8""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "material Former", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""PTFE""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""2.1""" & vbLf
  s = s & ".Mue ""1""" & vbLf
  s = s & ".TanD ""0.0002""" & vbLf
  s = s & ".TanDFreq ""1.65""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".Colour ""0.9"",""0.9"",""0.9""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "material PTFE", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Radome""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""2.9""" & vbLf
  s = s & ".Mue ""1""" & vbLf
  s = s & ".TanD ""0.01""" & vbLf
  s = s & ".TanDFreq ""1.65""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".Colour ""0.8"",""0.85"",""1""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "material Radome", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""RTV""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""3""" & vbLf
  s = s & ".Mue ""1""" & vbLf
  s = s & ".TanD ""0.02""" & vbLf
  s = s & ".TanDFreq ""1.65""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".Colour ""0.95"",""0.6"",""0.55""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "material RTV", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Gnd""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""50.950000""" & vbLf
  s = s & ".InnerRadius ""0.000000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-5.000000"", ""0.000000""" & vbLf
  s = s & ".Xcenter ""0.000000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""GHole""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""3.350000""" & vbLf
  s = s & ".InnerRadius ""0.000000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-5.000000"", ""0.000000""" & vbLf
  s = s & ".Xcenter ""-29.500000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Subtract ""ant:Gnd"", ""ant:GHole""" & vbLf
  AddToHistory "ground", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Ptfe""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PTFE""" & vbLf
  s = s & ".OuterRadius ""3.350000""" & vbLf
  s = s & ".InnerRadius ""1.000000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-15.000000"", ""0.000000""" & vbLf
  s = s & ".Xcenter ""-29.500000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Shield""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""4.150000""" & vbLf
  s = s & ".InnerRadius ""3.350000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-15.000000"", ""-5.000000""" & vbLf
  s = s & ".Xcenter ""-29.500000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Pin""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""1.000000""" & vbLf
  s = s & ".InnerRadius ""0.000000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-15.000000"", ""0.000000""" & vbLf
  s = s & ".Xcenter ""-29.500000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "coax", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Lead""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""0.625000""" & vbLf
  s = s & ".InnerRadius ""0.000000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""0.000000"", ""1.628700""" & vbLf
  s = s & ".Xcenter ""-29.500000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Sphere" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Knee00""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".CenterRadius ""0.625000""" & vbLf
  s = s & ".TopRadius ""0""" & vbLf
  s = s & ".BottomRadius ""0""" & vbLf
  s = s & ".Center ""-29.500000"", ""0.000000"", ""1.628700""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Jog""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""0.625000""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""x""" & vbLf
  s = s & ".Xrange ""-29.500000"", ""-25.210000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Zcenter ""1.628700""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Sphere" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Knee0""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".CenterRadius ""0.625000""" & vbLf
  s = s & ".TopRadius ""0""" & vbLf
  s = s & ".BottomRadius ""0""" & vbLf
  s = s & ".Center ""-25.210000"", ""0.000000"", ""1.628700""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "lead", s
  s = ""
  s = s & "With AnalyticalCurve" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""p_Low""" & vbLf
  s = s & ".Curve ""c_Low""" & vbLf
  s = s & ".LawX ""25.210000*cos(3.14159265+-1.00000000*t)""" & vbLf
  s = s & ".LawY ""25.210000*sin(3.14159265+-1.00000000*t)""" & vbLf
  s = s & ".LawZ ""1.628700+-0.31619657*t""" & vbLf
  s = s & ".ParameterRange ""0"", ""0.85358294""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "Low curve", s
  s = ""
  s = s & "WCS.ActivateWCS ""local""" & vbLf
  s = s & "WCS.SetOrigin ""-25.210000"", ""0.000000"", ""1.628700""" & vbLf
  s = s & "WCS.SetNormal ""0.00000000"", ""0.99992135"", ""-0.01254152""" & vbLf
  s = s & "WCS.SetUVector ""-1.00000000"", ""0.00000000"", ""0.00000000""" & vbLf
  s = s & "With Circle" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""q_Low""" & vbLf
  s = s & ".Curve ""c_Low""" & vbLf
  s = s & ".Radius ""0.625000""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "Low profile", s
  s = ""
  s = s & "With SweepCurve" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Low""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Twistangle ""0.0""" & vbLf
  s = s & ".Taperangle ""0.0""" & vbLf
  s = s & ".ProjectProfileToPathAdvanced ""True""" & vbLf
  s = s & ".Path ""c_Low:p_Low""" & vbLf
  s = s & ".Curve ""c_Low:q_Low""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "Low sweep", s
  s = ""
  s = s & "With Sphere" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Knee1""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".CenterRadius ""0.625000""" & vbLf
  s = s & ".TopRadius ""0""" & vbLf
  s = s & ".BottomRadius ""0""" & vbLf
  s = s & ".Center ""-16.570208"", ""18.999271"", ""1.358800""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "knee1", s
  s = ""
  s = s & "With AnalyticalCurve" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""p_Ramp""" & vbLf
  s = s & ".Curve ""c_Ramp""" & vbLf
  s = s & ".LawX ""25.210000*cos(2.28800971+-1.00000000*t)""" & vbLf
  s = s & ".LawY ""25.210000*sin(2.28800971+-1.00000000*t)""" & vbLf
  s = s & ".LawZ ""1.358800+1.58524690*t""" & vbLf
  s = s & ".ParameterRange ""0"", ""6.28318531""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "Ramp curve", s
  s = ""
  s = s & "WCS.ActivateWCS ""local""" & vbLf
  s = s & "WCS.SetOrigin ""-16.570208"", ""18.999271"", ""1.358800""" & vbLf
  s = s & "WCS.SetNormal ""0.75215468"", ""0.65599147"", ""0.06275772""" & vbLf
  s = s & "WCS.SetUVector ""-0.65728712"", ""0.75364026"", ""0.00000000""" & vbLf
  s = s & "With Circle" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""q_Ramp""" & vbLf
  s = s & ".Curve ""c_Ramp""" & vbLf
  s = s & ".Radius ""0.625000""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "Ramp profile", s
  s = ""
  s = s & "With SweepCurve" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Ramp""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Twistangle ""0.0""" & vbLf
  s = s & ".Taperangle ""0.0""" & vbLf
  s = s & ".ProjectProfileToPathAdvanced ""True""" & vbLf
  s = s & ".Path ""c_Ramp:p_Ramp""" & vbLf
  s = s & ".Curve ""c_Ramp:q_Ramp""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "Ramp sweep", s
  s = ""
  s = s & "With Sphere" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Knee2""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".CenterRadius ""0.625000""" & vbLf
  s = s & ".TopRadius ""0""" & vbLf
  s = s & ".BottomRadius ""0""" & vbLf
  s = s & ".Center ""-16.570208"", ""18.999271"", ""11.319200""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "knee2", s
  s = ""
  s = s & "With AnalyticalCurve" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""p_Helix""" & vbLf
  s = s & ".Curve ""c_Helix""" & vbLf
  s = s & ".LawX ""25.210000*cos(-3.99517559+-1.00000000*t)""" & vbLf
  s = s & ".LawY ""25.210000*sin(-3.99517559+-1.00000000*t)""" & vbLf
  s = s & ".LawZ ""11.319200+1.12368164*t""" & vbLf
  s = s & ".ParameterRange ""0"", ""18.84955592""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "Helix curve", s
  s = ""
  s = s & "WCS.ActivateWCS ""local""" & vbLf
  s = s & "WCS.SetOrigin ""-16.570208"", ""18.999271"", ""11.319200""" & vbLf
  s = s & "WCS.SetNormal ""0.75289273"", ""0.65663516"", ""0.04452864""" & vbLf
  s = s & "WCS.SetUVector ""-0.65728712"", ""0.75364026"", ""0.00000000""" & vbLf
  s = s & "With Circle" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""q_Helix""" & vbLf
  s = s & ".Curve ""c_Helix""" & vbLf
  s = s & ".Radius ""0.625000""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "Helix profile", s
  s = ""
  s = s & "With SweepCurve" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Helix""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Twistangle ""0.0""" & vbLf
  s = s & ".Taperangle ""0.0""" & vbLf
  s = s & ".ProjectProfileToPathAdvanced ""True""" & vbLf
  s = s & ".Path ""c_Helix:p_Helix""" & vbLf
  s = s & ".Curve ""c_Helix:q_Helix""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "Helix sweep", s
  s = ""
  s = s & "With Sphere" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""End""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".CenterRadius ""0.625000""" & vbLf
  s = s & ".TopRadius ""0""" & vbLf
  s = s & ".BottomRadius ""0""" & vbLf
  s = s & ".Center ""-16.570208"", ""18.999271"", ""32.500100""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "end", s
  s = ""
  s = s & "With Rotate" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Rtv""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""RTV""" & vbLf
  s = s & ".Mode ""Pointlist""" & vbLf
  s = s & ".StartAngle ""131.0933""" & vbLf
  s = s & ".Angle ""48.9067""" & vbLf
  s = s & ".Height ""0.0""" & vbLf
  s = s & ".RadiusRatio ""1.0""" & vbLf
  s = s & ".NSteps ""0""" & vbLf
  s = s & ".SplitClosedEdges ""True""" & vbLf
  s = s & ".SegmentedProfile ""False""" & vbLf
  s = s & ".SimplifySolid ""True""" & vbLf
  s = s & ".UseAdvancedSegmentedRotation ""True""" & vbLf
  s = s & ".CutEndOff ""False""" & vbLf
  s = s & ".Origin ""0.0"", ""0.0"", ""0.0""" & vbLf
  s = s & ".Rvector ""1.0"", ""0.0"", ""0.0""" & vbLf
  s = s & ".Zvector ""0.0"", ""0.0"", ""1.0""" & vbLf
  s = s & ".Point ""25.2100"", ""0.0000""" & vbLf
  s = s & ".LineTo ""30.2160"", ""0.0000""" & vbLf
  s = s & ".LineTo ""30.2160"", ""2.5838""" & vbLf
  s = s & ".LineTo ""25.2100"", ""2.5838""" & vbLf
  s = s & ".LineTo ""25.2100"", ""0.0000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "rtv band", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""RtvPost""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""RTV""" & vbLf
  s = s & ".OuterRadius ""3.500000""" & vbLf
  s = s & ".InnerRadius ""0.000000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""0.000000"", ""2.228700""" & vbLf
  s = s & ".Xcenter ""-29.500000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ant:Rtv"", ""ant:RtvPost""" & vbLf
  AddToHistory "rtv post", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Lead""" & vbLf
  AddToHistory "rtv insert Lead", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Knee0""" & vbLf
  AddToHistory "rtv insert Knee0", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Jog""" & vbLf
  AddToHistory "rtv insert Jog", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Knee00""" & vbLf
  AddToHistory "rtv insert Knee00", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Low""" & vbLf
  AddToHistory "rtv insert Low", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Knee1""" & vbLf
  AddToHistory "rtv insert Knee1", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Ramp""" & vbLf
  AddToHistory "rtv insert Ramp", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Knee2""" & vbLf
  AddToHistory "rtv insert Knee2", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:Helix""" & vbLf
  AddToHistory "rtv insert Helix", s
  s = ""
  s = s & "Solid.Insert ""ant:Rtv"", ""ant:End""" & vbLf
  AddToHistory "rtv insert End", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Wall""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Former""" & vbLf
  s = s & ".OuterRadius ""24.580000""" & vbLf
  s = s & ".InnerRadius ""21.580000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""0.000000"", ""37.900000""" & vbLf
  s = s & ".Xcenter ""0.000000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Floor""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Former""" & vbLf
  s = s & ".OuterRadius ""21.580000""" & vbLf
  s = s & ".InnerRadius ""10.500000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""0.000000"", ""2.500000""" & vbLf
  s = s & ".Xcenter ""0.000000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ant:Wall"", ""ant:Floor""" & vbLf
  AddToHistory "former", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Lead""" & vbLf
  AddToHistory "insert Lead", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Knee0""" & vbLf
  AddToHistory "insert Knee0", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Jog""" & vbLf
  AddToHistory "insert Jog", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Knee00""" & vbLf
  AddToHistory "insert Knee00", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Low""" & vbLf
  AddToHistory "insert Low", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Knee1""" & vbLf
  AddToHistory "insert Knee1", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Ramp""" & vbLf
  AddToHistory "insert Ramp", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Knee2""" & vbLf
  AddToHistory "insert Knee2", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:Helix""" & vbLf
  AddToHistory "insert Helix", s
  s = ""
  s = s & "Solid.Insert ""ant:Wall"", ""ant:End""" & vbLf
  AddToHistory "insert End", s
  s = ""
  s = s & "With Rotate" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Dome""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Radome""" & vbLf
  s = s & ".Mode ""Pointlist""" & vbLf
  s = s & ".StartAngle ""0.0""" & vbLf
  s = s & ".Angle ""360""" & vbLf
  s = s & ".Height ""0.0""" & vbLf
  s = s & ".RadiusRatio ""1.0""" & vbLf
  s = s & ".NSteps ""0""" & vbLf
  s = s & ".SplitClosedEdges ""True""" & vbLf
  s = s & ".SegmentedProfile ""False""" & vbLf
  s = s & ".SimplifySolid ""True""" & vbLf
  s = s & ".UseAdvancedSegmentedRotation ""True""" & vbLf
  s = s & ".CutEndOff ""False""" & vbLf
  s = s & ".Origin ""0.0"", ""0.0"", ""0.0""" & vbLf
  s = s & ".Rvector ""1.0"", ""0.0"", ""0.0""" & vbLf
  s = s & ".Zvector ""0.0"", ""0.0"", ""1.0""" & vbLf
  s = s & ".Point ""39.0000"", ""0.0000""" & vbLf
  s = s & ".LineTo ""38.8992"", ""5.0000""" & vbLf
  s = s & ".LineTo ""38.5366"", ""10.0000""" & vbLf
  s = s & ".LineTo ""37.8693"", ""15.0000""" & vbLf
  s = s & ".LineTo ""36.8709"", ""20.0000""" & vbLf
  s = s & ".LineTo ""35.5215"", ""25.0000""" & vbLf
  s = s & ".LineTo ""33.8049"", ""30.0000""" & vbLf
  s = s & ".LineTo ""31.7074"", ""35.0000""" & vbLf
  s = s & ".LineTo ""29.2172"", ""40.0000""" & vbLf
  s = s & ".LineTo ""26.3236"", ""45.0000""" & vbLf
  s = s & ".LineTo ""23.0168"", ""50.0000""" & vbLf
  s = s & ".LineTo ""19.2881"", ""55.0000""" & vbLf
  s = s & ".LineTo ""15.1294"", ""60.0000""" & vbLf
  s = s & ".LineTo ""10.5332"", ""65.0000""" & vbLf
  s = s & ".LineTo ""5.4922"", ""70.0000""" & vbLf
  s = s & ".LineTo ""0.0000"", ""75.0000""" & vbLf
  s = s & ".LineTo ""0.0000"", ""70.2000""" & vbLf
  s = s & ".LineTo ""3.4265"", ""67.8245""" & vbLf
  s = s & ".LineTo ""8.3728"", ""62.9185""" & vbLf
  s = s & ".LineTo ""12.8720"", ""58.0242""" & vbLf
  s = s & ".LineTo ""16.9323"", ""53.1425""" & vbLf
  s = s & ".LineTo ""20.5629"", ""48.2742""" & vbLf
  s = s & ".LineTo ""23.7736"", ""43.4197""" & vbLf
  s = s & ".LineTo ""26.5754"", ""38.5785""" & vbLf
  s = s & ".LineTo ""28.9803"", ""33.7499""" & vbLf
  s = s & ".LineTo ""31.0014"", ""28.9320""" & vbLf
  s = s & ".LineTo ""32.6528"", ""24.1219""" & vbLf
  s = s & ".LineTo ""33.9499"", ""19.3159""" & vbLf
  s = s & ".LineTo ""34.9098"", ""14.5092""" & vbLf
  s = s & ".LineTo ""35.5521"", ""9.6958""" & vbLf
  s = s & ".LineTo ""35.9021"", ""4.8670""" & vbLf
  s = s & ".LineTo ""36.0000"", ""0.0000""" & vbLf
  s = s & ".LineTo ""39.0000"", ""0.0000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Flange""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Radome""" & vbLf
  s = s & ".OuterRadius ""50.950000""" & vbLf
  s = s & ".InnerRadius ""37.500000""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""0.000000"", ""3.000000""" & vbLf
  s = s & ".Xcenter ""0.000000""" & vbLf
  s = s & ".Ycenter ""0.000000""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ant:Dome"", ""ant:Flange""" & vbLf
  AddToHistory "radome", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & ".Xmin ""expanded open""" & vbLf
  s = s & ".Xmax ""expanded open""" & vbLf
  s = s & ".Ymin ""expanded open""" & vbLf
  s = s & ".Ymax ""expanded open""" & vbLf
  s = s & ".Zmin ""open""" & vbLf
  s = s & ".Zmax ""expanded open""" & vbLf
  s = s & ".Xsymmetry ""none""" & vbLf
  s = s & ".Ysymmetry ""none""" & vbLf
  s = s & ".Zsymmetry ""none""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boundaries", s
  s = ""
  s = s & "With Port" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".PortNumber ""1""" & vbLf
  s = s & ".Label ""coax""" & vbLf
  s = s & ".NumberOfModes ""1""" & vbLf
  s = s & ".AdjustPolarization ""False""" & vbLf
  s = s & ".PolarizationAngle ""0.0""" & vbLf
  s = s & ".ReferencePlaneDistance ""0""" & vbLf
  s = s & ".Coordinates ""Free""" & vbLf
  s = s & ".Orientation ""zmin""" & vbLf
  s = s & ".PortOnBound ""True""" & vbLf
  s = s & ".ClipPickedPortToBound ""False""" & vbLf
  s = s & ".Xrange ""-33.650000"", ""-25.350000""" & vbLf
  s = s & ".Yrange ""-4.150000"", ""4.150000""" & vbLf
  s = s & ".Zrange ""-15.000000"", ""-15.000000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "port", s
  s = ""
  s = s & "Solver.FrequencyRange ""1"", ""2.3""" & vbLf
  AddToHistory "frequency", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1300""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.3""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1500""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.5""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1575""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.575""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1650""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.65""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1800""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.8""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff2000""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""2""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield monitors", s
  s = ""
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""0""" & vbLf
  s = s & ".SetPosition2 ""0""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""15""" & vbLf
  s = s & ".SetPosition2 ""0""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""15""" & vbLf
  s = s & ".SetPosition2 ""90""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""15""" & vbLf
  s = s & ".SetPosition2 ""180""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""15""" & vbLf
  s = s & ".SetPosition2 ""270""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""0""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""45""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""90""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""135""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""180""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""225""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""270""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""315""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf
  s = s & ".SetPosition1 ""180""" & vbLf
  s = s & ".SetPosition2 ""0""" & vbLf
  s = s & ".SetPosition3 ""100000""" & vbLf
  s = s & ".Orientation ""All""" & vbLf
  s = s & ".Origin ""zero""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield probes", s
  s = ""
  s = s & "With Mesh" & vbLf
  s = s & ".MeshType ""PBA""" & vbLf
  s = s & ".SetCreator ""High Frequency""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & ".SetMeshType ""Hex""" & vbLf
  s = s & ".Set ""Version"", 1%" & vbLf
  s = s & ".Set ""StepsPerWaveNear"", ""20""" & vbLf
  s = s & ".Set ""StepsPerWaveFar"", ""20""" & vbLf
  s = s & ".Set ""WavelengthRefinementSameAsNear"", ""1""" & vbLf
  s = s & ".Set ""StepsPerBoxNear"", ""20""" & vbLf
  s = s & ".Set ""StepsPerBoxFar"", ""1""" & vbLf
  s = s & ".Set ""RatioLimitGeometry"", ""20""" & vbLf
  s = s & ".Set ""EquilibrateOn"", ""1""" & vbLf
  s = s & ".Set ""Equilibrate"", ""1.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "mesh", s
  s = ""
  s = s & "ChangeSolverType ""HF Time Domain""" & vbLf
  s = s & "With Solver" & vbLf
  s = s & ".Method ""Hexahedral""" & vbLf
  s = s & ".CalculationType ""TD-S""" & vbLf
  s = s & ".StimulationPort ""1""" & vbLf
  s = s & ".StimulationMode ""1""" & vbLf
  s = s & ".SteadyStateLimit ""-40""" & vbLf
  s = s & ".MeshAdaption ""False""" & vbLf
  s = s & ".AutoNormImpedance ""True""" & vbLf
  s = s & ".NormingImpedance ""50""" & vbLf
  s = s & ".CalculateModesOnly ""False""" & vbLf
  s = s & ".SParaSymmetry ""False""" & vbLf
  s = s & ".StoreTDResultsInCache ""False""" & vbLf
  s = s & ".FullDeembedding ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "solver", s
  Plot.ZoomToStructure
End Sub
