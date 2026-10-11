' Vivaldi 2.4 GHz antipodal (printed), FR4 board 91 x 170.88 mm, dielectric h_diel=1.93 mm + copper h=0.035 mm.
' Full model history of Vivaldi_2.4GHz_91x171.cst (CST 2020 author's model + frequency range 1.4-3.4 GHz and
' farfield monitors 1.4...3.4 GHz step 0.1 added in CST 2026). The model is built by DXF import.
' Usage (CST 2024 and newer):
'   1) File -> New project (MW&RF&OPTICAL, any template), File -> Save As into the folder 02_CST of the package
'      (so that the folder 02_CST\DXF with KeepOut.dxf, Top.dxf, Bottom.dxf lies next to the .cst file);
'   2) Home -> Macros -> Run VBA macro -> this file. If DXF folder is not found, a dialog asks for Top.dxf.
'   3) Simulation -> Start (Frequency Domain solver, tetrahedral mesh with adaptation, as in the author's project).
' DXF files are copied into the project (Model\3D\<name>_<Id>.dxf) and imported as in the original project.
' WARNING: the author's history selects faces/edges of the imported DXF shapes BY NUMBER (Pick.PickFaceFromId /
'   PickEdgeFromId, Port .AddPotentialEdgePicked): via extrusions (18 cylinders D1.0) and the potentials of port 1
'   (microstrip = +, SMA pads and ground = -). Verified in CST 2026 (23 solids, identical volumes). If another CST version
'   numbers the DXF faces differently, the macro may stop with an error or build wrong vias/port. At the end the macro
'   counts solids (23) and vias (18) and shows a message ONLY if they differ; then check port 1 and the vias manually
'   (or use the CST 2026 project from this folder).
Option Explicit

Function DxfDir() As String
  Dim p As String, f As String
  p = GetProjectPath("Root") & "\DXF\"
  If Dir$(p & "Top.dxf") <> "" Then
    DxfDir = p
    Exit Function
  End If
  f = GetFilePath("Top.dxf", "dxf", GetProjectPath("Root"), "Select Top.dxf (folder 02_CST\DXF of the package)", 0)
  If f = "" Then
    DxfDir = ""
  Else
    DxfDir = Left$(f, InStrRev(f, "\"))
  End If
End Function

Sub Main()
  Dim s As String, d As String, m As String
  d = DxfDir()
  If d = "" Then
    MsgBox "DXF folder not found: put KeepOut.dxf, Top.dxf, Bottom.dxf into <project folder>\DXF\", vbCritical
    Exit Sub
  End If
  If Dir$(d & "Bottom.dxf") = "" Then
    MsgBox "File not found: " & d & "Bottom.dxf", vbCritical
    Exit Sub
  End If
  If Dir$(d & "KeepOut.dxf") = "" Then
    MsgBox "File not found: " & d & "KeepOut.dxf", vbCritical
    Exit Sub
  End If
  If Dir$(d & "Top.dxf") = "" Then
    MsgBox "File not found: " & d & "Top.dxf", vbCritical
    Exit Sub
  End If
  m = GetProjectPath("Model3D")
  If Right$(m, 1) <> "\" Then m = m & "\"
  FileCopy d & "KeepOut.dxf", m & "KeepOut_1.dxf"
  FileCopy d & "Bottom.dxf", m & "Bottom_1.dxf"
  FileCopy d & "Top.dxf", m & "Top_1.dxf"
  FileCopy d & "Bottom.dxf", m & "Bottom_2.dxf"
  FileCopy d & "Bottom.dxf", m & "Bottom_3.dxf"
  FileCopy d & "Top.dxf", m & "Top_2.dxf"
  StoreParameter "h_diel", "1.93"
  StoreParameter "h", "0.035"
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
  s = s & "Solver.FrequencyRange ""1"", ""4""" & vbLf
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
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Tet""" & vbLf
  s = s & "     .Set ""Version"", 1%" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Mesh" & vbLf
  s = s & "     .MeshType ""Tetrahedral""" & vbLf
  s = s & "End With" & vbLf
  s = s & "'set the solver type" & vbLf
  s = s & "ChangeSolverType(""HF Frequency Domain"")" & vbLf
  s = s & "'----------------------------------------------------------------------------" & vbLf
  AddToHistory "use template: Antenna - Planar_1.cfg", s
  s = ""
  s = s & "With DXF" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .FileName ""*KeepOut.dxf"" " & vbLf
  s = s & "     .AddAllShapes ""False"" " & vbLf
  s = s & "     .PreserveHoles ""True"" " & vbLf
  s = s & "     .CloseShapes ""True"" " & vbLf
  s = s & "     .AsCurves ""False"" " & vbLf
  s = s & "     .HealSelfIntersections ""False"" " & vbLf
  s = s & "     .Id ""1"" " & vbLf
  s = s & "     .SetSimplifyActive ""True"" " & vbLf
  s = s & "     .SetSimplifyAngle ""5.0"" " & vbLf
  s = s & "     .SetSimplifyRadiusTol ""5.0"" " & vbLf
  s = s & "     .SetSimplifyEdgeLength ""0.0"" " & vbLf
  s = s & "     .ScaleToUnit ""False"" " & vbLf
  s = s & "     .ImportFileUnits ""m"" " & vbLf
  s = s & "     .UseModelTolerance ""False"" " & vbLf
  s = s & "     .ModelTolerance ""0.0001"" " & vbLf
  s = s & "     .ConsiderPolylineStartAndEndWidth ""True"" " & vbLf
  s = s & "     .Version ""11.3"" " & vbLf
  s = s & "     .DiscardElevationsReadFromDXFFile ""True"" " & vbLf
  s = s & "     .AddLayer ""fr4_lab"", ""fr4_lab"", ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Read" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "import dxf file: KeepOut.dxf", s
  s = ""
  s = s & "With DXF" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .FileName ""*Bottom.dxf"" " & vbLf
  s = s & "     .AddAllShapes ""False"" " & vbLf
  s = s & "     .PreserveHoles ""True"" " & vbLf
  s = s & "     .CloseShapes ""True"" " & vbLf
  s = s & "     .AsCurves ""False"" " & vbLf
  s = s & "     .HealSelfIntersections ""False"" " & vbLf
  s = s & "     .Id ""1"" " & vbLf
  s = s & "     .SetSimplifyActive ""True"" " & vbLf
  s = s & "     .SetSimplifyAngle ""5.0"" " & vbLf
  s = s & "     .SetSimplifyRadiusTol ""5.0"" " & vbLf
  s = s & "     .SetSimplifyEdgeLength ""0.0"" " & vbLf
  s = s & "     .ScaleToUnit ""False"" " & vbLf
  s = s & "     .ImportFileUnits ""m"" " & vbLf
  s = s & "     .UseModelTolerance ""False"" " & vbLf
  s = s & "     .ModelTolerance ""0.0001"" " & vbLf
  s = s & "     .ConsiderPolylineStartAndEndWidth ""True"" " & vbLf
  s = s & "     .Version ""11.3"" " & vbLf
  s = s & "     .DiscardElevationsReadFromDXFFile ""True"" " & vbLf
  s = s & "     .AddLayer ""copper (annealed)"", ""copper (annealed)"", ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Read" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "import dxf file: Bottom.dxf", s
  s = ""
  s = s & "With DXF" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .FileName ""*Top.dxf"" " & vbLf
  s = s & "     .AddAllShapes ""False"" " & vbLf
  s = s & "     .PreserveHoles ""True"" " & vbLf
  s = s & "     .CloseShapes ""True"" " & vbLf
  s = s & "     .AsCurves ""False"" " & vbLf
  s = s & "     .HealSelfIntersections ""False"" " & vbLf
  s = s & "     .Id ""1"" " & vbLf
  s = s & "     .SetSimplifyActive ""True"" " & vbLf
  s = s & "     .SetSimplifyAngle ""5.0"" " & vbLf
  s = s & "     .SetSimplifyRadiusTol ""5.0"" " & vbLf
  s = s & "     .SetSimplifyEdgeLength ""0.0"" " & vbLf
  s = s & "     .ScaleToUnit ""False"" " & vbLf
  s = s & "     .ImportFileUnits ""m"" " & vbLf
  s = s & "     .UseModelTolerance ""False"" " & vbLf
  s = s & "     .ModelTolerance ""0.0001"" " & vbLf
  s = s & "     .ConsiderPolylineStartAndEndWidth ""True"" " & vbLf
  s = s & "     .Version ""11.3"" " & vbLf
  s = s & "     .DiscardElevationsReadFromDXFFile ""True"" " & vbLf
  s = s & "     .AddLayer ""copper (annealed)"", ""copper (annealed)"", ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Read" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "import dxf file: Top.dxf", s
  s = ""
  s = s & "Component.Delete ""copper (annealed)""" & vbLf
  AddToHistory "delete component: copper (annealed)", s
  s = ""
  s = s & "With DXF" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .FileName ""*Bottom.dxf"" " & vbLf
  s = s & "     .AddAllShapes ""False"" " & vbLf
  s = s & "     .PreserveHoles ""True"" " & vbLf
  s = s & "     .CloseShapes ""True"" " & vbLf
  s = s & "     .AsCurves ""False"" " & vbLf
  s = s & "     .HealSelfIntersections ""False"" " & vbLf
  s = s & "     .Id ""2"" " & vbLf
  s = s & "     .SetSimplifyActive ""True"" " & vbLf
  s = s & "     .SetSimplifyAngle ""5.0"" " & vbLf
  s = s & "     .SetSimplifyRadiusTol ""5.0"" " & vbLf
  s = s & "     .SetSimplifyEdgeLength ""0.0"" " & vbLf
  s = s & "     .ScaleToUnit ""False"" " & vbLf
  s = s & "     .ImportFileUnits ""m"" " & vbLf
  s = s & "     .UseModelTolerance ""False"" " & vbLf
  s = s & "     .ModelTolerance ""0.0001"" " & vbLf
  s = s & "     .ConsiderPolylineStartAndEndWidth ""True"" " & vbLf
  s = s & "     .Version ""11.3"" " & vbLf
  s = s & "     .DiscardElevationsReadFromDXFFile ""True"" " & vbLf
  s = s & "     .AddLayer ""copper (annealed)"", ""copper (annealed)"", ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Read" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "import dxf file: Bottom.dxf", s
  s = ""
  s = s & "Component.Rename ""copper (annealed)"", ""copper (annealed)_top""" & vbLf
  AddToHistory "rename component: copper (annealed) to: copper (annealed)_top", s
  s = ""
  s = s & "With DXF" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .FileName ""*Bottom.dxf"" " & vbLf
  s = s & "     .AddAllShapes ""False"" " & vbLf
  s = s & "     .PreserveHoles ""True"" " & vbLf
  s = s & "     .CloseShapes ""True"" " & vbLf
  s = s & "     .AsCurves ""False"" " & vbLf
  s = s & "     .HealSelfIntersections ""False"" " & vbLf
  s = s & "     .Id ""3"" " & vbLf
  s = s & "     .SetSimplifyActive ""True"" " & vbLf
  s = s & "     .SetSimplifyAngle ""5.0"" " & vbLf
  s = s & "     .SetSimplifyRadiusTol ""5.0"" " & vbLf
  s = s & "     .SetSimplifyEdgeLength ""0.0"" " & vbLf
  s = s & "     .ScaleToUnit ""False"" " & vbLf
  s = s & "     .ImportFileUnits ""m"" " & vbLf
  s = s & "     .UseModelTolerance ""False"" " & vbLf
  s = s & "     .ModelTolerance ""0.0001"" " & vbLf
  s = s & "     .ConsiderPolylineStartAndEndWidth ""True"" " & vbLf
  s = s & "     .Version ""11.3"" " & vbLf
  s = s & "     .DiscardElevationsReadFromDXFFile ""True"" " & vbLf
  s = s & "     .AddLayer ""copper (annealed)"", ""copper (annealed)"", ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Read" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "import dxf file: Bottom.dxf", s
  s = ""
  s = s & "Component.Delete ""copper (annealed)""" & vbLf
  AddToHistory "delete component: copper (annealed)", s
  s = ""
  s = s & "With DXF" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .FileName ""*Top.dxf"" " & vbLf
  s = s & "     .AddAllShapes ""False"" " & vbLf
  s = s & "     .PreserveHoles ""True"" " & vbLf
  s = s & "     .CloseShapes ""True"" " & vbLf
  s = s & "     .AsCurves ""False"" " & vbLf
  s = s & "     .HealSelfIntersections ""False"" " & vbLf
  s = s & "     .Id ""2"" " & vbLf
  s = s & "     .SetSimplifyActive ""True"" " & vbLf
  s = s & "     .SetSimplifyAngle ""5.0"" " & vbLf
  s = s & "     .SetSimplifyRadiusTol ""5.0"" " & vbLf
  s = s & "     .SetSimplifyEdgeLength ""0.0"" " & vbLf
  s = s & "     .ScaleToUnit ""False"" " & vbLf
  s = s & "     .ImportFileUnits ""m"" " & vbLf
  s = s & "     .UseModelTolerance ""False"" " & vbLf
  s = s & "     .ModelTolerance ""0.0001"" " & vbLf
  s = s & "     .ConsiderPolylineStartAndEndWidth ""True"" " & vbLf
  s = s & "     .Version ""11.3"" " & vbLf
  s = s & "     .DiscardElevationsReadFromDXFFile ""True"" " & vbLf
  s = s & "     .AddLayer ""copper (annealed)"", ""copper (annealed)"", ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Read" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "import dxf file: Top.dxf", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""Copper (annealed)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""static""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".SetMaterialUnit ""Hz"", ""mm""" & vbLf
  s = s & ".Epsilon ""1""" & vbLf
  s = s & ".Mu ""1.0""" & vbLf
  s = s & ".Kappa ""5.8e+007""" & vbLf
  s = s & ".TanD ""0.0""" & vbLf
  s = s & ".TanDFreq ""0.0""" & vbLf
  s = s & ".TanDGiven ""False""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".KappaM ""0""" & vbLf
  s = s & ".TanDM ""0.0""" & vbLf
  s = s & ".TanDMFreq ""0.0""" & vbLf
  s = s & ".TanDMGiven ""False""" & vbLf
  s = s & ".TanDMModel ""ConstTanD""" & vbLf
  s = s & ".DispModelEps ""None""" & vbLf
  s = s & ".DispModelMu ""None""" & vbLf
  s = s & ".DispersiveFittingSchemeEps ""Nth Order""" & vbLf
  s = s & ".DispersiveFittingSchemeMu ""Nth Order""" & vbLf
  s = s & ".UseGeneralDispersionEps ""False""" & vbLf
  s = s & ".UseGeneralDispersionMu ""False""" & vbLf
  s = s & ".FrqType ""all""" & vbLf
  s = s & ".Type ""Lossy metal""" & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Mu ""1.0""" & vbLf
  s = s & ".Kappa ""5.8e+007""" & vbLf
  s = s & ".Rho ""8930.0""" & vbLf
  s = s & ".ThermalType ""Normal""" & vbLf
  s = s & ".ThermalConductivity ""401.0""" & vbLf
  s = s & ".SpecificHeat ""390"", ""J/K/kg""" & vbLf
  s = s & ".MetabolicRate ""0""" & vbLf
  s = s & ".BloodFlow ""0""" & vbLf
  s = s & ".VoxelConvection ""0""" & vbLf
  s = s & ".MechanicsType ""Isotropic""" & vbLf
  s = s & ".YoungsModulus ""120""" & vbLf
  s = s & ".PoissonsRatio ""0.33""" & vbLf
  s = s & ".ThermalExpansionRate ""17""" & vbLf
  s = s & ".Colour ""1"", ""1"", ""0""" & vbLf
  s = s & ".Wireframe ""False""" & vbLf
  s = s & ".Reflection ""False""" & vbLf
  s = s & ".Allowoutline ""True""" & vbLf
  s = s & ".Transparentoutline ""False""" & vbLf
  s = s & ".Transparency ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_21"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_21 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_22"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_22 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_23"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_23 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_24"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_24 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_25"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_25 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_26"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_26 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_27"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_27 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_28"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_28 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_29"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_29 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_30"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_30 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_31"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_31 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_32"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_32 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_33"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_33 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_34"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_34 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_35"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_35 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_36"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_36 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_37"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_37 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_38"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_38 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_39"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_39 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_40"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_40 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):import_41"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):import_41 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_10"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_10 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_11"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_11 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_12"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_12 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_13"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_13 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_14"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_14 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_15"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_15 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_16"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_16 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_17"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_17 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_18"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_18 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_19"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_19 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_2"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_2 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_20"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_20 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_3"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_3 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_4"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_4 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_5"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_5 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_6"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_6 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_7"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_7 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_8"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_8 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:import_9"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:import_9 to: Copper (annealed)", s
  s = ""
  s = s & "Material.Delete ""copper (annealed)""" & vbLf
  AddToHistory "delete material: copper (annealed)", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""FR-4 (lossy)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""4.3""" & vbLf
  s = s & ".Mu ""1.0""" & vbLf
  s = s & ".Kappa ""0.0""" & vbLf
  s = s & ".TanD ""0.025""" & vbLf
  s = s & ".TanDFreq ""10.0""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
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
  s = s & ".ThermalConductivity ""0.3""" & vbLf
  s = s & ".SetActiveMaterial ""all""" & vbLf
  s = s & ".Colour ""0.94"", ""0.82"", ""0.76""" & vbLf
  s = s & ".Wireframe ""False""" & vbLf
  s = s & ".Transparency ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: FR-4 (lossy)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""fr4_lab:import_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: fr4_lab:import_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""copper (annealed)_top"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""-h_diel/2"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate copper (annealed)_top", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""copper (annealed)"" " & vbLf
  s = s & "     .Vector ""0"", ""0"", ""h_diel/2"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""False"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Transform ""Shape"", ""Translate"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate copper (annealed)", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""fr4_lab:import_1"", ""2""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""fr4_lab:import_1"", ""4""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""fr4_lab"" " & vbLf
  s = s & "     .Material ""FR-4 (lossy)"" " & vbLf
  s = s & "     .Xrange ""-45.5"", ""45.5"" " & vbLf
  s = s & "     .Yrange ""0"", ""170.88"" " & vbLf
  s = s & "     .Zrange ""-h_diel/2"", ""h_diel/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: fr4_lab:solid1", s
  s = ""
  s = s & "Solid.Add ""fr4_lab:import_1"", ""fr4_lab:solid1""" & vbLf
  AddToHistory "boolean add shapes: fr4_lab:import_1, fr4_lab:solid1", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_3"", ""330""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""copper (annealed)_top"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Mode ""Picks"" " & vbLf
  s = s & "     .Height ""-h"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .KeepMaterials ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude: copper (annealed)_top:solid1", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_41"", ""271""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""copper (annealed)"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Mode ""Picks"" " & vbLf
  s = s & "     .Height ""h"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .KeepMaterials ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude: copper (annealed):solid2", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_34"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_38"", ""3""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_37"", ""3""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_36"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_35"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_33"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_31"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_40"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_39"", ""3""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .NumberOfPickedFaces ""9"" " & vbLf
  s = s & "     .PickHeightDeterminedByFirstFace ""True"" " & vbLf
  s = s & "     .Component ""copper (annealed)"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Mode ""MultiplePicks"" " & vbLf
  s = s & "     .Height ""-h_diel"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .KeepMaterials ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude selected", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_4"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_2"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_17"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_18"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_6"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_7"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_19"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed)_top:import_20"", ""3""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .NumberOfPickedFaces ""8"" " & vbLf
  s = s & "     .PickHeightDeterminedByFirstFace ""True"" " & vbLf
  s = s & "     .Component ""copper (annealed)"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Mode ""MultiplePicks"" " & vbLf
  s = s & "     .Height ""h_diel"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .KeepMaterials ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude selected", s
  s = ""
  s = s & "Solid.Delete ""copper (annealed):import_41""" & vbLf
  AddToHistory "delete shape: copper (annealed):import_41", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_21"", ""12""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""copper (annealed):import_32"", ""12""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .NumberOfPickedFaces ""2"" " & vbLf
  s = s & "     .PickHeightDeterminedByFirstFace ""True"" " & vbLf
  s = s & "     .Component ""copper (annealed)"" " & vbLf
  s = s & "     .Material ""Copper (annealed)"" " & vbLf
  s = s & "     .Mode ""MultiplePicks"" " & vbLf
  s = s & "     .Height ""h"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .KeepMaterials ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude selected", s
  s = ""
  s = s & "Solid.Delete ""copper (annealed):import_21"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_22"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_23"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_24"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_25"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_26"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_27"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_28"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_29"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_30"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_31"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_32"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_33"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_34"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_35"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_36"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_37"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_38"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_39"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed):import_40""" & vbLf
  AddToHistory "delete shapes", s
  s = ""
  s = s & "Solid.Delete ""copper (annealed)_top:import_10"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_11"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_12"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_13"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_14"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_15"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_16"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_17"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_18"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_19"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_2"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_20"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_3"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_4"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_5"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_6"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_7"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_8"" " & vbLf
  s = s & "Solid.Delete ""copper (annealed)_top:import_9""" & vbLf
  AddToHistory "delete shapes", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""copper (annealed)_top:solid1"", ""223""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""copper (annealed)_top:solid1"", ""225""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickEdgeFromId ""copper (annealed):solid2"", ""653"", ""435""" & vbLf
  AddToHistory "pick edge", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-20"", ""20"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.75"", ""0.75"" " & vbLf
  s = s & "     .XrangeAdd ""2"", ""2"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""2"", ""2"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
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
  s = s & "     .Set ""StepsPerWaveNear"", ""25"" " & vbLf
  s = s & "     .Set ""StepsPerWaveFar"", ""25"" " & vbLf
  s = s & "     .Set ""WavelengthRefinementSameAsNear"", ""1"" " & vbLf
  s = s & "     'MAX CELL - GEOMETRY REFINEMENT " & vbLf
  s = s & "     .Set ""StepsPerBoxNear"", ""30"" " & vbLf
  s = s & "     .Set ""StepsPerBoxFar"", ""1"" " & vbLf
  s = s & "     .Set ""MaxStepNear"", ""0"" " & vbLf
  s = s & "     .Set ""MaxStepFar"", ""0"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrNear"", ""maxedge"" " & vbLf
  s = s & "     .Set ""ModelBoxDescrFar"", ""maxedge"" " & vbLf
  s = s & "     .Set ""UseMaxStepAbsolute"", ""0"" " & vbLf
  s = s & "     .Set ""GeometryRefinementSameAsNear"", ""0"" " & vbLf
  s = s & "     'MIN CELL " & vbLf
  s = s & "     .Set ""UseRatioLimitGeometry"", ""1"" " & vbLf
  s = s & "     .Set ""RatioLimitGeometry"", ""30"" " & vbLf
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
  s = s & "	  .PBAVersion ""2019102120"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties (Hexahedral)", s
  s = ""
  s = s & "With Solver " & vbLf
  s = s & "     .UseParallelization ""True""" & vbLf
  s = s & "     .MaximumNumberOfThreads ""128""" & vbLf
  s = s & "     .MaximumNumberOfCPUDevices ""2""" & vbLf
  s = s & "     .RemoteCalculation ""False""" & vbLf
  s = s & "     .UseDistributedComputing ""False""" & vbLf
  s = s & "     .MaxNumberOfDistributedComputingPorts ""64""" & vbLf
  s = s & "     .DistributeMatrixCalculation ""True""" & vbLf
  s = s & "     .MPIParallelization ""False""" & vbLf
  s = s & "     .HardwareAcceleration ""True""" & vbLf
  s = s & "     .MaximumNumberOfGPUs ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "UseDistributedComputingForParameters ""False""" & vbLf
  s = s & "MaxNumberOfDistributedComputingParameters ""2""" & vbLf
  s = s & "UseDistributedComputingMemorySetting ""False""" & vbLf
  s = s & "MinDistributedComputingMemoryLimit ""0""" & vbLf
  s = s & "UseDistributedComputingSharedDirectory ""False""" & vbLf
  AddToHistory "define time domain solver acceleration", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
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
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=2.4)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .MonitorValue ""2.4"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .Coordinates ""Structure"" " & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75"" " & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10"" " & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False"" " & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength"" " & vbLf
  s = s & "     .EnableNearfieldCalculation ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.4)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "          .Reset " & vbLf
  s = s & "          .Domain ""Frequency""" & vbLf
  s = s & "          .FieldType ""Farfield""" & vbLf
  s = s & "          .ExportFarfieldSource ""False"" " & vbLf
  s = s & "          .UseSubvolume ""False"" " & vbLf
  s = s & "          .Coordinates ""Structure"" " & vbLf
  s = s & "          .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75"" " & vbLf
  s = s & "          .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10"" " & vbLf
  s = s & "          .SetSubvolumeInflateWithOffset ""False"" " & vbLf
  s = s & "          .SetSubvolumeOffsetType ""FractionOfWavelength"" " & vbLf
  s = s & "          .EnableNearfieldCalculation ""True"" " & vbLf
  s = s & "          .CreateUsingLinearStep ""2"", ""3"", ""0.1""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitors (using linear step)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=1)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "     .MonitorValue ""1"" " & vbLf
  s = s & "     .ExportFarfieldSource ""False"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .Coordinates ""Structure"" " & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75"" " & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10"" " & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False"" " & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength"" " & vbLf
  s = s & "     .EnableNearfieldCalculation ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "          .Reset " & vbLf
  s = s & "          .Domain ""Frequency""" & vbLf
  s = s & "          .FieldType ""Farfield""" & vbLf
  s = s & "          .ExportFarfieldSource ""False"" " & vbLf
  s = s & "          .UseSubvolume ""False"" " & vbLf
  s = s & "          .Coordinates ""Structure"" " & vbLf
  s = s & "          .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75"" " & vbLf
  s = s & "          .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10"" " & vbLf
  s = s & "          .SetSubvolumeInflateWithOffset ""False"" " & vbLf
  s = s & "          .SetSubvolumeOffsetType ""FractionOfWavelength"" " & vbLf
  s = s & "          .EnableNearfieldCalculation ""True"" " & vbLf
  s = s & "          .CreateUsingLinearStep ""1.5"", ""3.5"", ""0.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitors (using linear step)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""h-field (f=2.4)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Hfield"" " & vbLf
  s = s & "     .MonitorValue ""2.4"" " & vbLf
  s = s & "     .UseSubvolume ""False"" " & vbLf
  s = s & "     .Coordinates ""Structure"" " & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75"" " & vbLf
  s = s & "     .SetSubvolumeOffset ""0.0"", ""0.0"", ""0.0"", ""0.0"", ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: h-field (f=2.4)", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickCenterpointFromId ""copper (annealed):solid4_4"", ""2""" & vbLf
  AddToHistory "pick center point", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""copper (annealed):solid4"" " & vbLf
  s = s & "     .Vector ""1.6"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate copper (annealed):solid4", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""FR-4 (loss free)""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & ".FrqType ""all""" & vbLf
  s = s & ".Type ""Normal""" & vbLf
  s = s & ".SetMaterialUnit ""GHz"", ""mm""" & vbLf
  s = s & ".Epsilon ""4.3""" & vbLf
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
  s = s & ".ThermalConductivity ""0.3""" & vbLf
  s = s & ".SetActiveMaterial ""all""" & vbLf
  s = s & ".Colour ""0.75"", ""0.95"", ""0.85""" & vbLf
  s = s & ".Wireframe ""False""" & vbLf
  s = s & ".Transparency ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material: FR-4 (loss free)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""fr4_lab:import_1"", ""FR-4 (loss free)""" & vbLf
  AddToHistory "change material: fr4_lab:import_1 to: FR-4 (loss free)", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Solver.FrequencyRange ""1"", ""4""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""copper (annealed):solid5"", ""1""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""copper (annealed):solid5_1"", ""1""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickMidpointFromId ""copper (annealed)_top:solid1"", ""335""" & vbLf
  AddToHistory "pick mid point", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-7.3"", ""7.3"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.417"", ""0.417"" " & vbLf
  s = s & "     .XrangeAdd ""1"", ""1"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""1"", ""1"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid2"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid2 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_1"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_1 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_2"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_2 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_3"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_3 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_4"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_4 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_5"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_5 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_6"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_6 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_7"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_7 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_8"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_8 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_1"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_1 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_2"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_2 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_3"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_3 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_4"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_4 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_5"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_5 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_6"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_6 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_7"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_7 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_8"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_8 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid5"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid5 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid5_1"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed):solid5_1 to: PEC", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:solid1"", ""PEC""" & vbLf
  AddToHistory "change material: copper (annealed)_top:solid1 to: PEC", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""copper (annealed):solid2"", ""437""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""copper (annealed):solid2"", ""435""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "Pick.PickMidpointFromId ""copper (annealed)_top:solid1"", ""335""" & vbLf
  AddToHistory "pick mid point", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-1.2"", ""1.2"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.417"", ""0.417"" " & vbLf
  s = s & "     .XrangeAdd ""1"", ""1"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""1"", ""1"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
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
  s = s & "     .ShowStructureProfile ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .AspectRatio ""Free"" " & vbLf
  s = s & "     .ShowGridlines ""True"" " & vbLf
  s = s & "     .SetSpecials ""enablepolarextralines"" " & vbLf
  s = s & "     .SetPlotMode ""Realized Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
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
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid2"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid2 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_1"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_1 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_2"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_2 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_3"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_3 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_4"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_4 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_5"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_5 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_6"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_6 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_7"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_7 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid3_8"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid3_8 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_1"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_1 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_2"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_2 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_3"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_3 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_4"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_4 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_5"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_5 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_6"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_6 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_7"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_7 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid4_8"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid4_8 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid5"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid5 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed):solid5_1"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed):solid5_1 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""copper (annealed)_top:solid1"", ""Copper (annealed)""" & vbLf
  AddToHistory "change material: copper (annealed)_top:solid1 to: Copper (annealed)", s
  s = ""
  s = s & "Solid.ChangeMaterial ""fr4_lab:import_1"", ""FR-4 (lossy)""" & vbLf
  AddToHistory "change material: fr4_lab:import_1 to: FR-4 (lossy)", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .Method ""Hexahedral""" & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""All""" & vbLf
  s = s & "     .StimulationMode ""All""" & vbLf
  s = s & "     .SteadyStateLimit ""-40""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .AutoNormImpedance ""True""" & vbLf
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
  s = s & "     .SetPlotMode ""Realized Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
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
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "ChangeSolverType ""HF Frequency Domain""" & vbLf
  AddToHistory "change solver type", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""3"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-1.2"", ""1.2"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-1.5"", ""1.5"" " & vbLf
  s = s & "     .XrangeAdd ""8"", ""8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""1"", ""7"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Shield ""none"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "Monitor.Delete ""farfield (f=1)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=1.5)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.1)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.2)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.3)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.5)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.6)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.7)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.8)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=2.9)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=3)"" " & vbLf
  s = s & "Monitor.Delete ""farfield (f=3.5)"" " & vbLf
  s = s & "Monitor.Delete ""h-field (f=2.4)""" & vbLf
  AddToHistory "delete monitors", s
  s = ""
  s = s & "With MeshAdaption3D" & vbLf
  s = s & "    .SetType ""HighFrequencyTet"" " & vbLf
  s = s & "    .SetAdaptionStrategy ""ExpertSystem"" " & vbLf
  s = s & "    .MinPasses ""3"" " & vbLf
  s = s & "    .MaxPasses ""12"" " & vbLf
  s = s & "    .ClearStopCriteria " & vbLf
  s = s & "    .MaxDeltaS ""0.02"" " & vbLf
  s = s & "    .NumberOfDeltaSChecks ""1"" " & vbLf
  s = s & "    .EnableInnerSParameterAdaptation ""True"" " & vbLf
  s = s & "    .PropagationConstantAccuracy ""0.005"" " & vbLf
  s = s & "    .NumberOfPropConstChecks ""2"" " & vbLf
  s = s & "    .EnablePortPropagationConstantAdaptation ""True"" " & vbLf
  s = s & "    .RemoveAllUserDefinedStopCriteria " & vbLf
  s = s & "    .AddStopCriterion ""All S-Parameters"", ""0.02"", ""1"", ""True"" " & vbLf
  s = s & "    .AddStopCriterion ""Reflection S-Parameters"", ""0.02"", ""1"", ""False"" " & vbLf
  s = s & "    .AddStopCriterion ""Transmission S-Parameters"", ""0.02"", ""1"", ""False"" " & vbLf
  s = s & "    .AddStopCriterion ""Portmode kz/k0"", ""0.005"", ""2"", ""True"" " & vbLf
  s = s & "    .AddStopCriterion ""All Probes"", ""0.05"", ""2"", ""False"" " & vbLf
  s = s & "    .AddSParameterStopCriterion ""True"", """", """", ""0.02"", ""1"", ""False"" " & vbLf
  s = s & "    .MinimumAcceptedCellGrowth ""0.5"" " & vbLf
  s = s & "    .RefThetaFactor """" " & vbLf
  s = s & "    .SetMinimumMeshCellGrowth ""5"" " & vbLf
  s = s & "    .ErrorEstimatorType ""Automatic"" " & vbLf
  s = s & "    .RefinementType ""Automatic"" " & vbLf
  s = s & "    .SnapToGeometry ""True"" " & vbLf
  s = s & "    .SubsequentChecksOnlyOnce ""False"" " & vbLf
  s = s & "    .WavelengthBasedRefinement ""True"" " & vbLf
  s = s & "    .EnableLinearGrowthLimitation ""True"" " & vbLf
  s = s & "    .SetLinearGrowthLimitation """" " & vbLf
  s = s & "    .SingularEdgeRefinement ""2"" " & vbLf
  s = s & "    .DDMRefinementType ""Automatic"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set 3d mesh adaptation properties", s
  s = ""
  s = s & "Solver.FrequencyRange ""2.3"", ""2.5""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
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
  s = s & "     .StoreSolutionCoefficients ""True"" " & vbLf
  s = s & "     .UseDoublePrecision ""False"" " & vbLf
  s = s & "     .UseDoublePrecision_ML ""True"" " & vbLf
  s = s & "     .MixedOrderSrf ""False"" " & vbLf
  s = s & "     .MixedOrderTet ""False"" " & vbLf
  s = s & "     .PreconditionerAccuracyIntEq ""0.15"" " & vbLf
  s = s & "     .MLFMMAccuracy ""Default"" " & vbLf
  s = s & "     .MinMLFMMBoxSize ""0.3"" " & vbLf
  s = s & "     .UseCFIEForCPECIntEq ""True"" " & vbLf
  s = s & "     .UseFastRCSSweepIntEq ""false"" " & vbLf
  s = s & "     .UseSensitivityAnalysis ""False"" " & vbLf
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
  s = s & "     .MaxCPUs ""128""" & vbLf
  s = s & "     .MaximumNumberOfCPUDevices ""8""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & "     .SetMeshType ""Unstr""" & vbLf
  s = s & "     .Set ""UseDC"", ""0""" & vbLf
  s = s & "End With" & vbLf
  s = s & "UseDistributedComputingForParameters ""False""" & vbLf
  s = s & "MaxNumberOfDistributedComputingParameters ""2""" & vbLf
  s = s & "UseDistributedComputingMemorySetting ""False""" & vbLf
  s = s & "MinDistributedComputingMemoryLimit ""0""" & vbLf
  s = s & "UseDistributedComputingSharedDirectory ""False""" & vbLf
  s = s & "With IESolver" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseFastFrequencySweep ""True"" " & vbLf
  s = s & "     .UseIEGroundPlane ""False"" " & vbLf
  s = s & "     .SetRealGroundMaterialName """" " & vbLf
  s = s & "     .CalcFarFieldInRealGround ""False"" " & vbLf
  s = s & "     .RealGroundModelType ""Auto"" " & vbLf
  s = s & "     .PreconditionerType ""Auto"" " & vbLf
  s = s & "     .ExtendThinWireModelByWireNubs ""False"" " & vbLf
  s = s & "End With" & vbLf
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
  s = s & "     .SetAccuracySetting ""Custom"" " & vbLf
  s = s & "     .CalculateSParaforFieldsources ""True"" " & vbLf
  s = s & "     .ModeTrackingCMA ""True"" " & vbLf
  s = s & "     .NumberOfModesCMA ""3"" " & vbLf
  s = s & "     .StartFrequencyCMA ""-1.0"" " & vbLf
  s = s & "     .SetAccuracySettingCMA ""Default"" " & vbLf
  s = s & "     .FrequencySamplesCMA ""0"" " & vbLf
  s = s & "     .SetMemSettingCMA ""Auto"" " & vbLf
  s = s & "     .CalculateModalWeightingCoefficientsCMA ""True"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define frequency domain solver parameters", s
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
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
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
  s = s & "     .StoreSolutionCoefficients ""True"" " & vbLf
  s = s & "     .UseDoublePrecision ""False"" " & vbLf
  s = s & "     .UseDoublePrecision_ML ""True"" " & vbLf
  s = s & "     .MixedOrderSrf ""False"" " & vbLf
  s = s & "     .MixedOrderTet ""False"" " & vbLf
  s = s & "     .PreconditionerAccuracyIntEq ""0.15"" " & vbLf
  s = s & "     .MLFMMAccuracy ""Default"" " & vbLf
  s = s & "     .MinMLFMMBoxSize ""0.3"" " & vbLf
  s = s & "     .UseCFIEForCPECIntEq ""True"" " & vbLf
  s = s & "     .UseFastRCSSweepIntEq ""false"" " & vbLf
  s = s & "     .UseSensitivityAnalysis ""False"" " & vbLf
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
  s = s & "     .MaxCPUs ""128""" & vbLf
  s = s & "     .MaximumNumberOfCPUDevices ""8""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With IESolver" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseFastFrequencySweep ""True"" " & vbLf
  s = s & "     .UseIEGroundPlane ""False"" " & vbLf
  s = s & "     .SetRealGroundMaterialName """" " & vbLf
  s = s & "     .CalcFarFieldInRealGround ""False"" " & vbLf
  s = s & "     .RealGroundModelType ""Auto"" " & vbLf
  s = s & "     .PreconditionerType ""Auto"" " & vbLf
  s = s & "     .ExtendThinWireModelByWireNubs ""False"" " & vbLf
  s = s & "End With" & vbLf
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
  s = s & "     .SetAccuracySetting ""Custom"" " & vbLf
  s = s & "     .CalculateSParaforFieldsources ""True"" " & vbLf
  s = s & "     .ModeTrackingCMA ""True"" " & vbLf
  s = s & "     .NumberOfModesCMA ""3"" " & vbLf
  s = s & "     .StartFrequencyCMA ""-1.0"" " & vbLf
  s = s & "     .SetAccuracySettingCMA ""Default"" " & vbLf
  s = s & "     .FrequencySamplesCMA ""0"" " & vbLf
  s = s & "     .SetMemSettingCMA ""Auto"" " & vbLf
  s = s & "     .CalculateModalWeightingCoefficientsCMA ""True"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define frequency domain solver parameters", s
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
  s = s & "     .SetPlotMode ""Realized Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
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
  s = s & "     .StoreSettings" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""5"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-1.2"", ""1.2"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.75"", ""0.75"" " & vbLf
  s = s & "     .XrangeAdd ""8"", ""8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""1"", ""7"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Shield ""none"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""3"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-1.2"", ""1.2"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.75"", ""0.75"" " & vbLf
  s = s & "     .XrangeAdd ""8"", ""8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""1"", ""7"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .AddPotentialEdgePicked ""1"", ""positive"", ""copper (annealed):solid2"", ""653"" " & vbLf
  s = s & "     .AddPotentialEdgePicked ""2"", ""negative"", ""copper (annealed):solid5"", ""11"" " & vbLf
  s = s & "     .AddPotentialEdgePicked ""2"", ""negative"", ""copper (annealed):solid5_1"", ""1"" " & vbLf
  s = s & "     .Shield ""none"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
  s = s & "     .ClearOldMultipins " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""3"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-1.2"", ""1.2"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.75"", ""0.75"" " & vbLf
  s = s & "     .XrangeAdd ""8"", ""8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""1"", ""7"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .AddPotentialEdgePicked ""1"", ""positive"", ""copper (annealed):solid2"", ""653"" " & vbLf
  s = s & "     .AddPotentialEdgePicked ""1"", ""negative"", ""copper (annealed):solid5"", ""11"" " & vbLf
  s = s & "     .AddPotentialEdgePicked ""1"", ""negative"", ""copper (annealed):solid5_1"", ""1"" " & vbLf
  s = s & "     .Shield ""none"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .LoadContentForModify ""1"" " & vbLf
  s = s & "     .Label """" " & vbLf
  s = s & "     .Folder """" " & vbLf
  s = s & "     .NumberOfModes ""3"" " & vbLf
  s = s & "     .AdjustPolarization ""False"" " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .TextMaxLimit ""0"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-1.2"", ""1.2"" " & vbLf
  s = s & "     .Yrange ""0"", ""0"" " & vbLf
  s = s & "     .Zrange ""-0.75"", ""0.75"" " & vbLf
  s = s & "     .XrangeAdd ""8"", ""8"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""1"", ""7"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .AddPotentialEdgePicked ""1"", ""negative"", ""copper (annealed)_top:solid1"", ""335"" " & vbLf
  s = s & "     .Shield ""none"" " & vbLf
  s = s & "     .WaveguideMonitor ""False"" " & vbLf
  s = s & "     .Modify " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "modify port: 1", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With FDSolver" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .SetMethod ""Tetrahedral"", ""General purpose"" " & vbLf
  s = s & "     .OrderTet ""Second"" " & vbLf
  s = s & "     .OrderSrf ""First"" " & vbLf
  s = s & "     .Stimulation ""All"", ""All"" " & vbLf
  s = s & "     .ResetExcitationList " & vbLf
  s = s & "     .AutoNormImpedance ""True"" " & vbLf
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
  s = s & "     .StoreSolutionCoefficients ""True"" " & vbLf
  s = s & "     .UseDoublePrecision ""False"" " & vbLf
  s = s & "     .UseDoublePrecision_ML ""True"" " & vbLf
  s = s & "     .MixedOrderSrf ""False"" " & vbLf
  s = s & "     .MixedOrderTet ""False"" " & vbLf
  s = s & "     .PreconditionerAccuracyIntEq ""0.15"" " & vbLf
  s = s & "     .MLFMMAccuracy ""Default"" " & vbLf
  s = s & "     .MinMLFMMBoxSize ""0.3"" " & vbLf
  s = s & "     .UseCFIEForCPECIntEq ""True"" " & vbLf
  s = s & "     .UseFastRCSSweepIntEq ""false"" " & vbLf
  s = s & "     .UseSensitivityAnalysis ""False"" " & vbLf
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
  s = s & "     .MaxCPUs ""128""" & vbLf
  s = s & "     .MaximumNumberOfCPUDevices ""8""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With IESolver" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .UseFastFrequencySweep ""True"" " & vbLf
  s = s & "     .UseIEGroundPlane ""False"" " & vbLf
  s = s & "     .SetRealGroundMaterialName """" " & vbLf
  s = s & "     .CalcFarFieldInRealGround ""False"" " & vbLf
  s = s & "     .RealGroundModelType ""Auto"" " & vbLf
  s = s & "     .PreconditionerType ""Auto"" " & vbLf
  s = s & "     .ExtendThinWireModelByWireNubs ""False"" " & vbLf
  s = s & "End With" & vbLf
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
  s = s & "     .SetAccuracySetting ""Custom"" " & vbLf
  s = s & "     .CalculateSParaforFieldsources ""True"" " & vbLf
  s = s & "     .ModeTrackingCMA ""True"" " & vbLf
  s = s & "     .NumberOfModesCMA ""3"" " & vbLf
  s = s & "     .StartFrequencyCMA ""-1.0"" " & vbLf
  s = s & "     .SetAccuracySettingCMA ""Default"" " & vbLf
  s = s & "     .FrequencySamplesCMA ""0"" " & vbLf
  s = s & "     .SetMemSettingCMA ""Auto"" " & vbLf
  s = s & "     .CalculateModalWeightingCoefficientsCMA ""True"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define frequency domain solver parameters", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""3D"" " & vbLf
  s = s & "     .Vary ""angle2"" " & vbLf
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
  s = s & "     .SetFrequency ""2.4"" " & vbLf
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
  s = s & "     .SetPlotMode ""Realized Gain"" " & vbLf
  s = s & "     .Distance ""1"" " & vbLf
  s = s & "     .UseFarfieldApproximation ""True"" " & vbLf
  s = s & "     .SetScaleLinear ""False"" " & vbLf
  s = s & "     .SetLogRange ""40"" " & vbLf
  s = s & "     .SetLogNorm ""0"" " & vbLf
  s = s & "     .DBUnit ""0"" " & vbLf
  s = s & "     .SetMaxReferenceMode ""abs"" " & vbLf
  s = s & "     .EnableFixPlotMaximum ""False"" " & vbLf
  s = s & "     .SetFixPlotMaximumValue ""1"" " & vbLf
  s = s & "     .SetInverseAxialRatio ""False"" " & vbLf
  s = s & "     .SetAxesType ""user"" " & vbLf
  s = s & "     .SetAntennaType ""isotropic_linear"" " & vbLf
  s = s & "     .Phistart ""1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .Thetastart ""0.000000e+00"", ""1.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .PolarizationVector ""-1.000000e+00"", ""0.000000e+00"", ""0.000000e+00"" " & vbLf
  s = s & "     .SetCoordinateSystemType ""ludwig2ae"" " & vbLf
  s = s & "     .SetAutomaticCoordinateSystem ""True"" " & vbLf
  s = s & "     .SetPolarizationType ""Slant"" " & vbLf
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
  s = s & "End With " & vbLf
  s = s & "" & vbLf
  AddToHistory "farfield plot options", s
  s = ""
  s = s & "Solver.FrequencyRange ""1.4"", ""3.4""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=1.4)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""1.4""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1.4)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=1.5)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""1.5""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1.5)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=1.6)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""1.6""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1.6)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=1.7)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""1.7""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1.7)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=1.8)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""1.8""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1.8)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=1.9)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""1.9""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=1.9)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.1)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.1""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.1)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.2)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.2""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.2)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.3)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.3""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.3)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.5)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.5""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.5)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.6)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.6""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.6)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.7)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.7""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.7)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.8)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.8""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.8)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=2.9)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""2.9""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=2.9)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=3)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""3""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=3)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=3.1)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""3.1""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=3.1)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=3.2)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""3.2""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=3.2)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=3.3)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""3.3""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=3.3)", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & "     .Reset" & vbLf
  s = s & "     .Name ""farfield (f=3.4)""" & vbLf
  s = s & "     .Domain ""Frequency""" & vbLf
  s = s & "     .FieldType ""Farfield""" & vbLf
  s = s & "     .MonitorValue ""3.4""" & vbLf
  s = s & "     .ExportFarfieldSource ""False""" & vbLf
  s = s & "     .UseSubvolume ""False""" & vbLf
  s = s & "     .Coordinates ""Structure""" & vbLf
  s = s & "     .SetSubvolume ""-45.5"", ""45.5"", ""0"", ""170.88"", ""-2.75"", ""2.75""" & vbLf
  s = s & "     .SetSubvolumeOffset ""10"", ""10"", ""10"", ""10"", ""10"", ""10""" & vbLf
  s = s & "     .SetSubvolumeInflateWithOffset ""False""" & vbLf
  s = s & "     .SetSubvolumeOffsetType ""FractionOfWavelength""" & vbLf
  s = s & "     .EnableNearfieldCalculation ""True""" & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=3.4)", s
  Dim nS As Long, nV As Long, i As Long, nm As String, msg As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  nS = Solid.GetNumberOfShapes
  nV = 0
  For i = 0 To nS - 1
    nm = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape nm, x1, x2, y1, y2, z1, z2
    If Abs((z2 - z1) - 1.93) < 0.01 And Abs((x2 - x1) - 1) < 0.01 And Abs((y2 - y1) - 1) < 0.01 Then nV = nV + 1
  Next i
  msg = ""
  If nS <> 23 Then msg = msg & "solids: " & nS & " (expected 23); "
  If nV <> 18 Then msg = msg & "vias D1.0: " & nV & " (expected 18); "
  If msg <> "" Then
    msg = "Model check FAILED: " & msg & vbLf & "Face/edge numbers in Pick...FromId items may differ in this CST version: "
    msg = msg & "re-pick the via faces (define extrude selected) and the potentials of port 1 manually."
    MsgBox msg, vbExclamation
  End If
  Plot.ZoomToStructure
End Sub
