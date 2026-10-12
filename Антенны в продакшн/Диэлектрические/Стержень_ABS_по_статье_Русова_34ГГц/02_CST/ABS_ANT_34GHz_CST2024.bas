' ABS rod antenna 34 GHz (Rusov et al.), developer model ABS_ANT as is + farfield monitors 33-35 GHz
' Run in CST 2024: new MWS project (template Antenna - Waveguide), Macros -> Run, then start TD solver.
' Pick...FromId items (port, picks) refer to face/edge numbers; check port 1 on the D5.8 waveguide after the run.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "lam", "8.8"
  StoreParameter "R1", "3.6"
  StoreParameter "R2", "2.9"
  StoreParameter "Rtr", "1.41"
  StoreParameter "Ltr", "2.42"
  StoreParameter "Lkr", "16.5"
  s = ""
  s = s & "'set the units" & vbLf
  s = s & "With Units" & vbLf
  s = s & "    .SetUnit ""Length"", ""mm""" & vbLf
  s = s & "    .SetUnit ""Frequency"", ""GHz""" & vbLf
  s = s & "    .SetUnit ""Voltage"", ""V""" & vbLf
  s = s & "    .SetUnit ""Resistance"", ""Ohm""" & vbLf
  s = s & "    .SetUnit ""Inductance"", ""nH""" & vbLf
  s = s & "    .SetUnit ""Temperature"",  ""degC""" & vbLf
  s = s & "    .SetUnit ""Time"", ""us""" & vbLf
  s = s & "    .SetUnit ""Current"", ""A""" & vbLf
  s = s & "    .SetUnit ""Conductance"", ""S""" & vbLf
  s = s & "    .SetUnit ""Capacitance"", ""pF""" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "ThermalSolver.AmbientTemperature ""0""" & vbLf
  s = s & "" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "" & vbLf
  s = s & "'set the frequency range" & vbLf
  s = s & "Solver.FrequencyRange ""33.6"", ""34.4""" & vbLf
  s = s & "" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "" & vbLf
  s = s & "Plot.DrawBox True" & vbLf
  s = s & "" & vbLf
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
  s = s & "" & vbLf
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
  s = s & "" & vbLf
  s = s & "' switch on FD-TET setting for accurate farfields" & vbLf
  s = s & "" & vbLf
  s = s & "FDSolver.ExtrudeOpenBC ""True""" & vbLf
  s = s & "" & vbLf
  s = s & "Mesh.FPBAAvoidNonRegUnite ""True""" & vbLf
  s = s & "Mesh.ConsiderSpaceForLowerMeshLimit ""False""" & vbLf
  s = s & "Mesh.MinimumStepNumber ""5""" & vbLf
  s = s & "" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Hex""" & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20""" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""HexTLM""" & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""20""" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "PostProcess1D.ActivateOperation ""vswr"", ""true""" & vbLf
  s = s & "PostProcess1D.ActivateOperation ""yz-matrices"", ""true""" & vbLf
  s = s & "" & vbLf
  s = s & "With FarfieldPlot" & vbLf
  s = s & "	.ClearCuts ' lateral=phi, polar=theta" & vbLf
  s = s & "	.AddCut ""lateral"", ""0"", ""1""" & vbLf
  s = s & "	.AddCut ""lateral"", ""90"", ""1""" & vbLf
  s = s & "	.AddCut ""polar"", ""90"", ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "" & vbLf
  s = s & "Dim sDefineAt As String" & vbLf
  s = s & "sDefineAt = ""33.6;34;34.4""" & vbLf
  s = s & "Dim sDefineAtName As String" & vbLf
  s = s & "sDefineAtName = ""33.6;34;34.4""" & vbLf
  s = s & "Dim sDefineAtToken As String" & vbLf
  s = s & "sDefineAtToken = ""f=""" & vbLf
  s = s & "Dim aFreq() As String" & vbLf
  s = s & "aFreq = Split(sDefineAt, "";"")" & vbLf
  s = s & "Dim aNames() As String" & vbLf
  s = s & "aNames = Split(sDefineAtName, "";"")" & vbLf
  s = s & "" & vbLf
  s = s & "Dim nIndex As Integer" & vbLf
  s = s & "For nIndex = LBound(aFreq) To UBound(aFreq)" & vbLf
  s = s & "" & vbLf
  s = s & "Dim zz_val As String" & vbLf
  s = s & "zz_val = aFreq (nIndex)" & vbLf
  s = s & "Dim zz_name As String" & vbLf
  s = s & "zz_name = sDefineAtToken & aNames (nIndex)" & vbLf
  s = s & "" & vbLf
  s = s & "' Define E-Field Monitors" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "    .Reset" & vbLf
  s = s & "    .Name ""e-field (""& zz_name &"")""" & vbLf
  s = s & "    .Dimension ""Volume""" & vbLf
  s = s & "    .Domain ""Frequency""" & vbLf
  s = s & "    .FieldType ""Efield""" & vbLf
  s = s & "    .MonitorValue  zz_val" & vbLf
  s = s & "    .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "' Define Farfield Monitors" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & "    .Reset" & vbLf
  s = s & "    .Name ""farfield (""& zz_name &"")""" & vbLf
  s = s & "    .Domain ""Frequency""" & vbLf
  s = s & "    .FieldType ""Farfield""" & vbLf
  s = s & "    .MonitorValue  zz_val" & vbLf
  s = s & "    .ExportFarfieldSource ""False""" & vbLf
  s = s & "    .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "Next" & vbLf
  s = s & "" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  s = s & "" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Hex""" & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "With Mesh" & vbLf
  s = s & "     .MeshType ""PBA""" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "'set the solver type" & vbLf
  s = s & "ChangeSolverType(""HF Time Domain"")" & vbLf
  s = s & "" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  AddToHistory "use template: Antenna - Waveguide.cfg", s
  s = ""
  s = s & "Component.New ""component1""" & vbLf
  AddToHistory "new component: component1", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .OuterRadius ""2"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-9.5"", ""0"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""-0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid1", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid1"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Solid.Delete ""component1:solid1""" & vbLf
  AddToHistory "delete shape: component1:solid1", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""R1+0.6"" " & vbLf
  s = s & "     .InnerRadius ""R2"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""2*lam"", ""0"" " & vbLf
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
  s = s & "     .OuterRadius ""R1+0.6"" " & vbLf
  s = s & "     .InnerRadius ""R1"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-Lkr"", ""0"" " & vbLf
  s = s & "     .Xcenter ""-0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid2", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""ABS_34GHZ""" & vbLf
  s = s & "     .Folder ""Polymer""" & vbLf
  s = s & "     .Rho ""0""" & vbLf
  s = s & "     .ThermalType ""Normal""" & vbLf
  s = s & "     .ThermalConductivity ""0""" & vbLf
  s = s & "     .SpecificHeat ""0"", ""J/K/kg""" & vbLf
  s = s & "     .DynamicViscosity ""0""" & vbLf
  s = s & "     .UseEmissivity ""True""" & vbLf
  s = s & "     .Emissivity ""0""" & vbLf
  s = s & "     .MetabolicRate ""0.0""" & vbLf
  s = s & "     .VoxelConvection ""0.0""" & vbLf
  s = s & "     .BloodFlow ""0""" & vbLf
  s = s & "     .MechanicsType ""Unused""" & vbLf
  s = s & "     .SolarRadiationAbsorptionType ""Opaque""" & vbLf
  s = s & "     .Absorptance ""0.0""" & vbLf
  s = s & "     .UseSemiTransparencyCalculator ""False""" & vbLf
  s = s & "     .SolarRadTransmittance ""0.0""" & vbLf
  s = s & "     .SolarRadReflectance ""0.0""" & vbLf
  s = s & "     .SolarRadSpecimenThickness ""0.0""" & vbLf
  s = s & "     .SolarRadRefractiveIndex ""1.0""" & vbLf
  s = s & "     .SolarRadAbsorptionCoefficient ""0.0""" & vbLf
  s = s & "     .IntrinsicCarrierDensityModel ""none""" & vbLf
  s = s & "     .FrqType ""all""" & vbLf
  s = s & "     .Type ""Normal""" & vbLf
  s = s & "     .MaterialUnit ""Frequency"", ""GHz""" & vbLf
  s = s & "     .MaterialUnit ""Geometry"", ""mm""" & vbLf
  s = s & "     .MaterialUnit ""Time"", ""us""" & vbLf
  s = s & "     .MaterialUnit ""Temperature"", ""degC""" & vbLf
  s = s & "     .Epsilon ""2.40""" & vbLf
  s = s & "     .Mu ""1""" & vbLf
  s = s & "     .Sigma ""0.0""" & vbLf
  s = s & "     .TanD ""0.0055""" & vbLf
  s = s & "     .TanDFreq ""34""" & vbLf
  s = s & "     .TanDGiven ""True""" & vbLf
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
  s = s & "     .DispModelEps ""None""" & vbLf
  s = s & "     .DispModelMu ""None""" & vbLf
  s = s & "     .DispersiveFittingSchemeEps ""Nth Order""" & vbLf
  s = s & "     .MaximalOrderNthModelFitEps ""10""" & vbLf
  s = s & "     .ErrorLimitNthModelFitEps ""0.1""" & vbLf
  s = s & "     .DispersiveFittingSchemeMu ""Nth Order""" & vbLf
  s = s & "     .MaximalOrderNthModelFitMu ""10""" & vbLf
  s = s & "     .ErrorLimitNthModelFitMu ""0.1""" & vbLf
  s = s & "     .UseGeneralDispersionEps ""False""" & vbLf
  s = s & "     .UseGeneralDispersionMu ""False""" & vbLf
  s = s & "     .NLAnisotropy ""False""" & vbLf
  s = s & "     .NLAStackingFactor ""1""" & vbLf
  s = s & "     .NLADirectionX ""1""" & vbLf
  s = s & "     .NLADirectionY ""0""" & vbLf
  s = s & "     .NLADirectionZ ""0""" & vbLf
  s = s & "     .Colour ""1"", ""0.666667"", ""0"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""False"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""0"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Polymer/ABS_34GHZ", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Polymer/ABS_34GHZ"" " & vbLf
  s = s & "     .OuterRadius ""Rtr"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-Ltr"", ""0"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""-0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid3", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Polymer/ABS_34GHZ"" " & vbLf
  s = s & "     .OuterRadius ""R1"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-17"", ""-Ltr"" " & vbLf
  s = s & "     .Xcenter ""-0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid4", s
  s = ""
  s = s & "With Cone " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Polymer/ABS_34GHZ"" " & vbLf
  s = s & "     .BottomRadius ""1"" " & vbLf
  s = s & "     .TopRadius ""R1"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""-17-28"", ""-17"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cone: component1:solid5", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""component1:solid1"", ""4"", ""4""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """"" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .NumberOfModes ""2""" & vbLf
  s = s & "     .AdjustPolarization ""False""" & vbLf
  s = s & "     .PolarizationAngle ""0.0""" & vbLf
  s = s & "     .ReferencePlaneDistance ""0""" & vbLf
  s = s & "     .TextSize ""50""" & vbLf
  s = s & "     .TextMaxLimit ""0""" & vbLf
  s = s & "     .Coordinates ""Picks""" & vbLf
  s = s & "     .Orientation ""positive""" & vbLf
  s = s & "     .PortOnBound ""False""" & vbLf
  s = s & "     .ClipPickedPortToBound ""False""" & vbLf
  s = s & "     .Xrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Yrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Zrange ""17.6"", ""17.6""" & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .SingleEnded ""False""" & vbLf
  s = s & "     .WaveguideMonitor ""False""" & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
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
  s = s & "     .Set ""FaceRefinementType"", ""NONE"" " & vbLf
  s = s & "     .Set ""FaceRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""FaceRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementType"", ""NONE"" " & vbLf
  s = s & "     .Set ""EllipseRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EllipseRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EllipseRefinementNSteps"", ""2"" " & vbLf
  s = s & "     .Set ""FaceRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""EdgeRefinementType"", ""RATIO"" " & vbLf
  s = s & "     .Set ""EdgeRefinementRatio"", ""2"" " & vbLf
  s = s & "     .Set ""EdgeRefinementStep"", ""0"" " & vbLf
  s = s & "     .Set ""EdgeRefinementBufferLines"", ""3"" " & vbLf
  s = s & "     .Set ""RefineEdgeMaterialGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""RefineAxialEdgeGlobal"", ""0"" " & vbLf
  s = s & "     .Set ""BufferLinesNear"", ""3"" " & vbLf
  s = s & "     .Set ""UseDielectrics"", ""1"" " & vbLf
  s = s & "     .Set ""EquilibrateOn"", ""1"" " & vbLf
  s = s & "     .Set ""Equilibrate"", ""1.5"" " & vbLf
  s = s & "     .Set ""IgnoreThinPanelMaterial"", ""0"" " & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings " & vbLf
  s = s & "     .SetMeshType ""Hex"" " & vbLf
  s = s & "     .Set ""SnapToAxialEdges"", ""0""" & vbLf
  s = s & "     .Set ""SnapToPlanes"", ""1""" & vbLf
  s = s & "     .Set ""SnapToSpheres"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipses"", ""0""" & vbLf
  s = s & "     .Set ""SnapToCylinders"", ""1""" & vbLf
  s = s & "     .Set ""SnapToCylinderCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToEllipseCenters"", ""1""" & vbLf
  s = s & "     .Set ""SnapToTori"", ""1""" & vbLf
  s = s & "     .Set ""SnapXYZ"" , ""1"", ""1"", ""1""" & vbLf
  s = s & "End With " & vbLf
  s = s & "With Mesh " & vbLf
  s = s & "     .ConnectivityCheck ""True""" & vbLf
  s = s & "     .UsePecEdgeModel ""True"" " & vbLf
  s = s & "     .PointAccEnhancement ""0"" " & vbLf
  s = s & "     .TSTVersion ""0""" & vbLf
  s = s & "	  .PBAVersion ""2024102825"" " & vbLf
  s = s & "     .SetCADProcessingMethod ""MultiThread22"", ""-1"" " & vbLf
  s = s & "     .SetGPUForMatrixCalculationDisabled ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral FIT)", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open""" & vbLf
  s = s & "     .Xmax ""expanded open""" & vbLf
  s = s & "     .Ymin ""expanded open""" & vbLf
  s = s & "     .Ymax ""expanded open""" & vbLf
  s = s & "     .Zmin ""expanded open""" & vbLf
  s = s & "     .Zmax ""electric""" & vbLf
  s = s & "     .Xsymmetry ""none""" & vbLf
  s = s & "     .Ysymmetry ""none""" & vbLf
  s = s & "     .Zsymmetry ""none""" & vbLf
  s = s & "     .ApplyInAllDirections ""False""" & vbLf
  s = s & "     .OpenAddSpaceFactor ""0.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define boundaries", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "" & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-30""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""False""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .RunDiscretizerOnly ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""TRUE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""36"", ""4.4"", ""60"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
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
  s = s & "     .SetFrequency ""-1"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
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
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""TRUE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""36"", ""4.4"", ""60"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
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
  s = s & "     .SetFrequency ""-1"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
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
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""TRUE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""36"", ""4.4"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
  s = s & "     .Vary ""angle2"" " & vbLf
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
  s = s & "     .SetFrequency ""-1"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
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
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""TRUE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""36"", ""4.4"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle2"" " & vbLf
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
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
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
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""TRUE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""-1"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""isotropic"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""1.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""spherical"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Abs"" " & vbLf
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
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""R1+0.6"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""2*lam"", ""2*lam+0.5"" " & vbLf
  s = s & "     .Xcenter ""0"" " & vbLf
  s = s & "     .Ycenter ""0"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid6", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & "     .Xmin ""expanded open""" & vbLf
  s = s & "     .Xmax ""expanded open""" & vbLf
  s = s & "     .Ymin ""expanded open""" & vbLf
  s = s & "     .Ymax ""expanded open""" & vbLf
  s = s & "     .Zmin ""expanded open""" & vbLf
  s = s & "     .Zmax ""open""" & vbLf
  s = s & "     .Xsymmetry ""none""" & vbLf
  s = s & "     .Ysymmetry ""none""" & vbLf
  s = s & "     .Zsymmetry ""none""" & vbLf
  s = s & "     .ApplyInAllDirections ""False""" & vbLf
  s = s & "     .OpenAddSpaceFactor ""0.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define boundaries", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "" & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-50""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""False""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .RunDiscretizerOnly ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "Solver.FrequencyRange ""32.5"", ""35.5""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid5"", ""1"", ""2"", ""0""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid5"", ""2"", ""3"", ""0""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
  s = s & "     .Label """"" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .NumberOfModes ""3""" & vbLf
  s = s & "     .AdjustPolarization ""False""" & vbLf
  s = s & "     .PolarizationAngle ""0.0""" & vbLf
  s = s & "     .ReferencePlaneDistance ""0""" & vbLf
  s = s & "     .TextSize ""50""" & vbLf
  s = s & "     .TextMaxLimit ""0""" & vbLf
  s = s & "     .Coordinates ""Picks""" & vbLf
  s = s & "     .Orientation ""positive""" & vbLf
  s = s & "     .PortOnBound ""False""" & vbLf
  s = s & "     .ClipPickedPortToBound ""False""" & vbLf
  s = s & "     .Xrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Yrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Zrange ""4.4"", ""4.4""" & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .SingleEnded ""False""" & vbLf
  s = s & "     .Shield ""none""" & vbLf
  s = s & "     .WaveguideMonitor ""False""" & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "" & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-60""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""False""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .RunDiscretizerOnly ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
  s = s & "     .Label """"" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .NumberOfModes ""2""" & vbLf
  s = s & "     .AdjustPolarization ""False""" & vbLf
  s = s & "     .PolarizationAngle ""0.0""" & vbLf
  s = s & "     .ReferencePlaneDistance ""0""" & vbLf
  s = s & "     .TextSize ""50""" & vbLf
  s = s & "     .TextMaxLimit ""0""" & vbLf
  s = s & "     .Coordinates ""Picks""" & vbLf
  s = s & "     .Orientation ""positive""" & vbLf
  s = s & "     .PortOnBound ""False""" & vbLf
  s = s & "     .ClipPickedPortToBound ""False""" & vbLf
  s = s & "     .Xrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Yrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Zrange ""4.4"", ""4.4""" & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .SingleEnded ""False""" & vbLf
  s = s & "     .Shield ""none""" & vbLf
  s = s & "     .WaveguideMonitor ""False""" & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = s & "     .RunDiscretizerOnly ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""1.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""ludwig3"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""1.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""ludwig3"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""-1.000000e+00"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Cartesian"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""-1.000000e+00"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "With FarfieldArray" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseArray ""FALSE"" " & vbLf
  s = s & "     .Arraytype ""Rectangular"" " & vbLf
  s = s & "     .XSet ""1"", ""1"", ""0"" " & vbLf
  s = s & "     .YSet ""1"", ""0"", ""0.0"" " & vbLf
  s = s & "     .ZSet ""1"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .AutoPhaseFromBoundary ""FALSE""" & vbLf
  s = s & "     .SetList" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield array properties", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle1"" " & vbLf
  s = s & "     .Theta ""180"" " & vbLf
  s = s & "     .Phi ""180"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""-1.000000e+00"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid3"", ""2"", ""3"", ""1""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid5"", ""2"", ""3"", ""2""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "With Dimension" & vbLf
  s = s & "    .Reset" & vbLf
  s = s & "    .CreationType ""picks""" & vbLf
  s = s & "    .SetType ""Distance""" & vbLf
  s = s & "    .SetID ""0""" & vbLf
  s = s & "    .SetOrientation ""Force-Y""" & vbLf
  s = s & "    .SetDistance ""-6.058154""" & vbLf
  s = s & "    .SetConnectedElement1 """"" & vbLf
  s = s & "    .SetConnectedElement2 """"" & vbLf
  s = s & "    .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "define distance dimension", s
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid5"", ""2"", ""3"", ""2""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickExtraCirclepointFromId ""component1:solid3"", ""2"", ""3"", ""2""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "With Dimension" & vbLf
  s = s & "    .Reset" & vbLf
  s = s & "    .CreationType ""picks""" & vbLf
  s = s & "    .SetType ""Distance""" & vbLf
  s = s & "    .SetID ""1""" & vbLf
  s = s & "    .SetOrientation ""Force-Y""" & vbLf
  s = s & "    .SetDistance ""-5.371041""" & vbLf
  s = s & "    .SetConnectedElement1 """"" & vbLf
  s = s & "    .SetConnectedElement2 """"" & vbLf
  s = s & "    .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "define distance dimension", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid3"", ""3""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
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
  s = s & "     .SetFrequency ""34"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .InvertAxes ""False"", ""False"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .IncludeUnitCellSidewalls ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1.0"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""unknown"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""0.000000e+00"", ""-1.000000e+00"" " & vbLf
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
  s = s & "     .EnablePhaseCenterCalculation ""True"" " & vbLf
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
  s = ""
  s = s & "ChangeSolverType ""HF Frequency Domain""" & vbLf
  AddToHistory "change solver type", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "" & vbLf
  s = s & "With FDSolver" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .SetMethod ""Tetrahedral"", ""General purpose"" " & vbLf
  s = s & "     .OrderTet ""Second"" " & vbLf
  s = s & "     .OrderSrf ""First"" " & vbLf
  s = s & "     .Stimulation ""All"", ""All"" " & vbLf
  s = s & "     .ResetExcitationList " & vbLf
  s = s & "     .AutoNormImpedance ""False"" " & vbLf
  s = s & "     .NormingImpedance ""50"" " & vbLf
  s = s & "     .ModesOnly ""False"" " & vbLf
  s = s & "     .ConsiderPortLossesTet ""True"" " & vbLf
  s = s & "     .SetShieldAllPorts ""False"" " & vbLf
  s = s & "     .AccuracyHex ""1e-6"" " & vbLf
  s = s & "     .AccuracyTet ""1e-4"" " & vbLf
  s = s & "     .AccuracySrf ""1e-3"" " & vbLf
  s = s & "     .LimitIterations ""False"" " & vbLf
  s = s & "     .MaxIterations ""0"" " & vbLf
  s = s & "     .SetCalcBlockExcitationsInParallel ""True"", ""True"", """" " & vbLf
  s = s & "     .StoreAllResults ""False"" " & vbLf
  s = s & "     .StoreResultsInCache ""False"" " & vbLf
  s = s & "     .UseHelmholtzEquation ""True"" " & vbLf
  s = s & "     .LowFrequencyStabilization ""True"" " & vbLf
  s = s & "     .Type ""Auto"" " & vbLf
  s = s & "     .MeshAdaptionHex ""False"" " & vbLf
  s = s & "     .MeshAdaptionTet ""True"" " & vbLf
  s = s & "     .AcceleratedRestart ""True"" " & vbLf
  s = s & "     .FreqDistAdaptMode ""Distributed"" " & vbLf
  s = s & "     .NewIterativeSolver ""True"" " & vbLf
  s = s & "     .TDCompatibleMaterials ""False"" " & vbLf
  s = s & "     .ExtrudeOpenBC ""True"" " & vbLf
  s = s & "     .SetOpenBCTypeHex ""Default"" " & vbLf
  s = s & "     .SetOpenBCTypeTet ""Default"" " & vbLf
  s = s & "     .AddMonitorSamples ""True"" " & vbLf
  s = s & "     .CalcPowerLoss ""True"" " & vbLf
  s = s & "     .CalcPowerLossPerComponent ""False"" " & vbLf
  s = s & "     .SetKeepSolutionCoefficients ""MonitorsAndMeshAdaptation"" " & vbLf
  s = s & "     .UseDoublePrecision ""False"" " & vbLf
  s = s & "     .UseDoublePrecision_ML ""True"" " & vbLf
  s = s & "     .MixedOrderSrf ""False"" " & vbLf
  s = s & "     .MixedOrderTet ""False"" " & vbLf
  s = s & "     .PreconditionerAccuracyIntEq ""0.15"" " & vbLf
  s = s & "     .MLFMMAccuracy ""Default"" " & vbLf
  s = s & "     .MinMLFMMBoxSize ""0.3"" " & vbLf
  s = s & "     .UseCFIEForCPECIntEq ""True"" " & vbLf
  s = s & "     .UseEnhancedCFIE2 ""True"" " & vbLf
  s = s & "     .UseFastRCSSweepIntEq ""false"" " & vbLf
  s = s & "     .UseSensitivityAnalysis ""False"" " & vbLf
  s = s & "     .UseEnhancedNFSImprint ""True"" " & vbLf
  s = s & "     .UseFastDirectFFCalc ""True"" " & vbLf
  s = s & "     .RemoveAllStopCriteria ""Hex""" & vbLf
  s = s & "     .AddStopCriterion ""All S-Parameters"", ""0.01"", ""2"", ""Hex"", ""True""" & vbLf
  s = s & "     .AddStopCriterion ""Reflection S-Parameters"", ""0.01"", ""2"", ""Hex"", ""False""" & vbLf
  s = s & "     .AddStopCriterion ""Transmission S-Parameters"", ""0.01"", ""2"", ""Hex"", ""False""" & vbLf
  s = s & "     .RemoveAllStopCriteria ""Tet""" & vbLf
  s = s & "     .AddStopCriterion ""All S-Parameters"", ""0.01"", ""2"", ""Tet"", ""True""" & vbLf
  s = s & "     .AddStopCriterion ""Reflection S-Parameters"", ""0.01"", ""2"", ""Tet"", ""False""" & vbLf
  s = s & "     .AddStopCriterion ""Transmission S-Parameters"", ""0.01"", ""2"", ""Tet"", ""False""" & vbLf
  s = s & "     .AddStopCriterion ""All Probes"", ""0.05"", ""2"", ""Tet"", ""True""" & vbLf
  s = s & "     .RemoveAllStopCriteria ""Srf""" & vbLf
  s = s & "     .AddStopCriterion ""All S-Parameters"", ""0.01"", ""2"", ""Srf"", ""True""" & vbLf
  s = s & "     .AddStopCriterion ""Reflection S-Parameters"", ""0.01"", ""2"", ""Srf"", ""False""" & vbLf
  s = s & "     .AddStopCriterion ""Transmission S-Parameters"", ""0.01"", ""2"", ""Srf"", ""False""" & vbLf
  s = s & "     .SweepMinimumSamples ""3"" " & vbLf
  s = s & "     .SetNumberOfResultDataSamples ""1001"" " & vbLf
  s = s & "     .SetResultDataSamplingMode ""Automatic"" " & vbLf
  s = s & "     .SweepWeightEvanescent ""1.0"" " & vbLf
  s = s & "     .AccuracyROM ""1e-4"" " & vbLf
  s = s & "     .AddSampleInterval """", """", ""1"", ""Automatic"", ""True"" " & vbLf
  s = s & "     .AddSampleInterval """", """", """", ""Automatic"", ""False"" " & vbLf
  s = s & "     .MPIParallelization ""False""" & vbLf
  s = s & "     .UseDistributedComputing ""False""" & vbLf
  s = s & "     .NetworkComputingStrategy ""RunRemote""" & vbLf
  s = s & "     .NetworkComputingJobCount ""3""" & vbLf
  s = s & "     .UseParallelization ""True""" & vbLf
  s = s & "     .MaxCPUs ""1024""" & vbLf
  s = s & "     .MaximumNumberOfCPUDevices ""2""" & vbLf
  s = s & "     .HardwareAcceleration ""False""" & vbLf
  s = s & "     .MaximumNumberOfGPUs ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "With IESolver" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseFastFrequencySweep ""True"" " & vbLf
  s = s & "     .UseIEGroundPlane ""False"" " & vbLf
  s = s & "     .SetRealGroundMaterialName """" " & vbLf
  s = s & "     .CalcFarFieldInRealGround ""False"" " & vbLf
  s = s & "     .RealGroundModelType ""Auto"" " & vbLf
  s = s & "     .PreconditionerType ""Auto"" " & vbLf
  s = s & "     .ExtendThinWireModelByWireNubs ""False"" " & vbLf
  s = s & "     .ExtraPreconditioning ""False"" " & vbLf
  s = s & "End With" & vbLf
  s = s & "" & vbLf
  s = s & "With IESolver" & vbLf
  s = s & "     .SetFMMFFCalcStopLevel ""0"" " & vbLf
  s = s & "     .SetFMMFFCalcNumInterpPoints ""6"" " & vbLf
  s = s & "     .UseFMMFarfieldCalc ""True"" " & vbLf
  s = s & "     .SetCFIEAlpha ""0.500000"" " & vbLf
  s = s & "     .LowFrequencyStabilization ""False"" " & vbLf
  s = s & "     .LowFrequencyStabilizationML ""True"" " & vbLf
  s = s & "     .Multilayer ""False"" " & vbLf
  s = s & "     .SetiMoMACC_I ""0.0001"" " & vbLf
  s = s & "     .SetiMoMACC_M ""0.0001"" " & vbLf
  s = s & "     .DeembedExternalPorts ""True"" " & vbLf
  s = s & "     .SetOpenBC_XY ""True"" " & vbLf
  s = s & "     .OldRCSSweepDefintion ""False"" " & vbLf
  s = s & "     .SetRCSOptimizationProperties ""True"", ""100"", ""0.00001"" " & vbLf
  s = s & "     .SetAccuracySetting ""Medium"" " & vbLf
  s = s & "     .CalculateSParaforFieldsources ""True"" " & vbLf
  s = s & "     .ModeTrackingCMA ""True"" " & vbLf
  s = s & "     .NumberOfModesCMA ""3"" " & vbLf
  s = s & "     .StartFrequencyCMA ""-1.0"" " & vbLf
  s = s & "     .SetAccuracySettingCMA ""Default"" " & vbLf
  s = s & "     .FrequencySamplesCMA ""0"" " & vbLf
  s = s & "     .SetMemSettingCMA ""Auto"" " & vbLf
  s = s & "     .CalculateModalWeightingCoefficientsCMA ""True"" " & vbLf
  s = s & "     .DetectThinDielectrics ""True"" " & vbLf
  s = s & "     .UseLegacyRadiatedPowerCalc ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define frequency domain solver parameters", s
  s = ""
  s = s & "Solid.Rename ""component1:solid6"", ""ас""" & vbLf
  AddToHistory "rename block: component1:solid6 to: component1:ас", s
  s = ""
  s = s & "Solid.Delete ""component1:ас""" & vbLf
  AddToHistory "delete shape: component1:ас", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""component1:solid1"", ""4"", ""4""" & vbLf
  AddToHistory "pick edge", s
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
  s = s & "     .TextSize ""100""" & vbLf
  s = s & "     .TextMaxLimit ""1""" & vbLf
  s = s & "     .Coordinates ""Picks""" & vbLf
  s = s & "     .Orientation ""positive""" & vbLf
  s = s & "     .PortOnBound ""True""" & vbLf
  s = s & "     .ClipPickedPortToBound ""False""" & vbLf
  s = s & "     .Xrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Yrange ""-2.9"", ""2.9""" & vbLf
  s = s & "     .Zrange ""17.6"", ""17.6""" & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & "     .SingleEnded ""False""" & vbLf
  s = s & "     .WaveguideMonitor ""False""" & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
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
  s = s & "     .SteadyStateLimit ""-40""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""False""" & vbLf
  s = s & "     .NormingImpedance ""50""" & vbLf
  s = s & "     .CalculateModesOnly ""False""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .RunDiscretizerOnly ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "     .UseSensitivityAnalysis ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define time domain solver parameters", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""34""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=33)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""33""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 33", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=33.5)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""33.5""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 33.5", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=34)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""34""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 34", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=34.5)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""34.5""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 34.5", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=35)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""35""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "ff 35", s
  Plot.ZoomToStructure
End Sub
