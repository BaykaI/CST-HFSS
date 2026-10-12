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
MakeSureParameterExists "dx", "12.0"
MakeSureParameterExists "dy", "12.0"
MakeSureParameterExists "wt", "5.0"
MakeSureParameterExists "tw", "1.2"
MakeSureParameterExists "th", "0.8"
MakeSureParameterExists "Lf", "48.0"
MakeSureParameterExists "eps_f", "15.0"
MakeSureParameterExists "eps_c", "20.0"
MakeSureParameterExists "L1", "3.2"
MakeSureParameterExists "eps_t1", "4.0"
MakeSureParameterExists "L2", "1.8"
MakeSureParameterExists "eps_t2", "11.0"
MakeSureParameterExists "gL", "2.0"
MakeSureParameterExists "M4pi", "2200.0"
MakeSureParameterExists "dHf", "20.0"
MakeSureParameterExists "Hin", "1.0"
MakeSureParameterExists "mlev", "1.0"
MakeSureParameterExists "msign", "1.0"
MakeSureParameterExists "Lin", "6.0"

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
 .Name "win"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_c"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.9", "0.9", "0.5"
 .Create
End With
With Material
 .Reset
 .Name "tr1"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_t1"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.6", "0.6", "0.9"
 .Create
End With
With Material
 .Reset
 .Name "tr2"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_t2"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.4", "0.4", "0.8"
 .Create
End With
With Material
 .Reset
 .Name "fer1_L"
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
 .DispCoeff4MuY "(msign)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer1_R"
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
 .DispCoeff4MuY "-(msign)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer1_T"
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
 .DispCoeff4MuX "(msign)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer1_B"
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
 .DispCoeff4MuX "-(msign)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 004 waveguide fill

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg"
 .Component "ps"
 .Material "fill"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "0", "2*Lin+(2*(L1+L2)+Lf)"
 .Create
End With

'@ 005 phase shifter

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "tr1a1"
 .Component "ps"
 .Material "tr1"
 .Xrange "(0)-wt/2", "(0)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(Lin)", "(Lin)+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a1"
 .Component "ps"
 .Material "tr2"
 .Xrange "(0)-wt/2", "(0)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(Lin)+L1", "(Lin)+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b1"
 .Component "ps"
 .Material "tr2"
 .Xrange "(0)-wt/2", "(0)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(Lin)+L1+L2+Lf", "(Lin)+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b1"
 .Component "ps"
 .Material "tr1"
 .Xrange "(0)-wt/2", "(0)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(Lin)+L1+2*L2+Lf", "(Lin)+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL1"
 .Component "ps"
 .Material "fer1_L"
 .Xrange "(0)-wt/2", "(0)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(Lin)+L1+L2", "(Lin)+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR1"
 .Component "ps"
 .Material "fer1_R"
 .Xrange "(0)+wt/2-tw", "(0)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(Lin)+L1+L2", "(Lin)+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT1"
 .Component "ps"
 .Material "fer1_T"
 .Xrange "(0)-wt/2+tw", "(0)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(Lin)+L1+L2", "(Lin)+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB1"
 .Component "ps"
 .Material "fer1_B"
 .Xrange "(0)-wt/2+tw", "(0)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(Lin)+L1+L2", "(Lin)+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win1"
 .Component "ps"
 .Material "win"
 .Xrange "(0)-wt/2+tw", "(0)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(Lin)+L1+L2", "(Lin)+L1+L2+Lf"
 .Create
End With

'@ 006 insert

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Insert "ps:wg", "ps:tr1a1"
Solid.Insert "ps:wg", "ps:tr2a1"
Solid.Insert "ps:wg", "ps:tr2b1"
Solid.Insert "ps:wg", "ps:tr1b1"
Solid.Insert "ps:wg", "ps:torL1"
Solid.Insert "ps:wg", "ps:torR1"
Solid.Insert "ps:wg", "ps:torT1"
Solid.Insert "ps:wg", "ps:torB1"
Solid.Insert "ps:wg", "ps:win1"

'@ 007 boundaries

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Boundary
 .Xmin "electric"
 .Xmax "electric"
 .Ymin "electric"
 .Ymax "electric"
 .Zmin "electric"
 .Zmax "electric"
End With

'@ 008 port1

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

'@ 009 port2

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
 .Zrange "2*Lin+(2*(L1+L2)+Lf)", "2*Lin+(2*(L1+L2)+Lf)"
 .Create
End With

'@ 010 solver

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

'@ stimulation all

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solver.StimulationPort "All"

'@ set PBA version

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Discretizer.PBAVersion "2023101624"

'@ stimulation port 1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solver.StimulationPort "1"

