' ABS rod antenna 14.3 GHz in WG 16x8 -> D16 transition (round 65 / taper 28 / rect 37 mm)
' Run in CST 2024: new empty MWS project, Macros -> Run, then start the Time Domain solver.
' Symmetry: x=0 magnetic, y=0 electric (port TE10, E || y).
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "Dw", "16.0"
  StoreParameter "a", "16.0"
  StoreParameter "b", "8.0"
  StoreParameter "Lc0", "65.0"
  StoreParameter "Lt", "28.0"
  StoreParameter "Lr", "37.0"
  StoreParameter "tw", "1.0"
  StoreParameter "Dout", "22.0"
  StoreParameter "Df", "36.0"
  StoreParameter "tf", "4.0"
  StoreParameter "sq", "35.0"
  StoreParameter "tsq", "4.0"
  StoreParameter "eps", "2.4"
  StoreParameter "tand", "0.0055"
  StoreParameter "Lti", "0.0"
  StoreParameter "Rti", "0.5"
  StoreParameter "Lin", "36.92222222222223"
  StoreParameter "Rtr", "3.6013888888888888"
  StoreParameter "Ltr", "5.634166666666665"
  StoreParameter "Lp", "1.1888111888111887"
  StoreParameter "Lc", "90.0"
  StoreParameter "Rt", "2.5"
  StoreParameter "L1", "25.0"
  StoreParameter "R1", "4.5"
  StoreParameter "Ltr2", "0.0"
  StoreParameter "Rtr2", "6.0"
  StoreParameter "fmin", "13.0"
  StoreParameter "fmax", "15.6"
  StoreParameter "nwl", "25.0"
  s = ""
  s = s & "With Units" & vbLf
  s = s & ".SetUnit ""Length"", ""mm""" & vbLf
  s = s & ".SetUnit ""Frequency"", ""GHz""" & vbLf
  s = s & ".SetUnit ""Time"", ""ns""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "units", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ABS""" & vbLf
  s = s & ".Folder """"" & vbLf
  s = s & ".FrqType ""all""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""eps""" & vbLf
  s = s & ".Mu ""1""" & vbLf
  s = s & ".TanD ""tand""" & vbLf
  s = s & ".TanDFreq ""14.3""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstKappa""" & vbLf
  s = s & ".Colour ""0.95"", ""0.93"", ""0.85""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "material ABS", s
  s = ""
  s = s & "Component.New ""ant""" & vbLf
  AddToHistory "component", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""pr""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Vacuum""" & vbLf
  s = s & ".Xrange ""-(a/2)"", ""a/2""" & vbLf
  s = s & ".Yrange ""-(b/2)"", ""b/2""" & vbLf
  s = s & ".Zrange ""-Lc0-Lt-1"", ""-Lc0-Lt""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "brick pr", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""pc""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Vacuum""" & vbLf
  s = s & ".OuterRadius ""Dw/2""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-Lc0"", ""-Lc0+1""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl pc", s
  s = ""
  s = s & "Pick.PickFaceFromPoint ""ant:pr"", ""0"", ""0"", ""-Lc0-Lt""" & vbLf
  s = s & "Pick.PickFaceFromPoint ""ant:pc"", ""0"", ""0"", ""-Lc0""" & vbLf
  AddToHistory "pick cav", s
  s = ""
  s = s & "With Loft" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""cav""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Vacuum""" & vbLf
  s = s & ".Tangency ""0.0""" & vbLf
  s = s & ".Minimizetwist ""true""" & vbLf
  s = s & ".CreateNew" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "loft cav", s
  s = ""
  s = s & "Pick.PickFaceFromPoint ""ant:pr"", ""0"", ""0"", ""-Lc0-Lt""" & vbLf
  s = s & "Pick.PickFaceFromPoint ""ant:pc"", ""0"", ""0"", ""-Lc0""" & vbLf
  AddToHistory "pick diel", s
  s = ""
  s = s & "With Loft" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""diel""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".Tangency ""0.0""" & vbLf
  s = s & ".Minimizetwist ""true""" & vbLf
  s = s & ".CreateNew" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "loft diel", s
  s = ""
  s = s & "Solid.Delete ""ant:pr""" & vbLf
  s = s & "Solid.Delete ""ant:pc""" & vbLf
  AddToHistory "del helpers", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""cavc""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Vacuum""" & vbLf
  s = s & ".OuterRadius ""Dw/2""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-Lc0"", ""0""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl cavc", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""dielc""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".OuterRadius ""Dw/2""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-Lc0"", ""0""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl dielc", s
  s = ""
  s = s & "Solid.Add ""ant:cav"", ""ant:cavc""" & vbLf
  s = s & "Solid.Add ""ant:diel"", ""ant:dielc""" & vbLf
  AddToHistory "round add", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""body""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""Dout/2""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-Lc0-Lt"", ""-tf""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl body", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""flange""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""Df/2""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-tf"", ""0""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl flange", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""rect""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-(a/2+tw)"", ""a/2+tw""" & vbLf
  s = s & ".Yrange ""-(b/2+tw)"", ""b/2+tw""" & vbLf
  s = s & ".Zrange ""-Lc0-Lt-Lr"", ""-Lc0-Lt""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "brick rect", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""sqf""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-(sq/2)"", ""sq/2""" & vbLf
  s = s & ".Yrange ""-(sq/2)"", ""sq/2""" & vbLf
  s = s & ".Zrange ""-Lc0-Lt-Lr"", ""-Lc0-Lt-Lr+tsq""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "brick sqf", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""cap""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-(a/2+tw)"", ""a/2+tw""" & vbLf
  s = s & ".Yrange ""-(b/2+tw)"", ""b/2+tw""" & vbLf
  s = s & ".Zrange ""-Lc0-Lt-Lr-1"", ""-Lc0-Lt-Lr""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "brick cap", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""rin""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Vacuum""" & vbLf
  s = s & ".Xrange ""-(a/2)"", ""a/2""" & vbLf
  s = s & ".Yrange ""-(b/2)"", ""b/2""" & vbLf
  s = s & ".Zrange ""-Lc0-Lt-Lr"", ""-Lc0-Lt""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "brick rin", s
  s = ""
  s = s & "Solid.Add ""ant:body"", ""ant:flange""" & vbLf
  s = s & "Solid.Add ""ant:body"", ""ant:rect""" & vbLf
  s = s & "Solid.Add ""ant:body"", ""ant:sqf""" & vbLf
  s = s & "Solid.Add ""ant:body"", ""ant:cap""" & vbLf
  s = s & "Solid.Subtract ""ant:body"", ""ant:cav""" & vbLf
  s = s & "Solid.Subtract ""ant:body"", ""ant:rin""" & vbLf
  AddToHistory "metal", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""keep""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".OuterRadius ""Dw""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-Lin"", ""0""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl keep", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""keep2""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".OuterRadius ""Rtr""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-Lin-Ltr"", ""-Lin""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl keep2", s
  s = ""
  s = s & "Solid.Add ""ant:keep"", ""ant:keep2""" & vbLf
  AddToHistory "keep add", s
  s = ""
  s = s & "Solid.Intersect ""ant:diel"", ""ant:keep""" & vbLf
  AddToHistory "rod inner", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""rod_p""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".OuterRadius ""Dw/2""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""0"", ""Lp""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cyl rod_p", s
  s = ""
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""rod_c1""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""Dw/2""" & vbLf
  s = s & ".TopRadius ""R1""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""Lp"", ""Lp+L1""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cone rod_c1", s
  s = ""
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""rod_cone""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""R1""" & vbLf
  s = s & ".TopRadius ""Rt""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""Lp+L1"", ""Lp+L1+Lc""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "cone rod_cone", s
  s = ""
  s = s & "Solid.Add ""ant:diel"", ""ant:rod_p""" & vbLf
  s = s & "Solid.Add ""ant:diel"", ""ant:rod_c1""" & vbLf
  s = s & "Solid.Add ""ant:diel"", ""ant:rod_cone""" & vbLf
  s = s & "Solid.Rename ""ant:diel"", ""rod""" & vbLf
  s = s & "Solid.Rename ""ant:body"", ""waveguide""" & vbLf
  AddToHistory "merge rod", s
  s = ""
  s = s & "With Port" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".PortNumber ""1""" & vbLf
  s = s & ".NumberOfModes ""1""" & vbLf
  s = s & ".AdjustPolarization ""False""" & vbLf
  s = s & ".PolarizationAngle ""0.0""" & vbLf
  s = s & ".ReferencePlaneDistance ""0""" & vbLf
  s = s & ".Coordinates ""Free""" & vbLf
  s = s & ".Orientation ""zmin""" & vbLf
  s = s & ".PortOnBound ""False""" & vbLf
  s = s & ".ClipPickedPortToBound ""False""" & vbLf
  s = s & ".Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & ".Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & ".Zrange ""-Lc0-Lt-Lr"", ""-Lc0-Lt-Lr""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "port", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & ".Xmin ""expanded open""" & vbLf
  s = s & ".Xmax ""expanded open""" & vbLf
  s = s & ".Ymin ""expanded open""" & vbLf
  s = s & ".Ymax ""expanded open""" & vbLf
  s = s & ".Zmin ""expanded open""" & vbLf
  s = s & ".Zmax ""expanded open""" & vbLf
  s = s & ".Xsymmetry ""magnetic""" & vbLf
  s = s & ".Ysymmetry ""electric""" & vbLf
  s = s & ".Zsymmetry ""none""" & vbLf
  s = s & ".ApplyInAllDirections ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boundaries", s
  s = ""
  s = s & "Solver.FrequencyRange ""fmin"", ""fmax""" & vbLf
  AddToHistory "frequency", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=13.9)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""13.9""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 13.9", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=14.1)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""14.1""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 14.1", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=14.3)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""14.3""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 14.3", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=14.5)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""14.5""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 14.5", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=14.7)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""14.7""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 14.7", s
  s = ""
  s = s & "With Mesh" & vbLf
  s = s & ".MeshType ""PBA""" & vbLf
  s = s & ".SetCreator ""High Frequency""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & ".SetMeshType ""Hex""" & vbLf
  s = s & ".Set ""Version"", 1%" & vbLf
  s = s & ".Set ""StepsPerWaveNear"", ""25""" & vbLf
  s = s & ".Set ""StepsPerWaveFar"", ""25""" & vbLf
  s = s & ".Set ""WavelengthRefinementSameAsNear"", ""1""" & vbLf
  s = s & ".Set ""StepsPerBoxNear"", ""10""" & vbLf
  s = s & ".Set ""StepsPerBoxFar"", ""1""" & vbLf
  s = s & ".Set ""RatioLimitGeometry"", ""15""" & vbLf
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
  s = s & ".StoreTDResultsInCache ""False""" & vbLf
  s = s & ".FullDeembedding ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "solver", s
  Plot.ZoomToStructure
End Sub
