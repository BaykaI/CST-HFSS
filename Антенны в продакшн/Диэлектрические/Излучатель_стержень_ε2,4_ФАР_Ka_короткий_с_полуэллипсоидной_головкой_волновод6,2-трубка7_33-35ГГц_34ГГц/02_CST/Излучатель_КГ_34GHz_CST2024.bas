' Radiator สร (reshetca7): dielectric rod eps 2.4 in D6.2 circular waveguide (tube D7), plate 30x30x2, port H11 at z = -34
' Run in CST 2024: new MWS project, Macros -> Run, then start TD solver (single port, default excitation).
Option Explicit

Sub Main()
  Dim s As String
  s = ""
  s = s & "With Units" & vbLf
  s = s & ".Geometry ""mm""" & vbLf
  s = s & ".Frequency ""GHz""" & vbLf
  s = s & ".Time ""ns""" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solver.FrequencyRange ""32"", ""35""" & vbLf
  AddToHistory "01 units", s
  s = ""
  s = s & "With Background" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""1.0""" & vbLf
  s = s & ".Mu ""1.0""" & vbLf
  s = s & ".XminSpace ""0.0""" & vbLf
  s = s & ".XmaxSpace ""0.0""" & vbLf
  s = s & ".YminSpace ""0.0""" & vbLf
  s = s & ".YmaxSpace ""0.0""" & vbLf
  s = s & ".ZminSpace ""0.0""" & vbLf
  s = s & ".ZmaxSpace ""0.0""" & vbLf
  s = s & "End With" & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "02 background", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ABS""" & vbLf
  s = s & ".FrqType ""all""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".Epsilon ""2.4""" & vbLf
  s = s & ".Mu ""1""" & vbLf
  s = s & ".TanD ""0.0055""" & vbLf
  s = s & ".TanDFreq ""34""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".Colour ""0.97"", ""0.77"", ""0.44""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "03 material", s
  s = ""
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_0""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""0.05""" & vbLf
  s = s & ".TopRadius ""3.1""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-22.3765"", ""-2.18478""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_1""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".OuterRadius ""3.1""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-2.18478"", ""0.916038""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_2""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""3.1""" & vbLf
  s = s & ".TopRadius ""3.04043""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""0.916038"", ""2.17968""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_3""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""3.04043""" & vbLf
  s = s & ".TopRadius ""2.86403""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""2.17968"", ""3.39475""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_4""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""2.86403""" & vbLf
  s = s & ".TopRadius ""2.57756""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""3.39475"", ""4.51457""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_5""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""2.57756""" & vbLf
  s = s & ".TopRadius ""2.19203""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""4.51457"", ""5.49611""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_6""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""2.19203""" & vbLf
  s = s & ".TopRadius ""1.72227""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""5.49611"", ""6.30163""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_7""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""1.72227""" & vbLf
  s = s & ".TopRadius ""1.18632""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""6.30163"", ""6.90019""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_8""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""1.18632""" & vbLf
  s = s & ".TopRadius ""0.60478""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""6.90019"", ""7.26878""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""r1_9""" & vbLf
  s = s & ".Component ""rods""" & vbLf
  s = s & ".Material ""ABS""" & vbLf
  s = s & ".BottomRadius ""0.60478""" & vbLf
  s = s & ".TopRadius ""0.02""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""7.26878"", ""7.39323""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_1""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_2""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_3""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_4""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_5""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_6""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_7""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_8""" & vbLf
  s = s & "Solid.Add ""rods:r1_0"", ""rods:r1_9""" & vbLf
  AddToHistory "04 rods", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""plate""" & vbLf
  s = s & ".Component ""metal""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".Xrange ""-15"", ""15""" & vbLf
  s = s & ".Yrange ""-15"", ""15""" & vbLf
  s = s & ".Zrange ""-2"", ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""h1""" & vbLf
  s = s & ".Component ""metal""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""3.1""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-2"", ""0""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Subtract ""metal:plate"", ""metal:h1""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""t1""" & vbLf
  s = s & ".Component ""metal""" & vbLf
  s = s & ".Material ""PEC""" & vbLf
  s = s & ".OuterRadius ""3.5""" & vbLf
  s = s & ".InnerRadius ""3.1""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""-34"", ""-2""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""0""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""metal:plate"", ""metal:t1""" & vbLf
  AddToHistory "05 metal", s
  s = ""
  s = s & "With Port" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".PortNumber ""1""" & vbLf
  s = s & ".NumberOfModes ""1""" & vbLf
  s = s & ".AdjustPolarization ""True""" & vbLf
  s = s & ".PolarizationAngle ""90.0""" & vbLf
  s = s & ".ReferencePlaneDistance ""0""" & vbLf
  s = s & ".Coordinates ""Free""" & vbLf
  s = s & ".Orientation ""zmin""" & vbLf
  s = s & ".PortOnBound ""False""" & vbLf
  s = s & ".Xrange ""-3.1"", ""3.1""" & vbLf
  s = s & ".Yrange ""-3.1"", ""3.1""" & vbLf
  s = s & ".Zrange ""-34"", ""-34""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "06 ports", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency""" & vbLf
  s = s & "With Solver" & vbLf
  s = s & ".Method ""Hexahedral""" & vbLf
  s = s & ".CalculationType ""TD-S""" & vbLf
  s = s & ".SteadyStateLimit ""-40""" & vbLf
  s = s & ".MeshAdaption ""False""" & vbLf
  s = s & ".AutoNormImpedance ""False""" & vbLf
  s = s & ".NormingImpedance ""50""" & vbLf
  s = s & ".CalculateModesOnly ""False""" & vbLf
  s = s & ".SParaSymmetry ""False""" & vbLf
  s = s & ".StoreTDResultsInCache ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "07 solver", s
  s = ""
  s = s & "With Mesh" & vbLf
  s = s & ".MeshType ""PBA""" & vbLf
  s = s & ".SetCreator ""High Frequency""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & ".SetMeshType ""Hex""" & vbLf
  s = s & ".Set ""Version"", 1%" & vbLf
  s = s & ".Set ""StepsPerWaveNear"", ""12""" & vbLf
  s = s & ".Set ""StepsPerWaveFar"", ""12""" & vbLf
  s = s & ".Set ""WavelengthRefinementSameAsNear"", ""1""" & vbLf
  s = s & ".Set ""StepsPerBoxNear"", ""15""" & vbLf
  s = s & ".Set ""StepsPerBoxFar"", ""1""" & vbLf
  s = s & ".Set ""UseRatioLimitGeometry"", ""1""" & vbLf
  s = s & ".Set ""RatioLimitGeometry"", ""20""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "09 mesh", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=33)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""33""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=33.5)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""33.5""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=34)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""34""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=34.5)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""34.5""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=35)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""35""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "10 monitors", s
  Plot.ZoomToStructure
End Sub
