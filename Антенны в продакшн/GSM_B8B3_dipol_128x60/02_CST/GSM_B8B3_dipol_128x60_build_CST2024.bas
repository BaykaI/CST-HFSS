' GSM/LTE B8 (880-960 MHz) + B3 (1710-1880 MHz) printed dipole on FR4 1.0 mm, board 128.16 x 60 mm, edge SMA.
' Usage (CST 2024 and newer): New empty MW&RF&OPTICAL project -> Home -> Macros -> Run VBA macro (or open and Run).
' Builds the parametric model in the History List: board, copper, feed, SMA with discrete port inside, farfield monitors,
' open boundaries, hexahedral mesh, Time Domain solver. Then start the solver (Simulation -> Start).
Sub Main()
  Dim s As String
  StoreParameter "sleeve", "1.0"
  StoreParameter "Lb", "128.16327360282983"
  StoreParameter "Wb", "60.0"
  StoreParameter "t_sub", "1.0"
  StoreParameter "t_cu", "0.035"
  StoreParameter "eps", "4.5"
  StoreParameter "tand", "0.022"
  StoreParameter "ec", "0.3"
  StoreParameter "xf", "60.2365481322035"
  StoreParameter "g", "2.0"
  StoreParameter "wcen", "8.0"
  StoreParameter "ws", "3.0"
  StoreParameter "Lsl", "1.0"
  StoreParameter "tp", "3.743619622187288"
  StoreParameter "hp", "1.9918361058483316"
  StoreParameter "L3", "48.13904858855602"
  StoreParameter "w3", "2.9545869244499796"
  StoreParameter "s3", "0.5"
  StoreParameter "xn", "4.377441158608648"
  StoreParameter "wn", "1.567901792194679"
  StoreParameter "tn0", "2.508539366413969"
  StoreParameter "yn", "4.046195254419668"
  StoreParameter "wm", "1.9"
  StoreParameter "vr", "0.3"
  StoreParameter "Lcab", "0.0"
  StoreParameter "rcab", "1.5"
  StoreParameter "sma", "1.0"
  StoreParameter "Lsma", "8.0"
  StoreParameter "ffmon", "1.0"
  StoreParameter "fmin", "0.6"
  StoreParameter "fmax", "2.4"
  StoreParameter "Wc", "60.0"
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
  s = s & ".Name ""FR4""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""eps""" & vbLf
  s = s & ".Mue ""1""" & vbLf
  s = s & ".TanD ""tand""" & vbLf
  s = s & ".TanDFreq ""1.5""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".Colour ""0.85"",""0.80"",""0.35""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Cu""" & vbLf
  s = s & ".Type ""Lossy metal""" & vbLf
  s = s & ".Sigma ""5.8e7""" & vbLf
  s = s & ".Mue ""1""" & vbLf
  s = s & ".Rho ""8930""" & vbLf
  s = s & ".Colour ""1"",""0.6"",""0.2""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "materials", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Board""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""FR4""" & vbLf
  s = s & ".Xrange ""0"", ""Lb""" & vbLf
  s = s & ".Yrange ""-Wb/2"", ""Wb/2""" & vbLf
  s = s & ".Zrange ""-t_sub"", ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "board", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Cold""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""0"", ""xf""" & vbLf
  s = s & ".Yrange ""-wcen/2"", ""wcen/2""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SlvT""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""0"", ""xf""" & vbLf
  s = s & ".Yrange ""wcen/2+ws"", ""(Wb/2-ec)""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SlvB""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""0"", ""xf""" & vbLf
  s = s & ".Yrange ""-(Wb/2-ec)"", ""-(wcen/2+ws)""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Brg""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""Lsl"", ""xf""" & vbLf
  s = s & ".Yrange ""-(Wb/2-ec)"", ""(Wb/2-ec)""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ant:Cold"", ""ant:SlvT""" & vbLf
  s = s & "Solid.Add ""ant:Cold"", ""ant:SlvB""" & vbLf
  s = s & "Solid.Add ""ant:Cold"", ""ant:Brg""" & vbLf
  AddToHistory "cold arm", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Pad""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)"", ""(xf+g)+tp""" & vbLf
  s = s & ".Yrange ""-hp"", ""hp""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""B3""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)"", ""(xf+g)+L3""" & vbLf
  s = s & ".Yrange ""-w3/2"", ""w3/2""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Plate""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)+xn"", ""Lb-ec""" & vbLf
  s = s & ".Yrange ""-(Wb/2-ec)"", ""(Wb/2-ec)""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Cut""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)+xn"", ""(xf+g)+L3+s3""" & vbLf
  s = s & ".Yrange ""-(w3/2+s3)"", ""w3/2+s3""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Subtract ""ant:Plate"", ""ant:Cut""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""NkT1""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)+tn0"", ""(xf+g)+tn0+wn""" & vbLf
  s = s & ".Yrange ""hp-0.5"", ""yn""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""NkT2""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)+tn0"", ""(xf+g)+xn+0.2""" & vbLf
  s = s & ".Yrange ""yn-wn"", ""yn""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""NkB1""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)+tn0"", ""(xf+g)+tn0+wn""" & vbLf
  s = s & ".Yrange ""-yn"", ""-(hp-0.5)""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""NkB2""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""(xf+g)+tn0"", ""(xf+g)+xn+0.2""" & vbLf
  s = s & ".Yrange ""-yn"", ""-(yn-wn)""" & vbLf
  s = s & ".Zrange ""0"", ""t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ant:Pad"", ""ant:B3""" & vbLf
  s = s & "Solid.Add ""ant:Pad"", ""ant:Plate""" & vbLf
  s = s & "Solid.Add ""ant:Pad"", ""ant:NkT1""" & vbLf
  s = s & "Solid.Add ""ant:Pad"", ""ant:NkT2""" & vbLf
  s = s & "Solid.Add ""ant:Pad"", ""ant:NkB1""" & vbLf
  s = s & "Solid.Add ""ant:Pad"", ""ant:NkB2""" & vbLf
  AddToHistory "hot arm", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Line""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""0"", ""(xf+g)+tp/2+vr""" & vbLf
  s = s & ".Yrange ""-wm/2"", ""wm/2""" & vbLf
  s = s & ".Zrange ""-t_sub-t_cu"", ""-t_sub""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Via""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""vr""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-t_sub-t_cu"", ""t_cu""" & vbLf
  s = s & ".Xcenter ""(xf+g)+tp/2""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "feed", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""PTFE""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""2.1""" & vbLf
  s = s & ".Mue ""1""" & vbLf
  s = s & ".Colour ""0.9"",""0.9"",""0.9""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "PTFE", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaBody""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""3.2""" & vbLf
  s = s & ".InnerRadius ""2.05""" & vbLf
  s = s & ".Axis ""x""" & vbLf
  s = s & ".Xrange ""-Lsma"", ""-0.5""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Zcenter ""(-t_sub-t_cu-0.635)""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaDiel""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PTFE""" & vbLf
  s = s & ".OuterRadius ""2.05""" & vbLf
  s = s & ".InnerRadius ""0.635""" & vbLf
  s = s & ".Axis ""x""" & vbLf
  s = s & ".Xrange ""-Lsma"", ""-0.5""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Zcenter ""(-t_sub-t_cu-0.635)""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaPin""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""0.635""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""x""" & vbLf
  s = s & ".Xrange ""-Lsma"", ""3""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Zcenter ""(-t_sub-t_cu-0.635)""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaLegT""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-0.5"", ""3""" & vbLf
  s = s & ".Yrange ""-2.5"", ""2.5""" & vbLf
  s = s & ".Zrange ""t_cu"", ""t_cu+0.5""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaRiser""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-1.0"", ""-0.5""" & vbLf
  s = s & ".Yrange ""-2.5"", ""2.5""" & vbLf
  s = s & ".Zrange ""t_cu"", ""(-t_sub-t_cu-0.635)+3.2""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""sma:SmaBody"", ""sma:SmaLegT""" & vbLf
  s = s & "Solid.Add ""sma:SmaBody"", ""sma:SmaRiser""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaLegB0""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-0.5"", ""3""" & vbLf
  s = s & ".Yrange ""2.6"", ""4.2""" & vbLf
  s = s & ".Zrange ""-t_sub-t_cu-0.4"", ""-t_sub-t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaVia0""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""0.3""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-t_sub-t_cu"", ""t_cu""" & vbLf
  s = s & ".Xcenter ""1.5""" & vbLf
  s = s & ".Ycenter ""3.4""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""sma:SmaBody"", ""sma:SmaLegB0""" & vbLf
  s = s & "Solid.Add ""sma:SmaBody"", ""sma:SmaVia0""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaLegB1""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-0.5"", ""3""" & vbLf
  s = s & ".Yrange ""-4.2"", ""-2.6""" & vbLf
  s = s & ".Zrange ""-t_sub-t_cu-0.4"", ""-t_sub-t_cu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SmaVia1""" & vbLf
  s = s & ".Component ""sma""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""0.3""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-t_sub-t_cu"", ""t_cu""" & vbLf
  s = s & ".Xcenter ""1.5""" & vbLf
  s = s & ".Ycenter ""-3.4""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""sma:SmaBody"", ""sma:SmaLegB1""" & vbLf
  s = s & "Solid.Add ""sma:SmaBody"", ""sma:SmaVia1""" & vbLf
  AddToHistory "sma", s
  s = ""
  s = s & "With DiscretePort" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".PortNumber ""1""" & vbLf
  s = s & ".Type ""SParameter""" & vbLf
  s = s & ".Label ""SMA""" & vbLf
  s = s & ".Impedance ""50""" & vbLf
  s = s & ".VoltagePortImpedance ""0.0""" & vbLf
  s = s & ".Voltage ""1.0""" & vbLf
  s = s & ".Current ""1.0""" & vbLf
  s = s & ".SetP1 ""False"", ""-Lsma+0.5"", ""0"", ""(-t_sub-t_cu-0.635)+0.635""" & vbLf
  s = s & ".SetP2 ""False"", ""-Lsma+0.5"", ""0"", ""(-t_sub-t_cu-0.635)+2.05""" & vbLf
  s = s & ".InvertDirection ""False""" & vbLf
  s = s & ".LocalCoordinates ""False""" & vbLf
  s = s & ".Monitor ""True""" & vbLf
  s = s & ".Radius ""0.0""" & vbLf
  s = s & ".Wire """"" & vbLf
  s = s & ".Position ""end1""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "port", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=0.88)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""0.88""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=0.92)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""0.92""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=0.96)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""0.96""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.71)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.71""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.795)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.795""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.88)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.88""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield monitors", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & ".Xmin ""expanded open""" & vbLf
  s = s & ".Xmax ""expanded open""" & vbLf
  s = s & ".Ymin ""expanded open""" & vbLf
  s = s & ".Ymax ""expanded open""" & vbLf
  s = s & ".Zmin ""expanded open""" & vbLf
  s = s & ".Zmax ""expanded open""" & vbLf
  s = s & ".Xsymmetry ""none""" & vbLf
  s = s & ".Ysymmetry ""none""" & vbLf
  s = s & ".Zsymmetry ""none""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boundaries", s
  s = ""
  s = s & "Solver.FrequencyRange ""fmin"", ""fmax""" & vbLf
  AddToHistory "frequency", s
  s = ""
  s = s & "With Mesh" & vbLf
  s = s & ".MeshType ""PBA""" & vbLf
  s = s & ".SetCreator ""High Frequency""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & ".SetMeshType ""Hex""" & vbLf
  s = s & ".Set ""Version"", 1%" & vbLf
  s = s & ".Set ""StepsPerWaveNear"", ""24""" & vbLf
  s = s & ".Set ""StepsPerWaveFar"", ""24""" & vbLf
  s = s & ".Set ""WavelengthRefinementSameAsNear"", ""1""" & vbLf
  s = s & ".Set ""StepsPerBoxNear"", ""20""" & vbLf
  s = s & ".Set ""StepsPerBoxFar"", ""1""" & vbLf
  s = s & ".Set ""RatioLimitGeometry"", ""30""" & vbLf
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
  s = s & ".StoreTDResultsInCache ""False""" & vbLf
  s = s & ".FullDeembedding ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "solver", s
  Plot.ZoomToStructure
End Sub
