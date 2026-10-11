' Rod radiator unit cell (infinite array, Floquet), 14.3 GHz: 10x5 guide eps 2.55 -> E-flare -> iris -> rod
' Run in CST 2024: new empty MWS project, Macros -> Run; set th_s/ph_s (scan), Frequency Domain solver.
' Lattice: rect dx x dy
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "Lair", "12.0"
  StoreParameter "Lc", "1.0"
  StoreParameter "Lfl", "6.0"
  StoreParameter "Lr", "20.0"
  StoreParameter "Lw", "16.0"
  StoreParameter "a", "10.0"
  StoreParameter "b", "5.0"
  StoreParameter "bap", "9.2"
  StoreParameter "dx", "12.0"
  StoreParameter "dy", "10.0"
  StoreParameter "eps_r", "2.55"
  StoreParameter "eps_w", "2.55"
  StoreParameter "hi", "0.47"
  StoreParameter "hi2", "0.02"
  StoreParameter "ph_s", "0.0"
  StoreParameter "rb", "4.2"
  StoreParameter "rt", "2.8"
  StoreParameter "th_s", "0.0"
  StoreParameter "ti", "0.5"
  StoreParameter "zi", "10.0"
  StoreParameter "zi2", "13.0"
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
  s = s & "MakeSureParameterExists ""Lw"", ""16.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_r"", ""2.55""" & vbLf
  s = s & "MakeSureParameterExists ""rb"", ""5.0""" & vbLf
  s = s & "MakeSureParameterExists ""rt"", ""2.3""" & vbLf
  s = s & "MakeSureParameterExists ""Lr"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lc"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""bap"", ""9.2""" & vbLf
  s = s & "MakeSureParameterExists ""hi"", ""0.6""" & vbLf
  s = s & "MakeSureParameterExists ""zi"", ""11.0""" & vbLf
  s = s & "MakeSureParameterExists ""ti"", ""0.5""" & vbLf
  s = s & "MakeSureParameterExists ""Lfl"", ""6.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lair"", ""12.0""" & vbLf
  s = s & "MakeSureParameterExists ""th_s"", ""0.0""" & vbLf
  s = s & "MakeSureParameterExists ""ph_s"", ""0.0""" & vbLf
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
  s = s & " .Name ""rod""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_r""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0005""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.3"", ""0.6"", ""1.0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "003 materials", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""plate""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-dx/2"", ""dx/2""" & vbLf
  s = s & " .Yrange ""-dy/2"", ""dy/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "004 plate", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "005 wg", s
  s = ""
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl_p""" & vbLf
  s = s & " .Curve ""fl_c""" & vbLf
  s = s & " .Point ""(0)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""(0)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""(0)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""(0)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""(0)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl_c:fl_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "006 flare", s
  s = ""
  s = s & "Solid.Insert ""rad:plate"", ""rad:wg""" & vbLf
  s = s & "Solid.Insert ""rad:plate"", ""rad:fl""" & vbLf
  AddToHistory "007 insert wg", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""(0)-a/2"", ""(0)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""(0)-a/2"", ""(0)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""rad:wg"", ""rad:irisT""" & vbLf
  s = s & "Solid.Insert ""rad:wg"", ""rad:irisB""" & vbLf
  AddToHistory "008 iris", s
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""0""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""0""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""rad:rodc"", ""rad:rodt""" & vbLf
  AddToHistory "009 rod", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""airtop""" & vbLf
  s = s & " .Component ""air""" & vbLf
  s = s & " .Material ""Vacuum""" & vbLf
  s = s & " .Xrange ""-dx/2"", ""dx/2""" & vbLf
  s = s & " .Yrange ""-dy/2"", ""dy/2""" & vbLf
  s = s & " .Zrange ""Lc+Lr"", ""Lc+Lr+Lair""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "010 air box marker", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & " .Xmin ""unit cell""" & vbLf
  s = s & " .Xmax ""unit cell""" & vbLf
  s = s & " .Ymin ""unit cell""" & vbLf
  s = s & " .Ymax ""unit cell""" & vbLf
  s = s & " .Zmin ""electric""" & vbLf
  s = s & " .Zmax ""expanded open""" & vbLf
  s = s & " .Xsymmetry ""none""" & vbLf
  s = s & " .Ysymmetry ""none""" & vbLf
  s = s & " .Zsymmetry ""none""" & vbLf
  s = s & " .XPeriodicShift ""0.0""" & vbLf
  s = s & " .YPeriodicShift ""0.0""" & vbLf
  s = s & " .ZPeriodicShift ""0.0""" & vbLf
  s = s & " .PeriodicUseConstantAngles ""False""" & vbLf
  s = s & " .SetPeriodicBoundaryAngles ""th_s"", ""ph_s""" & vbLf
  s = s & " .SetPeriodicBoundaryAnglesDirection ""outward""" & vbLf
  s = s & " .UnitCellFitToBoundingBox ""True""" & vbLf
  s = s & " .UnitCellDs1 ""0.0""" & vbLf
  s = s & " .UnitCellDs2 ""0.0""" & vbLf
  s = s & " .UnitCellAngle ""90.0""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With FloquetPort" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .SetDialogTheta ""0""" & vbLf
  s = s & " .SetDialogPhi ""0""" & vbLf
  s = s & " .SetPolarizationIndependentOfScanAnglePhi ""0.0"", ""False""" & vbLf
  s = s & " .SetSortCode ""+beta/pw""" & vbLf
  s = s & " .SetCustomizedListFlag ""False""" & vbLf
  s = s & " .Port ""Zmax""" & vbLf
  s = s & " .SetNumberOfModesConsidered ""2""" & vbLf
  s = s & " .SetDistanceToReferencePlane ""0.0""" & vbLf
  s = s & " .SetUseCircularPolarization ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "011 boundaries", s
  s = ""
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""1""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""-a/2"", ""a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "012 port", s
  s = ""
  s = s & "Solver.FrequencyRange ""13.0"", ""15.6""" & vbLf
  s = s & "ChangeSolverType ""HF Frequency Domain""" & vbLf
  s = s & "With FDSolver" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .SetMethod ""Tetrahedral"", ""General purpose""" & vbLf
  s = s & " .OrderTet ""Second""" & vbLf
  s = s & " .Stimulation ""1"", ""1""" & vbLf
  s = s & " .MeshAdaptionTet ""True""" & vbLf
  s = s & " .ResetSampleIntervals ""all""" & vbLf
  s = s & " .AddSampleInterval """", """", ""1"", ""Automatic"", ""True""" & vbLf
  s = s & " .AddSampleInterval """", """", """", ""Automatic"", ""False""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshAdaption3D" & vbLf
  s = s & " .SetType ""HighFrequencyTet""" & vbLf
  s = s & " .SetAdaptionStrategy ""Energy""" & vbLf
  s = s & " .MinPasses ""6""" & vbLf
  s = s & " .MaxPasses ""15""" & vbLf
  s = s & " .MaxDeltaS ""0.005""" & vbLf
  s = s & " .ClearStopCriteria" & vbLf
  s = s & " .AddSParameterStopCriterion ""True"", ""0"", ""0"", ""0.005"", ""2"", ""True""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "013 solver", s
  s = ""
  s = s & "MakeSureParameterExists ""hi2"", ""0.02""" & vbLf
  s = s & "MakeSureParameterExists ""zi2"", ""13""" & vbLf
  AddToHistory "params iris2", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisbT""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""(0)-a/2"", ""(0)+a/2""" & vbLf
  s = s & " .Yrange ""(0)+b/2-hi2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""-zi2-ti/2"", ""-zi2+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisbB""" & vbLf
  s = s & " .Component ""rad""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""(0)-a/2"", ""(0)+a/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)-b/2+hi2""" & vbLf
  s = s & " .Zrange ""-zi2-ti/2"", ""-zi2+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""rad:wg"", ""rad:irisbT""" & vbLf
  s = s & "Solid.Insert ""rad:wg"", ""rad:irisbB""" & vbLf
  AddToHistory "iris2", s
  Plot.ZoomToStructure
End Sub
