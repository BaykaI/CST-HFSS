' Array_4x4_24G_EdgeFed_RO3006 — Patch Antenna/24G_4x4Patch_EdgeFed_RO3006.cst
' Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)
' CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "M_thick", "0.035"
  StoreParameter "S_thick", "0.254"
  StoreParameter "S_x", "15"
  StoreParameter "S_y", "15"
  StoreParameter "W_100ohm", "0.2"
  StoreParameter "W_25ohm", "1.03"
  StoreParameter "W_35ohm", "0.6"
  StoreParameter "W_50ohm", "0.32"
  StoreParameter "Wantenna", "W_50ohm"
  StoreParameter "delay", "1.1"
  StoreParameter "delay1", "1.2"
  StoreParameter "edge", "0.4"
  StoreParameter "gap", "W_50ohm+0.4"
  StoreParameter "half_wl", "6.1"
  StoreParameter "insert", "0.9"
  StoreParameter "length", "2.38"
  StoreParameter "qw25", "1.66"
  StoreParameter "qw35", "1.4"
  StoreParameter "width", "3.4"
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
  s = s & "Solver.FrequencyRange ""20"", ""30""" & vbLf
  s = s & "Dim sDefineAt As String" & vbLf
  s = s & "sDefineAt = ""20;24;25;30""" & vbLf
  s = s & "Dim sDefineAtName As String" & vbLf
  s = s & "sDefineAtName = ""20;24;25;30""" & vbLf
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
  s = s & "     .Name ""Rogers RO3010 (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""10.2"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""0.0"" " & vbLf
  s = s & ".TanD ""0.0022"" " & vbLf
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
  s = s & ".ThermalConductivity ""0.66"" " & vbLf
  s = s & ".SetActiveMaterial ""all"" " & vbLf
  s = s & ".Colour ""0.94"", ""0.82"", ""0.76"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Rogers RO3010 (lossy)", s
  s = ""
  s = s & "Component.New ""substrate""" & vbLf
  AddToHistory "new component: substrate", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""substrate"" " & vbLf
  s = s & "     .Material ""Rogers RO3010 (lossy)"" " & vbLf
  s = s & "     .Xrange ""-S_x/2"", ""S_x/2"" " & vbLf
  s = s & "     .Yrange ""-S_y/2"", ""S_y/2"" " & vbLf
  s = s & "     .Zrange ""-S_thick"", ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: substrate:solid1", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Copper (pure)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Lossy metal"" " & vbLf
  s = s & ".MaterialUnit ""Frequency"", ""GHz""" & vbLf
  s = s & ".MaterialUnit ""Geometry"", ""mm""" & vbLf
  s = s & ".MaterialUnit ""Time"", ""s""" & vbLf
  s = s & ".MaterialUnit ""Temperature"", ""Kelvin""" & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Sigma ""5.96e+007"" " & vbLf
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
  s = s & ".ReferenceCoordSystem ""Global""" & vbLf
  s = s & ".CoordSystemType ""Cartesian""" & vbLf
  s = s & ".NLAnisotropy ""False""" & vbLf
  s = s & ".NLAStackingFactor ""1""" & vbLf
  s = s & ".NLADirectionX ""1""" & vbLf
  s = s & ".NLADirectionY ""0""" & vbLf
  s = s & ".NLADirectionZ ""0""" & vbLf
  s = s & ".ParticleProperty ""SecondaryEmission""" & vbLf
  s = s & ".SeModel ""Furman""" & vbLf
  s = s & ".SeVaughan ""175"", ""2.25"", ""0"", ""1.0"", ""7.5""" & vbLf
  s = s & ".SePlot1D ""True"", ""0"", ""100"", ""0"", ""1000""" & vbLf
  s = s & ".SeMaxSecondaries ""10""" & vbLf
  s = s & ".SeTsParam_T1 ""0.66""" & vbLf
  s = s & ".SeTsParam_T2 ""0.80""" & vbLf
  s = s & ".SeTsParam_T3 ""0.70""" & vbLf
  s = s & ".SeTsParam_T4 ""1.00""" & vbLf
  s = s & ".SeTsParam_SEY ""2.25""" & vbLf
  s = s & ".SeTsParam_Energy ""175""" & vbLf
  s = s & ".SeTsParam_S ""1.33""" & vbLf
  s = s & ".SeTsParam_PN ""0"", ""1.6""" & vbLf
  s = s & ".SeTsParam_PN ""1"", ""2.0""" & vbLf
  s = s & ".SeTsParam_PN ""2"", ""1.8""" & vbLf
  s = s & ".SeTsParam_PN ""3"", ""4.7""" & vbLf
  s = s & ".SeTsParam_PN ""4"", ""1.8""" & vbLf
  s = s & ".SeTsParam_PN ""5"", ""2.4""" & vbLf
  s = s & ".SeTsParam_PN ""6"", ""1.8""" & vbLf
  s = s & ".SeTsParam_PN ""7"", ""1.8""" & vbLf
  s = s & ".SeTsParam_PN ""8"", ""2.3""" & vbLf
  s = s & ".SeTsParam_PN ""9"", ""1.8""" & vbLf
  s = s & ".SeTsParam_EpsN ""0"", ""3.90""" & vbLf
  s = s & ".SeTsParam_EpsN ""1"", ""6.20""" & vbLf
  s = s & ".SeTsParam_EpsN ""2"", ""13.00""" & vbLf
  s = s & ".SeTsParam_EpsN ""3"", ""8.80""" & vbLf
  s = s & ".SeTsParam_EpsN ""4"", ""6.25""" & vbLf
  s = s & ".SeTsParam_EpsN ""5"", ""2.25""" & vbLf
  s = s & ".SeTsParam_EpsN ""6"", ""9.20""" & vbLf
  s = s & ".SeTsParam_EpsN ""7"", ""5.30""" & vbLf
  s = s & ".SeTsParam_EpsN ""8"", ""17.80""" & vbLf
  s = s & ".SeTsParam_EpsN ""9"", ""10.00""" & vbLf
  s = s & ".SeRdParam_R ""1.0""" & vbLf
  s = s & ".SeRdParam_R1 ""0.26""" & vbLf
  s = s & ".SeRdParam_R2 ""2.0""" & vbLf
  s = s & ".SeRdParam_Q ""0.4""" & vbLf
  s = s & ".SeRdParam_P1Inf ""0.01""" & vbLf
  s = s & ".SeRdParam_Energy ""40.0""" & vbLf
  s = s & ".SeBsParam_Sigma ""1.9""" & vbLf
  s = s & ".SeBsParam_E1 ""0.26""" & vbLf
  s = s & ".SeBsParam_E2 ""2.0""" & vbLf
  s = s & ".SeBsParam_P1Hat ""0.02""" & vbLf
  s = s & ".SeBsParam_P1Inf ""0.01""" & vbLf
  s = s & ".SeBsParam_Energy ""0.0""" & vbLf
  s = s & ".SeBsParam_P ""0.9""" & vbLf
  s = s & ".SeBsParam_W ""100.0""" & vbLf
  s = s & ".FrqType ""static"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""Hz"", ""mm"" " & vbLf
  s = s & ".Epsilon ""1"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""5.96e+007"" " & vbLf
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
  s = s & ".DispersiveFittingSchemeMue ""Nth Order""" & vbLf
  s = s & ".UseGeneralDispersionEps ""False"" " & vbLf
  s = s & ".UseGeneralDispersionMue ""False"" " & vbLf
  s = s & ".Colour ""1"", ""1"", ""0"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Reflection ""False"" " & vbLf
  s = s & ".Allowoutline ""True"" " & vbLf
  s = s & ".Transparentoutline ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Copper (pure)", s
  s = ""
  s = s & "Component.New ""ground""" & vbLf
  AddToHistory "new component: ground", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""ground"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Xrange ""-S_x/2"", ""S_x/2"" " & vbLf
  s = s & "     .Yrange ""-S_y/2"", ""S_y/2"" " & vbLf
  s = s & "     .Zrange ""-S_thick-M_thick"", ""-S_thick"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: ground:solid2", s
  s = ""
  s = s & "Component.New ""top""" & vbLf
  AddToHistory "new component: top", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Xrange ""-Wantenna/2"", ""Wantenna/2"" " & vbLf
  s = s & "     .Yrange ""-S_y/2"", ""-length/2+insert"" " & vbLf
  s = s & "     .Zrange ""0"", ""M_thick"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: top:solid3", s
  s = ""
  s = s & "Pick.PickFaceFromId ""top:solid3"", ""3""" & vbLf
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
  s = s & "     .Xrange ""-0.2"", ""0.2"" " & vbLf
  s = s & "     .Yrange ""-5"", ""-5"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""W_50ohm*8"", ""W_50ohm*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""S_thick"", ""S_thick*8"" " & vbLf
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
  s = s & "Solver.FrequencyRange ""20"", ""28""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Delete ""farfield (f=30)"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=28)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .Frequency ""28"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=28)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Delete ""e-field (f=30)"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""e-field (f=28)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Efield"" " & vbLf
  s = s & "     .Frequency ""28"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: e-field (f=28)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Delete ""h-field (f=30)"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""h-field (f=28)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Hfield"" " & vbLf
  s = s & "     .Frequency ""28"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"",  ""0.0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: h-field (f=28)", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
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
  s = s & "     .Xrange ""-0.21"", ""0.21"" " & vbLf
  s = s & "     .Yrange ""-5"", ""-5"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.034999999999999"" " & vbLf
  s = s & "     .XrangeAdd ""W_50ohm*10"", ""W_50ohm*10"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""S_thick+M_thick"", ""S_thick*8"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Shield ""none"" " & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Xrange ""-width/2"", ""width/2"" " & vbLf
  s = s & "     .Yrange ""-length/2"", ""length/2"" " & vbLf
  s = s & "     .Zrange ""0"", ""M_thick"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: top:solid4", s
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
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Xrange ""-gap/2"", ""gap/2"" " & vbLf
  s = s & "     .Yrange ""-length/2"", ""-length/2+insert"" " & vbLf
  s = s & "     .Zrange ""0"", ""M_thick"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: top:solid5", s
  s = ""
  s = s & "Solid.Subtract ""top:solid4"", ""top:solid5""" & vbLf
  AddToHistory "boolean subtract shapes: top:solid4, top:solid5", s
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
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""insert"", ""0.1"", ""0.8"", ""8"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:insert", s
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
  s = s & "Plot.DrawBox ""False""" & vbLf
  AddToHistory "switch bounding box", s
  s = ""
  s = s & "Plot.DrawWorkplane ""false""" & vbLf
  AddToHistory "switch working plane", s
  s = ""
  s = s & "Plot.DrawBox ""True""" & vbLf
  AddToHistory "switch bounding box", s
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
  s = s & "     .DeleteParameter ""Sequence 1"", ""insert"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:insert", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""width"", ""2.4"", ""2.8"", ""5"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:width", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""width"" " & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""width"", ""2.6"", ""3"", ""5"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:width", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""length"", ""1.4"", ""1.8"", ""5"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:length", s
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
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Rogers RO3006 (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""6.15"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""0.0"" " & vbLf
  s = s & ".TanD ""0.002"" " & vbLf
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
  s = s & ".ThermalConductivity ""0.61"" " & vbLf
  s = s & ".SetActiveMaterial ""all"" " & vbLf
  s = s & ".Colour ""0.94"", ""0.82"", ""0.76"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Rogers RO3006 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""substrate:solid1"", ""Rogers RO3006 (lossy)""" & vbLf
  AddToHistory "change material: substrate:solid1 to: Rogers RO3006 (lossy)", s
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
  s = s & "     .DeleteParameter ""Sequence 1"", ""width"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:width", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""length"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:length", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""insert"", ""0.1"", ""1.2"", ""12"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:insert", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""insert"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:insert", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""width"", ""3.1"", ""3.5"", ""5"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:width", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_1"", ""substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_1, substrate:solid1", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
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
  s = s & "     .Xrange ""-0.16"", ""0.16"" " & vbLf
  s = s & "     .Yrange ""-5"", ""-5"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""W_50ohm*8"", ""W_50ohm*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""S_thick+M_thick"", ""S_thick*8"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Shield ""none"" " & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""port1"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Port"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform port: translate port1", s
  s = ""
  s = s & "With Polygon " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""polygon1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Point ""0"", ""-length/2+insert"" " & vbLf
  s = s & "     .LineTo ""0"", ""-length/2-0.8"" " & vbLf
  s = s & "     .RLine ""-delay"", ""0"" " & vbLf
  s = s & "     .RLine ""0"", ""-0.8"" " & vbLf
  s = s & "     .RLine ""delay"", ""0"" " & vbLf
  s = s & "     .LineTo ""0"", ""-half_wl+length/2-insert"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve polygon: curve1:polygon1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""-half_wl"", ""0"" " & vbLf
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
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""-half_wl"", ""0"" " & vbLf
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
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_2"", ""substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_2, substrate:solid1", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_1_1"", ""substrate:solid1_1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_1_1, substrate:solid1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_1", s
  s = ""
  s = s & "Port.Delete ""1"" " & vbLf
  s = s & "Port.Delete ""2""" & vbLf
  AddToHistory "delete ports", s
  s = ""
  s = s & "Solid.Delete ""top:solid3""" & vbLf
  AddToHistory "delete shape: top:solid3", s
  s = ""
  s = s & "Solid.Delete ""top:solid3_1""" & vbLf
  AddToHistory "delete shape: top:solid3_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:polygon1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Transform ""Curve"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: mirror curve1:polygon1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:polygon1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_50ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid5", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:polygon1_1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_50ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid6", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-half_wl"" " & vbLf
  s = s & "     .Y1 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .X2 ""half_wl+half_wl"" " & vbLf
  s = s & "     .Y2 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid7"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_50ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid7", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""half_wl/2"" " & vbLf
  s = s & "     .Y1 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .X2 ""half_wl/2"" " & vbLf
  s = s & "     .Y2 ""-S_y/2-half_wl"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid8"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""Wantenna"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid8", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid5"", ""2"", ""3""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""2""" & vbLf
  AddToHistory "chamfer edges of: top:solid5", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid5"", ""12"", ""10""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""5""" & vbLf
  AddToHistory "chamfer edges of: top:solid5", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid5"", ""24"", ""18""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""9""" & vbLf
  AddToHistory "chamfer edges of: top:solid5", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid5"", ""27"", ""20""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""10""" & vbLf
  AddToHistory "chamfer edges of: top:solid5", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid6"", ""9"", ""8""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""4""" & vbLf
  AddToHistory "chamfer edges of: top:solid6", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid6"", ""21"", ""16""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""8""" & vbLf
  AddToHistory "chamfer edges of: top:solid6", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid6"", ""30"", ""22""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""11""" & vbLf
  AddToHistory "chamfer edges of: top:solid6", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid6"", ""6"", ""6""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""3""" & vbLf
  AddToHistory "chamfer edges of: top:solid6", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .X2 ""qw25"" " & vbLf
  s = s & "     .Y2 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid9"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_25ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid9", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid9"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid9", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""half_wl/2"" " & vbLf
  s = s & "     .Y1 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .X2 ""half_wl/2"" " & vbLf
  s = s & "     .Y2 ""-half_wl/2-0.6-qw35"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid10"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_35ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid10", s
  s = ""
  s = s & "Pick.PickFaceFromId ""top:solid8"", ""2""" & vbLf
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
  s = s & "     .Xrange ""2.965"", ""3.285"" " & vbLf
  s = s & "     .Yrange ""-11.25"", ""-11.25"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""W_50ohm*8"", ""W_50ohm*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""S_thick"", ""S_thick*8"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""width"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:width", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""-half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""-half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_3"", ""substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_3, substrate:solid1", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_1_2"", ""substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_1_2, substrate:solid1", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_2_1"", ""substrate:solid1_2""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_2_1, substrate:solid1_2", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_1_1_1"", ""substrate:solid1_2""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_1_1_1, substrate:solid1_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_4"", ""substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_4, substrate:solid1", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_4"", ""substrate:solid1_1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_4, substrate:solid1_1", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_2_2"", ""substrate:solid1_2""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_2_2, substrate:solid1_2", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_2_2"", ""substrate:solid1_1_1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_2_2, substrate:solid1_1_1", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_3_1"", ""substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_3_1, substrate:solid1", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_2_1_1"", ""substrate:solid1_2""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_2_1_1, substrate:solid1_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4"" " & vbLf
  s = s & "     .Vector ""-half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid4", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_2"" " & vbLf
  s = s & "     .Vector ""-half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid4_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid5"" " & vbLf
  s = s & "     .Vector ""-half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid5", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid4_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1_1"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid4_1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid6"" " & vbLf
  s = s & "     .Vector ""half_wl"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid6", s
  s = ""
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_1""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_1", s
  s = ""
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_1_1""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_1_1", s
  s = ""
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_1_1_1", s
  s = ""
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_1_2""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_1_2", s
  s = ""
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_2""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_2", s
  s = ""
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_2_1""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_2_1", s
  s = ""
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_3""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_3", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_2_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_2_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_3""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_3", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_3""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_3", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_3_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_3_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_4""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_4", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-half_wl"" " & vbLf
  s = s & "     .Y1 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .X2 ""-half_wl+qw35"" " & vbLf
  s = s & "     .Y2 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line2"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .X2 ""-qw35"" " & vbLf
  s = s & "     .Y2 ""-half_wl/2-0.6"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line2", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid11"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line2"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_35ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid11", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid12"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_35ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid12", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid11"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid11", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid12"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid12", s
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
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""-half_wl*2"", ""0"" " & vbLf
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
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""-half_wl*2"", ""0"" " & vbLf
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
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "Solid.Insert ""substrate:solid1_1"", ""substrate:solid1""" & vbLf
  AddToHistory "boolean insert shapes: substrate:solid1_1, substrate:solid1", s
  s = ""
  s = s & "Component.New ""top1""" & vbLf
  AddToHistory "new component: top1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid10"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid10", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid11"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid11", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid11_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid11_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid12"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid12", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid12_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid12_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1_1_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_1_1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1_2"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_1_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_2"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_2_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_2_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_3"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid4_3", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid5"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid5", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid5_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid5_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid6"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid6", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid6_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid6_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid7"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid7", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid9"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid9", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid9_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""-half_wl-length/2"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination ""top1"" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid9_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top1"" " & vbLf
  s = s & "     .Vector ""0"", ""-half_wl+length"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top1", s
  s = ""
  s = s & "Solid.Delete ""top:solid8""" & vbLf
  AddToHistory "delete shape: top:solid8", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""-half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""-half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top"" " & vbLf
  s = s & "     .Vector ""-half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top1"" " & vbLf
  s = s & "     .Vector ""-half_wl/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""0.6"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""0.6"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top"" " & vbLf
  s = s & "     .Vector ""0"", ""0.6"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top1"" " & vbLf
  s = s & "     .Vector ""0"", ""0.6"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""half_wl/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate ground", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""substrate"" " & vbLf
  s = s & "     .Vector ""0"", ""half_wl/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate substrate", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top"" " & vbLf
  s = s & "     .Vector ""0"", ""half_wl/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top1"" " & vbLf
  s = s & "     .Vector ""0"", ""half_wl/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""0.0"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""-half_wl*2+length/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line2"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""(-half_wl*2+length/2)/2+0.4"" " & vbLf
  s = s & "     .X2 ""half_wl*3/2+S_x/2"" " & vbLf
  s = s & "     .Y2 ""(-half_wl*2+length/2)/2+0.4"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line2", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid13"" " & vbLf
  s = s & "     .Component ""top1"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_50ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top1:solid13", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid14"" " & vbLf
  s = s & "     .Component ""top1"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line2"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_50ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top1:solid14", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""(-half_wl*2+length/2)/2+0.4"" " & vbLf
  s = s & "     .X2 ""qw35"" " & vbLf
  s = s & "     .Y2 ""(-half_wl*2+length/2)/2+0.4"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid15"" " & vbLf
  s = s & "     .Component ""top1"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_35ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top1:solid15", s
  s = ""
  s = s & "Pick.PickFaceFromId ""top1:solid14"", ""2""" & vbLf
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
  s = s & "     .Xrange ""14.15"", ""14.15"" " & vbLf
  s = s & "     .Yrange ""-5.665"", ""-5.345"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""W_50ohm*8"", ""W_50ohm*8"" " & vbLf
  s = s & "     .ZrangeAdd ""S_thick"", ""S_thick*8"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "With Polygon " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""polygon1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Point ""0"", ""0"" " & vbLf
  s = s & "     .LineTo ""0"", ""(-half_wl*2+length/2)/2-0.2"" " & vbLf
  s = s & "     .RLine ""-delay1"", ""0"" " & vbLf
  s = s & "     .RLine ""0"", ""-0.7"" " & vbLf
  s = s & "     .RLine ""delay1"", ""0"" " & vbLf
  s = s & "     .LineTo ""0"", ""-half_wl*2+length/2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve polygon: curve1:polygon1", s
  s = ""
  s = s & "Solid.Delete ""top1:solid13""" & vbLf
  AddToHistory "delete shape: top1:solid13", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid16"" " & vbLf
  s = s & "     .Component ""top1"" " & vbLf
  s = s & "     .Material ""Copper (pure)"" " & vbLf
  s = s & "     .Curve ""curve1:polygon1"" " & vbLf
  s = s & "     .Thickness ""M_thick"" " & vbLf
  s = s & "     .Width ""W_50ohm"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top1:solid16", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top1:solid16"", ""2"", ""3""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""2""" & vbLf
  AddToHistory "chamfer edges of: top1:solid16", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top1:solid16"", ""12"", ""10""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""5""" & vbLf
  AddToHistory "chamfer edges of: top1:solid16", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top1:solid16"", ""24"", ""18""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""9""" & vbLf
  AddToHistory "chamfer edges of: top1:solid16", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top1:solid16"", ""27"", ""20""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""edge"", ""45"", ""False"", ""10""" & vbLf
  AddToHistory "chamfer edges of: top1:solid16", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""qw25"", ""1.4"", ""1.7"", ""8"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:qw25", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""qw35"", ""1.4"", ""1.7"", ""8"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:qw35", s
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
  s = s & "     .SetFrequency ""24"" " & vbLf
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
  s = s & "Solid.Add ""substrate:solid1"", ""substrate:solid1_1""" & vbLf
  AddToHistory "boolean add shapes: substrate:solid1, substrate:solid1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1"" " & vbLf
  s = s & "" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""24""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & ".AutoNormImpedance ""True""" & vbLf
  s = s & ".NormingImpedance ""50""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: S-parameters normalized to fixed 50 Ohm", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=23.713)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.713""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.713", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=23.818)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.818""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.818", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=23.923)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.923""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.923", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.028)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.028""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.028", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.134)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.134""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.134", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.239)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.239""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.239", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.344)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.344""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.344", s
  Plot.ZoomToStructure
End Sub
