' Patch_CP_1p575G_BackFed_Air — Patch Antenna/1.575G_CircularlyPolarizedPatch_BackFed_Air.cst
' Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)
' CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "T", "1"
  StoreParameter "cut", "6"
  StoreParameter "d", "1.3"
  StoreParameter "delta", "-5.6"
  StoreParameter "dg", "3"
  StoreParameter "er", "1"
  StoreParameter "f", "1.575"
  StoreParameter "fixed", "15"
  StoreParameter "ground", "150"
  StoreParameter "p", "22"
  StoreParameter "patch", "15/f/sqr(er)*10+delta"
  StoreParameter "sma1", "1.3"
  StoreParameter "sma2", "3"
  StoreParameter "thick", "3.5"
  StoreParameter "x1", "4"
  StoreParameter "x2", "7"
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
  s = s & "     .Name ""FR-4 (lossy)""" & vbLf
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
  s = s & "Component.New ""component1""" & vbLf
  AddToHistory "new component: component1", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""FR-4 (lossy)"" " & vbLf
  s = s & "     .Xrange ""-ground/2"", ""ground/2"" " & vbLf
  s = s & "     .Yrange ""-ground/2"", ""ground/2"" " & vbLf
  s = s & "     .Zrange ""0"", ""thick"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid1", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-ground/2"", ""ground/2"" " & vbLf
  s = s & "     .Yrange ""-ground/2"", ""ground/2"" " & vbLf
  s = s & "     .Zrange ""-1"", ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid2", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""patch"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-patch/2"", ""patch/2"" " & vbLf
  s = s & "     .Yrange ""-patch/2"", ""patch/2"" " & vbLf
  s = s & "     .Zrange ""thick"", ""thick+T"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:patch", s
  s = ""
  s = s & "With Material " & vbLf
  s = s & "     .Name ""FR-4 (lossy)"" " & vbLf
  s = s & "     .Colour ""0"", ""0.501961"", ""0.501961"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .ChangeColour " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material colour: FR-4 (lossy)", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""cut"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-patch/2"", ""patch/2"" " & vbLf
  s = s & "     .Yrange ""-patch/2"", ""patch/2"" " & vbLf
  s = s & "     .Zrange ""thick"", ""thick+T"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:cut", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:cut"" " & vbLf
  s = s & "     .Origin ""CommonCenter"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Angle ""0"", ""0"", ""45"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .RotateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: rotate component1:cut", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:cut"" " & vbLf
  s = s & "     .Vector ""patch/2+patch/2/sqr(2)-cut"", ""patch/2+patch/2/sqr(2)-cut"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:cut", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:cut"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Angle ""0"", ""0"", ""180"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .RotateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: rotate component1:cut", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Subtract ""component1:patch"", ""component1:cut"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean subtract shapes: component1:patch, component1:cut", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Subtract ""component1:patch"", ""component1:cut_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean subtract shapes: component1:patch, component1:cut_1", s
  s = ""
  s = s & "Solver.FrequencyRange ""1.3"", ""1.8""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""d/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-1"", ""thick+T"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""p"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid3", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""dg/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-0.035"", ""0"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""p"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid4", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Subtract ""component1:solid2"", ""component1:solid4"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean subtract shapes: component1:solid2, component1:solid4", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid3"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization False " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-0.2"", ""0.2"" " & vbLf
  s = s & "     .Yrange ""5.8"", ""6.2"" " & vbLf
  s = s & "     .Zrange ""-0.035"", ""-0.035"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""FR-4 (lossy)"" " & vbLf
  s = s & "     .OuterRadius ""dg/2"" " & vbLf
  s = s & "     .InnerRadius ""d/2"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-1"", ""0"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""p"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid4", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid4"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization False " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-0.4"", ""0.4"" " & vbLf
  s = s & "     .Yrange ""5.6"", ""6.4"" " & vbLf
  s = s & "     .Zrange ""-0.035"", ""-0.035"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=1.575)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""1.575"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1.575)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""h-field (f=1.575)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Hfield"" " & vbLf
  s = s & "     .Frequency ""1.575"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: h-field (f=1.575)", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "Mesh.MeshType ""PBA""" & vbLf
  AddToHistory "set pba mesh type", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Teflon (PTFE) (loss free)""" & vbLf
  s = s & ".FrqType ""all"" " & vbLf
  s = s & ".Type ""Normal"" " & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""2.1"" " & vbLf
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
  s = s & ".Rho ""2200.0"" " & vbLf
  s = s & ".ThermalType ""Normal"" " & vbLf
  s = s & ".ThermalConductivity ""0.2""" & vbLf
  s = s & ".SetActiveMaterial ""all"" " & vbLf
  s = s & ".MechanicsType ""Isotropic""" & vbLf
  s = s & ".YoungsModulus ""0.5""" & vbLf
  s = s & ".PoissonsRatio ""0.4""" & vbLf
  s = s & ".ThermalExpansionRate ""140""" & vbLf
  s = s & ".Colour ""0.75"", ""0.95"", ""0.85"" " & vbLf
  s = s & ".Wireframe ""False"" " & vbLf
  s = s & ".Transparency ""0"" " & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Teflon (PTFE) (loss free)", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""sma1/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-10"", ""-1"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""p"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid5", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""FR-4 (lossy)"" " & vbLf
  s = s & "     .OuterRadius ""sma2/2"" " & vbLf
  s = s & "     .InnerRadius ""sma1/2"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-10"", ""-1"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""p"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid6", s
  s = ""
  s = s & "Solid.ChangeMaterial ""component1:solid6"", ""Teflon (PTFE) (loss free)""" & vbLf
  AddToHistory "change material: component1:solid6 to: Teflon (PTFE) (loss free)", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid7"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""sma2/2+0.5"" " & vbLf
  s = s & "     .InnerRadius ""sma2/2"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-10"", ""-1"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""p"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid7", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid7"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization False " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-2.775"", ""2.775"" " & vbLf
  s = s & "     .Yrange ""3.225"", ""8.775"" " & vbLf
  s = s & "     .Zrange ""-5"", ""-5"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "    .SetSimulationType ""Calculate port modes only"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set parametersweep options", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSequence ""Sequence 1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep sequence: Sequence 1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""sma1"", ""True"", ""1.1"", ""1.3"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:sma1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""sma2"", ""True"", ""4.4"", ""4.6"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:sma2", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""sma2"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:sma2", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""sma1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:sma1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""sma2"", ""True"", ""4.3"", ""4.6"", ""9"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:sma2", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "    .SetSimulationType ""Transient"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set parametersweep options", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""sma2"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:sma2", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""0"", ""9"", ""9"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSparameterWatch ""magdB"", ""1"", ""1"", ""1"", ""1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add watch: |S1,1| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-1"", ""1"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-2.5"", ""-2"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""4"", ""8"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+000 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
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
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""2"", ""8"", ""12"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Circular"" " & vbLf
  s = s & "     .SlantAngle 0.000000e+000 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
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
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""2"", ""8"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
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
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Circular"" " & vbLf
  s = s & "     .SlantAngle 4.500000e+001 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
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
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-3"", ""0"", ""7"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""2"", ""8"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""material1""" & vbLf
  s = s & "     .FrqType ""all"" " & vbLf
  s = s & "     .Type ""Normal"" " & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm"" " & vbLf
  s = s & "     .Epsilon ""2.55"" " & vbLf
  s = s & "     .Mue ""1"" " & vbLf
  s = s & "     .Kappa ""0"" " & vbLf
  s = s & "     .TanD ""0.0"" " & vbLf
  s = s & "     .TanDFreq ""0.0"" " & vbLf
  s = s & "     .TanDGiven ""False"" " & vbLf
  s = s & "     .TanDModel ""ConstTanD"" " & vbLf
  s = s & "     .KappaM ""0"" " & vbLf
  s = s & "     .TanDM ""0.0"" " & vbLf
  s = s & "     .TanDMFreq ""0.0"" " & vbLf
  s = s & "     .TanDMGiven ""False"" " & vbLf
  s = s & "     .TanDMModel ""ConstTanD"" " & vbLf
  s = s & "     .DispModelEps ""None"" " & vbLf
  s = s & "     .DispModelMue ""None"" " & vbLf
  s = s & "     .DispersiveFittingSchemeEps ""1st Order"" " & vbLf
  s = s & "     .DispersiveFittingSchemeMue ""1st Order"" " & vbLf
  s = s & "     .UseGeneralDispersionEps ""False"" " & vbLf
  s = s & "     .UseGeneralDispersionMue ""False"" " & vbLf
  s = s & "     .Rho ""0"" " & vbLf
  s = s & "     .ThermalType ""Normal"" " & vbLf
  s = s & "     .ThermalConductivity ""0"" " & vbLf
  s = s & "     .HeatCapacity ""0"" " & vbLf
  s = s & "     .MetabolicRate ""0"" " & vbLf
  s = s & "     .BloodFlow ""0"" " & vbLf
  s = s & "     .VoxelConvection ""0"" " & vbLf
  s = s & "     .MechanicsType ""Unused"" " & vbLf
  s = s & "     .Colour ""0"", ""1"", ""1"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: material1", s
  s = ""
  s = s & "Solver.FrequencyRange ""1"", ""3""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=2.96)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""2.96"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.96)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""component1:solid1"", ""material1""" & vbLf
  AddToHistory "change material: component1:solid1 to: material1", s
  s = ""
  s = s & "Solver.FrequencyRange ""1"", ""4""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "Solid.ChangeMaterial ""component1:solid1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: component1:solid1 to: FR-4 (lossy)", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""0"", ""20"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""0"", ""15"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "Monitor.Delete ""farfield (f=2.96)""" & vbLf
  AddToHistory "delete monitor: farfield (f=2.96)", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""16"", ""25"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Solver.FrequencyRange ""1"", ""2""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-1.1"", ""-3"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""2"", ""5"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 4.500000e+001 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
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
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""13"", ""20"", ""9"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""4"", ""13"", ""10"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-1.5"", ""-1.7"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""2.5"", ""2.7"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 4.500000e+001 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+001"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Solid.ChangeMaterial ""component1:solid1"", ""Vacuum""" & vbLf
  AddToHistory "change material: component1:solid1 to: Vacuum", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-3"", ""3"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""6"", ""10"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-2"", ""-6"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""3"", ""8"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-3"", ""-7"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""False"", ""11"", ""11"", ""2"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""0"", ""20"", ""20"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""2"", ""6"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-3"", ""-7"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""17"", ""20"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""20"", ""45"", ""10"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""4.5"", ""6"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-4"", ""-6"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""22"", ""28"", ""7"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""4.3"", ""5.3"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-4.5"", ""-5.5"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 4.500000e+001 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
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
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""18"", ""30"", ""21"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""20"", ""21"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 4.500000e+001 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+001"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 4.500000e+001 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+001"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""ABS""" & vbLf
  s = s & "     .FrqType ""all"" " & vbLf
  s = s & "     .Type ""Normal"" " & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm"" " & vbLf
  s = s & "     .Epsilon ""2.3"" " & vbLf
  s = s & "     .Mue ""1"" " & vbLf
  s = s & "     .Kappa ""0"" " & vbLf
  s = s & "     .TanD ""0.0"" " & vbLf
  s = s & "     .TanDFreq ""0.0"" " & vbLf
  s = s & "     .TanDGiven ""False"" " & vbLf
  s = s & "     .TanDModel ""ConstTanD"" " & vbLf
  s = s & "     .KappaM ""0"" " & vbLf
  s = s & "     .TanDM ""0.0"" " & vbLf
  s = s & "     .TanDMFreq ""0.0"" " & vbLf
  s = s & "     .TanDMGiven ""False"" " & vbLf
  s = s & "     .TanDMModel ""ConstTanD"" " & vbLf
  s = s & "     .DispModelEps ""None"" " & vbLf
  s = s & "     .DispModelMue ""None"" " & vbLf
  s = s & "     .DispersiveFittingSchemeEps ""1st Order"" " & vbLf
  s = s & "     .DispersiveFittingSchemeMue ""1st Order"" " & vbLf
  s = s & "     .UseGeneralDispersionEps ""False"" " & vbLf
  s = s & "     .UseGeneralDispersionMue ""False"" " & vbLf
  s = s & "     .Rho ""0"" " & vbLf
  s = s & "     .ThermalType ""Normal"" " & vbLf
  s = s & "     .ThermalConductivity ""0"" " & vbLf
  s = s & "     .HeatCapacity ""0"" " & vbLf
  s = s & "     .MetabolicRate ""0"" " & vbLf
  s = s & "     .BloodFlow ""0"" " & vbLf
  s = s & "     .VoxelConvection ""0"" " & vbLf
  s = s & "     .MechanicsType ""Unused"" " & vbLf
  s = s & "     .Colour ""0"", ""1"", ""1"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: ABS", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid8"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""ABS"" " & vbLf
  s = s & "     .OuterRadius ""x2/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""thick+T"", ""thick+T+3"" " & vbLf
  s = s & "     .Xcenter ""fixed"" " & vbLf
  s = s & "     .Ycenter ""fixed"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid8", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid9"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""ABS"" " & vbLf
  s = s & "     .OuterRadius ""X2/2"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""0"", ""thick"" " & vbLf
  s = s & "     .Xcenter ""fixed"" " & vbLf
  s = s & "     .Ycenter ""fixed"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid9", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid10"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""ABS"" " & vbLf
  s = s & "     .OuterRadius ""x1/2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-2"", ""thick+T"" " & vbLf
  s = s & "     .Xcenter ""fixed"" " & vbLf
  s = s & "     .Ycenter ""fixed"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid10", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:patch"", ""component1:solid10"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:patch, component1:solid10", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid2"", ""component1:solid10"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid2, component1:solid10", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid9"", ""component1:solid10"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid9, component1:solid10", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid10"" " & vbLf
  s = s & "     .Vector ""-fixed*2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid10", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid8"" " & vbLf
  s = s & "     .Vector ""-fixed*2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid8", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid9"" " & vbLf
  s = s & "     .Vector ""-fixed*2"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid9", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid10"" " & vbLf
  s = s & "     .Vector ""0"", ""-fixed*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid10", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid10_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-fixed*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid10_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid8"" " & vbLf
  s = s & "     .Vector ""0"", ""-fixed*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid8", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid8_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-fixed*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid8_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid9"" " & vbLf
  s = s & "     .Vector ""0"", ""-fixed*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid9", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component1:solid9_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-fixed*2"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component1:solid9_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:patch"", ""component1:solid10_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:patch, component1:solid10_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:patch"", ""component1:solid10_1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:patch, component1:solid10_1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:patch"", ""component1:solid10_2"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:patch, component1:solid10_2", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid2"", ""component1:solid10_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid2, component1:solid10_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid2"", ""component1:solid10_1_1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid2, component1:solid10_1_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid2"", ""component1:solid10_2"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid2, component1:solid10_2", s
  s = ""
  s = s & "Solid.Delete ""component1:solid1""" & vbLf
  AddToHistory "delete shape: component1:solid1", s
  s = ""
  s = s & "Solid.ChangeMaterial ""component1:solid4"", ""Vacuum""" & vbLf
  AddToHistory "change material: component1:solid4 to: Vacuum", s
  s = ""
  s = s & "Solid.ChangeMaterial ""component1:solid6"", ""Vacuum""" & vbLf
  AddToHistory "change material: component1:solid6 to: Vacuum", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid2"", ""component1:solid4"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid2, component1:solid4", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""2"", ""7"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""15"", ""30"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""5"", ""9"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""28"", ""32"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-7"", ""-5"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""5"", ""9"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-10"", ""-8"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""20"", ""40"", ""20"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""5"", ""6"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-9"", ""-8"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""10"", ""40"", ""15"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""5"", ""6"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-6.5"", ""-5.5"", ""11"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""0"", ""44"", ""44"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""4"", ""6"", ""10"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-8"", ""-6"", ""10"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""6"", ""8"", ""10"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-8"", ""-7"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""5"", ""7"", ""10"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-8.5"", ""-7.5"", ""8"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""cut"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""delta"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""10"", ""40"", ""31"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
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
  s = s & "     .SetTheta360 ""True"" " & vbLf
  s = s & "     .SymmetricRange ""True"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""1.575"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Directivity"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .Phistart ""1.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+000"", ""0.000000e+000"", ""1.000000e+000"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+000"", ""1.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetPolarizationType ""Linear"" " & vbLf
  s = s & "     .SlantAngle 4.500000e+001 " & vbLf
  s = s & "     .Origin ""bbox"" " & vbLf
  s = s & "     .Userorigin ""0.000000e+000"", ""0.000000e+000"", ""0.000000e+000"" " & vbLf
  s = s & "     .SetUserDecouplingPlane ""False"" " & vbLf
  s = s & "     .UseDecouplingPlane ""False"" " & vbLf
  s = s & "     .DecouplingPlaneAxis ""X"" " & vbLf
  s = s & "     .DecouplingPlanePosition ""0.000000e+000"" " & vbLf
  s = s & "     .EnablePhaseCenterCalculation ""False"" " & vbLf
  s = s & "     .SetPhaseCenterAngularLimit ""3.000000e+001"" " & vbLf
  s = s & "     .SetPhaseCenterComponent ""boresight"" " & vbLf
  s = s & "     .SetPhaseCenterPlane ""both"" " & vbLf
  s = s & "     .ShowPhaseCenter ""True"" " & vbLf
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""cut"", ""True"", ""4"", ""10"", ""13"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:cut", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""delta"", ""True"", ""-10"", ""-3"", ""14"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:delta", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid6"", ""2"", ""1"", ""0""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid6"", ""2"", ""1"", ""2""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Hex""" & vbLf
  s = s & "     .Set ""Version"", 0%" & vbLf
  s = s & "     .SetMeshType ""Tet""" & vbLf
  s = s & "     .Set ""Version"", 0%" & vbLf
  s = s & "     .SetMeshType ""Srf""" & vbLf
  s = s & "     .Set ""Version"", 0%" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Tet"" " & vbLf
  s = s & "     .Set ""CellsPerWavelengthPolicy"", ""cellsperwavelength"" " & vbLf
  s = s & "     .Set ""CurvatureOrderPolicy"", ""off"" " & vbLf
  s = s & "     .SetMeshType ""Plane"" " & vbLf
  s = s & "     .Set ""CurvatureOrderPolicy"", ""off"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (for backward compatibility)", s
  s = ""
  s = s & "ChangeSolverType ""HF Time Domain""" & vbLf
  AddToHistory "change solver type", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "" & vbLf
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
  s = s & "" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""1.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
  s = ""
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".ID 101" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".Orientation ""all""" & vbLf
  s = s & ".SetCoordinateSystemType ""spherical""" & vbLf
  s = s & ".SetPosition1 ""0""" & vbLf
  s = s & ".SetPosition2 ""0""" & vbLf
  s = s & ".SetPosition3 ""1000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".ID 102" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".Orientation ""all""" & vbLf
  s = s & ".SetCoordinateSystemType ""spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""0""" & vbLf
  s = s & ".SetPosition3 ""1000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".ID 103" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".Orientation ""all""" & vbLf
  s = s & ".SetCoordinateSystemType ""spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""90""" & vbLf
  s = s & ".SetPosition3 ""1000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".ID 104" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".Orientation ""all""" & vbLf
  s = s & ".SetCoordinateSystemType ""spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""180""" & vbLf
  s = s & ".SetPosition3 ""1000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Probe" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".ID 105" & vbLf
  s = s & ".AutoLabel 1" & vbLf
  s = s & ".Field ""efarfield""" & vbLf
  s = s & ".Orientation ""all""" & vbLf
  s = s & ".SetCoordinateSystemType ""spherical""" & vbLf
  s = s & ".SetPosition1 ""30""" & vbLf
  s = s & ".SetPosition2 ""270""" & vbLf
  s = s & ".SetPosition3 ""1000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: cp farfield probes", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.508)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.508""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.508", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.515)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.515""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.515", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.522)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.522""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.522", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.529)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.529""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.529", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.536)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.536""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.536", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.542)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.542""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.542", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.549)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.549""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.549", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.556)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.556""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.556", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.563)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.563""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.563", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.57)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.57""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.57", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=1.577)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.577""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 1.577", s
  Plot.ZoomToStructure
End Sub
