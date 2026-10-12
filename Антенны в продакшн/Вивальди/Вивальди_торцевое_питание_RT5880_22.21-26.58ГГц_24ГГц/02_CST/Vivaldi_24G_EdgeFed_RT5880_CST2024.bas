' Vivaldi_24G_EdgeFed_RT5880 — Vivaldi Antenna/24G_Vivaldi_EdgeFed_RT5880.cst
' Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)
' CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "Dc", "1.599"
  StoreParameter "Ft", "180"
  StoreParameter "Lf", "19"
  StoreParameter "Lmc", "1.599"
  StoreParameter "Lmt", "4.152"
  StoreParameter "Ls", "0.2868"
  StoreParameter "MT", "0.035"
  StoreParameter "Rs", "1.316"
  StoreParameter "Smc", "0.1434"
  StoreParameter "T", "0.254"
  StoreParameter "Wmc", "0.2868"
  StoreParameter "Wmt", "0.7"
  StoreParameter "Ws", "0.2"
  StoreParameter "m", "0.2"
  StoreParameter "x", "13"
  StoreParameter "y", "25."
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
  s = s & "Solver.FrequencyRange ""4"", ""7""" & vbLf
  s = s & "Dim sDefineAt As String" & vbLf
  s = s & "sDefineAt = ""4;5.58;7""" & vbLf
  s = s & "Dim sDefineAtName As String" & vbLf
  s = s & "sDefineAtName = ""4;5.58;7""" & vbLf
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
  s = s & "Component.New ""sub""" & vbLf
  AddToHistory "new component: sub", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Component ""sub"" " & vbLf
  s = s & "     .Material ""FR-4 (lossy)"" " & vbLf
  s = s & "     .Xrange ""-x/2"", ""x/2"" " & vbLf
  s = s & "     .Yrange ""0"", ""y"" " & vbLf
  s = s & "     .Zrange ""-T"", ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: sub:sub", s
  s = ""
  s = s & "With AnalyticalCurve" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""analytical1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .LawX ""exp(Ft*t/1000)*m+(1-m)"" " & vbLf
  s = s & "     .LawY ""t"" " & vbLf
  s = s & "     .LawZ ""0"" " & vbLf
  s = s & "     .ParameterRange ""0"", ""Lf"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve analytical: curve1:analytical1", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:analytical1"" " & vbLf
  s = s & "     .Vector ""-1"", ""y-Lf"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Curve"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: translate curve1:analytical1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""y-Lf"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""y-Lf-Ls-Dc/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:analytical1"" " & vbLf
  s = s & "     .Vector ""Ws/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Curve"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: translate curve1:analytical1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:line1"" " & vbLf
  s = s & "     .Vector ""Ws/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Curve"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: translate curve1:line1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:analytical1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Transform ""Curve"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: mirror curve1:analytical1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:line1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Transform ""Curve"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: mirror curve1:line1", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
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
  s = s & ".DispersiveFittingSchemeEps ""1st Order"" " & vbLf
  s = s & ".DispersiveFittingSchemeMue ""1st Order"" " & vbLf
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
  s = s & "Component.New ""metal""" & vbLf
  AddToHistory "new component: metal", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-x/2"", ""x/2"" " & vbLf
  s = s & "     .Yrange ""0"", ""y"" " & vbLf
  s = s & "     .Zrange ""0"", ""MT"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: metal:top", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line2"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""exp(Ft*Lf/1000)*m+1-m-1+Ws/2"" " & vbLf
  s = s & "     .Y1 ""y"" " & vbLf
  s = s & "     .X2 ""-exp(Ft*Lf/1000)*m-(1-m)+1-Ws/2"" " & vbLf
  s = s & "     .Y2 ""y"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line2", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line3"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""Ws/2"" " & vbLf
  s = s & "     .Y1 ""y-Lf-Ls-Dc/2"" " & vbLf
  s = s & "     .X2 ""-Ws/2"" " & vbLf
  s = s & "     .Y2 ""y-Lf-Ls-Dc/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line3", s
  s = ""
  s = s & "With ExtrudeCurve" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Thickness ""Mt"" " & vbLf
  s = s & "     .Twistangle ""0.0"" " & vbLf
  s = s & "     .Taperangle ""0.0"" " & vbLf
  s = s & "     .Curve ""curve1:analytical1"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrudeprofile: metal:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Subtract ""metal:top"", ""metal:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean subtract shapes: metal:top, metal:solid1", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .OuterRadius ""Dc/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""0"", ""MT"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""y-Lf-Ls-Dc/2"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: metal:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Subtract ""metal:top"", ""metal:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean subtract shapes: metal:top, metal:solid1", s
  s = ""
  s = s & "With Arc" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""arc1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .Orientation ""CounterClockwise"" " & vbLf
  s = s & "     .XCenter ""0"" " & vbLf
  s = s & "     .YCenter ""0"" " & vbLf
  s = s & "     .X1 ""Rs"" " & vbLf
  s = s & "     .Y1 ""0"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""0.0"" " & vbLf
  s = s & "     .Angle ""80"" " & vbLf
  s = s & "     .UseAngle ""True"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve arc: curve1:arc1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""Rs"" " & vbLf
  s = s & "     .Y1 ""0.0"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""0.0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line2"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""Rs*sin(10/180*pi)"" " & vbLf
  s = s & "     .Y1 ""Rs*cos(10/180*pi)"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""0.0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line2", s
  s = ""
  s = s & "With ExtrudeCurve" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Thickness ""-MT"" " & vbLf
  s = s & "     .Twistangle ""0.0"" " & vbLf
  s = s & "     .Taperangle ""0.0"" " & vbLf
  s = s & "     .Curve ""curve1:arc1"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrudeprofile: metal:solid1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""metal:solid1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror metal:solid1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""metal:solid1"" " & vbLf
  s = s & "     .Vector ""-Ws/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate metal:solid1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""metal:solid1"" " & vbLf
  s = s & "     .Vector ""0"", ""y-Lf-Ls+Smc"", ""-T"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate metal:solid1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-Ws/2"" " & vbLf
  s = s & "     .Y1 ""y-Lf-Ls+Smc"" " & vbLf
  s = s & "     .X2 ""-Ws/2+Lmc-Wmc/2"" " & vbLf
  s = s & "     .Y2 ""y-Lf-Ls+Smc"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:line1"" " & vbLf
  s = s & "     .Vector ""0"", ""Wmc/2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Curve"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: translate curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""-MT"" " & vbLf
  s = s & "     .Width ""Wmc"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: metal:solid2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""metal:solid2"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""-T"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate metal:solid2", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid1"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid2"", ""4""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Loft " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Tangency ""0.0"" " & vbLf
  s = s & "     .CreateNew " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define loft: metal:solid3", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-Ws/2+Lmc+Lmt"" " & vbLf
  s = s & "     .Y1 ""y-Lf-Ls+Ws/2+Smc"" " & vbLf
  s = s & "     .X2 ""x/2"" " & vbLf
  s = s & "     .Y2 ""y-Lf-Ls+Ws/2+Smc"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""-MT"" " & vbLf
  s = s & "     .Width ""Wmt"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: metal:solid4", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""metal:solid4"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""-T"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate metal:solid4", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid2"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid4"", ""4""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Loft " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Tangency ""0.0"" " & vbLf
  s = s & "     .CreateNew " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define loft: metal:solid5", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid4"", ""2""" & vbLf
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
  s = s & "     .Xrange ""26.5"", ""26.5"" " & vbLf
  s = s & "     .Yrange ""19.5125"", ""22.5495"" " & vbLf
  s = s & "     .Zrange ""-1.6098"", ""-1.5748"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""Wmt*4"", ""Wmt*4"" " & vbLf
  s = s & "     .ZrangeAdd ""T*8"", ""T"" " & vbLf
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
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""FR-4 (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .MaterialUnit ""Frequency"", ""GHz""" & vbLf
  s = s & "     .MaterialUnit ""Geometry"", ""mm""" & vbLf
  s = s & "     .MaterialUnit ""Time"", ""s""" & vbLf
  s = s & "     .MaterialUnit ""Temperature"", ""Kelvin""" & vbLf
  s = s & "     .Epsilon ""4.3""" & vbLf
  s = s & "     .Mue ""1.0""" & vbLf
  s = s & "     .Sigma ""0.0""" & vbLf
  s = s & "     .TanD ""0.025""" & vbLf
  s = s & "     .TanDFreq ""10.0""" & vbLf
  s = s & "     .TanDGiven ""True""" & vbLf
  s = s & "     .TanDModel ""ConstTanD""" & vbLf
  s = s & "     .EnableUserConstTanDModelOrderEps ""True""" & vbLf
  s = s & "     .ConstTanDModelOrderEps ""1""" & vbLf
  s = s & "     .SetElParametricConductivity ""False""" & vbLf
  s = s & "     .ReferenceCoordSystem ""Global""" & vbLf
  s = s & "     .CoordSystemType ""Cartesian""" & vbLf
  s = s & "     .SigmaM ""0.0""" & vbLf
  s = s & "     .TanDM ""0.0""" & vbLf
  s = s & "     .TanDMFreq ""0.0""" & vbLf
  s = s & "     .TanDMGiven ""False""" & vbLf
  s = s & "     .TanDMModel ""ConstTanD""" & vbLf
  s = s & "     .EnableUserConstTanDModelOrderMue ""True""" & vbLf
  s = s & "     .ConstTanDModelOrderMue ""1""" & vbLf
  s = s & "     .SetMagParametricConductivity ""False""" & vbLf
  s = s & "     .DispModelEps ""None""" & vbLf
  s = s & "     .DispModelMue ""None""" & vbLf
  s = s & "     .DispersiveFittingSchemeEps ""1st Order""" & vbLf
  s = s & "     .DispersiveFittingSchemeMue ""1st Order""" & vbLf
  s = s & "     .UseGeneralDispersionEps ""False""" & vbLf
  s = s & "     .UseGeneralDispersionMue ""False""" & vbLf
  s = s & "     .NLAnisotropy ""False""" & vbLf
  s = s & "     .NLAStackingFactor ""1""" & vbLf
  s = s & "     .NLADirectionX ""1""" & vbLf
  s = s & "     .NLADirectionY ""0""" & vbLf
  s = s & "     .NLADirectionZ ""0""" & vbLf
  s = s & "     .Rho ""0.0""" & vbLf
  s = s & "     .ThermalType ""Normal""" & vbLf
  s = s & "     .ThermalConductivity ""0.3""" & vbLf
  s = s & "     .HeatCapacity ""0""" & vbLf
  s = s & "     .MetabolicRate ""0""" & vbLf
  s = s & "     .BloodFlow ""0""" & vbLf
  s = s & "     .VoxelConvection ""0""" & vbLf
  s = s & "     .MechanicsType ""Unused""" & vbLf
  s = s & "     .Colour ""0.94"", ""0.82"", ""0.76"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: FR-4 (lossy)", s
  s = ""
  s = s & "Plot.DrawWorkplane ""false""" & vbLf
  AddToHistory "switch working plane", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Solver.FrequencyRange ""20"", ""30""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "Monitor.Delete ""e-field (f=4)"" " & vbLf
  s = s & "Monitor.Delete ""e-field (f=5.58)"" " & vbLf
  s = s & "Monitor.Delete ""e-field (f=7)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=4)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=5.58)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=7)"" " & vbLf
  s = s & "Monitor.Delete ""h-field (f=4)"" " & vbLf
  s = s & "Monitor.Delete ""h-field (f=5.58)"" " & vbLf
  s = s & "Monitor.Delete ""h-field (f=7)""" & vbLf
  AddToHistory "delete monitors", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""e-field (f=24)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Efield"" " & vbLf
  s = s & "     .Frequency ""24"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-8.24792458"",  ""8.24792458"",  ""-2.99792458"",  ""22.99792458"",  ""-5.31892458"",  ""3.03292458"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: e-field (f=24)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""h-field (f=24)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Hfield"" " & vbLf
  s = s & "     .Frequency ""24"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-8.24792458"",  ""8.24792458"",  ""-2.99792458"",  ""22.99792458"",  ""-5.31892458"",  ""3.03292458"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: h-field (f=24)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=24)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .Frequency ""24"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-8.24792458"",  ""8.24792458"",  ""-2.99792458"",  ""22.99792458"",  ""-5.31892458"",  ""3.03292458"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=24)", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Rogers RO4450B (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""3.3"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""0.0"" " & vbLf
  s = s & ".TanD ""0.004"" " & vbLf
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
  s = s & ".ThermalConductivity ""0.6"" " & vbLf
  s = s & ".SetActiveMaterial ""all"" " & vbLf
  s = s & ".Colour ""0.94"", ""0.82"", ""0.76"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Rogers RO4450B (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""sub:sub"", ""Rogers RO4450B (lossy)""" & vbLf
  AddToHistory "change material: sub:sub to: Rogers RO4450B (lossy)", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Rogers RT5880 (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""2.2"" " & vbLf
  s = s & ".Mue ""1.0"" " & vbLf
  s = s & ".Kappa ""0.0"" " & vbLf
  s = s & ".TanD ""0.0009"" " & vbLf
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
  s = s & ".ThermalConductivity ""0.20"" " & vbLf
  s = s & ".SetActiveMaterial ""all"" " & vbLf
  s = s & ".Colour ""0.94"", ""0.82"", ""0.76"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Rogers RT5880 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""sub:sub"", ""Rogers RT5880 (lossy)""" & vbLf
  AddToHistory "change material: sub:sub to: Rogers RT5880 (lossy)", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-Ws/2+Lmc"" " & vbLf
  s = s & "     .Y1 ""y-Ls-Lf+Smc-Lmt"" " & vbLf
  s = s & "     .X2 ""-Ws/2+Lmc"" " & vbLf
  s = s & "     .Y2 ""0.0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""-MT"" " & vbLf
  s = s & "     .Width ""Wmt"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: metal:solid6", s
  s = ""
  s = s & "Solid.Delete ""metal:solid5""" & vbLf
  AddToHistory "delete shape: metal:solid5", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid2"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid7"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Mode ""Picks"" " & vbLf
  s = s & "     .Height ""Wmc"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude: metal:solid7", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""metal:solid6"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""-T"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate metal:solid6", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid7"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid6"", ""4""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Loft " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid8"" " & vbLf
  s = s & "     .Component ""metal"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Tangency ""0.0"" " & vbLf
  s = s & "     .CreateNew " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define loft: metal:solid8", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "Solid.Delete ""metal:solid4""" & vbLf
  AddToHistory "delete shape: metal:solid4", s
  s = ""
  s = s & "Pick.PickFaceFromId ""metal:solid6"", ""2""" & vbLf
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
  s = s & "     .Xrange ""1.149"", ""1.849"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.289"", ""-0.254"" " & vbLf
  s = s & "     .XrangeAdd ""Wmc*8"", ""Wmc*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""T*8"", ""T"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""metal:solid7"", ""8"", ""5""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""0.2"", ""45"", ""False"", ""3""" & vbLf
  AddToHistory "chamfer edges of: metal:solid7", s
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
  s = s & "End With " & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""25""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=22.214)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""22.214""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 22.214", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=22.941)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""22.941""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 22.941", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=23.668)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.668""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.668", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.395)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.395""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.395", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=25.122)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""25.122""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 25.122", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=25.849)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""25.849""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 25.849", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=26.576)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""26.576""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 26.576", s
  Plot.ZoomToStructure
End Sub
