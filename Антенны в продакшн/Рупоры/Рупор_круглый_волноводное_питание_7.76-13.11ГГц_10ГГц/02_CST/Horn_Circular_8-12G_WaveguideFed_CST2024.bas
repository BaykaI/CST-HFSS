' Horn_Circular_8-12G_WaveguideFed — Horn Antenna/8-12G_CircularHorn_WaveguideFed.cst
' Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)
' CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "h", "294.87"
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
  s = s & "' switch on FD-TET setting for accurate farfields" & vbLf
  s = s & "FDSolver.ExtrudeOpenBC ""True"" " & vbLf
  s = s & "Mesh.FPBAAvoidNonRegUnite ""True"" " & vbLf
  s = s & "Mesh.ConsiderSpaceForLowerMeshLimit ""False"" " & vbLf
  s = s & "Mesh.MinimumStepNumber ""5""" & vbLf
  AddToHistory "use template: Antenna (Horn, Waveguide)", s
  s = ""
  s = s & "Component.New ""component1""" & vbLf
  AddToHistory "new component: component1", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""153.64/2+2.08"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""h"", ""h"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid1", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""25/2+2"" " & vbLf
  s = s & "     .InnerRadius ""0.0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""0"", ""0"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid2", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid2"", ""3""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid1"", ""3""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Loft " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Tangency ""0.0"" " & vbLf
  s = s & "     .CreateNew " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define loft: component1:solid3", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-22.86/2-2"", ""22.86/2+2"" " & vbLf
  s = s & "     .Yrange ""-10.16/2-2"", ""10.16/2+2"" " & vbLf
  s = s & "     .Zrange ""-60"", ""-40"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid4", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid3"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid4"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Loft " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Tangency ""0.080000"" " & vbLf
  s = s & "     .CreateNew " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define loft: component1:solid5", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid3"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid3"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Solid.ShellAdvanced ""component1:solid3"", ""Inside"", ""2"", ""True""" & vbLf
  AddToHistory "shell object: component1:solid3", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid5"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid5"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Solid.ShellAdvanced ""component1:solid5"", ""Inside"", ""2"", ""True""" & vbLf
  AddToHistory "shell object: component1:solid5", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid4"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid4"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Solid.ShellAdvanced ""component1:solid4"", ""Inside"", ""2"", ""True""" & vbLf
  AddToHistory "shell object: component1:solid4", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid4"", ""2""" & vbLf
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
  s = s & "     .PortOnBound ""True"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-13.43"", ""13.43"" " & vbLf
  s = s & "     .Yrange ""-7.08"", ""7.08"" " & vbLf
  s = s & "     .Zrange ""-60"", ""-60"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Solver.FrequencyRange ""6"", ""15""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=10.3)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""10.3"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=10.3)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=10.4)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""10.4"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=10.4)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=10.2)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""10.2"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=10.2)", s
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
  s = s & "Mesh.MeshType ""PBA""" & vbLf
  AddToHistory "set pba mesh type", s
  s = ""
  s = s & "Solid.Delete ""component1:solid1""" & vbLf
  AddToHistory "delete shape: component1:solid1", s
  s = ""
  s = s & "Solid.Delete ""component1:solid2""" & vbLf
  AddToHistory "delete shape: component1:solid2", s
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
  s = s & "     .AddParameter ""Sequence 1"", ""h"", ""True"", ""236.87"", ""240.87"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:h", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""h"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:h", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteSequence ""Sequence 1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep sequence: Sequence 1", s
  s = ""
  s = s & "Solver.FrequencyRange ""6"", ""12""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSequence ""Sequence 1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep sequence: Sequence 1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""h"", ""True"", ""236.87"", ""240.87"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:h", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""h"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""h"", ""True"", ""288.87"", ""300.87"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:h", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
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
  s = s & "     .SetFrequency ""10.3"" " & vbLf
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
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Hex""" & vbLf
  s = s & "     .Set ""Version"", 0%" & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (for backward compatibility)", s
  s = ""
  s = s & "ChangeSolverType ""HF Time Domain""" & vbLf
  AddToHistory "change solver type", s
  s = ""
  s = s & "Plot.DrawBox ""False""" & vbLf
  AddToHistory "switch bounding box", s
  s = ""
  s = s & "Plot.DrawWorkplane ""false""" & vbLf
  AddToHistory "switch working plane", s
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
  s = s & "     .PhaseReferenceFrequency ""Center"", ""9""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
  s = ""
  s = s & "Solver.FrequencyRange ""6.5"", ""14""" & vbLf
  AddToHistory "gh: frequency range", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=7.76)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""7.76""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 7.76", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=8.653)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""8.653""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 8.653", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=9.545)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""9.545""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 9.545", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=10)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""10""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 10", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=10.437)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""10.437""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 10.437", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=11.329)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""11.329""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 11.329", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=12.222)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""12.222""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 12.222", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=13.114)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""13.114""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 13.114", s
  Plot.ZoomToStructure
End Sub
