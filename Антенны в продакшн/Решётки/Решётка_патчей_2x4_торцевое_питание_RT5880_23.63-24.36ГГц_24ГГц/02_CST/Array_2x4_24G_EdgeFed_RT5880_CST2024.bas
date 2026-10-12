' Array_2x4_24G_EdgeFed_RT5880 — Patch Antenna/24G_2x4Patch_EdgeFed_RT5880.cst
' Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)
' CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "L1", "2"
  StoreParameter "MT", "0.035"
  StoreParameter "Mw35", "1.27"
  StoreParameter "Mw40", "1."
  StoreParameter "Mw45", "0.8"
  StoreParameter "Mw50", "0.7"
  StoreParameter "Mw57", "0.58"
  StoreParameter "Mw70", "0.4"
  StoreParameter "Mw81", "0.3"
  StoreParameter "Sl", "1"
  StoreParameter "Sw", "2"
  StoreParameter "Sx", "9.2"
  StoreParameter "Sy", "9.2"
  StoreParameter "T", "0.254"
  StoreParameter "depth", "0.8"
  StoreParameter "l", "3.93"
  StoreParameter "p", "6"
  StoreParameter "qw", "2.3"
  StoreParameter "qw1_3", "1.82"
  StoreParameter "qw2", "2.3"
  StoreParameter "r", "3*qw/3.14"
  StoreParameter "w", "5.4"
  StoreParameter "x", "20"
  StoreParameter "y", "20"
  s = ""
  s = s & "' Template for Antenna in Free Space" & vbLf
  s = s & "' ==================================" & vbLf
  s = s & "' (CSTxMWSxONLY)" & vbLf
  s = s & "' draw the bounding box" & vbLf
  s = s & "Plot.DrawBox True" & vbLf
  s = s & "' set units to mm, ghz" & vbLf
  s = s & "With Units " & vbLf
  s = s & "     .Geometry ""mm"" " & vbLf
  s = s & "     .Frequency ""ghz"" " & vbLf
  s = s & "     .Time ""ns"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "' set background material to vacuum" & vbLf
  s = s & "With Background " & vbLf
  s = s & "     .Type ""Normal"" " & vbLf
  s = s & "     .Epsilon ""1.0"" " & vbLf
  s = s & "     .Mue ""1.0"" " & vbLf
  s = s & "     .XminSpace ""0.0"" " & vbLf
  s = s & "     .XmaxSpace ""0.0"" " & vbLf
  s = s & "     .YminSpace ""0.0"" " & vbLf
  s = s & "     .YmaxSpace ""0.0"" " & vbLf
  s = s & "     .ZminSpace ""0.0"" " & vbLf
  s = s & "     .ZmaxSpace ""0.0"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "' set boundary conditions to open" & vbLf
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open"" " & vbLf
  s = s & "     .Xmax ""expanded open"" " & vbLf
  s = s & "     .Ymin ""expanded open"" " & vbLf
  s = s & "     .Ymax ""expanded open"" " & vbLf
  s = s & "     .Zmin ""expanded open"" " & vbLf
  s = s & "     .Zmax ""expanded open"" " & vbLf
  s = s & "     .Xsymmetry ""none"" " & vbLf
  s = s & "     .Ysymmetry ""none"" " & vbLf
  s = s & "     .Zsymmetry ""none"" " & vbLf
  s = s & "End With" & vbLf
  s = s & "' optimize mesh settings for planar structures" & vbLf
  s = s & "With Mesh " & vbLf
  s = s & "     .MergeThinPECLayerFixpoints ""True"" " & vbLf
  s = s & "     .RatioLimit ""20"" " & vbLf
  s = s & "     .AutomeshRefineAtPecLines ""True"", ""6""" & vbLf
  s = s & "     .FPBAAvoidNonRegUnite ""True"" " & vbLf
  s = s & "     .ConsiderSpaceForLowerMeshLimit ""False"" " & vbLf
  s = s & "     .MinimumStepNumber ""5"" " & vbLf
  s = s & "     .AnisotropicCurvatureRefinement ""True""" & vbLf
  s = s & "     .AnisotropicCurvatureRefinementFSM ""True""" & vbLf
  s = s & "End With " & vbLf
  s = s & "MeshSettings.SetMeshType ""HexTLM"" " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "' change mesh adaption scheme to energy " & vbLf
  s = s & "' 		(planar structures tend to store high energy " & vbLf
  s = s & "'     	 locally at edges rather than globally in volume)" & vbLf
  s = s & "MeshAdaption3D.SetAdaptionStrategy ""Energy"" " & vbLf
  s = s & "' switch on FD-TET setting for accurate farfields" & vbLf
  s = s & "FDSolver.ExtrudeOpenBC ""True""" & vbLf
  AddToHistory "use template: Antenna (Planar)", s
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
  s = s & "Component.New ""sub""" & vbLf
  AddToHistory "new component: sub", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""sub"" " & vbLf
  s = s & "     .Material ""Rogers RT5880 (lossy)"" " & vbLf
  s = s & "     .Xrange ""-x/2"", ""x/2"" " & vbLf
  s = s & "     .Yrange ""-y/2"", ""y/2"" " & vbLf
  s = s & "     .Zrange ""0"", ""T"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: sub:solid1", s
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
  s = s & "Component.New ""ground""" & vbLf
  AddToHistory "new component: ground", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""ground"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-x/2"", ""x/2"" " & vbLf
  s = s & "     .Yrange ""-y/2"", ""y/2"" " & vbLf
  s = s & "     .Zrange ""-MT"", ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: ground:solid2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""-T"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""-T"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "Solver.FrequencyRange ""20"", ""30""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With Background " & vbLf
  s = s & "     .ResetBackground " & vbLf
  s = s & "     .XminSpace ""0.0"" " & vbLf
  s = s & "     .XmaxSpace ""0.0"" " & vbLf
  s = s & "     .YminSpace ""0.0"" " & vbLf
  s = s & "     .YmaxSpace ""0.0"" " & vbLf
  s = s & "     .ZminSpace ""0.0"" " & vbLf
  s = s & "     .ZmaxSpace ""0.0"" " & vbLf
  s = s & "     .ApplyInAllDirections ""False"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .SetMaterialUnit ""Hz"", ""m""" & vbLf
  s = s & "     .Epsilon ""1.0""" & vbLf
  s = s & "     .Mue ""1.0""" & vbLf
  s = s & "     .ThinPanel ""False""" & vbLf
  s = s & "     .Thickness ""0""" & vbLf
  s = s & "     .Kappa ""0.0""" & vbLf
  s = s & "     .TanD ""0.0""" & vbLf
  s = s & "     .TanDFreq ""0.0""" & vbLf
  s = s & "     .TanDGiven ""False""" & vbLf
  s = s & "     .TanDModel ""ConstKappa""" & vbLf
  s = s & "     .ConstTanDModelOrderEps ""1""" & vbLf
  s = s & "     .ReferenceCoordSystem ""Global""" & vbLf
  s = s & "     .CoordSystemType ""Cartesian""" & vbLf
  s = s & "     .KappaM ""0""" & vbLf
  s = s & "     .TanDM ""0.0""" & vbLf
  s = s & "     .TanDMFreq ""0.0""" & vbLf
  s = s & "     .TanDMGiven ""False""" & vbLf
  s = s & "     .TanDMModel ""ConstKappa""" & vbLf
  s = s & "     .ConstTanDModelOrderMue ""1""" & vbLf
  s = s & "     .DispModelEps  ""None""" & vbLf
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
  s = s & "     .ThermalConductivity ""0.0""" & vbLf
  s = s & "     .HeatCapacity ""0.0""" & vbLf
  s = s & "     .MetabolicRate ""0""" & vbLf
  s = s & "     .BloodFlow ""0""" & vbLf
  s = s & "     .VoxelConvection ""0""" & vbLf
  s = s & "     .MechanicsType ""Unused""" & vbLf
  s = s & "     .Colour ""0.6"", ""0.6"", ""0.6"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .ChangeBackgroundMaterial" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define background", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""e-field (f=24)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Efield"" " & vbLf
  s = s & "     .Frequency ""24"" " & vbLf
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
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: h-field (f=24)", s
  s = ""
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""Version"", 0%" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Mesh " & vbLf
  s = s & "     .UseRatioLimit ""True"" " & vbLf
  s = s & "     .RatioLimit ""20"" " & vbLf
  s = s & "     .LinesPerWavelength ""10"" " & vbLf
  s = s & "     .MinimumStepNumber ""5"" " & vbLf
  s = s & "     .Automesh ""True"" " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""1""" & vbLf
  s = s & "     .StimulationMode ""1""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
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
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Material.SetUnitInMaterial ""$CoilMaterial$"", ""GHz"", ""mm""" & vbLf
  AddToHistory "set units in materials", s
  s = ""
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Tet""" & vbLf
  s = s & "     .Set ""Version"", 0%" & vbLf
  s = s & "     .SetMeshType ""Srf""" & vbLf
  s = s & "     .Set ""Version"", 0%" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Tet"" " & vbLf
  s = s & "     .Set ""CellsPerWavelengthPolicy"", ""cellsperwavelength"" " & vbLf
  s = s & "     .Set ""CurvatureOrderPolicy"", ""off"" " & vbLf
  s = s & "     .SetMeshType ""Plane"" " & vbLf
  s = s & "     .Set ""CurvatureOrderPolicy"", ""off"" " & vbLf
  s = s & "End With " & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "    .SetMeshType ""Hex""" & vbLf
  s = s & "    .Set ""PlaneMergeVersion"", 0" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (for backward compatibility)", s
  s = ""
  s = s & "ChangeSolverType ""HF Time Domain""" & vbLf
  AddToHistory "change solver type", s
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
  s = s & "     .Set ""EdgeRefinementRatio"", ""2"" " & vbLf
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
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""1""" & vbLf
  s = s & "     .StimulationMode ""1""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .CalculateModesOnly ""False""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "Component.New ""top""" & vbLf
  AddToHistory "new component: top", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-w/2"", ""w/2"" " & vbLf
  s = s & "     .Yrange ""-l/2"", ""l/2"" " & vbLf
  s = s & "     .Zrange ""0"", ""MT"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: top:solid3", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-Mw81/2-0.4"", ""Mw81/2+0.4"" " & vbLf
  s = s & "     .Yrange ""-l/2"", ""-l/2+depth"" " & vbLf
  s = s & "     .Zrange ""0"", ""MT"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: top:solid4", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Subtract ""top:solid3"", ""top:solid4"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean subtract shapes: top:solid3, top:solid4", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Xrange ""-Mw81/2"", ""Mw81/2"" " & vbLf
  s = s & "     .Yrange ""-l/2-L1-1.2+Mw81/2"", ""-l/2+depth"" " & vbLf
  s = s & "     .Zrange ""0"", ""MT"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: top:solid4", s
  s = ""
  s = s & "Pick.PickFaceFromId ""top:solid4"", ""3""" & vbLf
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
  s = s & "     .Xrange ""-0.1"", ""0.1"" " & vbLf
  s = s & "     .Yrange ""-10"", ""-10"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""Mw81*8"", ""Mw81*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""T"", ""T*8"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=24)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .Frequency ""24"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .SetSubvolume  ""-12.99792458"",  ""12.99792458"",  ""-12.99792458"",  ""12.99792458"",  ""-3.28692458"",  ""5.06492458"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=24)", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""1""" & vbLf
  s = s & "     .StimulationMode ""1""" & vbLf
  s = s & "     .SteadyStateLimit ""-30.0""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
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
  s = s & "     .Set ""StepsPerBoxNear"", ""5"" " & vbLf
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
  s = s & "     .Set ""EdgeRefinementRatio"", ""2"" " & vbLf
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
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""0"", ""1"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid3", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-Sy"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top:solid3_1", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""-Sy"", ""0"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""0"", ""-Sy"", ""0"" " & vbLf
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
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1, sub:solid1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1"" " & vbLf
  s = s & "     .X2 ""qw"" " & vbLf
  s = s & "     .Y2 ""-l/2-L1"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw57"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid5", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""qw1_3"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1"" " & vbLf
  s = s & "     .X2 ""Sx-qw1_3"" " & vbLf
  s = s & "     .Y2 ""-l/2-L1"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw81"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid6", s
  s = ""
  s = s & "Pick.PickFaceFromId ""top:solid6"", ""2""" & vbLf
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
  s = s & "     .Xrange ""10"", ""10"" " & vbLf
  s = s & "     .Yrange ""-4.1"", ""-3.8"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""Mw81*8"", ""Mw81*8"" " & vbLf
  s = s & "     .ZrangeAdd ""T"", ""T*8"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-Sw"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1"" " & vbLf
  s = s & "     .X2 ""Mw81/2"" " & vbLf
  s = s & "     .Y2 ""-l/2-L1"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""curve1:line1"" " & vbLf
  s = s & "     .Vector ""0"", ""-Sl"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Transform ""Curve"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform curve: translate curve1:line1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line2"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""-Sw"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1"" " & vbLf
  s = s & "     .X2 ""-Sw"" " & vbLf
  s = s & "     .Y2 ""-l/2-L1-Sl"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line2", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid7"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""-MT"" " & vbLf
  s = s & "     .Width ""Mw81"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid7", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid7"" " & vbLf
  s = s & "     .Vector ""0"", ""-1.2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top:solid7", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""0.0"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1-1.2-Sl-Mw81/2"" " & vbLf
  s = s & "     .X2 ""0.0"" " & vbLf
  s = s & "     .Y2 ""-Sy+l/2-depth"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid8"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw81"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid8", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid7"", ""18"", ""14""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""0.3"", ""45"", ""False"", ""7""" & vbLf
  AddToHistory "chamfer edges of: top:solid7", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid7"", ""2"", ""3""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""0.3"", ""45"", ""False"", ""2""" & vbLf
  AddToHistory "chamfer edges of: top:solid7", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid7"", ""9"", ""8""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""0.3"", ""45"", ""False"", ""4""" & vbLf
  AddToHistory "chamfer edges of: top:solid7", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""top:solid7"", ""12"", ""10""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "Solid.ChamferEdge ""0.3"", ""45"", ""False"", ""5""" & vbLf
  AddToHistory "chamfer edges of: top:solid7", s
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
  s = s & "     .Set ""StepsPerBoxNear"", ""5"" " & vbLf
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
  s = s & "     .Set ""EdgeRefinementRatio"", ""2"" " & vbLf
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
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid3", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3_1"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid3_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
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
  s = s & "     .Name ""top:solid5"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid5", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid7"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid7", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid8"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid8", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_2"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_2, sub:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_1"", ""sub:solid1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_1, sub:solid1_1", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""Sx/2"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1"" " & vbLf
  s = s & "     .X2 ""Sx/2"" " & vbLf
  s = s & "     .Y2 ""-l/2-L1+qw2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid9"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw45"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid9", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""Sx/2"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1+qw2"" " & vbLf
  s = s & "     .X2 ""Sx/2"" " & vbLf
  s = s & "     .Y2 ""y/2+p"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid10"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw50"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid10", s
  s = ""
  s = s & "Pick.PickFaceFromId ""top:solid10"", ""2""" & vbLf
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
  s = s & "     .Xrange ""4.65"", ""5.35"" " & vbLf
  s = s & "     .Yrange ""7.5"", ""7.5"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""Mw50*6"", ""Mw50*6"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""T"", ""T*8"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""p"", ""0"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""0"", ""p"", ""0"" " & vbLf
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
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_3"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_3, sub:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_2"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_2, sub:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_2"", ""sub:solid1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_2, sub:solid1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_2_1"", ""sub:solid1_2"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_2_1, sub:solid1_2", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_1_1"", ""sub:solid1_2"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_1_1, sub:solid1_2", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_1_1"", ""sub:solid1_1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_1_1, sub:solid1_1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid3", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3_1"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid3_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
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
  s = s & "     .Name ""top:solid7"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid7", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid8"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid8", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3_1_1"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid3_1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid3_2"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid3_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid4_1"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  s = s & "     .Name ""top:solid7_1"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid7_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid8_1"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate top:solid8_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_4"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_4, sub:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_2"", ""sub:solid1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_2, sub:solid1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_2_2"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_2_2, sub:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_1_1"", ""sub:solid1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_1_1, sub:solid1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_3_1"", ""sub:solid1_3"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_3_1, sub:solid1_3", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_2_1_1"", ""sub:solid1_3"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_2_1_1, sub:solid1_3", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_5"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_5, sub:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_5"", ""sub:solid1_2"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_5, sub:solid1_2", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_3"", ""sub:solid1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_3, sub:solid1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_3"", ""sub:solid1_1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_3, sub:solid1_1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_3_2"", ""sub:solid1_3"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_3_2, sub:solid1_3", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_3_2"", ""sub:solid1_2_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_3_2, sub:solid1_2_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_4_1"", ""sub:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_4_1, sub:solid1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_1_2_1"", ""sub:solid1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_1_2_1, sub:solid1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""sub:solid1_3_1_1"", ""sub:solid1_3"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: sub:solid1_3_1_1, sub:solid1_3", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""2*Sx"" " & vbLf
  s = s & "     .Y1 ""-l/2-L1"" " & vbLf
  s = s & "     .X2 ""Sx+qw"" " & vbLf
  s = s & "     .Y2 ""-l/2-L1"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid11"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw81"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid11", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid11"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid11", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""-Sx/2"", ""0"", ""0"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""-Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top"" " & vbLf
  s = s & "     .Vector ""-Sx/2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top", s
  s = ""
  s = s & "WCS.ActivateWCS ""local""" & vbLf
  AddToHistory "activate local coordinates", s
  s = ""
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "activate global coordinates", s
  s = ""
  s = s & "WCS.ActivateWCS ""local""" & vbLf
  AddToHistory "activate local coordinates", s
  s = ""
  s = s & "WCS.ActivateWCS ""global""" & vbLf
  AddToHistory "activate global coordinates", s
  s = ""
  s = s & "Plot.DrawWorkplane ""true""" & vbLf
  AddToHistory "switch working plane", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ground"" " & vbLf
  s = s & "     .Vector ""0"", ""l/2+L1"", ""0"" " & vbLf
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
  s = s & "     .Name ""sub"" " & vbLf
  s = s & "     .Vector ""0"", ""l/2+L1"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate sub", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top"" " & vbLf
  s = s & "     .Vector ""0"", ""l/2+L1"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top", s
  s = ""
  s = s & "Plot.DrawWorkplane ""false""" & vbLf
  AddToHistory "switch working plane", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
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
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_1_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_1_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_1_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_2_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_2_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_1_3""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_1_3", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_2_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_2_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_2_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_2_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_2_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_2_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_3""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_3", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_3_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_3_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_1_4""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_1_4", s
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
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_1_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_1_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_1_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_2_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_2_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_2_3""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_2_3", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_3""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_3", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_3_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_3_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_3_1_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_3_1_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_3_2""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_3_2", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_4""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_4", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_4_1""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_4_1", s
  s = ""
  s = s & "Solid.Add ""ground:solid2"", ""ground:solid2_5""" & vbLf
  AddToHistory "boolean add shapes: ground:solid2, ground:solid2_5", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_1""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_1", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_1_1""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_1_1", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_1_1_1""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_1_1_1", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_1_2""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_1_2", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_2""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_2", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_2_1""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_2_1", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_2_1_1""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_2_1_1", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_2_2""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_2_2", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_3""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_3", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_3_1""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_3_1", s
  s = ""
  s = s & "Solid.Add ""sub:solid1"", ""sub:solid1_4""" & vbLf
  AddToHistory "boolean add shapes: sub:solid1, sub:solid1_4", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""Sx/2"" " & vbLf
  s = s & "     .Y1 ""0.0"" " & vbLf
  s = s & "     .X2 ""Sx/2+qw"" " & vbLf
  s = s & "     .Y2 ""0.0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid12"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw57"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid12", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid12"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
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
  s = s & "Pick.PickFaceFromId ""top:solid10"", ""2""" & vbLf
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
  s = s & "     .Xrange ""-0.35"", ""0.35"" " & vbLf
  s = s & "     .Yrange ""19.965"", ""19.965"" " & vbLf
  s = s & "     .Zrange ""0"", ""0.035"" " & vbLf
  s = s & "     .XrangeAdd ""Mw50*8"", ""Mw50*8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""T"", ""T*10"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid5"" " & vbLf
  s = s & "     .Vector ""-Sx"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top:solid5", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid5_1"" " & vbLf
  s = s & "     .Vector ""Sx"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate top:solid5_1", s
  s = ""
  s = s & "With Line" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""line1"" " & vbLf
  s = s & "     .Curve ""curve1"" " & vbLf
  s = s & "     .X1 ""Sx/2"" " & vbLf
  s = s & "     .Y1 ""0.0"" " & vbLf
  s = s & "     .X2 ""Sx/2-qw1_3"" " & vbLf
  s = s & "     .Y2 ""0.0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define curve line: curve1:line1", s
  s = ""
  s = s & "With TraceFromCurve " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid13"" " & vbLf
  s = s & "     .Component ""top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Curve ""curve1:line1"" " & vbLf
  s = s & "     .Thickness ""MT"" " & vbLf
  s = s & "     .Width ""Mw40"" " & vbLf
  s = s & "     .RoundStart ""False"" " & vbLf
  s = s & "     .RoundEnd ""False"" " & vbLf
  s = s & "     .GapType ""2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define tracefromcurve: top:solid13", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""top:solid13"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .PlaneNormal ""1"", ""0"", ""0"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Destination """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .Transform ""Shape"", ""Mirror"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: mirror top:solid13", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""0"" " & vbLf
  s = s & "     .Phi ""0"" " & vbLf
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
  s = s & "With ParameterSweep" & vbLf
  s = s & "    .SetSimulationType ""Transient"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set parametersweep options", s
  s = ""
  s = s & "With Solver " & vbLf
  s = s & "     .UseParallelization ""True""" & vbLf
  s = s & "     .MaximumNumberOfThreads ""48""" & vbLf
  s = s & "     .UseDistributedComputing ""False""" & vbLf
  s = s & "     .MaxNumberOfDistributedComputingPorts ""2""" & vbLf
  s = s & "     .DistributeMatrixCalculation ""True""" & vbLf
  s = s & "     .MPIParallelization ""False""" & vbLf
  s = s & "     .HardwareAcceleration ""True""" & vbLf
  s = s & "     .MaximumNumberOfGPUs ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "UseDistributedComputingForParameters ""False"" " & vbLf
  s = s & "MaxNumberOfDistributedComputingParameters ""2"" " & vbLf
  s = s & "UseDistributedComputingMemorySetting ""False"" " & vbLf
  s = s & "MinDistributedComputingMemoryLimit ""0""" & vbLf
  AddToHistory "define time domain solver acceleration", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSequence ""Sequence 1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep sequence: Sequence 1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""Mw40"", ""0.9"", ""1.1"", ""5"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:Mw40", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""qw1_3"", ""2.1"", ""2.5"", ""6"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:qw1_3", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""qw1_3"" " & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""qw1_3"", ""1.9"", ""2.1"", ""6"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:qw1_3", s
  s = ""
  s = s & "With Solver " & vbLf
  s = s & "     .UseParallelization ""True""" & vbLf
  s = s & "     .MaximumNumberOfThreads ""48""" & vbLf
  s = s & "     .UseDistributedComputing ""False""" & vbLf
  s = s & "     .MaxNumberOfDistributedComputingPorts ""2""" & vbLf
  s = s & "     .DistributeMatrixCalculation ""True""" & vbLf
  s = s & "     .MPIParallelization ""False""" & vbLf
  s = s & "     .HardwareAcceleration ""False""" & vbLf
  s = s & "     .MaximumNumberOfGPUs ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "UseDistributedComputingForParameters ""False"" " & vbLf
  s = s & "MaxNumberOfDistributedComputingParameters ""2"" " & vbLf
  s = s & "UseDistributedComputingMemorySetting ""False"" " & vbLf
  s = s & "MinDistributedComputingMemoryLimit ""0""" & vbLf
  AddToHistory "define time domain solver acceleration", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""qw1_3"" " & vbLf
  s = s & "     .AddParameter_Samples ""Sequence 1"", ""qw1_3"", ""1.7"", ""2"", ""6"", ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:qw1_3", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""25""" & vbLf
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
  s = s & ".Name ""farfield (f=23.631)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.631""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.631", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=23.752)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.752""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.752", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=23.873)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.873""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.873", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=23.994)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""23.994""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 23.994", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.115)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.115""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.115", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.236)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.236""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.236", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=24.357)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""24.357""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 24.357", s
  Plot.ZoomToStructure
End Sub
