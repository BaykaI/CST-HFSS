' Patch antenna with two U-slots, 2.2-2.9 GHz, linear polarization (production model).
' Two FR4 boards KB-6160 1.5 mm, air gap 8 mm on M3 nylon standoffs, probe pin from microstrip feed, edge SMA.
' Model: copy of the developer model (all its history items) + production items appended at the end:
'   lossy FR4 (tand 0.02) and copper 5.8e7 S/m, standoff/key holes, nylon standoffs and screws, SMA ground pads,
'   discrete farfield monitors 2.10-3.00 GHz.
' Usage (CST Studio Suite 2024 and newer): File -> New -> empty MW&RF&OPTICAL project (any template),
'   Home -> Macros -> Run VBA macro -> select this file. Then Simulation -> Start (Time Domain solver).
' Units: mm, GHz. Generated automatically from the CST 2026 project history.

Sub Main()
  StoreParameter "h1", "1*1.5"
  StoreParameter "h2", "8"
  StoreParameter "t", "0.1"
  StoreParameter "a", "36.733595560065"
  StoreParameter "b", "55.139787200268"
  StoreParameter "d1", "3.1641707127711"
  StoreParameter "l_port", "4*1.75"
  StoreParameter "h_port", "1.4*1.75"
  StoreParameter "a1", "7.0651888394622"
  StoreParameter "b1", "6.4940212974691"
  StoreParameter "c1", "6.6649052929553"
  StoreParameter "w1", "1.9899550147186"
  StoreParameter "h3", "1*1.5"
  StoreParameter "dh", "0.056"
  StoreParameter "d_X", "35*1.25*1.75"
  StoreParameter "d_Y", "35*1.25*1.75"
  StoreParameter "f0", "1.7e+09"
  StoreParameter "lam0", "3e11/f0"
  StoreParameter "a2", "16.445229997111"
  StoreParameter "b2", "18.957532933057"
  StoreParameter "c2", "5.285987095954"
  StoreParameter "a0", "1.0764888906446"
  StoreParameter "coef", "1.05"
  StoreParameter "eps", "4.45"
  StoreParameter "eps2", "4.45"
  StoreParameter "w_T", "1.2837541771554"
  StoreParameter "L_T", "13.320023215147"
  StoreParameter "t_", "0.1"
  StoreParameter "w0", "2.8"
  StoreParameter "d_T", "d1+1"
  StoreParameter "ang", "0"
  StoreParameter "x", "cos(90*pi/180)"
  StoreParameter "w2", "2.6062952959186"
  StoreParameter "d4", "d1*1.75"
  StoreParameter "tand", "0.02"
  StoreParameter "tand_f", "2.55"
  StoreParameter "sig_cu", "58000000.0"
  StoreParameter "p_so", "32.0"
  StoreParameter "d_hole", "3.2"
  StoreParameter "d_clr", "4.4"
  StoreParameter "d_so", "5.5"
  StoreParameter "h_head", "2.4"
  StoreParameter "eps_ny", "3.5"
  StoreParameter "tand_ny", "0.02"
  StoreParameter "k_x", "32.0"
  StoreParameter "d_key", "1.6"
  StoreParameter "d_kclr", "2.8"
  StoreParameter "sma_x", "3.4"
  StoreParameter "sma_w", "2.2"
  StoreParameter "sma_l", "3.25"
  StoreParameter "sma_e", "1.5"
  StoreParameter "via_d", "0.6"
  StoreParameter "via_y", "2.5"
  Hist001
  Hist002
  Hist003
  Hist004
  Hist005
  Hist006
  Hist007
  Hist008
  Hist009
  Hist010
  Hist011
  Hist012
  Hist013
  Hist014
  Hist015
  Hist016
  Hist017
  Hist018
  Hist019
  Hist020
  Hist021
  Hist022
  Hist023
  Hist024
  Hist025
  Hist026
  Hist027
  Hist028
  Hist029
  Hist030
  Hist031
  Hist032
  Hist033
  Hist034
  Hist035
  Hist036
  Hist037
  Hist038
  Hist039
  Hist040
  Hist041
  Hist042
  Hist043
  Hist044
  Hist045
  Hist046
  Hist047
  Hist048
  Hist049
  Hist050
  Hist051
  Hist052
  Hist053
  Hist054
  Hist055
  Hist056
  Hist057
  Hist058
  Hist059
  Hist060
  Hist061
  Hist062
  Hist063
  Hist064
  Hist065
  Hist066
  Hist067
  Hist068
  Hist069
  Hist070
  Hist071
  Hist072
  Hist073
  Hist074
  Hist075
  Hist076
  Hist077
  Hist078
  Hist079
  Hist080
  Hist081
  Hist082
  Hist083
  Hist084
  Hist085
  Hist086
  Hist087
  Hist088
  Hist089
  Hist090
  Hist091
  Hist092
  Hist093
  Hist094
  Hist095
  Hist096
  Hist097
  Hist098
  Hist099
  Hist100
  Hist101
  Hist102
  Hist103
  Hist104
  Hist105
  Hist106
  Hist107
  Hist108
  Hist109
  Hist110
  Hist111
  Hist112
  Hist113
  Hist114
  Hist115
  Hist116
  Hist117
  Hist118
  Hist119
  Hist120
  Hist121
  Hist122
  Hist123
  Hist124
  Hist125
  Hist126
  Hist127
  Hist128
  Hist129
  Hist130
  Hist131
  Hist132
  Hist133
  Hist134
  Plot.ZoomToStructure
End Sub

Sub Hist001()
  Dim s As String
  s = ""
  s = s & "'set the units" & vbLf
  s = s & "With Units" & vbLf
  s = s & "    .Geometry ""mm""" & vbLf
  s = s & "    .Frequency ""GHz""" & vbLf
  s = s & "    .Voltage ""V""" & vbLf
  s = s & "    .Resistance ""Ohm""" & vbLf
  s = s & "    .Inductance ""H""" & vbLf
  s = s & "    .TemperatureUnit  ""Kelvin""" & vbLf
  s = s & "    .Time ""ns""" & vbLf
  s = s & "    .Current ""A""" & vbLf
  s = s & "    .Conductance ""Siemens""" & vbLf
  s = s & "    .Capacitance ""F""" & vbLf
  s = s & "End With" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "'set the frequency range" & vbLf
  s = s & "Solver.FrequencyRange ""2.2"", ""2.7""" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "Plot.DrawBox True" & vbLf
  s = s & "With Background" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .Epsilon ""1.0""" & vbLf
  s = s & "     .Mu ""1.0""" & vbLf
  s = s & "     .XminSpace ""0.0""" & vbLf
  s = s & "     .XmaxSpace ""0.0""" & vbLf
  s = s & "     .YminSpace ""0.0""" & vbLf
  s = s & "     .YmaxSpace ""0.0""" & vbLf
  s = s & "     .ZminSpace ""0.0""" & vbLf
  s = s & "     .ZmaxSpace ""0.0""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open""" & vbLf
  s = s & "     .Xmax ""expanded open""" & vbLf
  s = s & "     .Ymin ""expanded open""" & vbLf
  s = s & "     .Ymax ""expanded open""" & vbLf
  s = s & "     .Zmin ""expanded open""" & vbLf
  s = s & "     .Zmax ""expanded open""" & vbLf
  s = s & "     .Xsymmetry ""none""" & vbLf
  s = s & "     .Ysymmetry ""none""" & vbLf
  s = s & "     .Zsymmetry ""none""" & vbLf
  s = s & "End With" & vbLf
  s = s & "' optimize mesh settings for planar structures" & vbLf
  s = s & "With Mesh" & vbLf
  s = s & "     .MergeThinPECLayerFixpoints ""True""" & vbLf
  s = s & "     .RatioLimit ""20""" & vbLf
  s = s & "     .AutomeshRefineAtPecLines ""True"", ""6""" & vbLf
  s = s & "     .FPBAAvoidNonRegUnite ""True""" & vbLf
  s = s & "     .ConsiderSpaceForLowerMeshLimit ""False""" & vbLf
  s = s & "     .MinimumStepNumber ""5""" & vbLf
  s = s & "     .AnisotropicCurvatureRefinement ""True""" & vbLf
  s = s & "     .AnisotropicCurvatureRefinementFSM ""True""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Hex""" & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20""" & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1""" & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""HexTLM""" & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Tet""" & vbLf
  s = s & "     .Set ""VolMeshGradation"", ""1.5""" & vbLf
  s = s & "     .Set ""SrfMeshGradation"", ""1.5""" & vbLf
  s = s & "End With" & vbLf
  s = s & "' change mesh adaption scheme to energy" & vbLf
  s = s & "' 		(planar structures tend to store high energy" & vbLf
  s = s & "'     	 locally at edges rather than globally in volume)" & vbLf
  s = s & "MeshAdaption3D.SetAdaptionStrategy ""Energy""" & vbLf
  s = s & "' switch on FD-TET setting for accurate farfields" & vbLf
  s = s & "FDSolver.ExtrudeOpenBC ""True""" & vbLf
  s = s & "PostProcess1D.ActivateOperation ""vswr"", ""true""" & vbLf
  s = s & "PostProcess1D.ActivateOperation ""yz-matrices"", ""true""" & vbLf
  s = s & "With FarfieldPlot" & vbLf
  s = s & "	.ClearCuts ' lateral=phi, polar=theta" & vbLf
  s = s & "	.AddCut ""lateral"", ""0"", ""1""" & vbLf
  s = s & "	.AddCut ""lateral"", ""90"", ""1""" & vbLf
  s = s & "	.AddCut ""polar"", ""90"", ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "Dim sDefineAt As String" & vbLf
  s = s & "sDefineAt = ""2.45""" & vbLf
  s = s & "Dim sDefineAtName As String" & vbLf
  s = s & "sDefineAtName = ""2.45""" & vbLf
  s = s & "Dim sDefineAtToken As String" & vbLf
  s = s & "sDefineAtToken = ""f=""" & vbLf
  s = s & "Dim aFreq() As String" & vbLf
  s = s & "aFreq = Split(sDefineAt, "";"")" & vbLf
  s = s & "Dim aNames() As String" & vbLf
  s = s & "aNames = Split(sDefineAtName, "";"")" & vbLf
  s = s & "Dim nIndex As Integer" & vbLf
  s = s & "For nIndex = LBound(aFreq) To UBound(aFreq)" & vbLf
  s = s & "Dim zz_val As String" & vbLf
  s = s & "zz_val = aFreq (nIndex)" & vbLf
  s = s & "Dim zz_name As String" & vbLf
  s = s & "zz_name = sDefineAtToken & aNames (nIndex)" & vbLf
  s = s & "Next" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Hex""" & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Mesh" & vbLf
  s = s & "     .MeshType ""PBA""" & vbLf
  s = s & "End With" & vbLf
  s = s & "'set the solver type" & vbLf
  s = s & "ChangeSolverType(""HF Time Domain"")" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  AddToHistory "use template: Antenna - Planar_17.cfg", s
End Sub

Sub Hist002()
  Dim s As String
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Rogers RO4003C (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & "     .Epsilon ""3.55""" & vbLf
  s = s & "     .Mu ""1.0""" & vbLf
  s = s & "     .Kappa ""0.0""" & vbLf
  s = s & "     .TanD ""0.0027""" & vbLf
  s = s & "     .TanDFreq ""10.0""" & vbLf
  s = s & "     .TanDGiven ""True""" & vbLf
  s = s & "     .TanDModel ""ConstTanD""" & vbLf
  s = s & "     .KappaM ""0.0""" & vbLf
  s = s & "     .TanDM ""0.0""" & vbLf
  s = s & "     .TanDMFreq ""0.0""" & vbLf
  s = s & "     .TanDMGiven ""False""" & vbLf
  s = s & "     .TanDMModel ""ConstKappa""" & vbLf
  s = s & "     .DispModelEps ""None""" & vbLf
  s = s & "     .DispModelMu ""None""" & vbLf
  s = s & "     .DispersiveFittingSchemeEps ""General 1st""" & vbLf
  s = s & "     .DispersiveFittingSchemeMu ""General 1st""" & vbLf
  s = s & "     .UseGeneralDispersionEps ""False""" & vbLf
  s = s & "     .UseGeneralDispersionMu ""False""" & vbLf
  s = s & "     .Rho ""0.0""" & vbLf
  s = s & "     .ThermalType ""Normal""" & vbLf
  s = s & "     .ThermalConductivity ""0.64""" & vbLf
  s = s & "     .SetActiveMaterial ""all""" & vbLf
  s = s & "     .Colour ""0.94"", ""0.82"", ""0.76""" & vbLf
  s = s & "     .Wireframe ""False""" & vbLf
  s = s & "     .Transparency ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Rogers RO4003C (lossy)", s
End Sub

Sub Hist003()
  Dim s As String
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Rogers RT5880LZ (loss free)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""2.0""" & vbLf
  s = s & ".Mu ""1.0""" & vbLf
  s = s & ".Kappa ""0.0""" & vbLf
  s = s & ".TanD ""0.0""" & vbLf
  s = s & ".TanDFreq ""0.0""" & vbLf
  s = s & ".TanDGiven ""False""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".KappaM ""0.0""" & vbLf
  s = s & ".TanDM ""0.0""" & vbLf
  s = s & ".TanDMFreq ""0.0""" & vbLf
  s = s & ".TanDMGiven ""False""" & vbLf
  s = s & ".TanDMModel ""ConstKappa""" & vbLf
  s = s & ".DispModelEps ""None""" & vbLf
  s = s & ".DispModelMu ""None""" & vbLf
  s = s & ".DispersiveFittingSchemeEps ""General 1st""" & vbLf
  s = s & ".DispersiveFittingSchemeMu ""General 1st""" & vbLf
  s = s & ".UseGeneralDispersionEps ""False""" & vbLf
  s = s & ".UseGeneralDispersionMu ""False""" & vbLf
  s = s & ".Rho ""0.0""" & vbLf
  s = s & ".ThermalType ""Normal""" & vbLf
  s = s & ".ThermalConductivity ""0.33""" & vbLf
  s = s & ".SetActiveMaterial ""all""" & vbLf
  s = s & ".Colour ""0.75"", ""0.95"", ""0.85""" & vbLf
  s = s & ".Wireframe ""False""" & vbLf
  s = s & ".Transparency ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Rogers RT5880LZ (loss free)", s
End Sub

Sub Hist004()
  Dim s As String
  s = ""
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""DE104""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .Rho ""0.0""" & vbLf
  s = s & "     .ThermalType ""Normal""" & vbLf
  s = s & "     .ThermalConductivity ""0""" & vbLf
  s = s & "     .SpecificHeat ""0"", ""J/K/kg""" & vbLf
  s = s & "     .DynamicViscosity ""0""" & vbLf
  s = s & "     .Emissivity ""0""" & vbLf
  s = s & "     .MetabolicRate ""0.0""" & vbLf
  s = s & "     .VoxelConvection ""0.0""" & vbLf
  s = s & "     .BloodFlow ""0""" & vbLf
  s = s & "     .MechanicsType ""Unused""" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .MaterialUnit ""Frequency"", ""GHz""" & vbLf
  s = s & "     .MaterialUnit ""Geometry"", ""mm""" & vbLf
  s = s & "     .MaterialUnit ""Time"", ""ns""" & vbLf
  s = s & "     .MaterialUnit ""Temperature"", ""Kelvin""" & vbLf
  s = s & "     .Epsilon ""eps""" & vbLf
  s = s & "     .Mu ""1""" & vbLf
  s = s & "     .Sigma ""0""" & vbLf
  s = s & "     .TanD ""0.0""" & vbLf
  s = s & "     .TanDFreq ""0.0""" & vbLf
  s = s & "     .TanDGiven ""False""" & vbLf
  s = s & "     .TanDModel ""ConstTanD""" & vbLf
  s = s & "     .SetConstTanDStrategyEps ""AutomaticOrder""" & vbLf
  s = s & "     .ConstTanDModelOrderEps ""3""" & vbLf
  s = s & "     .DjordjevicSarkarUpperFreqEps ""0""" & vbLf
  s = s & "     .SetElParametricConductivity ""False""" & vbLf
  s = s & "     .ReferenceCoordSystem ""Global""" & vbLf
  s = s & "     .CoordSystemType ""Cartesian""" & vbLf
  s = s & "     .SigmaM ""0""" & vbLf
  s = s & "     .TanDM ""0.0""" & vbLf
  s = s & "     .TanDMFreq ""0.0""" & vbLf
  s = s & "     .TanDMGiven ""False""" & vbLf
  s = s & "     .TanDMModel ""ConstTanD""" & vbLf
  s = s & "     .SetConstTanDStrategyMu ""AutomaticOrder""" & vbLf
  s = s & "     .ConstTanDModelOrderMu ""3""" & vbLf
  s = s & "     .DjordjevicSarkarUpperFreqMu ""0""" & vbLf
  s = s & "     .SetMagParametricConductivity ""False""" & vbLf
  s = s & "     .DispModelEps  ""None""" & vbLf
  s = s & "     .DispModelMu ""None""" & vbLf
  s = s & "     .DispersiveFittingSchemeEps ""Nth Order""" & vbLf
  s = s & "     .MaximalOrderNthModelFitEps ""10""" & vbLf
  s = s & "     .ErrorLimitNthModelFitEps ""0.1""" & vbLf
  s = s & "     .UseOnlyDataInSimFreqRangeNthModelEps ""False""" & vbLf
  s = s & "     .DispersiveFittingSchemeMu ""Nth Order""" & vbLf
  s = s & "     .MaximalOrderNthModelFitMu ""10""" & vbLf
  s = s & "     .ErrorLimitNthModelFitMu ""0.1""" & vbLf
  s = s & "     .UseOnlyDataInSimFreqRangeNthModelMu ""False""" & vbLf
  s = s & "     .UseGeneralDispersionEps ""False""" & vbLf
  s = s & "     .UseGeneralDispersionMu ""False""" & vbLf
  s = s & "     .NLAnisotropy ""False""" & vbLf
  s = s & "     .NLAStackingFactor ""1""" & vbLf
  s = s & "     .NLADirectionX ""1""" & vbLf
  s = s & "     .NLADirectionY ""0""" & vbLf
  s = s & "     .NLADirectionZ ""0""" & vbLf
  s = s & "     .Colour ""1"", ""0.501961"", ""0.25098"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: material1", s
End Sub

Sub Hist005()
  Dim s As String
  s = ""
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""material2""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .Rho ""0.0""" & vbLf
  s = s & "     .ThermalType ""Normal""" & vbLf
  s = s & "     .ThermalConductivity ""0""" & vbLf
  s = s & "     .SpecificHeat ""0"", ""J/K/kg""" & vbLf
  s = s & "     .DynamicViscosity ""0""" & vbLf
  s = s & "     .Emissivity ""0""" & vbLf
  s = s & "     .MetabolicRate ""0.0""" & vbLf
  s = s & "     .VoxelConvection ""0.0""" & vbLf
  s = s & "     .BloodFlow ""0""" & vbLf
  s = s & "     .MechanicsType ""Unused""" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .MaterialUnit ""Frequency"", ""GHz""" & vbLf
  s = s & "     .MaterialUnit ""Geometry"", ""mm""" & vbLf
  s = s & "     .MaterialUnit ""Time"", ""ns""" & vbLf
  s = s & "     .MaterialUnit ""Temperature"", ""Kelvin""" & vbLf
  s = s & "     .Epsilon ""eps2""" & vbLf
  s = s & "     .Mu ""1""" & vbLf
  s = s & "     .Sigma ""0""" & vbLf
  s = s & "     .TanD ""0.0""" & vbLf
  s = s & "     .TanDFreq ""0.0""" & vbLf
  s = s & "     .TanDGiven ""False""" & vbLf
  s = s & "     .TanDModel ""ConstTanD""" & vbLf
  s = s & "     .SetConstTanDStrategyEps ""AutomaticOrder""" & vbLf
  s = s & "     .ConstTanDModelOrderEps ""3""" & vbLf
  s = s & "     .DjordjevicSarkarUpperFreqEps ""0""" & vbLf
  s = s & "     .SetElParametricConductivity ""False""" & vbLf
  s = s & "     .ReferenceCoordSystem ""Global""" & vbLf
  s = s & "     .CoordSystemType ""Cartesian""" & vbLf
  s = s & "     .SigmaM ""0""" & vbLf
  s = s & "     .TanDM ""0.0""" & vbLf
  s = s & "     .TanDMFreq ""0.0""" & vbLf
  s = s & "     .TanDMGiven ""False""" & vbLf
  s = s & "     .TanDMModel ""ConstTanD""" & vbLf
  s = s & "     .SetConstTanDStrategyMu ""AutomaticOrder""" & vbLf
  s = s & "     .ConstTanDModelOrderMu ""3""" & vbLf
  s = s & "     .DjordjevicSarkarUpperFreqMu ""0""" & vbLf
  s = s & "     .SetMagParametricConductivity ""False""" & vbLf
  s = s & "     .DispModelEps  ""None""" & vbLf
  s = s & "     .DispModelMu ""None""" & vbLf
  s = s & "     .DispersiveFittingSchemeEps ""Nth Order""" & vbLf
  s = s & "     .MaximalOrderNthModelFitEps ""10""" & vbLf
  s = s & "     .ErrorLimitNthModelFitEps ""0.1""" & vbLf
  s = s & "     .UseOnlyDataInSimFreqRangeNthModelEps ""False""" & vbLf
  s = s & "     .DispersiveFittingSchemeMu ""Nth Order""" & vbLf
  s = s & "     .MaximalOrderNthModelFitMu ""10""" & vbLf
  s = s & "     .ErrorLimitNthModelFitMu ""0.1""" & vbLf
  s = s & "     .UseOnlyDataInSimFreqRangeNthModelMu ""False""" & vbLf
  s = s & "     .UseGeneralDispersionEps ""False""" & vbLf
  s = s & "     .UseGeneralDispersionMu ""False""" & vbLf
  s = s & "     .NLAnisotropy ""False""" & vbLf
  s = s & "     .NLAStackingFactor ""1""" & vbLf
  s = s & "     .NLADirectionX ""1""" & vbLf
  s = s & "     .NLADirectionY ""0""" & vbLf
  s = s & "     .NLADirectionZ ""0""" & vbLf
  s = s & "     .Colour ""0"", ""1"", ""1"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: material1", s
End Sub

Sub Hist006()
  Dim s As String
  s = ""
  s = s & "Component.New ""component1""" & vbLf
  AddToHistory "new component: component1", s
End Sub

Sub Hist007()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""material2"" " & vbLf
  s = s & "     .Xrange ""-d_X/2"", ""d_X/2"" " & vbLf
  s = s & "     .Yrange ""-d_Y/2"", ""d_Y/2"" " & vbLf
  s = s & "     .Zrange ""h1+h2"", ""h1+h2+h3"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid1", s
End Sub

Sub Hist008()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-a/2"", ""a/2"" " & vbLf
  s = s & "     .Yrange ""-b/2"", ""b/2"" " & vbLf
  s = s & "     .Zrange ""h1+h2+h3"", ""h1+h2+h3+t"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid2", s
End Sub

Sub Hist009()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-d_X/2"", ""d_X/2"" " & vbLf
  s = s & "     .Yrange ""-d_Y/2"", ""d_Y/2"" " & vbLf
  s = s & "     .Zrange ""-t"", ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid3", s
End Sub

Sub Hist010()
  Dim s As String
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""d1/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid4", s
End Sub

Sub Hist011()
  Dim s As String
  s = ""
  s = s & "Solid.Insert ""component1:solid1"", ""component1:solid4""" & vbLf
  AddToHistory "boolean insert shapes: component1:solid1, component1:solid4", s
End Sub

Sub Hist012()
  Dim s As String
  s = ""
  s = s & "With Polygon " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""polygon1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Point ""a/2-c1-a1"", ""b1/2"" " & vbLf
  s = s & "     .LineTo ""a/2-c1"", ""b1/2"" " & vbLf
  s = s & "     .LineTo ""a/2-c1"", ""-b1/2"" " & vbLf
  s = s & "     .LineTo ""a/2-c1-a1"", ""-b1/2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve polygon: curve1:polygon1", s
End Sub

Sub Hist013()
  Dim s As String
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Thickness ""t"" " & vbLf
  s = s & "     .Width ""w1"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .DeleteCurve ""True"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: component1:solid6", s
End Sub

Sub Hist014()
  Dim s As String
  s = ""
  s = s & "With Polygon " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""polygon2"" " & vbLf
  s = s & "     .Curve ""curve2"" " & vbLf
  s = s & "     .Point ""-a/2+c2+a2"", ""b2/2"" " & vbLf
  s = s & "     .LineTo ""-a/2+c2"", ""b2/2"" " & vbLf
  s = s & "     .LineTo ""-a/2+c2"", ""-b2/2"" " & vbLf
  s = s & "     .LineTo ""-a/2+c2+a2"", ""-b2/2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve polygon: curve1:polygon1", s
End Sub

Sub Hist015()
  Dim s As String
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid7"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Curve ""curve2"" " & vbLf
  s = s & "     .Thickness ""t"" " & vbLf
  s = s & "     .Width ""w2"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .DeleteCurve ""True"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: component1:solid6", s
End Sub

Sub Hist016()
  Dim s As String
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid6"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""h1+h2+h3"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid6", s
End Sub

Sub Hist017()
  Dim s As String
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid7"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""h1+h2+h3"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid6", s
End Sub

Sub Hist018()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid2"", ""component1:solid6""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid2, component1:solid6", s
End Sub

Sub Hist019()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid2"", ""component1:solid7""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid2, component1:solid6", s
End Sub

Sub Hist020()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""DE104"" " & vbLf
  s = s & "     .Xrange ""-d_X/2"", ""d_X/2"" " & vbLf
  s = s & "     .Yrange ""-d_Y/2"", ""d_Y/2"" " & vbLf
  s = s & "     .Zrange ""0"", ""h1"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid6", s
End Sub

Sub Hist021()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid8"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-w_T/2"", ""w_T/2"" " & vbLf
  s = s & "     .Yrange ""0"", ""-L_T"" " & vbLf
  s = s & "     .Zrange ""h1"", ""h1+t_"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid8", s
End Sub

Sub Hist022()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid9"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-w0/2"", ""w0/2"" " & vbLf
  s = s & "     .Yrange ""-d_Y/2"", ""-L_T"" " & vbLf
  s = s & "     .Zrange ""h1"", ""h1+t_"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid9", s
End Sub

Sub Hist023()
  Dim s As String
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid2"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Angle ""0"", ""0"", ""ang"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Rotate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: rotate component1:solid2", s
End Sub

Sub Hist024()
  Dim s As String
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "" & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-40""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""False""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
End Sub

Sub Hist025()
  Dim s As String
  s = ""
  s = s & "PostProcess1D.ActivateOperation ""yz-matrices"", ""FALSE""" & vbLf
  AddToHistory "s-parameter post processing: yz-matrices", s
End Sub

Sub Hist026()
  Dim s As String
  s = ""
  s = s & "PostProcess1D.ActivateOperation ""vswr"", ""FALSE""" & vbLf
  AddToHistory "s-parameter post processing: vswr", s
End Sub

Sub Hist027()
  Dim s As String
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open""" & vbLf
  s = s & "     .Xmax ""expanded open""" & vbLf
  s = s & "     .Ymin ""expanded open""" & vbLf
  s = s & "     .Ymax ""expanded open""" & vbLf
  s = s & "     .Zmin ""expanded open""" & vbLf
  s = s & "     .Zmax ""expanded open""" & vbLf
  s = s & "     .Xsymmetry ""none""" & vbLf
  s = s & "     .Ysymmetry ""magnetic""" & vbLf
  s = s & "     .Zsymmetry ""none""" & vbLf
  s = s & "     .ApplyInAllDirections ""False""" & vbLf
  s = s & "     .OpenAddSpaceFactor ""0.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define boundaries", s
End Sub

Sub Hist028()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""15"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""15"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist029()
  Dim s As String
  s = ""
  s = s & "PostProcess1D.ActivateOperation ""vswr"", ""TRUE""" & vbLf
  AddToHistory "s-parameter post processing: vswr", s
End Sub

Sub Hist030()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""15"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""15"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist031()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""15"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""15"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist032()
  Dim s As String
  s = ""
  s = s & "Group.Add ""meshgroup1"", ""mesh""" & vbLf
  AddToHistory "create group: meshgroup1", s
End Sub

Sub Hist033()
  Dim s As String
  s = ""
  s = s & "With MeshSettings" & vbLf
  s = s & "     With .ItemMeshSettings (""group$meshgroup1"")" & vbLf
  s = s & "          .SetMeshType ""Hex""" & vbLf
  s = s & "          .Set ""EdgeRefinement"", ""1""" & vbLf
  s = s & "          .Set ""Extend"", ""0"", ""0"", ""0""" & vbLf
  s = s & "          .Set ""Fixpoints"", 1" & vbLf
  s = s & "          .Set ""MeshType"", ""Default""" & vbLf
  s = s & "          .Set ""NumSteps"", ""0"", ""0"", ""1""" & vbLf
  s = s & "          .Set ""Priority"", ""0""" & vbLf
  s = s & "          .Set ""RefinementPolicy"", ""STEPS_PER_DIM""" & vbLf
  s = s & "          .Set ""SnappingIntervals"", 0, 0, 0" & vbLf
  s = s & "          .Set ""SnappingPriority"", 0" & vbLf
  s = s & "          .Set ""SnapTo"", ""1"", ""1"", ""1""" & vbLf
  s = s & "          .Set ""Step"", ""0"", ""0"", ""0""" & vbLf
  s = s & "          .Set ""StepRatio"", ""0"", ""0"", ""0""" & vbLf
  s = s & "          .Set ""StepRefinementCollectPolicy"", ""REFINE_ALL""" & vbLf
  s = s & "          .Set ""StepRefinementExtentPolicy"", ""EXTENT_ABS_VALUE""" & vbLf
  s = s & "          .Set ""UseDielectrics"", 1" & vbLf
  s = s & "          .Set ""UseEdgeRefinement"", 0" & vbLf
  s = s & "          .Set ""UseForRefinement"", 1" & vbLf
  s = s & "          .Set ""UseForSnapping"", 1" & vbLf
  s = s & "          .Set ""UseSameExtendXYZ"", 1" & vbLf
  s = s & "          .Set ""UseSameStepWidthXYZ"", 0" & vbLf
  s = s & "          .Set ""UseSnappingPriority"", 0" & vbLf
  s = s & "          .Set ""UseStepAndExtend"", 1" & vbLf
  s = s & "          .Set ""UseVolumeRefinement"", 0" & vbLf
  s = s & "          .Set ""VolumeRefinement"", ""1""" & vbLf
  s = s & "     End With" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set local mesh properties for: meshgroup1", s
End Sub

Sub Hist034()
  Dim s As String
  s = ""
  s = s & "Group.AddItem ""solid$component1:solid2"", ""meshgroup1""" & vbLf
  AddToHistory "add items to group: ""meshgroup1""", s
End Sub

Sub Hist035()
  Dim s As String
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
End Sub

Sub Hist036()
  Dim s As String
  s = ""
  s = s & "WCS.ActivateWCS ""local""" & vbLf
  AddToHistory "activate local coordinates", s
End Sub

Sub Hist037()
  Dim s As String
  s = ""
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "activate global coordinates", s
End Sub

Sub Hist038()
  Dim s As String
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid2"", ""24""" & vbLf
  AddToHistory "pick face", s
End Sub

Sub Hist039()
  Dim s As String
  s = ""
  s = s & "WCS.ActivateWCS ""local""" & vbLf
  AddToHistory "activate local coordinates", s
End Sub

Sub Hist040()
  Dim s As String
  s = ""
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "activate global coordinates", s
End Sub

Sub Hist041()
  Dim s As String
  s = ""
  s = s & "WCS.AlignWCSWithSelected ""Face""" & vbLf
  AddToHistory "align wcs with face", s
End Sub

Sub Hist042()
  Dim s As String
  s = ""
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "activate global coordinates", s
End Sub

Sub Hist043()
  Dim s As String
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid10"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""d_T/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""h1"", ""h1+t"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid10", s
End Sub

Sub Hist044()
  Dim s As String
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid6"", ""3""" & vbLf
  AddToHistory "pick face", s
End Sub

Sub Hist045()
  Dim s As String
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """"" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .NumberOfModes ""1""" & vbLf
  s = s & "     .AdjustPolarization ""False""" & vbLf
  s = s & "     .PolarizationAngle ""0.0""" & vbLf
  s = s & "     .ReferencePlaneDistance ""0""" & vbLf
  s = s & "     .TextSize ""50""" & vbLf
  s = s & "     .TextMaxLimit ""0""" & vbLf
  s = s & "     .Coordinates ""Free""" & vbLf
  s = s & "     .Orientation ""ymin""" & vbLf
  s = s & "     .PortOnBound ""False""" & vbLf
  s = s & "     .ClipPickedPortToBound ""False""" & vbLf
  s = s & "     .Xrange ""-3*w0"", ""3*w0""" & vbLf
  s = s & "     .Yrange ""-d_Y/2"", ""-d_Y/2""" & vbLf
  s = s & "     .Zrange ""0"", ""3*w0""" & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .SingleEnded ""False""" & vbLf
  s = s & "     .WaveguideMonitor ""False""" & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
End Sub

Sub Hist046()
  Dim s As String
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open""" & vbLf
  s = s & "     .Xmax ""expanded open""" & vbLf
  s = s & "     .Ymin ""expanded open""" & vbLf
  s = s & "     .Ymax ""expanded open""" & vbLf
  s = s & "     .Zmin ""expanded open""" & vbLf
  s = s & "     .Zmax ""expanded open""" & vbLf
  s = s & "     .Xsymmetry ""none""" & vbLf
  s = s & "     .Ysymmetry ""none""" & vbLf
  s = s & "     .Zsymmetry ""none""" & vbLf
  s = s & "     .ApplyInAllDirections ""False""" & vbLf
  s = s & "     .OpenAddSpaceFactor ""0.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define boundaries", s
End Sub

Sub Hist047()
  Dim s As String
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""90"" " & vbLf
  s = s & "     .Phi ""90"" " & vbLf
  s = s & "     .Step ""5"" " & vbLf
  s = s & "     .Step2 ""5"" " & vbLf
  s = s & "     .SetLockSteps ""True"" " & vbLf
  s = s & "     .SetPlotRangeOnly ""False"" " & vbLf
  s = s & "     .SetThetaStart ""0"" " & vbLf
  s = s & "     .SetThetaEnd ""180"" " & vbLf
  s = s & "     .SetPhiStart ""0"" " & vbLf
  s = s & "     .SetPhiEnd ""360"" " & vbLf
  s = s & "     .SetTheta360 ""False"" " & vbLf
  s = s & "     .SymmetricRange ""False"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""-1"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""True"" " & vbLf
  s = s & "     .ShowStructureProfile ""True"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""1.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+00 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+00"" " & vbLf
  s = s & "     .LossyGround ""False"" " & vbLf
  s = s & "     .GroundEpsilon ""1"" " & vbLf
  s = s & "     .GroundKappa ""0"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+01"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .ClearCuts " & vbLf
  s = s & "     .AddCut ""lateral"", ""0"", ""1""  " & vbLf
  s = s & "     .AddCut ""lateral"", ""90"", ""1""  " & vbLf
  s = s & "     .AddCut ""polar"", ""90"", ""1""  " & vbLf
  s = s & "" & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
End Sub

Sub Hist048()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""12"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""12"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""15"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist049()
  Dim s As String
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open""" & vbLf
  s = s & "     .Xmax ""expanded open""" & vbLf
  s = s & "     .Ymin ""expanded open""" & vbLf
  s = s & "     .Ymax ""expanded open""" & vbLf
  s = s & "     .Zmin ""expanded open""" & vbLf
  s = s & "     .Zmax ""expanded open""" & vbLf
  s = s & "     .Xsymmetry ""magnetic""" & vbLf
  s = s & "     .Ysymmetry ""none""" & vbLf
  s = s & "     .Zsymmetry ""none""" & vbLf
  s = s & "     .ApplyInAllDirections ""False""" & vbLf
  s = s & "     .OpenAddSpaceFactor ""0.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define boundaries", s
End Sub

Sub Hist050()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""12"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""12"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""15"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist051()
  Dim s As String
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid2"" " & vbLf
  s = s & "     .Vector ""a0*cos(ang*pi/180)"", ""a0*sin(ang*pi/180)"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid2", s
End Sub

Sub Hist052()
  Dim s As String
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open""" & vbLf
  s = s & "     .Xmax ""expanded open""" & vbLf
  s = s & "     .Ymin ""expanded open""" & vbLf
  s = s & "     .Ymax ""expanded open""" & vbLf
  s = s & "     .Zmin ""expanded open""" & vbLf
  s = s & "     .Zmax ""expanded open""" & vbLf
  s = s & "     .Xsymmetry ""none""" & vbLf
  s = s & "     .Ysymmetry ""none""" & vbLf
  s = s & "     .Zsymmetry ""none""" & vbLf
  s = s & "     .ApplyInAllDirections ""False""" & vbLf
  s = s & "     .OpenAddSpaceFactor ""0.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define boundaries", s
End Sub

Sub Hist053()
  Dim s As String
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""90"" " & vbLf
  s = s & "     .Phi ""90"" " & vbLf
  s = s & "     .Step ""2"" " & vbLf
  s = s & "     .Step2 ""2"" " & vbLf
  s = s & "     .SetLockSteps ""True"" " & vbLf
  s = s & "     .SetPlotRangeOnly ""False"" " & vbLf
  s = s & "     .SetThetaStart ""0"" " & vbLf
  s = s & "     .SetThetaEnd ""180"" " & vbLf
  s = s & "     .SetPhiStart ""0"" " & vbLf
  s = s & "     .SetPhiEnd ""360"" " & vbLf
  s = s & "     .SetTheta360 ""False"" " & vbLf
  s = s & "     .SymmetricRange ""False"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""-1"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""True"" " & vbLf
  s = s & "     .ShowStructureProfile ""True"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""True"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""True"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""1.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+00 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+00"" " & vbLf
  s = s & "     .LossyGround ""False"" " & vbLf
  s = s & "     .GroundEpsilon ""1"" " & vbLf
  s = s & "     .GroundKappa ""0"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+01"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .ClearCuts " & vbLf
  s = s & "     .AddCut ""lateral"", ""0"", ""1""  " & vbLf
  s = s & "     .AddCut ""lateral"", ""90"", ""1""  " & vbLf
  s = s & "     .AddCut ""polar"", ""90"", ""1""  " & vbLf
  s = s & "" & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
End Sub

Sub Hist054()
  Dim s As String
  s = ""
  s = s & "Plot.DrawBox ""False""" & vbLf
  AddToHistory "switch bounding box", s
End Sub

Sub Hist055()
  Dim s As String
  s = ""
  s = s & "Plot.DrawWorkplane ""false""" & vbLf
  AddToHistory "switch working plane", s
End Sub

Sub Hist056()
  Dim s As String
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""0"" " & vbLf
  s = s & "     .Phi ""0"" " & vbLf
  s = s & "     .Step ""1"" " & vbLf
  s = s & "     .Step2 ""1"" " & vbLf
  s = s & "     .SetLockSteps ""True"" " & vbLf
  s = s & "     .SetPlotRangeOnly ""False"" " & vbLf
  s = s & "     .SetThetaStart ""0"" " & vbLf
  s = s & "     .SetThetaEnd ""180"" " & vbLf
  s = s & "     .SetPhiStart ""0"" " & vbLf
  s = s & "     .SetPhiEnd ""360"" " & vbLf
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""5"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""True"" " & vbLf
  s = s & "     .ShowStructureProfile ""True"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""True"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""1.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+00 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+00"" " & vbLf
  s = s & "     .LossyGround ""False"" " & vbLf
  s = s & "     .GroundEpsilon ""1"" " & vbLf
  s = s & "     .GroundKappa ""0"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+01"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .ClearCuts " & vbLf
  s = s & "     .AddCut ""lateral"", ""0"", ""1""  " & vbLf
  s = s & "     .AddCut ""lateral"", ""90"", ""1""  " & vbLf
  s = s & "     .AddCut ""polar"", ""90"", ""1""  " & vbLf
  s = s & "" & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
End Sub

Sub Hist057()
  Dim s As String
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
End Sub

Sub Hist058()
  Dim s As String
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid11"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .OuterRadius ""d4/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-h1"", ""0"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid11", s
End Sub

Sub Hist059()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid3"", ""component1:solid11""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid3, component1:solid11", s
End Sub

Sub Hist060()
  Dim s As String
  s = ""
  s = s & "With Solver " & vbLf
  s = s & "     .UseParallelization ""True""" & vbLf
  s = s & "     .MaximumNumberOfThreads ""1024""" & vbLf
  s = s & "     .MaximumNumberOfCPUDevices ""2""" & vbLf
  s = s & "     .RemoteCalculation ""False""" & vbLf
  s = s & "     .UseDistributedComputing ""False""" & vbLf
  s = s & "     .MaxNumberOfDistributedComputingPorts ""64""" & vbLf
  s = s & "     .DistributeMatrixCalculation ""True""" & vbLf
  s = s & "     .MPIParallelization ""False""" & vbLf
  s = s & "     .AutomaticMPI ""False""" & vbLf
  s = s & "     .HardwareAcceleration ""True""" & vbLf
  s = s & "     .MaximumNumberOfGPUs ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "UseDistributedComputingForParameters ""False""" & vbLf
  s = s & "MaxNumberOfDistributedComputingParameters ""2""" & vbLf
  s = s & "UseDistributedComputingMemorySetting ""False""" & vbLf
  s = s & "MinDistributedComputingMemoryLimit ""0""" & vbLf
  s = s & "UseDistributedComputingSharedDirectory ""False""" & vbLf
  AddToHistory "define time domain solver acceleration", s
End Sub

Sub Hist061()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""20"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist062()
  Dim s As String
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""0"" " & vbLf
  s = s & "     .Phi ""0"" " & vbLf
  s = s & "     .Step ""2"" " & vbLf
  s = s & "     .Step2 ""2"" " & vbLf
  s = s & "     .SetLockSteps ""True"" " & vbLf
  s = s & "     .SetPlotRangeOnly ""False"" " & vbLf
  s = s & "     .SetThetaStart ""0"" " & vbLf
  s = s & "     .SetThetaEnd ""180"" " & vbLf
  s = s & "     .SetPhiStart ""0"" " & vbLf
  s = s & "     .SetPhiEnd ""360"" " & vbLf
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""5"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""True"" " & vbLf
  s = s & "     .ShowStructureProfile ""True"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""True"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""1.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+00 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+00"" " & vbLf
  s = s & "     .LossyGround ""False"" " & vbLf
  s = s & "     .GroundEpsilon ""1"" " & vbLf
  s = s & "     .GroundKappa ""0"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+01"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .ClearCuts " & vbLf
  s = s & "     .AddCut ""lateral"", ""0"", ""1""  " & vbLf
  s = s & "     .AddCut ""lateral"", ""90"", ""1""  " & vbLf
  s = s & "     .AddCut ""polar"", ""90"", ""1""  " & vbLf
  s = s & "" & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
End Sub

Sub Hist063()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""20"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist064()
  Dim s As String
  s = ""
  s = s & "With Solver " & vbLf
  s = s & "     .UseParallelization ""True""" & vbLf
  s = s & "     .MaximumNumberOfThreads ""1024""" & vbLf
  s = s & "     .MaximumNumberOfCPUDevices ""2""" & vbLf
  s = s & "     .RemoteCalculation ""False""" & vbLf
  s = s & "     .UseDistributedComputing ""False""" & vbLf
  s = s & "     .MaxNumberOfDistributedComputingPorts ""64""" & vbLf
  s = s & "     .DistributeMatrixCalculation ""True""" & vbLf
  s = s & "     .MPIParallelization ""False""" & vbLf
  s = s & "     .AutomaticMPI ""False""" & vbLf
  s = s & "     .HardwareAcceleration ""True""" & vbLf
  s = s & "     .MaximumNumberOfGPUs ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "UseDistributedComputingForParameters ""False""" & vbLf
  s = s & "MaxNumberOfDistributedComputingParameters ""2""" & vbLf
  s = s & "UseDistributedComputingMemorySetting ""False""" & vbLf
  s = s & "MinDistributedComputingMemoryLimit ""0""" & vbLf
  s = s & "UseDistributedComputingSharedDirectory ""False""" & vbLf
  AddToHistory "define time domain solver acceleration", s
End Sub

Sub Hist065()
  Dim s As String
  s = ""
  s = s & "Solver.FrequencyRange ""2.0"", ""2.9""" & vbLf
  AddToHistory "define frequency range", s
End Sub

Sub Hist066()
  Dim s As String
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""20"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""20"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "     .Set ""MinStepGeometryX"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryY"", ""0"" " & vbLf
  s = s & "     .Set ""MinStepGeometryZ"", ""0"" " & vbLf
  s = s & "     .Set ""UseSameMinStepGeometryXYZ"", ""1"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""PlaneMergeVersion"", ""2"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""FaceRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementOn"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementPolicy"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementOn"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementPolicy"", ""1"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""6"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""0"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""1""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Discretizer " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2018092019"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
End Sub

Sub Hist067()
  Dim s As String
  s = ""
  s = s & "' New treefolder created with additional material information for each of the dispersive materials defined so far" & vbLf
  AddToHistory "--- execute Macro: Calculate Additional Dispersive Material Information ---", s
End Sub

Sub Hist068()
  Dim s As String
  s = ""
  s = s & "With Material" & vbLf
  s = s & "        .Reset" & vbLf
  s = s & "        .Name ""Rogers RO4003C (lossy)""" & vbLf
  s = s & "        .Folder ""Surface Impedances of Dispersive Materials (Macro)""" & vbLf
  s = s & "        .FrqType ""all""" & vbLf
  s = s & "        .Type ""Lossy metal""" & vbLf
  s = s & "        .MaterialUnit ""Frequency"", Units.GetFrequencyUnit" & vbLf
  s = s & "        .MaterialUnit ""Geometry"", Units.GetGeometryUnit" & vbLf
  s = s & "        .MaterialUnit ""Time"", Units.GetTimeUnit" & vbLf
  s = s & "        .MaterialUnit ""Temperature"", ""Kelvin""" & vbLf
  s = s & "        .SetTabulatedSurfaceImpedanceModel ""Opaque""" & vbLf
  s = s & "        .DispersiveFittingSchemeTabSI ""Nth Order""" & vbLf
  s = s & "        .MaximalOrderNthModelFitTabSI ""10""" & vbLf
  s = s & "        .ErrorLimitNthModelFitTabSI ""0.01""" & vbLf
  s = s & "        .UseOnlyDataInSimFreqRangeNthModelTabSI ""True""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2"", ""199.654157655345"", ""0.265736349792003"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2"", ""199.654157655345"", ""0.265736349792003"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00090098381042"", ""199.654237922117"", ""0.265724057935195"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00180172920227"", ""199.654318188984"", ""0.265711766048612"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0027027130127"", ""199.654398455946"", ""0.265699474132252"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00360369682312"", ""199.654478723001"", ""0.265687182186116"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00450444221497"", ""199.654558990048"", ""0.26567491632246"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00540542602539"", ""199.654639257188"", ""0.265662650429091"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00630640983582"", ""199.65471283967"", ""0.265650357822708"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00720715522766"", ""199.654793106887"", ""0.265638117983469"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0075204372406"", ""199.654819863342"", ""0.265633863948081"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00810813903809"", ""199.654873374199"", ""0.265625878114581"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00900912284851"", ""199.654953641606"", ""0.265613638216041"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.00990986824036"", ""199.655033909002"", ""0.265601424400293"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01081085205078"", ""199.655114176494"", ""0.265589210554957"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01171159744263"", ""199.655187759278"", ""0.265576970003978"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01261258125305"", ""199.655268026846"", ""0.265564782213206"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01351356506348"", ""199.655348294613"", ""0.265552568280343"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01441431045532"", ""199.655428562266"", ""0.265540406543086"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01506924629211"", ""199.655482077143"", ""0.265531532731755"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01531529426575"", ""199.655508830118"", ""0.265528218663739"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01621627807617"", ""199.655582413119"", ""0.265516030197486"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01711702346802"", ""199.655662681048"", ""0.265503868373011"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01801800727844"", ""199.655742949071"", ""0.265491706519074"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01891899108887"", ""199.655823217084"", ""0.265479570748425"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.01981973648071"", ""199.65589680032"", ""0.265467408283138"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02072072029114"", ""199.655977068514"", ""0.265455272454888"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02162170410156"", ""199.656057336699"", ""0.265443162710082"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02252244949341"", ""199.656130920083"", ""0.265431026274291"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02264618873596"", ""199.656144296645"", ""0.26542938226053"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02342343330383"", ""199.656211188449"", ""0.265418916472006"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02432441711426"", ""199.656291456805"", ""0.26540683275332"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0252251625061"", ""199.656365040337"", ""0.265394722347296"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02612614631653"", ""199.656445308875"", ""0.265382638571254"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02702713012695"", ""199.656525577403"", ""0.265370580878966"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0279278755188"", ""199.656599161186"", ""0.265358470389921"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02882885932922"", ""199.656679429791"", ""0.265346438753456"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.02972984313965"", ""199.656759698595"", ""0.265334380974723"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0302517414093"", ""199.656799836884"", ""0.2653273858884"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03063058853149"", ""199.656833282423"", ""0.265322322629013"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03153157234192"", ""199.656913551303"", ""0.265310290906257"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03243231773376"", ""199.656993820175"", ""0.265298285267564"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03333330154419"", ""199.65706740415"", ""0.26528625295243"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03423428535461"", ""199.657147673203"", ""0.26527424725675"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03513503074646"", ""199.657221257344"", ""0.265262214887001"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03603601455688"", ""199.657301526474"", ""0.265250235247666"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03693699836731"", ""199.657375110677"", ""0.265238228936694"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03783774375916"", ""199.657455379883"", ""0.265226275353886"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03788614273071"", ""199.657462067514"", ""0.265225649160443"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03873872756958"", ""199.657535649185"", ""0.265214321742119"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.03963971138"", ""199.657609233536"", ""0.265202341462319"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04054045677185"", ""199.657689503018"", ""0.26519038779381"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04144144058228"", ""199.657763087431"", ""0.265178433573145"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0423424243927"", ""199.657843356991"", ""0.26516650596147"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04324316978455"", ""199.657916941466"", ""0.265154577800118"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04414415359497"", ""199.657997211206"", ""0.265142650131856"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0450451374054"", ""199.658070795847"", ""0.265130721916332"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04554891586304"", ""199.658117618648"", ""0.265124092677142"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04594588279724"", ""199.658151065561"", ""0.265118846418814"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04684686660767"", ""199.658224650263"", ""0.26510694426287"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04774785041809"", ""199.658304920158"", ""0.265095068708979"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04864859580994"", ""199.658378505026"", ""0.26508316649901"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.04954957962036"", ""199.65845208987"", ""0.2650712903764"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05045056343079"", ""199.658532359929"", ""0.265059440852382"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05135130882263"", ""199.658605944834"", ""0.265047590789708"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05225229263306"", ""199.65868621497"", ""0.265035767323348"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0531530380249"", ""199.658759800041"", ""0.265023917206884"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05324053764343"", ""199.65876648988"", ""0.265022768702518"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05405402183533"", ""199.658840070358"", ""0.265012093684397"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05495500564575"", ""199.658913655491"", ""0.265000269628108"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0558557510376"", ""199.658987240703"", ""0.264988445545567"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05675673484802"", ""199.659067511081"", ""0.264976674167586"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05765771865845"", ""199.659141096355"", ""0.264964876145456"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05855846405029"", ""199.659221366913"", ""0.264953104711593"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.05945944786072"", ""199.659294952249"", ""0.264941332750023"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06036043167114"", ""199.659368537664"", ""0.264929560762316"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06096124649048"", ""199.659422051469"", ""0.264921730496901"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06126117706299"", ""199.659448808387"", ""0.26491781535945"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06216216087341"", ""199.659522393864"", ""0.264906069432511"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06306314468384"", ""199.659595979524"", ""0.264894297365259"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06396389007568"", ""199.659676250307"", ""0.264882604107895"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06486487388611"", ""199.659749836029"", ""0.264870858101557"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06576585769653"", ""199.659823421727"", ""0.264859138183461"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06666660308838"", ""199.6598970074"", ""0.264847444353695"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0675675868988"", ""199.659977278433"", ""0.264835777100842"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06846857070923"", ""199.660050864272"", ""0.264824083217992"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06871104240417"", ""199.660070933028"", ""0.264820924835204"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.06936931610107"", ""199.66012445019"", ""0.264812389309178"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0702702999115"", ""199.660204721388"", ""0.264800748088289"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07117128372192"", ""199.660278307368"", ""0.264789080240921"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07207202911377"", ""199.660351893427"", ""0.264777412367646"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07297301292419"", ""199.660425479462"", ""0.264765770583022"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07387375831604"", ""199.660505750911"", ""0.264754155367369"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07477474212646"", ""199.660579337008"", ""0.264742539644517"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07567572593689"", ""199.660652923184"", ""0.264730923895872"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07648968696594"", ""199.660719819512"", ""0.264720430575712"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07657647132874"", ""199.660726509439"", ""0.264719308121437"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07747745513916"", ""199.66080009567"", ""0.264707718435915"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07837843894958"", ""199.660880367456"", ""0.264696129199016"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.07927918434143"", ""199.66095395375"", ""0.264684565575618"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08018016815186"", ""199.661027540226"", ""0.26467297581175"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08108115196228"", ""199.661101126677"", ""0.264661412136971"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08198189735413"", ""199.661174713105"", ""0.264649874551369"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08288288116455"", ""199.661248299611"", ""0.264638336940147"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08378386497498"", ""199.661328571614"", ""0.264626825885555"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08429789543152"", ""199.661368711026"", ""0.264620221612618"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08468461036682"", ""199.661402158287"", ""0.264615288221957"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08558559417725"", ""199.661475744935"", ""0.26460377664771"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08648657798767"", ""199.661549331662"", ""0.264592265047902"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08738732337952"", ""199.661622918365"", ""0.264580779537562"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08828830718994"", ""199.661696505147"", ""0.264569294001717"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.08918929100037"", ""199.661770092009"", ""0.264557808440369"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09009003639221"", ""199.661843678846"", ""0.264546348968633"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09099102020264"", ""199.661923951239"", ""0.264534916044625"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09189200401306"", ""199.661997538243"", ""0.264523456520864"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09213519096375"", ""199.662017607364"", ""0.264520350184647"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09279274940491"", ""199.662071125222"", ""0.264512023086863"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09369373321533"", ""199.66214471228"", ""0.264500589627472"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09459447860718"", ""199.662218299417"", ""0.264489156142693"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0954954624176"", ""199.66229188653"", ""0.264477748747816"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09639644622803"", ""199.662365473723"", ""0.264466341327609"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09729719161987"", ""199.662439060891"", ""0.26445495999742"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.0981981754303"", ""199.662512648138"", ""0.264443578641957"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09909915924072"", ""199.662586235465"", ""0.264432197261221"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.09999990463257"", ""199.662659822768"", ""0.264420841970647"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10000205039978"", ""199.662659822871"", ""0.264420815855211"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10090088844299"", ""199.66273341015"", ""0.264409486654857"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10180187225342"", ""199.662806997611"", ""0.264398131313851"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10270261764526"", ""199.662880585048"", ""0.264386802063152"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10360360145569"", ""199.662954172564"", ""0.264375472787295"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10450458526611"", ""199.66302776016"", ""0.264364143486279"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10540533065796"", ""199.663101347731"", ""0.264352840275714"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10630631446838"", ""199.663174935278"", ""0.264341563155686"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10720729827881"", ""199.663248523008"", ""0.264330259894949"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10789847373962"", ""199.66330204318"", ""0.264321592985077"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10810804367065"", ""199.663322110714"", ""0.264318982724807"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.10900902748108"", ""199.663395698396"", ""0.264307731645346"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1099100112915"", ""199.663469286261"", ""0.264296454425146"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11081075668335"", ""199.663542873997"", ""0.264285229411467"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11171174049377"", ""199.66360977627"", ""0.264273951709638"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1126127243042"", ""199.663683364158"", ""0.264262726647183"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11351346969604"", ""199.663756952126"", ""0.2642515015598"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11441445350647"", ""199.663830540069"", ""0.264240302563385"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11531519889832"", ""199.663904128092"", ""0.2642291035421"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11582469940186"", ""199.66394426798"", ""0.264222759931095"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11621618270874"", ""199.663977716195"", ""0.264217904495944"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11711716651917"", ""199.664051304273"", ""0.2642067315409"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11801791191101"", ""199.66412489243"", ""0.264195558561043"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11891889572144"", ""199.664191794858"", ""0.264184385133843"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.11981987953186"", ""199.664265383063"", ""0.264173238221558"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12072062492371"", ""199.664338971348"", ""0.264162091284519"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12162160873413"", ""199.664412559712"", ""0.264150944322724"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12252259254456"", ""199.664486147949"", ""0.264139849568479"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1234233379364"", ""199.664559736369"", ""0.264128728673413"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12378072738647"", ""199.664586497274"", ""0.264124316704563"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12432432174683"", ""199.664626639015"", ""0.264117607337882"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12522530555725"", ""199.664700227482"", ""0.264106512510784"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1261260509491"", ""199.664773816029"", ""0.264095417659046"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12702703475952"", ""199.664847404552"", ""0.264084348898963"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12792801856995"", ""199.664920993051"", ""0.26407330623062"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12882876396179"", ""199.664987895947"", ""0.264062210894892"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.12972974777222"", ""199.665061484494"", ""0.26405119429494"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13063073158264"", ""199.665135073224"", ""0.264040151554113"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13153147697449"", ""199.665208661929"", ""0.264029134905198"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13176655769348"", ""199.665222045253"", ""0.264026236793823"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13243246078491"", ""199.6652755649"", ""0.264018091709663"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13333344459534"", ""199.665349153654"", ""0.264007101129392"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13423418998718"", ""199.665422742487"", ""0.263996110524712"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13513517379761"", ""199.6654963314"", ""0.263985119895622"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13603591918945"", ""199.665563234445"", ""0.263974128840888"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13693690299988"", ""199.665636823406"", ""0.263963164280696"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1378378868103"", ""199.665710412343"", ""0.263952225812786"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13873863220215"", ""199.665777315494"", ""0.263941260806014"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13963961601257"", ""199.665850904583"", ""0.263930322290595"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.13978242874146"", ""199.665864283371"", ""0.263928599382424"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.140540599823"", ""199.665924493647"", ""0.263919409867599"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14144134521484"", ""199.665991396904"", ""0.263908470909035"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14234232902527"", ""199.666064986121"", ""0.263897558438643"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14324331283569"", ""199.666138575313"", ""0.263886672060815"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14414405822754"", ""199.666205478573"", ""0.263875785267533"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14504504203796"", ""199.666279067917"", ""0.26386489884245"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14594602584839"", ""199.666352657237"", ""0.263854038510073"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14684677124023"", ""199.666419560603"", ""0.263843177765603"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14774775505066"", ""199.666493149971"", ""0.263832343503023"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14782857894897"", ""199.666499839946"", ""0.263831351446066"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14864873886108"", ""199.666566739419"", ""0.26382150921638"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.14954948425293"", ""199.666633642891"", ""0.263810674520994"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15045046806335"", ""199.666707232387"", ""0.263799866304346"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15135145187378"", ""199.666774135998"", ""0.263789031564151"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15225219726563"", ""199.666847725542"", ""0.263778249417636"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15315318107605"", ""199.666914629186"", ""0.263767440749763"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15405416488647"", ""199.666988218779"", ""0.263756684673549"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15495491027832"", ""199.667061808451"", ""0.263745928573444"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15585589408875"", ""199.667128712201"", ""0.263735145955227"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15590476989746"", ""199.667135400583"", ""0.263734571754023"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15675663948059"", ""199.667202301922"", ""0.26372441592562"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15765762329102"", ""199.667269205707"", ""0.26371365938008"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15855860710144"", ""199.667342795475"", ""0.263702955421139"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.15945935249329"", ""199.667409699294"", ""0.263692224948438"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16036033630371"", ""199.667483289215"", ""0.263681520943001"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16126132011414"", ""199.667550193068"", ""0.263670816543275"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16216206550598"", ""199.667623783037"", ""0.263660138608756"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16306304931641"", ""199.667690687028"", ""0.263649434164758"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16396403312683"", ""199.667764277046"", ""0.263638782301295"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16401147842407"", ""199.667764279322"", ""0.26363820771763"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16486477851868"", ""199.667831180968"", ""0.263628130047982"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1657657623291"", ""199.667904771033"", ""0.263617504255772"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16666674613953"", ""199.667971675093"", ""0.263606851958402"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16756749153137"", ""199.668045265311"", ""0.263596226120033"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1684684753418"", ""199.668112169405"", ""0.263585599896182"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.16936945915222"", ""199.668185759568"", ""0.263575026246894"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17027020454407"", ""199.668252663799"", ""0.263564399979119"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17117118835449"", ""199.668326254114"", ""0.26355382628387"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17207217216492"", ""199.668393158277"", ""0.263543252207543"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17214870452881"", ""199.668399848024"", ""0.263542364563714"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17297291755676"", ""199.668460062505"", ""0.263532678109871"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17387390136719"", ""199.66853365294"", ""0.263522130464043"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17477488517761"", ""199.668600557203"", ""0.263511582440404"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17567563056946"", ""199.668674147687"", ""0.263501060866582"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17657661437988"", ""199.668741051984"", ""0.263490538917137"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17747735977173"", ""199.668807956347"", ""0.263480016946451"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17837834358215"", ""199.668881546952"", ""0.263469521422523"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.17927932739258"", ""199.668948451349"", ""0.263459025526221"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18018007278442"", ""199.669022042002"", ""0.26344855607466"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18031644821167"", ""199.669028734603"", ""0.263446963228579"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18108105659485"", ""199.669088946434"", ""0.263438086252905"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18198204040527"", ""199.669155850931"", ""0.263427616410013"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18288278579712"", ""199.669229441705"", ""0.263417173008818"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18378376960754"", ""199.669296346237"", ""0.263406729240662"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18468475341797"", ""199.669363250835"", ""0.263396285451422"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18558549880981"", ""199.669436841626"", ""0.263385894218937"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18648648262024"", ""199.669503746258"", ""0.263375476504647"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18738746643066"", ""199.669570650956"", ""0.263365058769327"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18828821182251"", ""199.669644241869"", ""0.263354693587815"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18851494789124"", ""199.669657625021"", ""0.26335205632835"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.18918919563293"", ""199.669711146601"", ""0.263344301927634"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19009017944336"", ""199.669778051295"", ""0.263333936364704"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19099092483521"", ""199.669851642329"", ""0.263323597234443"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19189190864563"", ""199.669918547161"", ""0.263313231628637"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19279289245605"", ""199.669985451956"", ""0.263302892120217"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1936936378479"", ""199.670052356816"", ""0.263292552590922"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19459462165833"", ""199.67012594794"", ""0.263282265608634"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19549560546875"", ""199.670192852835"", ""0.263271952154989"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1963963508606"", ""199.670259757796"", ""0.263261638680524"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.1967442035675"", ""199.670286519178"", ""0.263257669995485"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19729733467102"", ""199.670326662718"", ""0.263251351303682"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19819808006287"", ""199.670400253933"", ""0.263241116469998"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.19909906387329"", ""199.670467158994"", ""0.263230829050629"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20000004768372"", ""199.670534064017"", ""0.263220567729017"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20090079307556"", ""199.670600969002"", ""0.263210332505242"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20180177688599"", ""199.670667874053"", ""0.263200097260803"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20270276069641"", ""199.670741465534"", ""0.263189888436098"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20360350608826"", ""199.67080837062"", ""0.263179679267954"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20450448989868"", ""199.670875275771"", ""0.263169470079199"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20500445365906"", ""199.670915416973"", ""0.263163830363432"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20540547370911"", ""199.670942180885"", ""0.263159286988518"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20630621910095"", ""199.671009086065"", ""0.263149103877279"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20720720291138"", ""199.671082677708"", ""0.263138947180851"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2081081867218"", ""199.671149582922"", ""0.263128790146256"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20900893211365"", ""199.671216488202"", ""0.263118633091153"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.20990991592407"", ""199.671283393445"", ""0.263108502134365"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2108108997345"", ""199.671350298753"", ""0.263098371157122"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21171164512634"", ""199.671417204127"", ""0.263088240159425"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21261262893677"", ""199.671490795902"", ""0.263078161689545"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21329569816589"", ""199.671537632066"", ""0.263070484900164"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21351361274719"", ""199.671557701208"", ""0.263068082887821"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21441435813904"", ""199.671624606682"", ""0.263057977946794"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21531534194946"", ""199.671691512119"", ""0.263047899104345"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21621632575989"", ""199.671758417519"", ""0.263037846360553"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21711707115173"", ""199.671825322984"", ""0.263027793596465"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21801805496216"", ""199.671892228515"", ""0.263017740812079"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.218918800354"", ""199.671959134008"", ""0.263007714126482"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.21981978416443"", ""199.672026039567"", ""0.26299768742064"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22072076797485"", ""199.672092945089"", ""0.262987686813691"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22161817550659"", ""199.672159850573"", ""0.262977712305716"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2216215133667"", ""199.672159850676"", ""0.262977686186551"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22252249717712"", ""199.672233442843"", ""0.262967711957691"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22342348098755"", ""199.672300348465"", ""0.262957737408398"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22432422637939"", ""199.672367254153"", ""0.262947762838965"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22522521018982"", ""199.672434159804"", ""0.262937814368665"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22612619400024"", ""199.67250106552"", ""0.262927865878277"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22702693939209"", ""199.672567971199"", ""0.262917943487127"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22792792320251"", ""199.672634876944"", ""0.262908021075941"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22882890701294"", ""199.672701782754"", ""0.262898098644721"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22972965240479"", ""199.672768688527"", ""0.262888202312868"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.22997188568115"", ""199.672788759065"", ""0.262885539006534"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23063063621521"", ""199.672835594366"", ""0.262878305961033"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23153162002563"", ""199.67290250027"", ""0.262868409589216"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23243236541748"", ""199.672969406137"", ""0.262858539316898"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23333334922791"", ""199.673036311967"", ""0.262848695144158"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23423433303833"", ""199.673103217863"", ""0.262838850951541"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23513507843018"", ""199.673170123824"", ""0.262829006739046"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2360360622406"", ""199.673237029748"", ""0.26281918862626"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23693704605103"", ""199.673303935737"", ""0.262809370493649"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23783779144287"", ""199.673370841793"", ""0.262799552341212"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23835706710815"", ""199.673404297836"", ""0.262793885787608"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2387387752533"", ""199.673437747811"", ""0.262789760288616"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.23963952064514"", ""199.673504653792"", ""0.26277999433594"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24054050445557"", ""199.673564873294"", ""0.26277017584484"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24144148826599"", ""199.673631779296"", ""0.262760435973402"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24234223365784"", ""199.673698685468"", ""0.262750669962527"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24324321746826"", ""199.673765591602"", ""0.262740930051727"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24414420127869"", ""199.673832497699"", ""0.26273121624108"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24504494667053"", ""199.673899403861"", ""0.262721502410817"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24594593048096"", ""199.67396631009"", ""0.262711788560938"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24677395820618"", ""199.674026526494"", ""0.262702858016011"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24684691429138"", ""199.674033216281"", ""0.262702100811343"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24774765968323"", ""199.674100122538"", ""0.262692413042185"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24864864349365"", ""199.674167028861"", ""0.262682725253464"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.24954962730408"", ""199.674227248432"", ""0.262673037175757"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25045037269592"", ""199.674294154674"", ""0.262663401588896"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25135135650635"", ""199.674361061084"", ""0.262653739862547"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25225234031677"", ""199.674427967355"", ""0.262644130356797"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25315308570862"", ""199.674494873794"", ""0.26263449471156"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25405406951904"", ""199.674561780195"", ""0.262624885166972"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25495505332947"", ""199.67462868656"", ""0.262615301723112"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25522232055664"", ""199.674648758369"", ""0.262612455418336"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25585579872131"", ""199.67468890623"", ""0.262605691877141"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25675678253174"", ""199.67475581272"", ""0.262596108395518"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25765776634216"", ""199.674822719172"", ""0.262586551014752"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25855851173401"", ""199.67488962569"", ""0.262576993614685"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.25945949554443"", ""199.674956532171"", ""0.262567462315578"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26036047935486"", ""199.675016751925"", ""0.262557904619181"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2612612247467"", ""199.675083658531"", ""0.262548373282517"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26216220855713"", ""199.6751505651"", ""0.262538868046942"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26306295394897"", ""199.675217471631"", ""0.262529388912537"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26370239257813"", ""199.675264306645"", ""0.262522651637566"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2639639377594"", ""199.675284378332"", ""0.262519883638596"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26486492156982"", ""199.675344598066"", ""0.262510404212937"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26576566696167"", ""199.675411504789"", ""0.262500925022033"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26666665077209"", ""199.675478411474"", ""0.262491471932454"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26756763458252"", ""199.675545318123"", ""0.262482044944276"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26846837997437"", ""199.675605538087"", ""0.262472565446915"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.26936936378479"", ""199.675672444758"", ""0.262463164542106"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27027034759521"", ""199.675739351597"", ""0.262453737497741"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27117109298706"", ""199.675806258297"", ""0.262444362675528"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27207207679749"", ""199.675866478286"", ""0.262434935347846"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27221441268921"", ""199.675879858018"", ""0.262433473083405"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27297306060791"", ""199.67593338511"", ""0.262425560488663"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27387380599976"", ""199.676000292001"", ""0.262416185610546"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27477478981018"", ""199.676060511955"", ""0.262406810471054"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27567577362061"", ""199.676127418765"", ""0.262397487797463"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27657651901245"", ""199.676194325743"", ""0.262388138984294"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27747750282288"", ""199.676261232684"", ""0.262378816273017"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2783784866333"", ""199.676321452664"", ""0.262369493304254"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.27927923202515"", ""199.676388359627"", ""0.262360196677089"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28018021583557"", ""199.676455266657"", ""0.262350900031146"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28075838088989"", ""199.676495412389"", ""0.262344945894083"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.281081199646"", ""199.676515486705"", ""0.262341603130597"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28198194503784"", ""199.676582393757"", ""0.262332332568943"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28288292884827"", ""199.676649300771"", ""0.262323088109493"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28378367424011"", ""199.676709520888"", ""0.262313817277403"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28468465805054"", ""199.676776427925"", ""0.262304598902496"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28558564186096"", ""199.676836648051"", ""0.262295354156824"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28648638725281"", ""199.676903555213"", ""0.262286135745586"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28738737106323"", ""199.676970462338"", ""0.262276943436781"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28828835487366"", ""199.677030682533"", ""0.262267724759988"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2891891002655"", ""199.67709758968"", ""0.262258558536058"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.28933453559875"", ""199.677110969759"", ""0.262257070087685"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29009008407593"", ""199.677164496894"", ""0.262249392293613"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29099106788635"", ""199.677224717158"", ""0.262240199685946"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2918918132782"", ""199.677291624393"", ""0.262231059528554"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29279279708862"", ""199.677351844666"", ""0.262221893007798"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29369378089905"", ""199.677418751924"", ""0.26221277893561"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29459452629089"", ""199.677485659248"", ""0.262203664845013"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29549551010132"", ""199.677545879487"", ""0.262194550515081"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29639649391174"", ""199.677612786834"", ""0.262185462509893"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29729723930359"", ""199.677673007082"", ""0.262176374267267"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.2979428768158"", ""199.677719842861"", ""0.262169871585229"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29819822311401"", ""199.677739914451"", ""0.262167312347641"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29909920692444"", ""199.677800134812"", ""0.262158224071086"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.29999995231628"", ""199.677867042203"", ""0.262149188237147"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30090093612671"", ""199.677927262574"", ""0.262140126048118"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30180191993713"", ""199.677994169988"", ""0.262131116300019"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30270266532898"", ""199.678054390368"", ""0.262122080198661"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3036036491394"", ""199.678121297907"", ""0.262113070415049"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30450439453125"", ""199.678181518297"", ""0.262104060401486"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30540537834167"", ""199.678248425858"", ""0.262095076703942"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3063063621521"", ""199.678308646258"", ""0.262086092778322"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30658364295959"", ""199.678328718742"", ""0.262083350641492"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30720710754395"", ""199.678375553842"", ""0.262077135166998"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30810809135437"", ""199.678435774251"", ""0.262068177329466"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30900907516479"", ""199.678502681858"", ""0.262059245804514"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.30990982055664"", ""199.678562902277"", ""0.262050314055219"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31081080436707"", ""199.678629809906"", ""0.262041408616792"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31171178817749"", ""199.678690030437"", ""0.26203247683415"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31261253356934"", ""199.678756938089"", ""0.262023597482374"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31351351737976"", ""199.67881715863"", ""0.262014691788189"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31441450119019"", ""199.678884066304"", ""0.262005838523215"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31525707244873"", ""199.678944284593"", ""0.261997533597859"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31531524658203"", ""199.678944286855"", ""0.261996958917633"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31621623039246"", ""199.679011194655"", ""0.261988105617759"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31711721420288"", ""199.679071415216"", ""0.261979252100904"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31801795959473"", ""199.67913163583"", ""0.261970398567958"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31891894340515"", ""199.679198543609"", ""0.26196159746008"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.31981992721558"", ""199.67925876413"", ""0.261952796138006"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32072067260742"", ""199.679325672034"", ""0.261943994995458"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32162165641785"", ""199.679385892668"", ""0.261935193640501"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32252264022827"", ""199.679452800491"", ""0.26192644470734"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32342338562012"", ""199.679513021135"", ""0.261917669441597"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32396292686462"", ""199.679553165897"", ""0.261912420063127"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32432436943054"", ""199.679573241833"", ""0.261908894159905"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32522511482239"", ""199.679640149738"", ""0.26190017129754"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32612609863281"", ""199.679700370445"", ""0.261891422105234"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32702708244324"", ""199.679760591103"", ""0.261882699019174"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32792782783508"", ""199.679827499091"", ""0.261874002227857"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32882881164551"", ""199.679887719861"", ""0.261865279109228"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.32972979545593"", ""199.679954627871"", ""0.26185660840585"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33063054084778"", ""199.680014848549"", ""0.261847937499172"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3315315246582"", ""199.68007506928"", ""0.261839266576734"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33243250846863"", ""199.680141977372"", ""0.261830621944858"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33270144462585"", ""199.680155362472"", ""0.261828010082514"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33333325386047"", ""199.680202198113"", ""0.261821977112367"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3342342376709"", ""199.680262418908"", ""0.261813332264162"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33513522148132"", ""199.680329327082"", ""0.261804713704013"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33603596687317"", ""199.680389547886"", ""0.261796094945926"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33693695068359"", ""199.680449768641"", ""0.261787502294593"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33783793449402"", ""199.680516676898"", ""0.261778909806423"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33873867988586"", ""199.680576897663"", ""0.261770343245451"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.33963966369629"", ""199.680637118584"", ""0.261761750546415"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34054064750671"", ""199.680697339353"", ""0.261753210076794"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34144139289856"", ""199.680764247648"", ""0.261744669766958"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.341472864151"", ""199.680764248881"", ""0.261744356296442"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34234237670898"", ""199.68082446853"", ""0.261736129265423"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34324336051941"", ""199.680884689465"", ""0.261727588748363"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34414410591125"", ""199.68095159774"", ""0.261719100633724"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34504508972168"", ""199.681011818582"", ""0.261710612330078"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34594583511353"", ""199.681072039581"", ""0.261702097888338"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34684681892395"", ""199.68113226053"", ""0.261693609553809"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34774780273438"", ""199.681199168844"", ""0.261685173618548"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34864854812622"", ""199.681259389804"", ""0.261676711375083"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.34954953193665"", ""199.681319610714"", ""0.261668275238997"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35027742385864"", ""199.681366450343"", ""0.261661432243706"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35045051574707"", ""199.68137983178"", ""0.261659812964791"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35135126113892"", ""199.681440052694"", ""0.261651402920819"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35225224494934"", ""199.681506961209"", ""0.261642993026557"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35315322875977"", ""199.681567182133"", ""0.261634609074015"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35405397415161"", ""199.681627403214"", ""0.261626198983349"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35495495796204"", ""199.681687624245"", ""0.261617815000301"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35585594177246"", ""199.681754532697"", ""0.26160948340947"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35675668716431"", ""199.681814753738"", ""0.261601125518092"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35765767097473"", ""199.681874974833"", ""0.261592767611521"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.35855865478516"", ""199.681935195878"", ""0.261584435812759"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3591148853302"", ""199.681975341663"", ""0.261579290532459"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.359459400177"", ""199.681995416977"", ""0.261576103998851"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36036038398743"", ""199.682055638026"", ""0.261567798292846"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36126136779785"", ""199.682122546637"", ""0.261559518851347"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3621621131897"", ""199.682182767799"", ""0.261551213114325"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36306309700012"", ""199.682242988912"", ""0.261542933485327"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36396408081055"", ""199.682303210079"", ""0.261534653841277"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36486482620239"", ""199.682363431197"", ""0.261526400305345"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36576581001282"", ""199.682423652368"", ""0.261518146754409"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36666655540466"", ""199.682490561034"", ""0.261509945586408"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36756753921509"", ""199.682550782215"", ""0.261501718127916"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36798572540283"", ""199.682577547817"", ""0.261497904735367"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36846852302551"", ""199.682611003347"", ""0.261493516777735"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.36936926841736"", ""199.682671224533"", ""0.261485315412644"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37027025222778"", ""199.682731445772"", ""0.261477114032642"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37117123603821"", ""199.682791666961"", ""0.261468938761069"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37207198143005"", ""199.682851888205"", ""0.261460763474632"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37297296524048"", ""199.682912109399"", ""0.261452614296719"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3738739490509"", ""199.682972330646"", ""0.261444465103989"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37477469444275"", ""199.683039239547"", ""0.261436342163914"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37567567825317"", ""199.683099460805"", ""0.261428219064209"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3765766620636"", ""199.683159682014"", ""0.261420122073219"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37688994407654"", ""199.683179756241"", ""0.261417301163325"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37747740745544"", ""199.683219903379"", ""0.261411998944001"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37837839126587"", ""199.683280124592"", ""0.261403928047074"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.37927937507629"", ""199.683340345961"", ""0.261395831011919"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38018012046814"", ""199.683400567179"", ""0.261387786209199"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38108110427856"", ""199.683460788553"", ""0.26137971526825"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38198208808899"", ""199.683521009877"", ""0.261371670436251"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38288283348083"", ""199.683581231255"", ""0.261363625589626"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38378381729126"", ""199.683641452584"", ""0.261355606852045"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38468480110168"", ""199.683701673864"", ""0.261347614223581"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38558554649353"", ""199.6837618953"", ""0.261339595456865"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38582754135132"", ""199.683781966936"", ""0.261337479837578"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38648653030396"", ""199.683822116687"", ""0.261331602799312"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3873872756958"", ""199.683882338025"", ""0.261323636250993"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38828825950623"", ""199.683942559417"", ""0.261315669688189"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.38918924331665"", ""199.684002780759"", ""0.261307729234714"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.3900899887085"", ""199.684063002257"", ""0.261299762642962"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39099097251892"", ""199.684123223604"", ""0.261291848284448"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39189195632935"", ""199.684183445107"", ""0.261283907787658"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39279270172119"", ""199.684243666459"", ""0.261276019524247"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39369368553162"", ""199.684303887966"", ""0.26126810512256"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39459466934204"", ""199.684364109424"", ""0.261260216830438"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39479875564575"", ""199.684377492069"", ""0.261258440653386"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39549541473389"", ""199.684424330834"", ""0.261252354647952"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39639639854431"", ""199.684484552297"", ""0.26124449245117"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39729738235474"", ""199.684544773813"", ""0.261236630240091"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39819812774658"", ""199.684604995281"", ""0.261228794138766"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.39909911155701"", ""199.684665216802"", ""0.261220958023191"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40000009536743"", ""199.684725438274"", ""0.261213148017465"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40090084075928"", ""199.6847856598"", ""0.261205337997537"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4018018245697"", ""199.684845881379"", ""0.261197527963407"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40270280838013"", ""199.684906102909"", ""0.261189744039243"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40360355377197"", ""199.684966324493"", ""0.261181960100924"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40380382537842"", ""199.684979707051"", ""0.261180236140309"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4045045375824"", ""199.685026546028"", ""0.261174202272667"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40540552139282"", ""199.685086767616"", ""0.261166444430302"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40630626678467"", ""199.685140301344"", ""0.261158686457963"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40720725059509"", ""199.685200522931"", ""0.261150954712454"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40810799598694"", ""199.685260744469"", ""0.261143249077193"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40900897979736"", ""199.685320966163"", ""0.261135517303586"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.40990996360779"", ""199.685381187706"", ""0.26112783776463"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41081070899963"", ""199.685441409302"", ""0.261120158211708"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41171169281006"", ""199.685501630952"", ""0.26111247864482"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41261267662048"", ""199.685561852553"", ""0.261104825188392"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41284251213074"", ""199.685575236254"", ""0.261102839952371"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41351342201233"", ""199.685622074207"", ""0.261097171718045"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41441440582275"", ""199.685675608051"", ""0.261089492000461"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41531538963318"", ""199.685735829704"", ""0.261081864627524"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41621613502502"", ""199.685796051411"", ""0.261074237240715"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41711711883545"", ""199.685856273069"", ""0.261066635964577"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41801810264587"", ""199.685916494678"", ""0.26105906079918"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41891884803772"", ""199.685976716443"", ""0.261051459495416"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.41981983184814"", ""199.686036938159"", ""0.261043884302441"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42072081565857"", ""199.68609047192"", ""0.261036308992242"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42162156105042"", ""199.686150693635"", ""0.261028759897138"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42191529273987"", ""199.686170767312"", ""0.261026304486606"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42252254486084"", ""199.686210915403"", ""0.261021210788305"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42342352867126"", ""199.686271137123"", ""0.261013687790447"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42432427406311"", ""199.686331358896"", ""0.261006164778905"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42522525787354"", ""199.686391580621"", ""0.260998667878433"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42612624168396"", ""199.686445114457"", ""0.260991144740687"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42702698707581"", ""199.68650533618"", ""0.260983673938478"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42792797088623"", ""199.686565557957"", ""0.260976203122681"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.42882871627808"", ""199.686625779787"", ""0.260968732293295"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4297297000885"", ""199.686686001569"", ""0.260961287575189"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43063068389893"", ""199.686739535433"", ""0.260953816623576"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43102240562439"", ""199.686766300332"", ""0.260950603641232"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43153142929077"", ""199.686799757213"", ""0.260946398004032"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4324324131012"", ""199.686859979047"", ""0.260938979370994"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43333339691162"", ""199.686920200833"", ""0.260931586849422"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43423414230347"", ""199.686973734676"", ""0.260924168097356"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43513512611389"", ""199.687033956563"", ""0.260916775549617"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43603610992432"", ""199.687094178401"", ""0.260909409113459"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43693685531616"", ""199.687154400293"", ""0.260902042663902"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43783783912659"", ""199.687207934116"", ""0.260894676111875"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43873882293701"", ""199.687268156007"", ""0.260887335761364"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.43963956832886"", ""199.687328377849"", ""0.26088002152262"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44016361236572"", ""199.687361835213"", ""0.260875763563798"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44054055213928"", ""199.687388599744"", ""0.260872707270571"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44144153594971"", ""199.68744213365"", ""0.260865366793954"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44234228134155"", ""199.687502355545"", ""0.260858078641202"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44324326515198"", ""199.687562577493"", ""0.260850790475192"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4441442489624"", ""199.687616111332"", ""0.260843502212049"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44504499435425"", ""199.687676333279"", ""0.26083624014552"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44594597816467"", ""199.687736555177"", ""0.260829004191061"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4468469619751"", ""199.687796777129"", ""0.260821768223438"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44774770736694"", ""199.68785031105"", ""0.260814506036393"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44864869117737"", ""199.687910533001"", ""0.260807296168503"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44933915138245"", ""199.687957371958"", ""0.260801784277423"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.44954943656921"", ""199.687970755006"", ""0.260800086287497"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45045042037964"", ""199.68802428886"", ""0.260792876314639"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45135140419006"", ""199.688084510864"", ""0.26078569253355"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45225214958191"", ""199.688144732819"", ""0.260778534864833"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45315313339233"", ""199.688198266708"", ""0.260771350981079"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45405411720276"", ""199.688258488764"", ""0.260764193287021"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4549548625946"", ""199.688318710772"", ""0.26075706170545"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45585584640503"", ""199.688372244697"", ""0.260749903911"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45675683021545"", ""199.688432466704"", ""0.260742798429734"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4576575756073"", ""199.688492688764"", ""0.260735692935541"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45854902267456"", ""199.688546222315"", ""0.260728665733008"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45855855941772"", ""199.688546222622"", ""0.260728587356213"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.45945954322815"", ""199.688606444681"", ""0.260721507962509"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46036028862"", ""199.688659978629"", ""0.260714402359511"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46126127243042"", ""199.688720200687"", ""0.260707349066409"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46216225624084"", ""199.688780422799"", ""0.260700295760474"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46306300163269"", ""199.68883395668"", ""0.260693242373087"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46396398544312"", ""199.688894178791"", ""0.260686215167937"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46486496925354"", ""199.688954400854"", ""0.260679214075761"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46576571464539"", ""199.68900793477"", ""0.260672186778582"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46666669845581"", ""199.689068156934"", ""0.260665185661616"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46756768226624"", ""199.689121690838"", ""0.260658184466853"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46779370307922"", ""199.68913507432"", ""0.260656434166393"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46846842765808"", ""199.689181912898"", ""0.260651235576817"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.46936941146851"", ""199.689235446892"", ""0.260644234358751"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47027015686035"", ""199.689295669054"", ""0.260637285444086"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47117114067078"", ""199.689355891168"", ""0.260630362642693"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4720721244812"", ""199.689409425095"", ""0.260623413641235"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47297286987305"", ""199.68946964731"", ""0.260616490815328"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47387385368347"", ""199.689523181225"", ""0.260609567916702"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4747748374939"", ""199.689583403337"", ""0.260602697318316"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47567558288574"", ""199.689636937341"", ""0.260595774396649"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47657656669617"", ""199.689697159555"", ""0.260588903773909"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47707319259644"", ""199.689730616147"", ""0.260585141910896"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47747755050659"", ""199.68975738172"", ""0.26058205926474"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47837829589844"", ""199.689810915658"", ""0.260575188560389"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.47927927970886"", ""199.689871137924"", ""0.260568344026982"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48018026351929"", ""199.68992467185"", ""0.260561499425881"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48108100891113"", ""199.689984894115"", ""0.260554680994423"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48198199272156"", ""199.690038428029"", ""0.260547862496702"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48288297653198"", ""199.690098650293"", ""0.260541070167328"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48378372192383"", ""199.690152184195"", ""0.26053427777312"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48468470573425"", ""199.690212406459"", ""0.260527511545967"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48558568954468"", ""199.69026594045"", ""0.260520719129128"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4863874912262"", ""199.690319471416"", ""0.260514710490144"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48648643493652"", ""199.690326162713"", ""0.260513979004311"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48738741874695"", ""199.690379696693"", ""0.26050721269118"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48828840255737"", ""199.690439918955"", ""0.260500498668833"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.48918914794922"", ""199.690493452922"", ""0.260493758459543"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49009013175964"", ""199.690553675286"", ""0.260487044413417"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49099087715149"", ""199.690607209241"", ""0.260480330308077"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49189186096191"", ""199.690667431502"", ""0.260473668491057"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49279284477234"", ""199.690720965445"", ""0.26046698048982"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49369359016418"", ""199.690781187808"", ""0.260460318649205"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49459457397461"", ""199.690834721841"", ""0.260453630625684"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49549555778503"", ""199.690888255814"", ""0.260446968717868"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49573683738708"", ""199.690908328138"", ""0.260445218371458"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49639630317688"", ""199.690948478121"", ""0.260440359095293"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.4972972869873"", ""199.691002012082"", ""0.260433723291862"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49819827079773"", ""199.691062234491"", ""0.260427113645875"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.49909901618958"", ""199.69111576844"", ""0.260420503946942"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5"", ""199.691175990849"", ""0.260413920404197"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50090098381042"", ""199.691229524785"", ""0.260407336809891"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50180172920227"", ""199.691283058765"", ""0.26040075320494"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5027027130127"", ""199.69134328122"", ""0.260394195754282"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50360369682312"", ""199.691396815187"", ""0.260387638254111"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50450444221497"", ""199.691457037642"", ""0.26038110690699"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50512146949768"", ""199.691490497867"", ""0.260376639416564"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50540542602539"", ""199.691510571598"", ""0.26037457551173"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50630640983582"", ""199.691570794052"", ""0.260368070268282"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50720715522766"", ""199.691624327995"", ""0.260361564978064"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50810813903809"", ""199.691677861981"", ""0.260355059677327"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50900912284851"", ""199.691738084482"", ""0.26034858052653"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.50990986824036"", ""199.691791618456"", ""0.260342101330988"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51081085205078"", ""199.691845152472"", ""0.260335622124969"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51171159744263"", ""199.691905374918"", ""0.260329195193942"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51261258125305"", ""199.691958908922"", ""0.260322742093291"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51351356506348"", ""199.692019131369"", ""0.260316341266457"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51441431045532"", ""199.692072665361"", ""0.260309914271305"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5145411491394"", ""199.692079357547"", ""0.260308999856492"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51531529426575"", ""199.692126199395"", ""0.26030348726576"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51621627807617"", ""199.692186421889"", ""0.260297112532251"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51711702346802"", ""199.692239955911"", ""0.260290711632358"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51801800727844"", ""199.692293489874"", ""0.260284336849183"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51891899108887"", ""199.692353712414"", ""0.260277988209226"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.51981973648071"", ""199.692407246468"", ""0.260271613404806"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52072072029114"", ""199.692460780461"", ""0.260265264717212"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52162170410156"", ""199.692521002947"", ""0.260258968298167"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52252244949341"", ""199.69257453703"", ""0.260252619589436"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52342343330383"", ""199.692628071054"", ""0.260246296997639"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52399659156799"", ""199.692668218586"", ""0.260242325799974"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52432441711426"", ""199.692688293587"", ""0.260240026672639"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5252251625061"", ""199.692741827599"", ""0.260233730187037"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52612614631653"", ""199.692795361654"", ""0.260227433691252"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52702713012695"", ""199.692855584234"", ""0.260221189460521"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5279278755188"", ""199.692909118175"", ""0.260214945198395"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52882885932922"", ""199.69296265226"", ""0.260208674798837"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.52972984313965"", ""199.693016186285"", ""0.260202430516491"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53063058853149"", ""199.693076408859"", ""0.260196238496921"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53153157234192"", ""199.693129942872"", ""0.260190020321182"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53243231773376"", ""199.693183476928"", ""0.260183802135386"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53333330154419"", ""199.693243699549"", ""0.260177636210648"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53348731994629"", ""199.693250392464"", ""0.260176565001626"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53423428535461"", ""199.693297233594"", ""0.260171444131612"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53513503074646"", ""199.693350767578"", ""0.260165278170045"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53603601455688"", ""199.693404301605"", ""0.260159112198505"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53693699836731"", ""199.693464524322"", ""0.260152972358246"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53783774375916"", ""199.693518058337"", ""0.260146832493704"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53873872756958"", ""199.693571592292"", ""0.260140718746802"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.53963971138"", ""199.693625126392"", ""0.260134578862419"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54054045677185"", ""199.693685349"", ""0.260128517362187"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54144144058228"", ""199.693738883088"", ""0.260122403585017"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5423424243927"", ""199.693792417117"", ""0.260116315925616"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54301381111145"", ""199.693832567488"", ""0.260111795898032"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54324316978455"", ""199.693845951188"", ""0.260110228256368"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54414415359497"", ""199.693906173891"", ""0.260104192841442"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5450451374054"", ""199.693959707849"", ""0.26009815740737"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54594588279724"", ""199.694013241951"", ""0.26009209583579"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54684686660767"", ""199.694066775993"", ""0.26008606038217"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54774785041809"", ""199.694120309976"", ""0.260080051046575"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54864859580994"", ""199.69418053272"", ""0.260074067834771"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.54954957962036"", ""199.694234066793"", ""0.260068058479143"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55045056343079"", ""199.694287600807"", ""0.260062075241646"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55135130882263"", ""199.694341134863"", ""0.26005609199447"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55225229263306"", ""199.694394668961"", ""0.260050108737614"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55257606506348"", ""199.694414743762"", ""0.260047992387323"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5531530380249"", ""199.694454891747"", ""0.260044177729577"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55405402183533"", ""199.694508425732"", ""0.260038246708675"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55495500564575"", ""199.694561959759"", ""0.260032315678178"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5558557510376"", ""199.694615493829"", ""0.260026384638086"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55675673484802"", ""199.694669027839"", ""0.2600204797164"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55765771865845"", ""199.694722561892"", ""0.260014574785161"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55855846405029"", ""199.694782784767"", ""0.260008695971471"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.55945944786072"", ""199.694836318808"", ""0.260002817148615"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56036043167114"", ""199.694889852892"", ""0.259996938316246"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56126117706299"", ""199.694943386916"", ""0.259991085602477"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56216216087341"", ""199.694996920983"", ""0.259985232879238"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56217432022095"", ""199.694996921289"", ""0.259985154494845"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56306314468384"", ""199.69505045499"", ""0.259979406274682"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56396389007568"", ""199.695110677852"", ""0.259973605784361"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56486487388611"", ""199.69516421195"", ""0.259967779160378"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56576585769653"", ""199.695217745988"", ""0.259961978655187"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56666660308838"", ""199.695271280069"", ""0.259956178140609"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5675675868988"", ""199.69532481409"", ""0.259950403744906"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56846857070923"", ""199.695378348153"", ""0.25994462933986"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.56936931610107"", ""199.69543188226"", ""0.259938854925471"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5702702999115"", ""199.695485416306"", ""0.259933106630061"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57117128372192"", ""199.695538950294"", ""0.259927384453693"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57180857658386"", ""199.695579099868"", ""0.259923334502667"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57207202911377"", ""199.695599173287"", ""0.259921662258272"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57297301292419"", ""199.695652707365"", ""0.259915940062803"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57387375831604"", ""199.695706241383"", ""0.259910243986485"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57477474212646"", ""199.695759775444"", ""0.25990454790095"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57567572593689"", ""199.695813309547"", ""0.259898851806197"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57657647132874"", ""199.695866843591"", ""0.259893181830699"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57747745513916"", ""199.695920377678"", ""0.259887511846026"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57837843894958"", ""199.695973911705"", ""0.259881867980693"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.57927918434143"", ""199.696027445774"", ""0.259876224106225"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58018016815186"", ""199.696080979886"", ""0.259870580222625"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58108115196228"", ""199.696134513939"", ""0.259864962458469"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5814790725708"", ""199.696161279604"", ""0.259862506308922"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58198189735413"", ""199.696188048034"", ""0.259859344685221"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58288288116455"", ""199.69624158207"", ""0.259853753031501"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58378386497498"", ""199.696301805081"", ""0.259848187480104"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58468461036682"", ""199.696355339105"", ""0.259842621936402"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58558559417725"", ""199.696408873172"", ""0.259837056383693"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58648657798767"", ""199.696462407282"", ""0.259831490821977"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58738732337952"", ""199.696515941332"", ""0.25982595137998"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58828830718994"", ""199.696569475424"", ""0.259820411929019"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.58918929100037"", ""199.69662300956"", ""0.259814872469091"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59009003639221"", ""199.696676543636"", ""0.259809359128989"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59099102020264"", ""199.696730077652"", ""0.259803871908775"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59118604660034"", ""199.6967434605"", ""0.259802669939643"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59189200401306"", ""199.696783611813"", ""0.259798358550847"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59279274940491"", ""199.696837145813"", ""0.259792897441703"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59369373321533"", ""199.696890679957"", ""0.259787410194845"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59459447860718"", ""199.696944214042"", ""0.259781949068001"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5954954624176"", ""199.696997748067"", ""0.259776514061234"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59639644622803"", ""199.697051282237"", ""0.259771052916732"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59729719161987"", ""199.697104816246"", ""0.259765644021308"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.5981981754303"", ""199.697158350399"", ""0.259760208988148"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59909915924072"", ""199.697211884493"", ""0.259754800075192"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.59999990463257"", ""199.697265418528"", ""0.259749417282503"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60090088844299"", ""199.697318952605"", ""0.2597440344811"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60092949867249"", ""199.697318953319"", ""0.259743851577801"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60180187225342"", ""199.697372486725"", ""0.259738651670983"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60270261764526"", ""199.697426020785"", ""0.259733294981238"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60360360145569"", ""199.697479554888"", ""0.259727938282821"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60450458526611"", ""199.697533089034"", ""0.259722581575734"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60540533065796"", ""199.69758662312"", ""0.259717250989122"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60630631446838"", ""199.697640157249"", ""0.259711920393881"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60720729827881"", ""199.697693691319"", ""0.2597066159192"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60810804367065"", ""199.697740536353"", ""0.259701285338942"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.60900902748108"", ""199.697794070401"", ""0.259696006976835"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6099100112915"", ""199.697847604491"", ""0.259690728606182"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61070966720581"", ""199.697894447084"", ""0.259686051233996"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61081075668335"", ""199.697901138623"", ""0.259685450226984"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61171174049377"", ""199.697954672697"", ""0.259680197968533"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6126127243042"", ""199.698008206813"", ""0.259674945701578"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61351346969604"", ""199.69806174087"", ""0.259669719555454"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61441445350647"", ""199.698115274969"", ""0.259664493400869"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61531519889832"", ""199.698168809111"", ""0.259659267237822"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61621618270874"", ""199.698222343194"", ""0.259654067195711"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61711716651917"", ""199.698275877319"", ""0.259648867145181"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61801791191101"", ""199.698329411385"", ""0.259643693215671"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61891889572144"", ""199.698382945494"", ""0.259638519277783"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.61981987953186"", ""199.698429790499"", ""0.259633319241178"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62052631378174"", ""199.69847663095"", ""0.259629295024589"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62072062492371"", ""199.698483324585"", ""0.259628171416541"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62162160873413"", ""199.698536858715"", ""0.259623023583569"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62252259254456"", ""199.698590392785"", ""0.259617901871803"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6234233379364"", ""199.698643926898"", ""0.259612780151744"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62432432174683"", ""199.698697461053"", ""0.259607658423391"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62522530555725"", ""199.698750995149"", ""0.25960256281635"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6261260509491"", ""199.698804529288"", ""0.259597467201058"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62702703475952"", ""199.698858063368"", ""0.25959239770716"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62792801856995"", ""199.698904908295"", ""0.259587302119214"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62882876396179"", ""199.698958442455"", ""0.259582232609394"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.62972974777222"", ""199.699011976555"", ""0.259577189221071"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63038015365601"", ""199.699052126572"", ""0.259573556920378"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63063073158264"", ""199.699065510698"", ""0.259572145824581"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63153147697449"", ""199.699119044781"", ""0.259567128549673"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63243246078491"", ""199.699172578908"", ""0.259562111266639"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63333344459534"", ""199.699219423749"", ""0.259557094022386"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63423418998718"", ""199.699272957853"", ""0.259552102853422"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63513517379761"", ""199.699326492"", ""0.259547111676376"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63603591918945"", ""199.699380026088"", ""0.259542146621097"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63693690299988"", ""199.699433560218"", ""0.259537181557777"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6378378868103"", ""199.699487094392"", ""0.259532216486416"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63873863220215"", ""199.699533939248"", ""0.259527251456959"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.63963961601257"", ""199.699587473399"", ""0.259522312499954"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64027094841003"", ""199.699627622946"", ""0.259518889173905"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.640540599823"", ""199.699641007491"", ""0.259517399664904"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64144134521484"", ""199.699694541626"", ""0.259512486821897"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64234232902527"", ""199.699748075702"", ""0.259507600100929"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64324331283569"", ""199.699801609922"", ""0.259502687242027"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64414405822754"", ""199.699848454691"", ""0.259497800558153"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64504504203796"", ""199.69990198889"", ""0.259492913813916"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64594602584839"", ""199.699955523029"", ""0.25948805319184"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64684677124023"", ""199.700009057109"", ""0.259483218691991"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64774775505066"", ""199.700062591231"", ""0.25947838418431"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64864873886108"", ""199.700109436081"", ""0.259473523594076"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.64954948425293"", ""199.700162970182"", ""0.259468715201363"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6501989364624"", ""199.700203120276"", ""0.259465239552592"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65045046806335"", ""199.700216504325"", ""0.259463906800861"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65135145187378"", ""199.700270038511"", ""0.259459098392569"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65225219726563"", ""199.700316883302"", ""0.259454290033868"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65315318107605"", ""199.700370417364"", ""0.259449533870969"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65405416488647"", ""199.700423951571"", ""0.259444751570102"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65495491027832"", ""199.700477485719"", ""0.259439995391771"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65585589408875"", ""199.70052433045"", ""0.259435239265057"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65675663948059"", ""199.700577864577"", ""0.259430509202122"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65765762329102"", ""199.700631398745"", ""0.259425779131524"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65855860710144"", ""199.700684932855"", ""0.259421075183627"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.65945935249329"", ""199.700731777629"", ""0.259416345158971"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66016435623169"", ""199.700771928878"", ""0.259412660405283"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66036033630371"", ""199.700785311819"", ""0.25941164119629"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66126132011414"", ""199.700838845949"", ""0.259406963356411"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66216206550598"", ""199.700892380123"", ""0.259402285508954"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66306304931641"", ""199.700939224838"", ""0.259397607717075"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66396403312683"", ""199.700992758989"", ""0.259392955985421"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66486477851868"", ""199.701046293183"", ""0.259388304246229"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6657657623291"", ""199.701099827319"", ""0.259383678630027"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66666674613953"", ""199.701146671974"", ""0.259379053071379"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66756749153137"", ""199.70120020619"", ""0.259374427440658"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6684684753418"", ""199.701253740346"", ""0.259369827933029"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.66936945915222"", ""199.701300585007"", ""0.259365228484406"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6701672077179"", ""199.701347427665"", ""0.259361151641757"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67027020454407"", ""199.701354119244"", ""0.25936062896234"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67117118835449"", ""199.701407653319"", ""0.259356081694116"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67207217216492"", ""199.701454498088"", ""0.259351482225046"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67297291755676"", ""199.701508032243"", ""0.259346934942505"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67387390136719"", ""199.701561566339"", ""0.259342413783303"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67477488517761"", ""199.701615100478"", ""0.259337892616774"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67567563056946"", ""199.701661945188"", ""0.259333345381878"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67657661437988"", ""199.701715479408"", ""0.259328824201134"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67747735977173"", ""199.701769013568"", ""0.259324329143852"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67837834358215"", ""199.701815858181"", ""0.259319834150375"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.67927932739258"", ""199.701869392422"", ""0.259315339078981"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68018007278442"", ""199.701922926501"", ""0.259310896262003"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68020749092102"", ""199.701922927112"", ""0.259310739476901"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68108105659485"", ""199.701969771222"", ""0.25930640124854"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68198204040527"", ""199.702023305381"", ""0.259301958417571"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68288278579712"", ""199.702076839583"", ""0.2592975155794"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68378376960754"", ""199.702123684208"", ""0.259293072807846"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68468475341797"", ""199.702177218389"", ""0.259288656086676"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68558549880981"", ""199.702224062982"", ""0.259284239433066"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68648648262024"", ""199.702277597141"", ""0.259279848829018"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68738746643066"", ""199.702331131343"", ""0.259275458217852"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68828821182251"", ""199.702377975941"", ""0.259271067675633"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.68918919563293"", ""199.702431510121"", ""0.25926670318173"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69009017944336"", ""199.702485044344"", ""0.259262338680752"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69028568267822"", ""199.702491737766"", ""0.259261371754068"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69099092483521"", ""199.702531888949"", ""0.259257974250099"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69189190864563"", ""199.70258542315"", ""0.259253635866526"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69279289245605"", ""199.702632267722"", ""0.259249297554205"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6936936378479"", ""199.702685801902"", ""0.259244985288158"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69459462165833"", ""199.702739336124"", ""0.25924067301512"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69549560546875"", ""199.702786180702"", ""0.259236360814696"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.6963963508606"", ""199.702839714903"", ""0.259232074659326"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69729733467102"", ""199.702893249045"", ""0.259227814628237"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69819808006287"", ""199.702940093629"", ""0.259223528539905"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.69909906387329"", ""199.702993627851"", ""0.259219268495416"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70000004768372"", ""199.703040472403"", ""0.259215008525804"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7004017829895"", ""199.703067238582"", ""0.25921312674508"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70090079307556"", ""199.703094006603"", ""0.259210774599245"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70180177688599"", ""199.703140851124"", ""0.25920654074847"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70270276069641"", ""199.703194385302"", ""0.259202332939963"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70360350608826"", ""199.703247919524"", ""0.259198125124633"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70450448989868"", ""199.70329476405"", ""0.259193917386416"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70540547370911"", ""199.70334829825"", ""0.259189735689279"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70630621910095"", ""199.703395142847"", ""0.259185527938723"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70720720291138"", ""199.703448677025"", ""0.259181372359878"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7081081867218"", ""199.70349552159"", ""0.259177190728469"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70900893211365"", ""199.703549055747"", ""0.259173061268038"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.70990991592407"", ""199.703602589946"", ""0.259168931800909"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71055579185486"", ""199.703636050394"", ""0.259165952374827"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7108108997345"", ""199.703649434517"", ""0.259164776282466"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71171164512634"", ""199.703702968695"", ""0.259160672933893"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71261262893677"", ""199.703749813234"", ""0.259156543534848"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71351361274719"", ""199.70380334739"", ""0.259152466304952"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71441435813904"", ""199.703850191898"", ""0.259148363025421"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71531534194946"", ""199.703903726134"", ""0.259144285782693"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71621632575989"", ""199.70395057061"", ""0.259140208622774"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71711707115173"", ""199.704004104825"", ""0.259136157498904"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71801805496216"", ""199.704050949269"", ""0.259132106458712"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.718918800354"", ""199.704104483565"", ""0.259128055322113"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.71981978416443"", ""199.704151327977"", ""0.259124030401745"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72072076797485"", ""199.704204862251"", ""0.259120005384186"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72074818611145"", ""199.70420486276"", ""0.259119874725454"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7216215133667"", ""199.704251706734"", ""0.259115980451992"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72252249717712"", ""199.704305240885"", ""0.259112007685357"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72342348098755"", ""199.704352085336"", ""0.25910800887318"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72432422637939"", ""199.704405619567"", ""0.259104036094039"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72522521018982"", ""199.704452464088"", ""0.259100037270131"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72612619400024"", ""199.704505998297"", ""0.259096090610349"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72702693939209"", ""199.704552842685"", ""0.259092144038495"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72792792320251"", ""199.704606376975"", ""0.259088197366311"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72882890701294"", ""199.704653221433"", ""0.25908425078286"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.72972965240479"", ""199.7047067556"", ""0.259080356362159"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73063063621521"", ""199.704753600026"", ""0.25907643589911"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7309787273407"", ""199.70477367558"", ""0.259074919957054"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73153162002563"", ""199.704807134273"", ""0.259072541466148"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73243236541748"", ""199.704853978668"", ""0.259068647123599"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73333334922791"", ""199.704907512893"", ""0.259064778810418"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73423433303833"", ""199.704954357359"", ""0.259060884456443"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73513507843018"", ""199.705007891562"", ""0.259057042263144"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7360360622406"", ""199.705054735996"", ""0.259053174029841"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73693704605103"", ""199.70510827028"", ""0.259049331824444"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73783779144287"", ""199.705155114683"", ""0.259045489711911"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7387387752533"", ""199.705208648843"", ""0.259041699758718"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.73963952064514"", ""199.705255493316"", ""0.259037857634929"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74054050445557"", ""199.705302337719"", ""0.259034041637868"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74124789237976"", ""199.705342488958"", ""0.25903106196623"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74144148826599"", ""199.705355871896"", ""0.259030277799132"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74234223365784"", ""199.70540271637"", ""0.259026461790891"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74324321746826"", ""199.705456250526"", ""0.259022724072517"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74414420127869"", ""199.705503094968"", ""0.259018934185372"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74504494667053"", ""199.705556629204"", ""0.259015196455205"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74594593048096"", ""199.705603473614"", ""0.259011432689252"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74684691429138"", ""199.705650317956"", ""0.259007695050274"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74774765968323"", ""199.705703852208"", ""0.259003983434983"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74864864349365"", ""199.705750696518"", ""0.25900027191739"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.74954962730408"", ""199.705804230851"", ""0.258996560290429"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75045037269592"", ""199.70585107513"", ""0.258992874894316"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75135135650635"", ""199.70590460944"", ""0.258989189388119"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75155544281006"", ""199.705911302694"", ""0.258988353045938"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75225234031677"", ""199.705951453789"", ""0.258985503981172"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75315308570862"", ""199.70599829807"", ""0.258981844701445"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75405406951904"", ""199.706051832397"", ""0.258978185310546"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75495505332947"", ""199.706098676747"", ""0.258974526020061"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75585579872131"", ""199.706152210951"", ""0.258970918882675"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75675678253174"", ""199.70619905527"", ""0.258967285713997"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75765776634216"", ""199.706245899621"", ""0.258963652540163"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75855851173401"", ""199.706299433943"", ""0.258960045385903"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.75945949554443"", ""199.706346278263"", ""0.258956438333992"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76036047935486"", ""199.706393122515"", ""0.258952857409567"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7612612247467"", ""199.706446656853"", ""0.258949276371122"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76190185546875"", ""199.706480116992"", ""0.258946740960364"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76216220855713"", ""199.706493501073"", ""0.258945721568812"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76306295394897"", ""199.706547035389"", ""0.25894216665179"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7639639377594"", ""199.706593879679"", ""0.258938611839025"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76486492156982"", ""199.706640724002"", ""0.258935057021215"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76576566696167"", ""199.706694258233"", ""0.25893155435305"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76666665077209"", ""199.706741102525"", ""0.258928025657564"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76756763458252"", ""199.706787946849"", ""0.258924496957069"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76846837997437"", ""199.706841481096"", ""0.258921020405295"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.76936936378479"", ""199.706888325389"", ""0.258917517827258"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77027034759521"", ""199.706935169715"", ""0.25891401524425"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77117109298706"", ""199.706988703978"", ""0.258910564809044"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77207207679749"", ""199.707035548273"", ""0.258907088348628"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77228736877441"", ""199.707048931651"", ""0.258906278003359"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77297306060791"", ""199.707082392498"", ""0.258903638016154"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77387380599976"", ""199.707135926778"", ""0.258900213697716"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77477478981018"", ""199.707182771073"", ""0.258896763355109"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77567577362061"", ""199.7072296153"", ""0.258893339140539"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77657651901245"", ""199.707283149596"", ""0.258889940939047"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77747750282288"", ""199.707329993893"", ""0.258886516714422"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7783784866333"", ""199.707376838122"", ""0.258883118617926"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.77927923202515"", ""199.707430372434"", ""0.25887974653356"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78018021583557"", ""199.707477216631"", ""0.258876374560116"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.781081199646"", ""199.70752406086"", ""0.258873002581884"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78198194503784"", ""199.707577595189"", ""0.258869656614843"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78271174430847"", ""199.707611056706"", ""0.258866912055587"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78288292884827"", ""199.707624439489"", ""0.258866284626709"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78378367424011"", ""199.70767128372"", ""0.258862938766893"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78468465805054"", ""199.707718127882"", ""0.258859619035452"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78558564186096"", ""199.707771662163"", ""0.258856325313986"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78648638725281"", ""199.707818506395"", ""0.258853005572794"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78738737106323"", ""199.707865350661"", ""0.258849685826887"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.78828835487366"", ""199.707918884957"", ""0.2588464182232"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7891891002655"", ""199.707965729191"", ""0.258843124600785"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79009008407593"", ""199.708012573357"", ""0.258839857106932"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79099106788635"", ""199.708059417555"", ""0.258836589608439"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.7918918132782"", ""199.708112951905"", ""0.258833348117774"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79279279708862"", ""199.708159796072"", ""0.258830106742981"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79317545890808"", ""199.708179872139"", ""0.258828721314276"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79369378089905"", ""199.708206640272"", ""0.258826865363584"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79459452629089"", ""199.708260174638"", ""0.258823649991116"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79549551010132"", ""199.708307018807"", ""0.258820434735554"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79639649391174"", ""199.708353863008"", ""0.258817219475424"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79729723930359"", ""199.70840070714"", ""0.25881403034412"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79819822311401"", ""199.708454241459"", ""0.258810867218585"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79909920692444"", ""199.708501085662"", ""0.258807678077912"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.79999995231628"", ""199.708547929795"", ""0.258804515066159"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80090093612671"", ""199.708594773962"", ""0.258801352049912"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80180191993713"", ""199.708648308335"", ""0.25879821503825"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80270266532898"", ""199.70869515247"", ""0.258795078146219"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8036036491394"", ""199.708741996638"", ""0.25879194124973"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80367827415466"", ""199.708748687939"", ""0.258791679789371"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80450439453125"", ""199.708788840839"", ""0.258788804348784"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80540537834167"", ""199.708835684971"", ""0.258785693576946"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8063063621521"", ""199.708889219334"", ""0.25878260880826"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80720710754395"", ""199.708936063435"", ""0.258779524160884"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80810809135437"", ""199.708982907569"", ""0.258776439509124"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80900907516479"", ""199.709029751735"", ""0.25877335485298"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.80990982055664"", ""199.709083286152"", ""0.258770296198839"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81081080436707"", ""199.709130130287"", ""0.25876723766731"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81171178817749"", ""199.709176974354"", ""0.258764205265133"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81261253356934"", ""199.709223818453"", ""0.258761172858646"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81351351737976"", ""199.709270662585"", ""0.258758140447849"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81422066688538"", ""199.709310813868"", ""0.258755761505352"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81441450119019"", ""199.709324196991"", ""0.258755134037666"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81531524658203"", ""199.709371041092"", ""0.25875212775173"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81621623039246"", ""199.709417885226"", ""0.258749121461521"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81711721420288"", ""199.709464729291"", ""0.25874614130085"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81801795959473"", ""199.709511573491"", ""0.258743135002112"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81891894340515"", ""199.709565107785"", ""0.258740206970285"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.81981992721558"", ""199.709611951953"", ""0.258737226796617"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82072067260742"", ""199.709658796053"", ""0.258734272752599"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82162165641785"", ""199.709705640083"", ""0.258731344838288"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82252264022827"", ""199.709752484249"", ""0.258728390785889"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82342338562012"", ""199.709799328345"", ""0.258725462863233"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82432436943054"", ""199.709852862667"", ""0.258722587072167"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8248028755188"", ""199.709872939953"", ""0.258721018637337"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82522511482239"", ""199.709899706834"", ""0.258719659140921"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82612609863281"", ""199.70994655083"", ""0.258716783473514"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82702708244324"", ""199.709993394961"", ""0.258713881667997"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82792782783508"", ""199.710040239023"", ""0.258711005992392"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82882881164551"", ""199.710087083118"", ""0.258708130312697"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.82972979545593"", ""199.710140617468"", ""0.258705306763117"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83063054084778"", ""199.710187461531"", ""0.25870245720908"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8315315246582"", ""199.710234305628"", ""0.25869960765099"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83243250846863"", ""199.710281149656"", ""0.258696784222979"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83333325386047"", ""199.710327993716"", ""0.258693960790952"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8342342376709"", ""199.71037483781"", ""0.258691137354909"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83513522148132"", ""199.710421681835"", ""0.258688340049037"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83542466163635"", ""199.710441756651"", ""0.258687451079332"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83603596687317"", ""199.710475216249"", ""0.258685568737419"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83693695068359"", ""199.710522060345"", ""0.25868277142332"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83783793449402"", ""199.710568904371"", ""0.258680000239486"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83873867988586"", ""199.71061574843"", ""0.25867722905171"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.83963966369629"", ""199.710662592523"", ""0.258674457859991"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84054064750671"", ""199.710709436546"", ""0.25867171279863"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84144139289856"", ""199.710756280602"", ""0.258668967733363"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84234237670898"", ""199.71080312459"", ""0.258666248798528"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84324336051941"", ""199.71084996861"", ""0.258663529859823"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84414410591125"", ""199.710903503064"", ""0.258660836913108"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84504508972168"", ""199.710950347053"", ""0.258658144100799"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84594583511353"", ""199.710997191075"", ""0.258655451284658"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8460865020752"", ""199.711003883212"", ""0.258655032994933"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84684681892395"", ""199.71104403513"", ""0.258652758464685"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84774780273438"", ""199.711090879117"", ""0.258650091775329"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84864854812622"", ""199.711137723136"", ""0.258647425082178"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.84954953193665"", ""199.711184567188"", ""0.258644758385231"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85045051574707"", ""199.711231411171"", ""0.258642117818994"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85135126113892"", ""199.711278255187"", ""0.258639477248999"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85225224494934"", ""199.711325099236"", ""0.258636836675244"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85315322875977"", ""199.711378633664"", ""0.258634248225602"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85405397415161"", ""199.711425477682"", ""0.258631633778677"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85495495796204"", ""199.711472321632"", ""0.258629045462629"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85585594177246"", ""199.711519165614"", ""0.258626457142897"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85675668716431"", ""199.711566009629"", ""0.258623868819479"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85678839683533"", ""199.711566010035"", ""0.258623764280932"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85765767097473"", ""199.711612853676"", ""0.258621280492376"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.85855865478516"", ""199.711659697656"", ""0.258618718296261"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.859459400177"", ""199.711706541566"", ""0.258616182231189"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86036038398743"", ""199.711753385611"", ""0.258613620027796"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86126136779785"", ""199.711800229587"", ""0.258611083955483"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8621621131897"", ""199.711847073596"", ""0.258608547879558"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86306309700012"", ""199.711893917536"", ""0.258606037934787"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86396408081055"", ""199.71194076151"", ""0.258603527986441"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86486482620239"", ""199.711987605516"", ""0.25860101803452"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86576581001282"", ""199.712034449453"", ""0.258598534213844"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86666655540466"", ""199.712081293424"", ""0.258596050389631"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86753058433533"", ""199.712128136919"", ""0.258593697236166"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86756753921509"", ""199.712128137325"", ""0.258593592696737"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86846852302551"", ""199.71218167189"", ""0.258591134854652"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.86936926841736"", ""199.712228515862"", ""0.258588677154502"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87027025222778"", ""199.712275359765"", ""0.258586245585765"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87117123603821"", ""199.712322203702"", ""0.258583814013564"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87207198143005"", ""199.712369047671"", ""0.258581382437899"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87297296524048"", ""199.712415891673"", ""0.258578950858769"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8738739490509"", ""199.712462735606"", ""0.258576545411163"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87477469444275"", ""199.712509579573"", ""0.258574139960129"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87567567825317"", ""199.71255642347"", ""0.258571760640692"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8765766620636"", ""199.712603267401"", ""0.258569381317865"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87747740745544"", ""199.712650111364"", ""0.258567001991647"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8783130645752"", ""199.71269026407"", ""0.258564779620928"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87837839126587"", ""199.71269695536"", ""0.258564622662037"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.87927937507629"", ""199.712743799288"", ""0.258562269464136"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88018012046814"", ""199.712790643249"", ""0.25855991626288"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88108110427856"", ""199.71283748714"", ""0.258557589193406"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88198208808899"", ""199.712884331065"", ""0.258555262120614"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88288283348083"", ""199.712931175023"", ""0.258552935044505"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88378381729126"", ""199.712978018912"", ""0.25855063410027"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88468480110168"", ""199.713024862834"", ""0.258548333152753"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88558554649353"", ""199.713071706789"", ""0.258546032201956"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88648653030396"", ""199.713118550675"", ""0.258543757383124"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8873872756958"", ""199.713165394594"", ""0.258541482561048"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88828825950623"", ""199.713212238546"", ""0.258539207735729"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88913631439209"", ""199.713252391285"", ""0.258537063734938"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.88918924331665"", ""199.713259082429"", ""0.258536959042466"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.8900899887085"", ""199.713305926345"", ""0.258534710345997"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89099097251892"", ""199.713352770294"", ""0.25853246164632"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89189195632935"", ""199.713399614174"", ""0.258530239078793"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89279270172119"", ""199.713439767432"", ""0.258527990524923"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89369368553162"", ""199.713486611272"", ""0.258525794086656"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89459466934204"", ""199.713533455246"", ""0.258523571509847"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89549541473389"", ""199.713580299152"", ""0.258521375065295"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89639639854431"", ""199.713627142989"", ""0.258519204753055"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89729738235474"", ""199.713673986859"", ""0.258517034437719"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89819812774658"", ""199.713720830762"", ""0.258514864119285"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.89909911155701"", ""199.713767674698"", ""0.258512693797754"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.90000009536743"", ""199.713814518565"", ""0.258510549608646"", ""1.0""" & vbLf
  s = s & "        .AddTabulatedSurfaceImpedanceFittingValue ""2.90000009536743"", ""199.713814518565"", ""0.258510549608646"", ""1.0""" & vbLf
  s = s & "        .Create" & vbLf
  s = s & "    End With" & vbLf
  AddToHistory "Define Material: Rogers RO4003C (lossy) (Surface Impedance)", s
End Sub

Sub Hist069()
  Dim s As String
  s = ""
  s = s & "" & vbLf
  AddToHistory "--- execute Macro: Calculate Additional Dispersive Material Information ---", s
End Sub

Sub Hist070()
  Dim s As String
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (broadband)"" " & vbLf
  s = s & "     .Domain ""Time"" " & vbLf
  s = s & "     .Accuracy ""1e-3"" " & vbLf
  s = s & "     .Samples ""21"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .TransientFarfield ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (broadband)", s
End Sub

Sub Hist071()
  Dim s As String
  s = ""
  s = s & "Solver.FrequencyRange ""2.1"", ""3.0""" & vbLf
  AddToHistory "define frequency range", s
End Sub

Sub Hist072()
  Dim s As String
  s = ""
  s = s & "Monitor.Delete ""farfield (broadband)""" & vbLf
  AddToHistory "delete monitor: farfield (broadband)", s
End Sub

Sub Hist073()
  Dim s As String
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (broadband)"" " & vbLf
  s = s & "     .Domain ""Time"" " & vbLf
  s = s & "     .Accuracy ""1e-3"" " & vbLf
  s = s & "     .Samples ""21"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .TransientFarfield ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (broadband)", s
End Sub

Sub Hist074()
  Dim s As String
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""2.55""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
End Sub

Sub Hist075()
  Dim s As String
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.1)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.1""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.15)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.15""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.2)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.2""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.25)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.25""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.3)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.3""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.35)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.35""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.4)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.4""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.45)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.45""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.5)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.5""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.55)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.55""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.6)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.6""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.65)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.65""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.7)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.7""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.75)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.75""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.8)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.8""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.85)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.85""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.9)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.9""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.95)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.95""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=3)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""3""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitors: 2.10-3.00 GHz step 0.05", s
End Sub

Sub Hist076()
  Dim s As String
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""FR4_KB6160_niz""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & "     .Epsilon ""eps""" & vbLf
  s = s & "     .Mu ""1""" & vbLf
  s = s & "     .Kappa ""0""" & vbLf
  s = s & "     .TanD ""tand""" & vbLf
  s = s & "     .TanDFreq ""tand_f""" & vbLf
  s = s & "     .TanDGiven ""True""" & vbLf
  s = s & "     .TanDModel ""ConstTanD""" & vbLf
  s = s & "     .KappaM ""0""" & vbLf
  s = s & "     .TanDM ""0""" & vbLf
  s = s & "     .TanDMFreq ""0""" & vbLf
  s = s & "     .TanDMGiven ""False""" & vbLf
  s = s & "     .TanDMModel ""ConstKappa""" & vbLf
  s = s & "     .DispModelEps ""None""" & vbLf
  s = s & "     .DispModelMu ""None""" & vbLf
  s = s & "     .Colour ""1"", ""0.501961"", ""0.25098""" & vbLf
  s = s & "     .Wireframe ""False""" & vbLf
  s = s & "     .Transparency ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""FR4_KB6160_verh""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & "     .Epsilon ""eps2""" & vbLf
  s = s & "     .Mu ""1""" & vbLf
  s = s & "     .Kappa ""0""" & vbLf
  s = s & "     .TanD ""tand""" & vbLf
  s = s & "     .TanDFreq ""tand_f""" & vbLf
  s = s & "     .TanDGiven ""True""" & vbLf
  s = s & "     .TanDModel ""ConstTanD""" & vbLf
  s = s & "     .KappaM ""0""" & vbLf
  s = s & "     .TanDM ""0""" & vbLf
  s = s & "     .TanDMFreq ""0""" & vbLf
  s = s & "     .TanDMGiven ""False""" & vbLf
  s = s & "     .TanDMModel ""ConstKappa""" & vbLf
  s = s & "     .DispModelEps ""None""" & vbLf
  s = s & "     .DispModelMu ""None""" & vbLf
  s = s & "     .Colour ""0"", ""1"", ""1""" & vbLf
  s = s & "     .Wireframe ""False""" & vbLf
  s = s & "     .Transparency ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Cu_med""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Lossy metal""" & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & "     .Mu ""1.0""" & vbLf
  s = s & "     .Kappa ""sig_cu""" & vbLf
  s = s & "     .Rho ""8930.0""" & vbLf
  s = s & "     .Colour ""1"", ""0.66"", ""0""" & vbLf
  s = s & "     .Wireframe ""False""" & vbLf
  s = s & "     .Transparency ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: FR4_KB6160 (eps, tand) and copper 5.8e7", s
End Sub

Sub Hist077()
  Dim s As String
  s = ""
  s = s & "Solid.ChangeMaterial ""component1:solid6"", ""FR4_KB6160_niz""" & vbLf
  s = s & "Solid.ChangeMaterial ""component1:solid1"", ""FR4_KB6160_verh""" & vbLf
  s = s & "Solid.ChangeMaterial ""component1:solid2"", ""Cu_med""" & vbLf
  s = s & "Solid.ChangeMaterial ""component1:solid3"", ""Cu_med""" & vbLf
  s = s & "Solid.ChangeMaterial ""component1:solid4"", ""Cu_med""" & vbLf
  s = s & "Solid.ChangeMaterial ""component1:solid8"", ""Cu_med""" & vbLf
  s = s & "Solid.ChangeMaterial ""component1:solid9"", ""Cu_med""" & vbLf
  s = s & "Solid.ChangeMaterial ""component1:solid10"", ""Cu_med""" & vbLf
  AddToHistory "change material: lossy FR4 and copper instead of PEC", s
End Sub

Sub Hist078()
  Dim s As String
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Poliamid_PA6""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & "     .Epsilon ""eps_ny""" & vbLf
  s = s & "     .Mu ""1""" & vbLf
  s = s & "     .Kappa ""0""" & vbLf
  s = s & "     .TanD ""tand_ny""" & vbLf
  s = s & "     .TanDFreq ""tand_f""" & vbLf
  s = s & "     .TanDGiven ""True""" & vbLf
  s = s & "     .TanDModel ""ConstTanD""" & vbLf
  s = s & "     .DispModelEps ""None""" & vbLf
  s = s & "     .DispModelMu ""None""" & vbLf
  s = s & "     .Colour ""0.85"", ""0.85"", ""0.75""" & vbLf
  s = s & "     .Wireframe ""False""" & vbLf
  s = s & "     .Transparency ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Poliamid_PA6", s
End Sub

Sub Hist079()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""hole1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:hole1", s
End Sub

Sub Hist080()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid6"", ""component1:hole1""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid6, component1:hole1", s
End Sub

Sub Hist081()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""holeB1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:holeB1", s
End Sub

Sub Hist082()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid1"", ""component1:holeB1""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid1, component1:holeB1", s
End Sub

Sub Hist083()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""clr1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_clr/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""0""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:clr1", s
End Sub

Sub Hist084()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid3"", ""component1:clr1""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid3, component1:clr1", s
End Sub

Sub Hist085()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""stoika1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1"", ""h1+h2""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:stoika1", s
End Sub

Sub Hist086()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintA1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintA1", s
End Sub

Sub Hist087()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintB1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2"", ""h1+h2+h3""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintB1", s
End Sub

Sub Hist088()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaA1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t-h_head"", ""-t""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaA1", s
End Sub

Sub Hist089()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaB1""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2+h3"", ""h1+h2+h3+h_head""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaB1", s
End Sub

Sub Hist090()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""hole2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:hole2", s
End Sub

Sub Hist091()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid6"", ""component1:hole2""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid6, component1:hole2", s
End Sub

Sub Hist092()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""holeB2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:holeB2", s
End Sub

Sub Hist093()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid1"", ""component1:holeB2""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid1, component1:holeB2", s
End Sub

Sub Hist094()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""clr2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_clr/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""0""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:clr2", s
End Sub

Sub Hist095()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid3"", ""component1:clr2""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid3, component1:clr2", s
End Sub

Sub Hist096()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""stoika2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1"", ""h1+h2""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:stoika2", s
End Sub

Sub Hist097()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintA2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintA2", s
End Sub

Sub Hist098()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintB2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2"", ""h1+h2+h3""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintB2", s
End Sub

Sub Hist099()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaA2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t-h_head"", ""-t""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaA2", s
End Sub

Sub Hist100()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaB2""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2+h3"", ""h1+h2+h3+h_head""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaB2", s
End Sub

Sub Hist101()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""hole3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:hole3", s
End Sub

Sub Hist102()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid6"", ""component1:hole3""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid6, component1:hole3", s
End Sub

Sub Hist103()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""holeB3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:holeB3", s
End Sub

Sub Hist104()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid1"", ""component1:holeB3""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid1, component1:holeB3", s
End Sub

Sub Hist105()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""clr3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_clr/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""0""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:clr3", s
End Sub

Sub Hist106()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid3"", ""component1:clr3""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid3, component1:clr3", s
End Sub

Sub Hist107()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""stoika3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1"", ""h1+h2""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:stoika3", s
End Sub

Sub Hist108()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintA3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintA3", s
End Sub

Sub Hist109()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintB3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2"", ""h1+h2+h3""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintB3", s
End Sub

Sub Hist110()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaA3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t-h_head"", ""-t""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaA3", s
End Sub

Sub Hist111()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaB3""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2+h3"", ""h1+h2+h3+h_head""" & vbLf
  s = s & "     .Xcenter ""-p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaB3", s
End Sub

Sub Hist112()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""hole4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:hole4", s
End Sub

Sub Hist113()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid6"", ""component1:hole4""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid6, component1:hole4", s
End Sub

Sub Hist114()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""holeB4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:holeB4", s
End Sub

Sub Hist115()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid1"", ""component1:holeB4""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid1, component1:holeB4", s
End Sub

Sub Hist116()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""clr4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_clr/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""0""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:clr4", s
End Sub

Sub Hist117()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid3"", ""component1:clr4""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid3, component1:clr4", s
End Sub

Sub Hist118()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""stoika4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1"", ""h1+h2""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:stoika4", s
End Sub

Sub Hist119()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintA4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintA4", s
End Sub

Sub Hist120()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""vintB4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_hole/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2"", ""h1+h2+h3""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:vintB4", s
End Sub

Sub Hist121()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaA4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t-h_head"", ""-t""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaA4", s
End Sub

Sub Hist122()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""golovkaB4""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Poliamid_PA6""" & vbLf
  s = s & "     .OuterRadius ""d_so/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""h1+h2+h3"", ""h1+h2+h3+h_head""" & vbLf
  s = s & "     .Xcenter ""p_so""" & vbLf
  s = s & "     .Ycenter ""-p_so""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:golovkaB4", s
End Sub

Sub Hist123()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""keyA""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_key/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""k_x""" & vbLf
  s = s & "     .Ycenter ""0""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:keyA", s
End Sub

Sub Hist124()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid6"", ""component1:keyA""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid6, component1:keyA", s
End Sub

Sub Hist125()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""keyB""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_key/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""h1+h2+h3+t""" & vbLf
  s = s & "     .Xcenter ""k_x""" & vbLf
  s = s & "     .Ycenter ""0""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:keyB", s
End Sub

Sub Hist126()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid1"", ""component1:keyB""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid1, component1:keyB", s
End Sub

Sub Hist127()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""keyC""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Vacuum""" & vbLf
  s = s & "     .OuterRadius ""d_kclr/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""-t"", ""0""" & vbLf
  s = s & "     .Xcenter ""k_x""" & vbLf
  s = s & "     .Ycenter ""0""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:keyC", s
End Sub

Sub Hist128()
  Dim s As String
  s = ""
  s = s & "Solid.Subtract ""component1:solid3"", ""component1:keyC""" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid3, component1:keyC", s
End Sub

Sub Hist129()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""sma_padL""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Cu_med""" & vbLf
  s = s & "     .Xrange ""-(sma_x+sma_w/2)"", ""-(sma_x-sma_w/2)""" & vbLf
  s = s & "     .Yrange ""-d_Y/2+sma_e"", ""-d_Y/2+sma_e+sma_l""" & vbLf
  s = s & "     .Zrange ""h1"", ""h1+t_""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:sma_padL", s
End Sub

Sub Hist130()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""sma_viaL""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Cu_med""" & vbLf
  s = s & "     .OuterRadius ""via_d/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""0"", ""h1""" & vbLf
  s = s & "     .Xcenter ""-sma_x""" & vbLf
  s = s & "     .Ycenter ""-d_Y/2+via_y""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:sma_viaL", s
End Sub

Sub Hist131()
  Dim s As String
  s = ""
  s = s & "Solid.Insert ""component1:solid6"", ""component1:sma_viaL""" & vbLf
  AddToHistory "boolean insert shapes: component1:solid6, component1:sma_viaL", s
End Sub

Sub Hist132()
  Dim s As String
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""sma_padR""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Cu_med""" & vbLf
  s = s & "     .Xrange ""sma_x-sma_w/2"", ""sma_x+sma_w/2""" & vbLf
  s = s & "     .Yrange ""-d_Y/2+sma_e"", ""-d_Y/2+sma_e+sma_l""" & vbLf
  s = s & "     .Zrange ""h1"", ""h1+t_""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:sma_padR", s
End Sub

Sub Hist133()
  Dim s As String
  s = ""
  s = s & "With Cylinder" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""sma_viaR""" & vbLf
  s = s & "     .Component ""component1""" & vbLf
  s = s & "     .Material ""Cu_med""" & vbLf
  s = s & "     .OuterRadius ""via_d/2""" & vbLf
  s = s & "     .InnerRadius ""0.0""" & vbLf
  s = s & "     .Axis ""z""" & vbLf
  s = s & "     .Zrange ""0"", ""h1""" & vbLf
  s = s & "     .Xcenter ""sma_x""" & vbLf
  s = s & "     .Ycenter ""-d_Y/2+via_y""" & vbLf
  s = s & "     .Segments ""0""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:sma_viaR", s
End Sub

Sub Hist134()
  Dim s As String
  s = ""
  s = s & "Solid.Insert ""component1:solid6"", ""component1:sma_viaR""" & vbLf
  AddToHistory "boolean insert shapes: component1:solid6, component1:sma_viaR", s
End Sub

