'# MWS Version: Version 2024.1 - Oct 16 2023 - ACIS 33.0.1 -

'# length = mm
'# frequency = GHz
'# time = ns
'# frequency range: fmin = 13.0 fmax = 15.6
'# created = '[VERSION]2024.1|33.0.1|20231016[/VERSION]


'@ 001 units

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Units
.Geometry "mm"
.Frequency "GHz"
.Time "ns"
End With

'@ 002 params

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
MakeSureParameterExists "a", "10.0"
MakeSureParameterExists "b", "5.0"
MakeSureParameterExists "eps_w", "2.55"
MakeSureParameterExists "dx", "12.0"
MakeSureParameterExists "dy", "12.0"
MakeSureParameterExists "Lw", "16.0"
MakeSureParameterExists "eps_r", "2.55"
MakeSureParameterExists "rb", "5.0"
MakeSureParameterExists "rt", "2.3"
MakeSureParameterExists "Lr", "20.0"
MakeSureParameterExists "Lc", "1.0"
MakeSureParameterExists "bap", "9.2"
MakeSureParameterExists "hi", "0.6"
MakeSureParameterExists "zi", "11.0"
MakeSureParameterExists "ti", "0.5"
MakeSureParameterExists "Lfl", "6.0"
MakeSureParameterExists "Lair", "12.0"
MakeSureParameterExists "th_s", "0.0"
MakeSureParameterExists "ph_s", "0.0"

'@ 003 materials

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fill"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_w"
 .Mu "1"
 .TanD "0.0005"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.8", "0.9", "1.0"
 .Create
End With
With Material
 .Reset
 .Name "rod"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_r"
 .Mu "1"
 .TanD "0.0005"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.3", "0.6", "1.0"
 .Create
End With

'@ 004 plate

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "plate"
 .Component "rad"
 .Material "PEC"
 .Xrange "-dx/2", "dx/2"
 .Yrange "-dy/2", "dy/2"
 .Zrange "-Lw", "0"
 .Create
End With

'@ 005 wg

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg"
 .Component "rad"
 .Material "fill"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With

'@ 006 flare

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Polygon3D
 .Reset
 .Name "fl_p"
 .Curve "fl_c"
 .Point "(0)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "(0)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "(0)-a/2", "(0)+bap/2", "0"
 .Point "(0)-a/2", "(0)-bap/2", "0"
 .Point "(0)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl"
 .Component "rad"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl_c:fl_p"
 .Create
End With

'@ 007 insert wg

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Insert "rad:plate", "rad:wg"
Solid.Insert "rad:plate", "rad:fl"

'@ 008 iris

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "irisT"
 .Component "rad"
 .Material "PEC"
 .Xrange "(0)-a/2", "(0)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB"
 .Component "rad"
 .Material "PEC"
 .Xrange "(0)-a/2", "(0)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "rad:wg", "rad:irisT"
Solid.Insert "rad:wg", "rad:irisB"

'@ 009 rod

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cylinder
 .Reset
 .Name "rodc"
 .Component "rad"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "0"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt"
 .Component "rad"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "0"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "rad:rodc", "rad:rodt"

'@ 010 air box marker

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "airtop"
 .Component "air"
 .Material "Vacuum"
 .Xrange "-dx/2", "dx/2"
 .Yrange "-dy/2", "dy/2"
 .Zrange "Lc+Lr", "Lc+Lr+Lair"
 .Create
End With

'@ 011 boundaries

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Boundary
 .Xmin "unit cell"
 .Xmax "unit cell"
 .Ymin "unit cell"
 .Ymax "unit cell"
 .Zmin "electric"
 .Zmax "expanded open"
 .Xsymmetry "none"
 .Ysymmetry "none"
 .Zsymmetry "none"
 .XPeriodicShift "0.0"
 .YPeriodicShift "0.0"
 .ZPeriodicShift "0.0"
 .PeriodicUseConstantAngles "False"
 .SetPeriodicBoundaryAngles "th_s", "ph_s"
 .SetPeriodicBoundaryAnglesDirection "outward"
 .UnitCellFitToBoundingBox "True"
 .UnitCellDs1 "0.0"
 .UnitCellDs2 "0.0"
 .UnitCellAngle "90.0"
End With
With FloquetPort
 .Reset
 .SetDialogTheta "0"
 .SetDialogPhi "0"
 .SetPolarizationIndependentOfScanAnglePhi "0.0", "False"
 .SetSortCode "+beta/pw"
 .SetCustomizedListFlag "False"
 .Port "Zmax"
 .SetNumberOfModesConsidered "2"
 .SetDistanceToReferencePlane "0.0"
 .SetUseCircularPolarization "False"
End With

'@ 012 port

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "1"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 013 solver

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solver.FrequencyRange "13.0", "15.6"
ChangeSolverType "HF Frequency Domain"
With FDSolver
 .Reset
 .SetMethod "Tetrahedral", "General purpose"
 .OrderTet "Second"
 .Stimulation "1", "1"
 .MeshAdaptionTet "True"
 .ResetSampleIntervals "all"
 .AddSampleInterval "", "", "1", "Automatic", "True"
 .AddSampleInterval "", "", "", "Automatic", "False"
End With
With MeshAdaption3D
 .SetType "HighFrequencyTet"
 .SetAdaptionStrategy "Energy"
 .MinPasses "6"
 .MaxPasses "15"
 .MaxDeltaS "0.005"
 .ClearStopCriteria
 .AddSParameterStopCriterion "True", "0", "0", "0.005", "2", "True"
End With

'@ params iris2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
MakeSureParameterExists "hi2", "0.02"
MakeSureParameterExists "zi2", "13"

'@ iris2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "irisbT"
 .Component "rad"
 .Material "PEC"
 .Xrange "(0)-a/2", "(0)+a/2"
 .Yrange "(0)+b/2-hi2", "(0)+b/2"
 .Zrange "-zi2-ti/2", "-zi2+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisbB"
 .Component "rad"
 .Material "PEC"
 .Xrange "(0)-a/2", "(0)+a/2"
 .Yrange "(0)-b/2", "(0)-b/2+hi2"
 .Zrange "-zi2-ti/2", "-zi2+ti/2"
 .Create
End With
Solid.Insert "rad:wg", "rad:irisbT"
Solid.Insert "rad:wg", "rad:irisbB"

