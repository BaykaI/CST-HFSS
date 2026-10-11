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
MakeSureParameterExists "N", "8"
MakeSureParameterExists "Lin", "6.0"
MakeSureParameterExists "Gx", "20.0"
MakeSureParameterExists "Gy", "24.0"
MakeSureParameterExists "gt", "2.0"
MakeSureParameterExists "eps_r", "2.55"
MakeSureParameterExists "bap", "9.2"
MakeSureParameterExists "Lfl", "6.0"
MakeSureParameterExists "rb", "5.0"
MakeSureParameterExists "rt", "2.3"
MakeSureParameterExists "Lr", "20.0"
MakeSureParameterExists "Lc", "1.0"
MakeSureParameterExists "hi", "0.6"
MakeSureParameterExists "zi", "11.0"
MakeSureParameterExists "ti", "0.5"
MakeSureParameterExists "Lw", "16.0"
MakeSureParameterExists "mlev1", "1.0"
MakeSureParameterExists "msign1", "1.0"
MakeSureParameterExists "mlev2", "1.0"
MakeSureParameterExists "msign2", "1.0"
MakeSureParameterExists "mlev3", "1.0"
MakeSureParameterExists "msign3", "1.0"
MakeSureParameterExists "mlev4", "1.0"
MakeSureParameterExists "msign4", "1.0"
MakeSureParameterExists "mlev5", "1.0"
MakeSureParameterExists "msign5", "1.0"
MakeSureParameterExists "mlev6", "1.0"
MakeSureParameterExists "msign6", "1.0"
MakeSureParameterExists "mlev7", "1.0"
MakeSureParameterExists "msign7", "1.0"
MakeSureParameterExists "mlev8", "1.0"
MakeSureParameterExists "msign8", "1.0"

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

'@ 004 ferrite ch1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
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
 .DispCoeff2Mu "mlev1*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign1)*Hin"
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
 .DispCoeff2Mu "mlev1*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign1)*Hin"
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
 .DispCoeff2Mu "mlev1*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign1)*Hin"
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
 .DispCoeff2Mu "mlev1*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign1)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 005 ferrite ch2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fer2_L"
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
 .DispCoeff2Mu "mlev2*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign2)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer2_R"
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
 .DispCoeff2Mu "mlev2*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign2)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer2_T"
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
 .DispCoeff2Mu "mlev2*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign2)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer2_B"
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
 .DispCoeff2Mu "mlev2*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign2)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 006 ferrite ch3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fer3_L"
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
 .DispCoeff2Mu "mlev3*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign3)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer3_R"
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
 .DispCoeff2Mu "mlev3*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign3)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer3_T"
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
 .DispCoeff2Mu "mlev3*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign3)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer3_B"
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
 .DispCoeff2Mu "mlev3*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign3)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 007 ferrite ch4

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fer4_L"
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
 .DispCoeff2Mu "mlev4*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign4)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer4_R"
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
 .DispCoeff2Mu "mlev4*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign4)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer4_T"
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
 .DispCoeff2Mu "mlev4*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign4)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer4_B"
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
 .DispCoeff2Mu "mlev4*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign4)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 008 ferrite ch5

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fer5_L"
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
 .DispCoeff2Mu "mlev5*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign5)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer5_R"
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
 .DispCoeff2Mu "mlev5*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign5)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer5_T"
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
 .DispCoeff2Mu "mlev5*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign5)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer5_B"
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
 .DispCoeff2Mu "mlev5*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign5)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 009 ferrite ch6

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fer6_L"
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
 .DispCoeff2Mu "mlev6*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign6)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer6_R"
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
 .DispCoeff2Mu "mlev6*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign6)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer6_T"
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
 .DispCoeff2Mu "mlev6*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign6)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer6_B"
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
 .DispCoeff2Mu "mlev6*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign6)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 010 ferrite ch7

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fer7_L"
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
 .DispCoeff2Mu "mlev7*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign7)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer7_R"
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
 .DispCoeff2Mu "mlev7*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign7)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer7_T"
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
 .DispCoeff2Mu "mlev7*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign7)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer7_B"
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
 .DispCoeff2Mu "mlev7*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign7)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 011 ferrite ch8

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fer8_L"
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
 .DispCoeff2Mu "mlev8*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "(msign8)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer8_R"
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
 .DispCoeff2Mu "mlev8*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "-(msign8)*Hin"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer8_T"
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
 .DispCoeff2Mu "mlev8*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "(msign8)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With
With Material
 .Reset
 .Name "fer8_B"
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
 .DispCoeff2Mu "mlev8*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "-(msign8)*Hin"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "0"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With

'@ 012 housing

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "housing"
 .Component "body"
 .Material "PEC"
 .Xrange "-N*dx/2", "N*dx/2"
 .Yrange "-dy/2", "dy/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-gt"
 .Create
End With
With Brick
 .Reset
 .Name "flange"
 .Component "body"
 .Material "PEC"
 .Xrange "-N*dx/2-Gx", "N*dx/2+Gx"
 .Yrange "-dy/2-Gy", "dy/2+Gy"
 .Zrange "-gt", "0"
 .Create
End With

'@ 013 merge body

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Add "body:housing", "body:flange"

'@ 014 channel 1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg1"
 .Component "ch1"
 .Material "fill"
 .Xrange "(1-(N+1)/2)*dx-a/2", "(1-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl1_p"
 .Curve "fl1_c"
 .Point "((1-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((1-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((1-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((1-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((1-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl1"
 .Component "ch1"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl1_c:fl1_p"
 .Create
End With
Solid.Insert "body:housing", "ch1:wg1"
Solid.Insert "body:housing", "ch1:fl1"
With Brick
 .Reset
 .Name "irisT1"
 .Component "ch1"
 .Material "PEC"
 .Xrange "((1-(N+1)/2)*dx)-a/2", "((1-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB1"
 .Component "ch1"
 .Material "PEC"
 .Xrange "((1-(N+1)/2)*dx)-a/2", "((1-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch1:wg1", "ch1:irisT1"
Solid.Insert "ch1:wg1", "ch1:irisB1"
With Brick
 .Reset
 .Name "tr1a1"
 .Component "ch1"
 .Material "tr1"
 .Xrange "((1-(N+1)/2)*dx)-wt/2", "((1-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a1"
 .Component "ch1"
 .Material "tr2"
 .Xrange "((1-(N+1)/2)*dx)-wt/2", "((1-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b1"
 .Component "ch1"
 .Material "tr2"
 .Xrange "((1-(N+1)/2)*dx)-wt/2", "((1-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b1"
 .Component "ch1"
 .Material "tr1"
 .Xrange "((1-(N+1)/2)*dx)-wt/2", "((1-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL1"
 .Component "ch1"
 .Material "fer1_L"
 .Xrange "((1-(N+1)/2)*dx)-wt/2", "((1-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR1"
 .Component "ch1"
 .Material "fer1_R"
 .Xrange "((1-(N+1)/2)*dx)+wt/2-tw", "((1-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT1"
 .Component "ch1"
 .Material "fer1_T"
 .Xrange "((1-(N+1)/2)*dx)-wt/2+tw", "((1-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB1"
 .Component "ch1"
 .Material "fer1_B"
 .Xrange "((1-(N+1)/2)*dx)-wt/2+tw", "((1-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win1"
 .Component "ch1"
 .Material "win"
 .Xrange "((1-(N+1)/2)*dx)-wt/2+tw", "((1-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch1:wg1", "ch1:tr1a1"
Solid.Insert "ch1:wg1", "ch1:tr2a1"
Solid.Insert "ch1:wg1", "ch1:tr2b1"
Solid.Insert "ch1:wg1", "ch1:tr1b1"
Solid.Insert "ch1:wg1", "ch1:torL1"
Solid.Insert "ch1:wg1", "ch1:torR1"
Solid.Insert "ch1:wg1", "ch1:torT1"
Solid.Insert "ch1:wg1", "ch1:torB1"
Solid.Insert "ch1:wg1", "ch1:win1"
With Cylinder
 .Reset
 .Name "rodc1"
 .Component "ch1"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(1-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt1"
 .Component "ch1"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(1-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch1:rodc1", "ch1:rodt1"

'@ 015 port 1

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
 .Xrange "(1-(N+1)/2)*dx-a/2", "(1-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 016 channel 2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg2"
 .Component "ch2"
 .Material "fill"
 .Xrange "(2-(N+1)/2)*dx-a/2", "(2-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl2_p"
 .Curve "fl2_c"
 .Point "((2-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((2-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((2-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((2-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((2-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl2"
 .Component "ch2"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl2_c:fl2_p"
 .Create
End With
Solid.Insert "body:housing", "ch2:wg2"
Solid.Insert "body:housing", "ch2:fl2"
With Brick
 .Reset
 .Name "irisT2"
 .Component "ch2"
 .Material "PEC"
 .Xrange "((2-(N+1)/2)*dx)-a/2", "((2-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB2"
 .Component "ch2"
 .Material "PEC"
 .Xrange "((2-(N+1)/2)*dx)-a/2", "((2-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch2:wg2", "ch2:irisT2"
Solid.Insert "ch2:wg2", "ch2:irisB2"
With Brick
 .Reset
 .Name "tr1a2"
 .Component "ch2"
 .Material "tr1"
 .Xrange "((2-(N+1)/2)*dx)-wt/2", "((2-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a2"
 .Component "ch2"
 .Material "tr2"
 .Xrange "((2-(N+1)/2)*dx)-wt/2", "((2-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b2"
 .Component "ch2"
 .Material "tr2"
 .Xrange "((2-(N+1)/2)*dx)-wt/2", "((2-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b2"
 .Component "ch2"
 .Material "tr1"
 .Xrange "((2-(N+1)/2)*dx)-wt/2", "((2-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL2"
 .Component "ch2"
 .Material "fer2_L"
 .Xrange "((2-(N+1)/2)*dx)-wt/2", "((2-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR2"
 .Component "ch2"
 .Material "fer2_R"
 .Xrange "((2-(N+1)/2)*dx)+wt/2-tw", "((2-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT2"
 .Component "ch2"
 .Material "fer2_T"
 .Xrange "((2-(N+1)/2)*dx)-wt/2+tw", "((2-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB2"
 .Component "ch2"
 .Material "fer2_B"
 .Xrange "((2-(N+1)/2)*dx)-wt/2+tw", "((2-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win2"
 .Component "ch2"
 .Material "win"
 .Xrange "((2-(N+1)/2)*dx)-wt/2+tw", "((2-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch2:wg2", "ch2:tr1a2"
Solid.Insert "ch2:wg2", "ch2:tr2a2"
Solid.Insert "ch2:wg2", "ch2:tr2b2"
Solid.Insert "ch2:wg2", "ch2:tr1b2"
Solid.Insert "ch2:wg2", "ch2:torL2"
Solid.Insert "ch2:wg2", "ch2:torR2"
Solid.Insert "ch2:wg2", "ch2:torT2"
Solid.Insert "ch2:wg2", "ch2:torB2"
Solid.Insert "ch2:wg2", "ch2:win2"
With Cylinder
 .Reset
 .Name "rodc2"
 .Component "ch2"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt2"
 .Component "ch2"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch2:rodc2", "ch2:rodt2"

'@ 017 port 2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "2"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(N+1)/2)*dx-a/2", "(2-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 018 channel 3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg3"
 .Component "ch3"
 .Material "fill"
 .Xrange "(3-(N+1)/2)*dx-a/2", "(3-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl3_p"
 .Curve "fl3_c"
 .Point "((3-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((3-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((3-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((3-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((3-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl3"
 .Component "ch3"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl3_c:fl3_p"
 .Create
End With
Solid.Insert "body:housing", "ch3:wg3"
Solid.Insert "body:housing", "ch3:fl3"
With Brick
 .Reset
 .Name "irisT3"
 .Component "ch3"
 .Material "PEC"
 .Xrange "((3-(N+1)/2)*dx)-a/2", "((3-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB3"
 .Component "ch3"
 .Material "PEC"
 .Xrange "((3-(N+1)/2)*dx)-a/2", "((3-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch3:wg3", "ch3:irisT3"
Solid.Insert "ch3:wg3", "ch3:irisB3"
With Brick
 .Reset
 .Name "tr1a3"
 .Component "ch3"
 .Material "tr1"
 .Xrange "((3-(N+1)/2)*dx)-wt/2", "((3-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a3"
 .Component "ch3"
 .Material "tr2"
 .Xrange "((3-(N+1)/2)*dx)-wt/2", "((3-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b3"
 .Component "ch3"
 .Material "tr2"
 .Xrange "((3-(N+1)/2)*dx)-wt/2", "((3-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b3"
 .Component "ch3"
 .Material "tr1"
 .Xrange "((3-(N+1)/2)*dx)-wt/2", "((3-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL3"
 .Component "ch3"
 .Material "fer3_L"
 .Xrange "((3-(N+1)/2)*dx)-wt/2", "((3-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR3"
 .Component "ch3"
 .Material "fer3_R"
 .Xrange "((3-(N+1)/2)*dx)+wt/2-tw", "((3-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT3"
 .Component "ch3"
 .Material "fer3_T"
 .Xrange "((3-(N+1)/2)*dx)-wt/2+tw", "((3-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB3"
 .Component "ch3"
 .Material "fer3_B"
 .Xrange "((3-(N+1)/2)*dx)-wt/2+tw", "((3-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win3"
 .Component "ch3"
 .Material "win"
 .Xrange "((3-(N+1)/2)*dx)-wt/2+tw", "((3-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch3:wg3", "ch3:tr1a3"
Solid.Insert "ch3:wg3", "ch3:tr2a3"
Solid.Insert "ch3:wg3", "ch3:tr2b3"
Solid.Insert "ch3:wg3", "ch3:tr1b3"
Solid.Insert "ch3:wg3", "ch3:torL3"
Solid.Insert "ch3:wg3", "ch3:torR3"
Solid.Insert "ch3:wg3", "ch3:torT3"
Solid.Insert "ch3:wg3", "ch3:torB3"
Solid.Insert "ch3:wg3", "ch3:win3"
With Cylinder
 .Reset
 .Name "rodc3"
 .Component "ch3"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt3"
 .Component "ch3"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch3:rodc3", "ch3:rodt3"

'@ 019 port 3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "3"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(N+1)/2)*dx-a/2", "(3-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 020 channel 4

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg4"
 .Component "ch4"
 .Material "fill"
 .Xrange "(4-(N+1)/2)*dx-a/2", "(4-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl4_p"
 .Curve "fl4_c"
 .Point "((4-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((4-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((4-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((4-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((4-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl4"
 .Component "ch4"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl4_c:fl4_p"
 .Create
End With
Solid.Insert "body:housing", "ch4:wg4"
Solid.Insert "body:housing", "ch4:fl4"
With Brick
 .Reset
 .Name "irisT4"
 .Component "ch4"
 .Material "PEC"
 .Xrange "((4-(N+1)/2)*dx)-a/2", "((4-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB4"
 .Component "ch4"
 .Material "PEC"
 .Xrange "((4-(N+1)/2)*dx)-a/2", "((4-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch4:wg4", "ch4:irisT4"
Solid.Insert "ch4:wg4", "ch4:irisB4"
With Brick
 .Reset
 .Name "tr1a4"
 .Component "ch4"
 .Material "tr1"
 .Xrange "((4-(N+1)/2)*dx)-wt/2", "((4-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a4"
 .Component "ch4"
 .Material "tr2"
 .Xrange "((4-(N+1)/2)*dx)-wt/2", "((4-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b4"
 .Component "ch4"
 .Material "tr2"
 .Xrange "((4-(N+1)/2)*dx)-wt/2", "((4-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b4"
 .Component "ch4"
 .Material "tr1"
 .Xrange "((4-(N+1)/2)*dx)-wt/2", "((4-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL4"
 .Component "ch4"
 .Material "fer4_L"
 .Xrange "((4-(N+1)/2)*dx)-wt/2", "((4-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR4"
 .Component "ch4"
 .Material "fer4_R"
 .Xrange "((4-(N+1)/2)*dx)+wt/2-tw", "((4-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT4"
 .Component "ch4"
 .Material "fer4_T"
 .Xrange "((4-(N+1)/2)*dx)-wt/2+tw", "((4-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB4"
 .Component "ch4"
 .Material "fer4_B"
 .Xrange "((4-(N+1)/2)*dx)-wt/2+tw", "((4-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win4"
 .Component "ch4"
 .Material "win"
 .Xrange "((4-(N+1)/2)*dx)-wt/2+tw", "((4-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch4:wg4", "ch4:tr1a4"
Solid.Insert "ch4:wg4", "ch4:tr2a4"
Solid.Insert "ch4:wg4", "ch4:tr2b4"
Solid.Insert "ch4:wg4", "ch4:tr1b4"
Solid.Insert "ch4:wg4", "ch4:torL4"
Solid.Insert "ch4:wg4", "ch4:torR4"
Solid.Insert "ch4:wg4", "ch4:torT4"
Solid.Insert "ch4:wg4", "ch4:torB4"
Solid.Insert "ch4:wg4", "ch4:win4"
With Cylinder
 .Reset
 .Name "rodc4"
 .Component "ch4"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt4"
 .Component "ch4"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch4:rodc4", "ch4:rodt4"

'@ 021 port 4

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "4"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(N+1)/2)*dx-a/2", "(4-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 022 channel 5

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg5"
 .Component "ch5"
 .Material "fill"
 .Xrange "(5-(N+1)/2)*dx-a/2", "(5-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl5_p"
 .Curve "fl5_c"
 .Point "((5-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((5-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((5-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((5-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((5-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl5"
 .Component "ch5"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl5_c:fl5_p"
 .Create
End With
Solid.Insert "body:housing", "ch5:wg5"
Solid.Insert "body:housing", "ch5:fl5"
With Brick
 .Reset
 .Name "irisT5"
 .Component "ch5"
 .Material "PEC"
 .Xrange "((5-(N+1)/2)*dx)-a/2", "((5-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB5"
 .Component "ch5"
 .Material "PEC"
 .Xrange "((5-(N+1)/2)*dx)-a/2", "((5-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch5:wg5", "ch5:irisT5"
Solid.Insert "ch5:wg5", "ch5:irisB5"
With Brick
 .Reset
 .Name "tr1a5"
 .Component "ch5"
 .Material "tr1"
 .Xrange "((5-(N+1)/2)*dx)-wt/2", "((5-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a5"
 .Component "ch5"
 .Material "tr2"
 .Xrange "((5-(N+1)/2)*dx)-wt/2", "((5-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b5"
 .Component "ch5"
 .Material "tr2"
 .Xrange "((5-(N+1)/2)*dx)-wt/2", "((5-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b5"
 .Component "ch5"
 .Material "tr1"
 .Xrange "((5-(N+1)/2)*dx)-wt/2", "((5-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL5"
 .Component "ch5"
 .Material "fer5_L"
 .Xrange "((5-(N+1)/2)*dx)-wt/2", "((5-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR5"
 .Component "ch5"
 .Material "fer5_R"
 .Xrange "((5-(N+1)/2)*dx)+wt/2-tw", "((5-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT5"
 .Component "ch5"
 .Material "fer5_T"
 .Xrange "((5-(N+1)/2)*dx)-wt/2+tw", "((5-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB5"
 .Component "ch5"
 .Material "fer5_B"
 .Xrange "((5-(N+1)/2)*dx)-wt/2+tw", "((5-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win5"
 .Component "ch5"
 .Material "win"
 .Xrange "((5-(N+1)/2)*dx)-wt/2+tw", "((5-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch5:wg5", "ch5:tr1a5"
Solid.Insert "ch5:wg5", "ch5:tr2a5"
Solid.Insert "ch5:wg5", "ch5:tr2b5"
Solid.Insert "ch5:wg5", "ch5:tr1b5"
Solid.Insert "ch5:wg5", "ch5:torL5"
Solid.Insert "ch5:wg5", "ch5:torR5"
Solid.Insert "ch5:wg5", "ch5:torT5"
Solid.Insert "ch5:wg5", "ch5:torB5"
Solid.Insert "ch5:wg5", "ch5:win5"
With Cylinder
 .Reset
 .Name "rodc5"
 .Component "ch5"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt5"
 .Component "ch5"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch5:rodc5", "ch5:rodt5"

'@ 023 port 5

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "5"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(N+1)/2)*dx-a/2", "(5-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 024 channel 6

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg6"
 .Component "ch6"
 .Material "fill"
 .Xrange "(6-(N+1)/2)*dx-a/2", "(6-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl6_p"
 .Curve "fl6_c"
 .Point "((6-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((6-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((6-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((6-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((6-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl6"
 .Component "ch6"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl6_c:fl6_p"
 .Create
End With
Solid.Insert "body:housing", "ch6:wg6"
Solid.Insert "body:housing", "ch6:fl6"
With Brick
 .Reset
 .Name "irisT6"
 .Component "ch6"
 .Material "PEC"
 .Xrange "((6-(N+1)/2)*dx)-a/2", "((6-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB6"
 .Component "ch6"
 .Material "PEC"
 .Xrange "((6-(N+1)/2)*dx)-a/2", "((6-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch6:wg6", "ch6:irisT6"
Solid.Insert "ch6:wg6", "ch6:irisB6"
With Brick
 .Reset
 .Name "tr1a6"
 .Component "ch6"
 .Material "tr1"
 .Xrange "((6-(N+1)/2)*dx)-wt/2", "((6-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a6"
 .Component "ch6"
 .Material "tr2"
 .Xrange "((6-(N+1)/2)*dx)-wt/2", "((6-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b6"
 .Component "ch6"
 .Material "tr2"
 .Xrange "((6-(N+1)/2)*dx)-wt/2", "((6-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b6"
 .Component "ch6"
 .Material "tr1"
 .Xrange "((6-(N+1)/2)*dx)-wt/2", "((6-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL6"
 .Component "ch6"
 .Material "fer6_L"
 .Xrange "((6-(N+1)/2)*dx)-wt/2", "((6-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR6"
 .Component "ch6"
 .Material "fer6_R"
 .Xrange "((6-(N+1)/2)*dx)+wt/2-tw", "((6-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT6"
 .Component "ch6"
 .Material "fer6_T"
 .Xrange "((6-(N+1)/2)*dx)-wt/2+tw", "((6-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB6"
 .Component "ch6"
 .Material "fer6_B"
 .Xrange "((6-(N+1)/2)*dx)-wt/2+tw", "((6-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win6"
 .Component "ch6"
 .Material "win"
 .Xrange "((6-(N+1)/2)*dx)-wt/2+tw", "((6-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch6:wg6", "ch6:tr1a6"
Solid.Insert "ch6:wg6", "ch6:tr2a6"
Solid.Insert "ch6:wg6", "ch6:tr2b6"
Solid.Insert "ch6:wg6", "ch6:tr1b6"
Solid.Insert "ch6:wg6", "ch6:torL6"
Solid.Insert "ch6:wg6", "ch6:torR6"
Solid.Insert "ch6:wg6", "ch6:torT6"
Solid.Insert "ch6:wg6", "ch6:torB6"
Solid.Insert "ch6:wg6", "ch6:win6"
With Cylinder
 .Reset
 .Name "rodc6"
 .Component "ch6"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(6-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt6"
 .Component "ch6"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(6-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch6:rodc6", "ch6:rodt6"

'@ 025 port 6

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "6"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(6-(N+1)/2)*dx-a/2", "(6-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 026 channel 7

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg7"
 .Component "ch7"
 .Material "fill"
 .Xrange "(7-(N+1)/2)*dx-a/2", "(7-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl7_p"
 .Curve "fl7_c"
 .Point "((7-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((7-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((7-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((7-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((7-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl7"
 .Component "ch7"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl7_c:fl7_p"
 .Create
End With
Solid.Insert "body:housing", "ch7:wg7"
Solid.Insert "body:housing", "ch7:fl7"
With Brick
 .Reset
 .Name "irisT7"
 .Component "ch7"
 .Material "PEC"
 .Xrange "((7-(N+1)/2)*dx)-a/2", "((7-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB7"
 .Component "ch7"
 .Material "PEC"
 .Xrange "((7-(N+1)/2)*dx)-a/2", "((7-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch7:wg7", "ch7:irisT7"
Solid.Insert "ch7:wg7", "ch7:irisB7"
With Brick
 .Reset
 .Name "tr1a7"
 .Component "ch7"
 .Material "tr1"
 .Xrange "((7-(N+1)/2)*dx)-wt/2", "((7-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a7"
 .Component "ch7"
 .Material "tr2"
 .Xrange "((7-(N+1)/2)*dx)-wt/2", "((7-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b7"
 .Component "ch7"
 .Material "tr2"
 .Xrange "((7-(N+1)/2)*dx)-wt/2", "((7-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b7"
 .Component "ch7"
 .Material "tr1"
 .Xrange "((7-(N+1)/2)*dx)-wt/2", "((7-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL7"
 .Component "ch7"
 .Material "fer7_L"
 .Xrange "((7-(N+1)/2)*dx)-wt/2", "((7-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR7"
 .Component "ch7"
 .Material "fer7_R"
 .Xrange "((7-(N+1)/2)*dx)+wt/2-tw", "((7-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT7"
 .Component "ch7"
 .Material "fer7_T"
 .Xrange "((7-(N+1)/2)*dx)-wt/2+tw", "((7-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB7"
 .Component "ch7"
 .Material "fer7_B"
 .Xrange "((7-(N+1)/2)*dx)-wt/2+tw", "((7-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win7"
 .Component "ch7"
 .Material "win"
 .Xrange "((7-(N+1)/2)*dx)-wt/2+tw", "((7-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch7:wg7", "ch7:tr1a7"
Solid.Insert "ch7:wg7", "ch7:tr2a7"
Solid.Insert "ch7:wg7", "ch7:tr2b7"
Solid.Insert "ch7:wg7", "ch7:tr1b7"
Solid.Insert "ch7:wg7", "ch7:torL7"
Solid.Insert "ch7:wg7", "ch7:torR7"
Solid.Insert "ch7:wg7", "ch7:torT7"
Solid.Insert "ch7:wg7", "ch7:torB7"
Solid.Insert "ch7:wg7", "ch7:win7"
With Cylinder
 .Reset
 .Name "rodc7"
 .Component "ch7"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(7-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt7"
 .Component "ch7"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(7-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch7:rodc7", "ch7:rodt7"

'@ 027 port 7

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "7"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(7-(N+1)/2)*dx-a/2", "(7-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 028 channel 8

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg8"
 .Component "ch8"
 .Material "fill"
 .Xrange "(8-(N+1)/2)*dx-a/2", "(8-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl8_p"
 .Curve "fl8_c"
 .Point "((8-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Point "((8-(N+1)/2)*dx)-a/2", "(0)+b/2", "(0)-Lfl"
 .Point "((8-(N+1)/2)*dx)-a/2", "(0)+bap/2", "0"
 .Point "((8-(N+1)/2)*dx)-a/2", "(0)-bap/2", "0"
 .Point "((8-(N+1)/2)*dx)-a/2", "(0)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl8"
 .Component "ch8"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl8_c:fl8_p"
 .Create
End With
Solid.Insert "body:housing", "ch8:wg8"
Solid.Insert "body:housing", "ch8:fl8"
With Brick
 .Reset
 .Name "irisT8"
 .Component "ch8"
 .Material "PEC"
 .Xrange "((8-(N+1)/2)*dx)-a/2", "((8-(N+1)/2)*dx)+a/2"
 .Yrange "b/2-hi", "b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB8"
 .Component "ch8"
 .Material "PEC"
 .Xrange "((8-(N+1)/2)*dx)-a/2", "((8-(N+1)/2)*dx)+a/2"
 .Yrange "-b/2", "-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "ch8:wg8", "ch8:irisT8"
Solid.Insert "ch8:wg8", "ch8:irisB8"
With Brick
 .Reset
 .Name "tr1a8"
 .Component "ch8"
 .Material "tr1"
 .Xrange "((8-(N+1)/2)*dx)-wt/2", "((8-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))", "(-Lw-(2*(L1+L2)+Lf))+L1"
 .Create
End With
With Brick
 .Reset
 .Name "tr2a8"
 .Component "ch8"
 .Material "tr2"
 .Xrange "((8-(N+1)/2)*dx)-wt/2", "((8-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1", "(-Lw-(2*(L1+L2)+Lf))+L1+L2"
 .Create
End With
With Brick
 .Reset
 .Name "tr2b8"
 .Component "ch8"
 .Material "tr2"
 .Xrange "((8-(N+1)/2)*dx)-wt/2", "((8-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "tr1b8"
 .Component "ch8"
 .Material "tr1"
 .Xrange "((8-(N+1)/2)*dx)-wt/2", "((8-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf", "(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torL8"
 .Component "ch8"
 .Material "fer8_L"
 .Xrange "((8-(N+1)/2)*dx)-wt/2", "((8-(N+1)/2)*dx)-wt/2+tw"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torR8"
 .Component "ch8"
 .Material "fer8_R"
 .Xrange "((8-(N+1)/2)*dx)+wt/2-tw", "((8-(N+1)/2)*dx)+wt/2"
 .Yrange "(0)-b/2", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torT8"
 .Component "ch8"
 .Material "fer8_T"
 .Xrange "((8-(N+1)/2)*dx)-wt/2+tw", "((8-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)+b/2)-th", "(0)+b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "torB8"
 .Component "ch8"
 .Material "fer8_B"
 .Xrange "((8-(N+1)/2)*dx)-wt/2+tw", "((8-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "(0)-b/2", "((0)-b/2)+th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
With Brick
 .Reset
 .Name "win8"
 .Component "ch8"
 .Material "win"
 .Xrange "((8-(N+1)/2)*dx)-wt/2+tw", "((8-(N+1)/2)*dx)+wt/2-tw"
 .Yrange "((0)-b/2)+th", "((0)+b/2)-th"
 .Zrange "(-Lw-(2*(L1+L2)+Lf))+L1+L2", "(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"
 .Create
End With
Solid.Insert "ch8:wg8", "ch8:tr1a8"
Solid.Insert "ch8:wg8", "ch8:tr2a8"
Solid.Insert "ch8:wg8", "ch8:tr2b8"
Solid.Insert "ch8:wg8", "ch8:tr1b8"
Solid.Insert "ch8:wg8", "ch8:torL8"
Solid.Insert "ch8:wg8", "ch8:torR8"
Solid.Insert "ch8:wg8", "ch8:torT8"
Solid.Insert "ch8:wg8", "ch8:torB8"
Solid.Insert "ch8:wg8", "ch8:win8"
With Cylinder
 .Reset
 .Name "rodc8"
 .Component "ch8"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(8-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt8"
 .Component "ch8"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(8-(N+1)/2)*dx"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch8:rodc8", "ch8:rodt8"

'@ 029 port 8

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port
 .Reset
 .PortNumber "8"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(8-(N+1)/2)*dx-a/2", "(8-(N+1)/2)*dx+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "(-Lw-(2*(L1+L2)+Lf)-Lin)", "(-Lw-(2*(L1+L2)+Lf)-Lin)"
 .Create
End With

'@ 030 boundaries

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Boundary
 .Xmin "expanded open"
 .Xmax "expanded open"
 .Ymin "expanded open"
 .Ymax "expanded open"
 .Zmin "open"
 .Zmax "expanded open"
 .Xsymmetry "none"
 .Ysymmetry "none"
 .Zsymmetry "none"
End With

'@ 031 farfield monitors

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Monitor
 .Reset
 .Name "farfield (f=13.6)"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "13.6"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With
With Monitor
 .Reset
 .Name "farfield (f=14.3)"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "14.3"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With
With Monitor
 .Reset
 .Name "farfield (f=15.0)"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "15.0"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With

'@ 032 solver

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solver.FrequencyRange "13.0", "15.6"
ChangeSolverType "HF Time Domain"
With MeshSettings
 .SetMeshType "Hex"
 .Set "Version", 1%
 .Set "StepsPerWaveNear", "16"
 .Set "StepsPerWaveFar", "16"
 .Set "StepsPerBoxNear", "10"
 .Set "StepsPerBoxFar", "1"
End With
With Solver
 .Method "Hexahedral"
 .SteadyStateLimit "-35"
 .AutoNormImpedance "False"
 .StimulationPort "Selected"
 .ResetExcitationModes
 .SimultaneousExcitation "True"
 .SetSimultaneousExcitAutoLabel "False"
 .SetSimultaneousExcitationLabel "equal"
 .SetSimultaneousExcitationOffset "Phaseshift"
 .PhaseRefFrequency "14.3"
 .ExcitationPortMode "1", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "2", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "3", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "4", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "5", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "6", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "7", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "8", "1", "1.0", "0.0", "default", "True"
End With
With Solver
 .HardwareAcceleration "True"
 .MaximumNumberOfGPUs "1"
End With

'@ set PBA version

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Discretizer.PBAVersion "2023101624"

