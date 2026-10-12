'# MWS Version: Version 2024.1 - Oct 16 2023 - ACIS 33.0.1 -

'# length = mm
'# frequency = GHz
'# time = ns
'# frequency range: fmin = 12.5 fmax = 16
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
MakeSureParameterExists "s", "3.2"
MakeSureParameterExists "Lh", "6.0"
MakeSureParameterExists "a1", "6.4"
MakeSureParameterExists "e1", "4.4"
MakeSureParameterExists "L1", "4.45"
MakeSureParameterExists "a2", "4.4"
MakeSureParameterExists "e2", "9.0"
MakeSureParameterExists "L2", "2.9"
MakeSureParameterExists "Lcw", "8.0"
MakeSureParameterExists "Lwt", "10.0"
MakeSureParameterExists "Lq", "23.0"
MakeSureParameterExists "Lt", "7.0"
MakeSureParameterExists "ts", "0.2"
MakeSureParameterExists "eps_s", "40.0"
MakeSureParameterExists "Lf", "35.0"
MakeSureParameterExists "Lin", "5.0"
MakeSureParameterExists "eps_f", "15.0"
MakeSureParameterExists "gL", "2.0"
MakeSureParameterExists "M4pi", "2200.0"
MakeSureParameterExists "dHf", "20.0"
MakeSureParameterExists "Hin", "1.0"
MakeSureParameterExists "mlev", "1.0"
MakeSureParameterExists "msign", "1.0"
MakeSureParameterExists "bs", "s"
MakeSureParameterExists "wf", "s"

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
 .Name "d1"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "e1"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.6", "0.8", "1.0"
 .Create
End With
With Material
 .Reset
 .Name "d2"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "e2"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.6", "0.8", "1.0"
 .Create
End With
With Material
 .Reset
 .Name "ferdiel"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_f"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.5", "0.35", "0.35"
 .Create
End With
With Material
 .Reset
 .Name "slotmat"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_s"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.95", "0.95", "0.95"
 .Create
End With
With Material
 .Reset
 .Name "ferz1"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_f"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .DispModelMu "Gyrotropic"
 .UseSISystem "False"
 .GyroMuFreq "14.3"
 .DispCoeff1Mu "gL"
 .DispCoeff2Mu "mlev*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "msign*Hin"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 004 guide

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg"
 .Component "ps"
 .Material "fill"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "0", "2*(Lin+Lh+L1+L2+Lq)+Lf"
 .Create
End With

'@ 005 structure

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Polygon3D
 .Reset
 .Name "wT1_p"
 .Curve "wT1_c"
 .Point "-a/2", "b/2", "Lin"
 .Point "-a/2", "b/2", "Lin+Lh"
 .Point "-a/2", "bs/2", "Lin+Lh"
 .Point "-a/2", "b/2", "Lin"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "wT1"
 .Component "ps"
 .Material "PEC"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "wT1_c:wT1_p"
 .Create
End With
With Polygon3D
 .Reset
 .Name "wB1_p"
 .Curve "wB1_c"
 .Point "-a/2", "-b/2", "Lin"
 .Point "-a/2", "-bs/2", "Lin+Lh"
 .Point "-a/2", "-b/2", "Lin+Lh"
 .Point "-a/2", "-b/2", "Lin"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "wB1"
 .Component "ps"
 .Material "PEC"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "wB1_c:wB1_p"
 .Create
End With
With Polygon3D
 .Reset
 .Name "wT2_p"
 .Curve "wT2_c"
 .Point "-a/2", "b/2", "Lin+2*Lh+2*(L1+L2+Lq)+Lf"
 .Point "-a/2", "bs/2", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Point "-a/2", "b/2", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Point "-a/2", "b/2", "Lin+2*Lh+2*(L1+L2+Lq)+Lf"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "wT2"
 .Component "ps"
 .Material "PEC"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "wT2_c:wT2_p"
 .Create
End With
With Polygon3D
 .Reset
 .Name "wB2_p"
 .Curve "wB2_c"
 .Point "-a/2", "-b/2", "Lin+2*Lh+2*(L1+L2+Lq)+Lf"
 .Point "-a/2", "-b/2", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Point "-a/2", "-bs/2", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Point "-a/2", "-b/2", "Lin+2*Lh+2*(L1+L2+Lq)+Lf"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "wB2"
 .Component "ps"
 .Material "PEC"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "wB2_c:wB2_p"
 .Create
End With
With Brick
 .Reset
 .Name "pT"
 .Component "ps"
 .Material "PEC"
 .Xrange "-a/2", "a/2"
 .Yrange "s/2", "b/2"
 .Zrange "Lin+Lh", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "pB"
 .Component "ps"
 .Material "PEC"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "-s/2"
 .Zrange "Lin+Lh", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "c1a"
 .Component "ps"
 .Material "d1"
 .Xrange "-a1/2", "a1/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh", "Lin+Lh+L1"
 .Create
End With
With Brick
 .Reset
 .Name "l1a"
 .Component "ps"
 .Material "PEC"
 .Xrange "-a/2", "-a1/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh", "Lin+Lh+L1"
 .Create
End With
With Brick
 .Reset
 .Name "r1a"
 .Component "ps"
 .Material "PEC"
 .Xrange "a1/2", "a/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh", "Lin+Lh+L1"
 .Create
End With
With Brick
 .Reset
 .Name "c2a"
 .Component "ps"
 .Material "d2"
 .Xrange "-a2/2", "a2/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1", "Lin+Lh+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "l2a"
 .Component "ps"
 .Material "PEC"
 .Xrange "-a/2", "-a2/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1", "Lin+Lh+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "r2a"
 .Component "ps"
 .Material "PEC"
 .Xrange "a2/2", "a/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1", "Lin+Lh+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "c2b"
 .Component "ps"
 .Material "d2"
 .Xrange "-a2/2", "a2/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2+2*Lq+Lf", "Lin+Lh+L1+2*L2+2*Lq+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "l2b"
 .Component "ps"
 .Material "PEC"
 .Xrange "-a/2", "-a2/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2+2*Lq+Lf", "Lin+Lh+L1+2*L2+2*Lq+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "r2b"
 .Component "ps"
 .Material "PEC"
 .Xrange "a2/2", "a/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2+2*Lq+Lf", "Lin+Lh+L1+2*L2+2*Lq+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "c1b"
 .Component "ps"
 .Material "d1"
 .Xrange "-a1/2", "a1/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+2*L2+2*Lq+Lf", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "l1b"
 .Component "ps"
 .Material "PEC"
 .Xrange "-a/2", "-a1/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+2*L2+2*Lq+Lf", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "r1b"
 .Component "ps"
 .Material "PEC"
 .Xrange "a1/2", "a/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+2*L2+2*Lq+Lf", "Lin+Lh+2*(L1+L2+Lq)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "polA"
 .Component "ps"
 .Material "ferdiel"
 .Xrange "-s/2", "s/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2", "Lin+Lh+L1+L2+Lq"
 .Create
End With
With Brick
 .Reset
 .Name "rod"
 .Component "ps"
 .Material "ferz1"
 .Xrange "-s/2", "s/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2+Lq", "Lin+Lh+L1+L2+Lq+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "polB"
 .Component "ps"
 .Material "ferdiel"
 .Xrange "-s/2", "s/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2+Lq+Lf", "Lin+Lh+L1+L2+2*Lq+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "sL"
 .Component "ps"
 .Material "PEC"
 .Xrange "-a/2", "-s/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2", "Lin+Lh+L1+L2+2*Lq+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "sR"
 .Component "ps"
 .Material "PEC"
 .Xrange "s/2", "a/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2", "Lin+Lh+L1+L2+2*Lq+Lf"
 .Create
End With

'@ 006 polarizer plates

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Polygon3D
 .Reset
 .Name "slA_p"
 .Curve "slA_c"
 .Point "-s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2)+Lt"
 .Point "-s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2+Lq)-Lt"
 .Point "0", "-ts/2", "Lin+Lh+L1+L2+Lq"
 .Point "s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2+Lq)-Lt"
 .Point "s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2)+Lt"
 .Point "0", "-ts/2", "Lin+Lh+L1+L2"
 .Point "-s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2)+Lt"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "slA"
 .Component "ps"
 .Material "slotmat"
 .Thickness "ts"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "slA_c:slA_p"
 .Create
End With
With Transform
 .Reset
 .Name "ps:slA"
 .Origin "Free"
 .Center "0", "0", "0"
 .Angle "0", "0", "45"
 .MultipleObjects "False"
 .GroupObjects "False"
 .Repetitions "1"
 .MultipleSelection "False"
 .Transform "Shape", "Rotate"
End With
With Brick
 .Reset
 .Name "slAclip"
 .Component "ps"
 .Material "slotmat"
 .Xrange "-s/2", "s/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2", "Lin+Lh+L1+L2+Lq"
 .Create
End With
Solid.Intersect "ps:slA", "ps:slAclip"
With Polygon3D
 .Reset
 .Name "slB_p"
 .Curve "slB_c"
 .Point "-s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2+Lq+Lf)+Lt"
 .Point "-s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2+2*Lq+Lf)-Lt"
 .Point "0", "-ts/2", "Lin+Lh+L1+L2+2*Lq+Lf"
 .Point "s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2+2*Lq+Lf)-Lt"
 .Point "s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2+Lq+Lf)+Lt"
 .Point "0", "-ts/2", "Lin+Lh+L1+L2+Lq+Lf"
 .Point "-s*0.7071068", "-ts/2", "(Lin+Lh+L1+L2+Lq+Lf)+Lt"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "slB"
 .Component "ps"
 .Material "slotmat"
 .Thickness "ts"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "slB_c:slB_p"
 .Create
End With
With Transform
 .Reset
 .Name "ps:slB"
 .Origin "Free"
 .Center "0", "0", "0"
 .Angle "0", "0", "-45"
 .MultipleObjects "False"
 .GroupObjects "False"
 .Repetitions "1"
 .MultipleSelection "False"
 .Transform "Shape", "Rotate"
End With
With Brick
 .Reset
 .Name "slBclip"
 .Component "ps"
 .Material "slotmat"
 .Xrange "-s/2", "s/2"
 .Yrange "-s/2", "s/2"
 .Zrange "Lin+Lh+L1+L2+Lq+Lf", "Lin+Lh+L1+L2+2*Lq+Lf"
 .Create
End With
Solid.Intersect "ps:slB", "ps:slBclip"
Solid.Insert "ps:polA", "ps:slA"
Solid.Insert "ps:polB", "ps:slB"

'@ 007 insert

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Insert "ps:wg", "ps:wT1"
Solid.Insert "ps:wg", "ps:wB1"
Solid.Insert "ps:wg", "ps:wT2"
Solid.Insert "ps:wg", "ps:wB2"
Solid.Insert "ps:wg", "ps:pT"
Solid.Insert "ps:wg", "ps:pB"
Solid.Insert "ps:wg", "ps:c1a"
Solid.Insert "ps:wg", "ps:l1a"
Solid.Insert "ps:wg", "ps:r1a"
Solid.Insert "ps:wg", "ps:c2a"
Solid.Insert "ps:wg", "ps:l2a"
Solid.Insert "ps:wg", "ps:r2a"
Solid.Insert "ps:wg", "ps:c2b"
Solid.Insert "ps:wg", "ps:l2b"
Solid.Insert "ps:wg", "ps:r2b"
Solid.Insert "ps:wg", "ps:c1b"
Solid.Insert "ps:wg", "ps:l1b"
Solid.Insert "ps:wg", "ps:r1b"
Solid.Insert "ps:wg", "ps:polA"
Solid.Insert "ps:wg", "ps:slA"
Solid.Insert "ps:wg", "ps:rod"
Solid.Insert "ps:wg", "ps:polB"
Solid.Insert "ps:wg", "ps:slB"
Solid.Insert "ps:wg", "ps:sL"
Solid.Insert "ps:wg", "ps:sR"

'@ 008 boundaries

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Boundary
 .Xmin "electric"
 .Xmax "electric"
 .Ymin "electric"
 .Ymax "electric"
 .Zmin "electric"
 .Zmax "electric"
End With

'@ 009 port1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "1"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Full"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "0", "0"
 .Create
End With

'@ 010 port2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "2"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Full"
 .Orientation "zmax"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "2*(Lin+Lh+L1+L2+Lq)+Lf", "2*(Lin+Lh+L1+L2+Lq)+Lf"
 .Create
End With

'@ 011 solver

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solver.FrequencyRange "12.5", "16"
ChangeSolverType "HF Time Domain"
With MeshSettings
 .SetMeshType "Hex"
 .Set "Version", 1%
 .Set "StepsPerWaveNear", "20"
 .Set "StepsPerWaveFar", "20"
 .Set "StepsPerBoxNear", "10"
 .Set "StepsPerBoxFar", "1"
End With
With Solver
 .Method "Hexahedral"
 .SteadyStateLimit "-45"
 .StimulationPort "1"
 .StimulationMode "1"
 .AutoNormImpedance "False"
End With

'@ stimulation

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solver.StimulationPort "1"

'@ set PBA version

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Discretizer.PBAVersion "2023101624"

