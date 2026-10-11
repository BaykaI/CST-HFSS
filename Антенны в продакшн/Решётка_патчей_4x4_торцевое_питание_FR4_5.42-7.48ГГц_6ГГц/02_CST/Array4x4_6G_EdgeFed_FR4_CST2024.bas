' Array4x4_6G_EdgeFed_FR4 — Patch Antenna/6G_4x4Patch_EdgeFed_FR4.cst
' Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)
' CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "LineToPatch", "3"
  StoreParameter "MW45", "3.45"
  StoreParameter "MW58", "2.7"
  StoreParameter "MW82", "1"
  StoreParameter "MetT", "0.035"
  StoreParameter "MlineW", "2.8"
  StoreParameter "QW45", "9"
  StoreParameter "QW58", "9.17"
  StoreParameter "QW58_2", "3"
  StoreParameter "SubT", "1.57"
  StoreParameter "X", "35"
  StoreParameter "Y", "35"
  StoreParameter "dis", "30"
  StoreParameter "gap", "1"
  StoreParameter "insert", "3"
  StoreParameter "l", "11.2"
  StoreParameter "w", "15"
  s = ""
  s = s & "'set the units" & vbLf
  s = s & "With Units" & vbLf
  s = s & "    .Geometry ""mm""" & vbLf
  s = s & "    .Frequency ""GHz""" & vbLf
  s = s & "    .Voltage ""V""" & vbLf
  s = s & "    .Resistance ""Ohm""" & vbLf
  s = s & "    .Inductance ""NanoH""" & vbLf
  s = s & "    .TemperatureUnit  ""Kelvin""" & vbLf
  s = s & "    .Time ""ns""" & vbLf
  s = s & "    .Current ""A""" & vbLf
  s = s & "    .Conductance ""Siemens""" & vbLf
  s = s & "    .Capacitance ""PikoF""" & vbLf
  s = s & "End With" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "Plot.DrawBox True" & vbLf
  s = s & "With Background" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .Epsilon ""1.0""" & vbLf
  s = s & "     .Mue ""1.0""" & vbLf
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
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "'set the frequency range" & vbLf
  s = s & "Solver.FrequencyRange ""2"", ""3""" & vbLf
  s = s & "Dim sDefineAt As String" & vbLf
  s = s & "sDefineAt = ""2;2.4;3""" & vbLf
  s = s & "Dim sDefineAtName As String" & vbLf
  s = s & "sDefineAtName = ""2;2.4;3""" & vbLf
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
  s = s & "' Define E-Field Monitors" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "    .Reset" & vbLf
  s = s & "    .Name ""e-field (""& zz_name &"")""" & vbLf
  s = s & "    .Dimension ""Volume""" & vbLf
  s = s & "    .Domain ""Frequency""" & vbLf
  s = s & "    .FieldType ""Efield""" & vbLf
  s = s & "    .Frequency zz_val" & vbLf
  s = s & "    .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "' Define H-Field Monitors" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "    .Reset" & vbLf
  s = s & "    .Name ""h-field (""& zz_name &"")""" & vbLf
  s = s & "    .Dimension ""Volume""" & vbLf
  s = s & "    .Domain ""Frequency""" & vbLf
  s = s & "    .FieldType ""Hfield""" & vbLf
  s = s & "    .Frequency zz_val" & vbLf
  s = s & "    .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "' Define Farfield Monitors" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "    .Reset" & vbLf
  s = s & "    .Name ""farfield (""& zz_name &"")""" & vbLf
  s = s & "    .Domain ""Frequency""" & vbLf
  s = s & "    .FieldType ""Farfield""" & vbLf
  s = s & "    .Frequency zz_val" & vbLf
  s = s & "    .ExportFarfieldSource ""False""" & vbLf
  s = s & "    .Create" & vbLf
  s = s & "End With" & vbLf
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
  AddToHistory "use template: Antenna - Planar", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""FR-4 (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""4.3"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""0.0"" " & vbLf
  s = s & ".TanD ""0.025"" " & vbLf
  s = s & ".TanDFreq ""10.0"" " & vbLf
  s = s & ".TanDGiven ""True"" " & vbLf
  s = s & ".TanDModel ""ConstTanD"" " & vbLf
  s = s & ".KappaM ""0.0"" " & vbLf
  s = s & ".TanDM ""0.0"" " & vbLf
  s = s & ".TanDMFreq ""0.0"" " & vbLf
  s = s & ".TanDMGiven ""False"" " & vbLf
  s = s & ".TanDMModel ""ConstKappa"" " & vbLf
  s = s & ".DispModelEps ""None"" " & vbLf
  s = s & ".DispModelMue ""None"" " & vbLf
  s = s & ".DispersiveFittingSchemeEps ""General 1st"" " & vbLf
  s = s & ".DispersiveFittingSchemeMue ""General 1st"" " & vbLf
  s = s & ".UseGeneralDispersionEps ""False"" " & vbLf
  s = s & ".UseGeneralDispersionMue ""False"" " & vbLf
  s = s & ".Rho ""0.0"" " & vbLf
  s = s & ".ThermalType ""Normal"" " & vbLf
  s = s & ".ThermalConductivity ""0.3"" " & vbLf
  s = s & ".SetActiveMaterial ""all"" " & vbLf
  s = s & ".Colour ""0.94"", ""0.82"", ""0.76"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: FR-4 (lossy)", s
  s = ""
  s = s & "Component.New ""Substrate""" & vbLf
  AddToHistory "new component: Substrate", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""Substrate"" " & vbLf
  s = s & "     .Material ""FR-4 (lossy)"" " & vbLf
  s = s & "     .Xrange ""-X/2"", ""X/2"" " & vbLf
  s = s & "     .Yrange ""-Y/2"", ""Y/2"" " & vbLf
  s = s & "     .Zrange ""-SubT"", ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: Substrate:solid1", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Copper (annealed)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""static"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""Hz"", ""mm"" " & vbLf
  s = s & ".Epsilon ""1"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""5.8e+007"" " & vbLf
  s = s & ".TanD ""0.0"" " & vbLf
  s = s & ".TanDFreq ""0.0"" " & vbLf
  s = s & ".TanDGiven ""False"" " & vbLf
  s = s & ".TanDModel ""ConstTanD"" " & vbLf
  s = s & ".KappaM ""0"" " & vbLf
  s = s & ".TanDM ""0.0"" " & vbLf
  s = s & ".TanDMFreq ""0.0"" " & vbLf
  s = s & ".TanDMGiven ""False"" " & vbLf
  s = s & ".TanDMModel ""ConstTanD"" " & vbLf
  s = s & ".DispModelEps ""None"" " & vbLf
  s = s & ".DispModelMue ""None"" " & vbLf
  s = s & ".DispersiveFittingSchemeEps ""Nth Order"" " & vbLf
  s = s & ".DispersiveFittingSchemeMue ""Nth Order"" " & vbLf
  s = s & ".UseGeneralDispersionEps ""False"" " & vbLf
  s = s & ".UseGeneralDispersionMue ""False"" " & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Lossy metal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""5.8e+007"" " & vbLf
  s = s & ".Rho ""8930.0"" " & vbLf
  s = s & ".ThermalType ""Normal"" " & vbLf
  s = s & ".ThermalConductivity ""401.0"" " & vbLf
  s = s & ".HeatCapacity ""0.39"" " & vbLf
  s = s & ".MetabolicRate ""0"" " & vbLf
  s = s & ".BloodFlow ""0"" " & vbLf
  s = s & ".VoxelConvection ""0"" " & vbLf
  s = s & ".MechanicsType ""Isotropic"" " & vbLf
  s = s & ".YoungsModulus ""120"" " & vbLf
  s = s & ".PoissonsRatio ""0.33"" " & vbLf
  s = s & ".ThermalExpansionRate ""17"" " & vbLf
  s = s & ".Colour ""1"", ""1"", ""0"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Reflection ""False"" " & vbLf
  s = s & ".Allowoutline ""True"" " & vbLf
  s = s & ".Transparentoutline ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Copper (annealed)", s
  s = ""
  s = s & "Component.New ""Ground""" & vbLf
  AddToHistory "new component: Ground", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""Ground"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-X/2"", ""X/2"" " & vbLf
  s = s & "     .Yrange ""-Y/2"", ""Y/2"" " & vbLf
  s = s & "     .Zrange ""-SubT-MetT"", ""-SubT"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: Ground:solid2", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-Y/2"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""-l/2+insert"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "Component.New ""Top""" & vbLf
  AddToHistory "new component: Top", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW82"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid3", s
  s = ""
  s = s & "Pick.PickFaceFromId ""Top:solid3"", ""4""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-1"", ""1"" " & vbLf
  s = s & "     .Yrange ""-50"", ""-50"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""MlineW*8"", ""MlineW*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""SubT"", ""SubT*10"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""True""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-w/2"", ""w/2"" " & vbLf
  s = s & "     .Yrange ""-l/2"", ""l/2"" " & vbLf
  s = s & "     .Zrange ""0"", ""MetT"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: Top:solid4", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-MW82/2-gap"", ""MW82/2+gap"" " & vbLf
  s = s & "     .Yrange ""-l/2"", ""-l/2+insert"" " & vbLf
  s = s & "     .Zrange ""0"", ""MetT"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: Top:solid5", s
  s = ""
  s = s & "Solid.Subtract ""Top:solid4"", ""Top:solid5""" & vbLf
  AddToHistory "boolean subtract shapes: Top:solid4, Top:solid5", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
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
  s = ""
  s = s & "Plot.DrawWorkplane ""false""" & vbLf
  AddToHistory "switch working plane", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "    .SetSimulationType ""Transient"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set parametersweep options", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSequence ""Sequence 1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep sequence: Sequence 1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""insert"", ""1"", ""13"", ""21"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:insert", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""insert"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:insert", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""l"", ""27"", ""29"", ""3"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:l", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""l"" " & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""l"", ""27"", ""29"", ""6"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:l", s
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
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .PBAType ""Fast PBA"" " & vbLf
  s = s & "     .AutomaticPBAType ""True"" " & vbLf
  s = s & "     .FPBAAccuracyEnhancement ""enable""" & vbLf
  s = s & "     .ConnectivityCheck ""False""" & vbLf
  s = s & "     .ConvertGeometryDataAfterMeshing ""True"" " & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .GapDetection ""False"" " & vbLf
  s = s & "     .FPBAGapTolerance ""1e-3"" " & vbLf
  s = s & "     .SetMaxParallelMesherThreads ""Hex"", ""12""" & vbLf
  s = s & "     .SetParallelMesherMode ""Hex"", ""Maximum""" & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .UseSplitComponents ""True"" " & vbLf
  s = s & "     .EnableSubgridding ""False"" " & vbLf
  s = s & "     .PBAFillLimit ""99"" " & vbLf
  s = s & "     .AlwaysExcludePec ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
  s = ""
  s = s & "Monitor.Delete ""e-field (f=2)"" " & vbLf
  s = s & "Monitor.Delete ""e-field (f=2.4)"" " & vbLf
  s = s & "Monitor.Delete ""e-field (f=3)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.4)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=3)"" " & vbLf
  s = s & "Monitor.Delete ""h-field (f=2)"" " & vbLf
  s = s & "Monitor.Delete ""h-field (f=2.4)"" " & vbLf
  s = s & "Monitor.Delete ""h-field (f=3)""" & vbLf
  AddToHistory "delete monitors", s
  s = ""
  s = s & "Solver.FrequencyRange ""4"", ""7""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""e-field (f=5.8)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Efield"" " & vbLf
  s = s & "     .Frequency ""5.8"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-48.626929909091"",  ""48.626929909091"",  ""-48.626929909091"",  ""48.626929909091"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: e-field (f=5.8)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""h-field (f=5.8)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Hfield"" " & vbLf
  s = s & "     .Frequency ""5.8"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-48.626929909091"",  ""48.626929909091"",  ""-48.626929909091"",  ""48.626929909091"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: h-field (f=5.8)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=5.8)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .Frequency ""5.8"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-48.626929909091"",  ""48.626929909091"",  ""-48.626929909091"",  ""48.626929909091"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=5.8)", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""True""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Ground"" " & vbLf
  s = s & "     .Vector ""dis"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Substrate"" " & vbLf
  s = s & "     .Vector ""dis"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top:solid4"" " & vbLf
  s = s & "     .Vector ""dis"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top:solid4", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1"", ""Substrate:solid1_1""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1, Substrate:solid1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Ground"" " & vbLf
  s = s & "     .Vector ""-dis/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Substrate"" " & vbLf
  s = s & "     .Vector ""-dis/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top"" " & vbLf
  s = s & "     .Vector ""-dis/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "Solid.Delete ""Top:solid3""" & vbLf
  AddToHistory "delete shape: Top:solid3", s
  s = ""
  s = s & "With Polygon " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""polygon1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Point ""-dis/2"", ""0"" " & vbLf
  s = s & "     .RLine ""0"", ""-l/2-LineToPatch"" " & vbLf
  s = s & "     .RLine ""dis"", ""0"" " & vbLf
  s = s & "     .RLine ""0"", ""l/2+LineToPatch"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve polygon: curve1:polygon1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:polygon1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW82"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid5", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""Top:solid5"", ""18"", ""14""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""1.5"", ""45"", ""False"", ""7""" & vbLf
  AddToHistory "chamfer edges of: Top:solid5", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""Top:solid5"", ""15"", ""12""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""1.5"", ""45"", ""False"", ""6""" & vbLf
  AddToHistory "chamfer edges of: Top:solid5", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-l/2-LineToPatch"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""-l/2-LineToPatch-QW58"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW58"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid6", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-l/2-LineToPatch"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""-Y/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid7"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW82"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid7", s
  s = ""
  s = s & "Pick.PickFaceFromId ""Top:solid7"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-0.5"", ""0.5"" " & vbLf
  s = s & "     .Yrange ""-17.5"", ""-17.5"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""MW82*8"", ""MW82*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""SubT"", ""SubT*10"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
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
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""l"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:l", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""QW58"", ""5.5"", ""6"", ""10"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:QW58", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Ground"" " & vbLf
  s = s & "     .Vector ""0"", ""-dis"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""-dis"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top:solid4"" " & vbLf
  s = s & "     .Vector ""0"", ""-dis"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top:solid4", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top:solid4_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-dis"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top:solid4_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top:solid5"" " & vbLf
  s = s & "     .Vector ""0"", ""-dis"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top:solid5", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_2"", ""Substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_2, Substrate:solid1", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_1_1"", ""Substrate:solid1_1""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_1_1, Substrate:solid1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Ground"" " & vbLf
  s = s & "     .Vector ""0"", ""l/2+LineToPatch+dis/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""l/2+LineToPatch+dis/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top"" " & vbLf
  s = s & "     .Vector ""0"", ""l/2+LineToPatch+dis/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-dis/2"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""-dis/2+QW58"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid8"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW58"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid8", s
  s = ""
  s = s & "Solid.Delete ""Top:solid7""" & vbLf
  AddToHistory "delete shape: Top:solid7", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""dis/2"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""-dis/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid9"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW82"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid9", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "With Polygon " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""polygon1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Point ""-10"", ""0"" " & vbLf
  s = s & "     .RLine ""12"", ""0"" " & vbLf
  s = s & "     .RLine ""QW58_2"", ""QW58_2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve polygon: curve1:polygon1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid10"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:polygon1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW58"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid10", s
  s = ""
  s = s & "With Polygon " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""polygon1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Point ""-10"", ""0"" " & vbLf
  s = s & "     .RLine ""12"", ""0"" " & vbLf
  s = s & "     .RLine ""7"", ""7"" " & vbLf
  s = s & "     .LineTo ""(X+dis)/2"", ""7"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve polygon: curve1:polygon1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid11"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:polygon1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW82"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid11", s
  s = ""
  s = s & "Pick.PickFaceFromId ""Top:solid11"", ""4""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""32.5"", ""32.5"" " & vbLf
  s = s & "     .Yrange ""5.5"", ""8.5"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""MlineW*8"", ""MlineW*8"" " & vbLf
  s = s & "     .ZrangeAdd ""SubT"", ""SubT*10"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""True""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""Top:solid10"", ""12"", ""10""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""4"", ""22.5"", ""False"", ""5""" & vbLf
  AddToHistory "chamfer edges of: Top:solid10", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""Top:solid11"", ""18"", ""14""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""2"", ""22.5"", ""False"", ""7""" & vbLf
  AddToHistory "chamfer edges of: Top:solid11", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""Top:solid11"", ""6"", ""6""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""1.5"", ""22.5"", ""False"", ""3""" & vbLf
  AddToHistory "chamfer edges of: Top:solid11", s
  s = ""
  s = s & "Pick.PickFaceFromId ""Top:solid10"", ""6""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-10"" " & vbLf
  s = s & "     .Y1 ""0.0"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""0.0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid12"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW45"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid12", s
  s = ""
  s = s & "Solid.Insert ""Top:solid10"", ""Top:solid12""" & vbLf
  AddToHistory "boolean insert shapes: Top:solid10, Top:solid12", s
  s = ""
  s = s & "Solid.Subtract ""Top:solid11"", ""Top:solid12""" & vbLf
  AddToHistory "boolean subtract shapes: Top:solid11, Top:solid12", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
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
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "     'MAX CELL - WAVELENGTH REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerWaveNear"", ""10"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""10"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""10"" " & vbLf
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
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .PBAType ""Fast PBA"" " & vbLf
  s = s & "     .AutomaticPBAType ""True"" " & vbLf
  s = s & "     .FPBAAccuracyEnhancement ""enable""" & vbLf
  s = s & "     .ConnectivityCheck ""False""" & vbLf
  s = s & "     .ConvertGeometryDataAfterMeshing ""True"" " & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .GapDetection ""False"" " & vbLf
  s = s & "     .FPBAGapTolerance ""1e-3"" " & vbLf
  s = s & "     .SetMaxParallelMesherThreads ""Hex"", ""12""" & vbLf
  s = s & "     .SetParallelMesherMode ""Hex"", ""Maximum""" & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .UseSplitComponents ""True"" " & vbLf
  s = s & "     .EnableSubgridding ""False"" " & vbLf
  s = s & "     .PBAFillLimit ""99"" " & vbLf
  s = s & "     .AlwaysExcludePec ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""QW58"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:QW58", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""QW45"", ""3"", ""5"", ""10"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:QW45", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""e-field (f=6.02)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Efield"" " & vbLf
  s = s & "     .Frequency ""6.02"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-46.126929909091"",  ""46.126929909091"",  ""-37.526929909091"",  ""54.726929909091"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: e-field (f=6.02)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""h-field (f=6.02)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Hfield"" " & vbLf
  s = s & "     .Frequency ""6.02"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-46.126929909091"",  ""46.126929909091"",  ""-37.526929909091"",  ""54.726929909091"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: h-field (f=6.02)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=6.02)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .Frequency ""6.02"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-46.126929909091"",  ""46.126929909091"",  ""-37.526929909091"",  ""54.726929909091"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=6.02)", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Ground"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""dis"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror Ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Substrate"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""dis"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror Substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""dis"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror Top", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_1_2"", ""Substrate:solid1_1""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_1_2, Substrate:solid1_1", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_1_1_1"", ""Substrate:solid1_1_1""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_1_1_1, Substrate:solid1_1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Ground"" " & vbLf
  s = s & "     .Vector ""0"", ""dis*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""dis*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top"" " & vbLf
  s = s & "     .Vector ""0"", ""dis*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_2_2"", ""Substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_2_2, Substrate:solid1", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_1_1_2"", ""Substrate:solid1_1""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_1_1_2, Substrate:solid1_1", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_2_1_1"", ""Substrate:solid1_3""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_2_1_1, Substrate:solid1_3", s
  s = ""
  s = s & "Solid.Insert ""Substrate:solid1_1_1_1_1"", ""Substrate:solid1_1_2""" & vbLf
  AddToHistory "boolean insert shapes: Substrate:solid1_1_1_1_1, Substrate:solid1_1_2", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Ground"" " & vbLf
  s = s & "     .Vector ""0"", ""-7"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""-7"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""Top"" " & vbLf
  s = s & "     .Vector ""0"", ""-7"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate Top", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""dis"" " & vbLf
  s = s & "     .Y1 ""0.0"" " & vbLf
  s = s & "     .X2 ""dis"" " & vbLf
  s = s & "     .Y2 ""dis*2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid12"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW82"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid12", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""dis"" " & vbLf
  s = s & "     .Y1 ""0.0"" " & vbLf
  s = s & "     .X2 ""dis"" " & vbLf
  s = s & "     .Y2 ""QW58"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid13"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW58"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid13", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""dis"" " & vbLf
  s = s & "     .Y1 ""dis*2"" " & vbLf
  s = s & "     .X2 ""dis"" " & vbLf
  s = s & "     .Y2 ""dis*2-QW58"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid14"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW58"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid14", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""dis"" " & vbLf
  s = s & "     .Y1 ""dis"" " & vbLf
  s = s & "     .X2 ""dis*2+X/2+dis/2"" " & vbLf
  s = s & "     .Y2 ""dis"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid15"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MlineW"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid15", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""dis"" " & vbLf
  s = s & "     .Y1 ""dis"" " & vbLf
  s = s & "     .X2 ""dis+QW45"" " & vbLf
  s = s & "     .Y2 ""dis"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid16"" " & vbLf
  s = s & "     .Component ""Top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MetT"" " & vbLf
  s = s & "     .Width ""MW45"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: Top:solid16", s
  s = ""
  s = s & "Pick.PickFaceFromId ""Top:solid15"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""92.5"", ""92.5"" " & vbLf
  s = s & "     .Yrange ""28.6"", ""31.4"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""MlineW*8"", ""MlineW*8"" " & vbLf
  s = s & "     .ZrangeAdd ""SubT"", ""SubT*10"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=5.5)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .Frequency ""5.5"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-46.126929909091"",  ""106.12692990909"",  ""-44.526929909091"",  ""107.72692990909"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=5.5)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=6.5)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .Frequency ""6.5"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-46.126929909091"",  ""106.12692990909"",  ""-44.526929909091"",  ""107.72692990909"",  ""-15.231929909091"",  ""29.361929909091"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=6.5)", s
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
  s = s & "     .SetFrequency ""6.02"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+000 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
  s = s & "     .LossyGround ""False"" " & vbLf
  s = s & "     .GroundEpsilon ""1"" " & vbLf
  s = s & "     .GroundKappa ""0"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+001"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""FR-4 (loss free)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""4.3"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""0.0"" " & vbLf
  s = s & ".TanD ""0.0"" " & vbLf
  s = s & ".TanDFreq ""0.0"" " & vbLf
  s = s & ".TanDGiven ""False"" " & vbLf
  s = s & ".TanDModel ""ConstTanD"" " & vbLf
  s = s & ".KappaM ""0.0"" " & vbLf
  s = s & ".TanDM ""0.0"" " & vbLf
  s = s & ".TanDMFreq ""0.0"" " & vbLf
  s = s & ".TanDMGiven ""False"" " & vbLf
  s = s & ".TanDMModel ""ConstKappa"" " & vbLf
  s = s & ".DispModelEps ""None"" " & vbLf
  s = s & ".DispModelMue ""None"" " & vbLf
  s = s & ".DispersiveFittingSchemeEps ""General 1st"" " & vbLf
  s = s & ".DispersiveFittingSchemeMue ""General 1st"" " & vbLf
  s = s & ".UseGeneralDispersionEps ""False"" " & vbLf
  s = s & ".UseGeneralDispersionMue ""False"" " & vbLf
  s = s & ".Rho ""0.0"" " & vbLf
  s = s & ".ThermalType ""Normal"" " & vbLf
  s = s & ".ThermalConductivity ""0.3""" & vbLf
  s = s & ".SetActiveMaterial ""all"" " & vbLf
  s = s & ".Colour ""0.75"", ""0.95"", ""0.85"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1_1_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1_1_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1_2"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1_2 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_2"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_2 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_2_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_2_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_3"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_3 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2_1_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2_1_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2_2"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2_2 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_3"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_3 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_3_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_3_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_4"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: Substrate:solid1_4 to: FR-4 (loss free)", s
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
  s = s & "     .SetFrequency ""6.02"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+000 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
  s = s & "     .LossyGround ""False"" " & vbLf
  s = s & "     .GroundEpsilon ""1"" " & vbLf
  s = s & "     .GroundKappa ""0"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+001"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1_1_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1_1_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_1_2"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_1_2 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_2"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_2 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_2_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_2_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_1_3"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_1_3 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2_1_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2_1_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_2_2"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_2_2 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_3"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_3 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_3_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_3_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""Substrate:solid1_4"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: Substrate:solid1_4 to: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1_1_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1_1_1_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1_1_2""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1_1_2", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1_2""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1_2", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1_2_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1_2_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_1_3""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_1_3", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_2""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_2", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_2_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_2_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_2_1_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_2_1_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_2_2""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_2_2", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_3""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_3", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_3_1""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_3_1", s
  s = ""
  s = s & "Solid.Add ""Substrate:solid1"", ""Substrate:solid1_4""" & vbLf
  AddToHistory "boolean add shapes: Substrate:solid1, Substrate:solid1_4", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""90"" " & vbLf
  s = s & "     .Phi ""90"" " & vbLf
  s = s & "     .Step ""1"" " & vbLf
  s = s & "     .Step2 ""1"" " & vbLf
  s = s & "     .SetLockSteps ""True"" " & vbLf
  s = s & "     .SetPlotRangeOnly ""False"" " & vbLf
  s = s & "     .SetThetaStart ""0"" " & vbLf
  s = s & "     .SetThetaEnd ""180"" " & vbLf
  s = s & "     .SetPhiStart ""0"" " & vbLf
  s = s & "     .SetPhiEnd ""360"" " & vbLf
  s = s & "     .SetTheta360 ""False"" " & vbLf
  s = s & "     .SymmetricRange ""False"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""6.02"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+000 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
  s = s & "     .LossyGround ""False"" " & vbLf
  s = s & "     .GroundEpsilon ""1"" " & vbLf
  s = s & "     .GroundKappa ""0"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+001"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With " & vbLf
  s = s & "" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""5.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
  s = ""
  s = s & "Solver.FrequencyRange ""4"", ""8.5""" & vbLf
  AddToHistory "gh: frequency range", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=5.424)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""5.424""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 5.424", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=5.766)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""5.766""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 5.766", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=6)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""6""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 6", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=6.109)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""6.109""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 6.109", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=6.452)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""6.452""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 6.452", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=6.795)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""6.795""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 6.795", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=7.137)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""7.137""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 7.137", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=7.48)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""7.48""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 7.48", s
  Plot.ZoomToStructure
End Sub
