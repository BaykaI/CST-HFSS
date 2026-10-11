'# MWS Version: Version 2020.1 - Oct 21 2019 - ACIS 29.0.1 -

'# length = mm
'# frequency = GHz
'# time = ns
'# frequency range: fmin = 2.3 fmax = 2.5
'# created = '[VERSION]2020.1|29.0.1|20191021[/VERSION]


'@ use template: Antenna - Planar_1.cfg

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
'set the units
With Units
    .Geometry "mm"
    .Frequency "GHz"
    .Voltage "V"
    .Resistance "Ohm"
    .Inductance "H"
    .TemperatureUnit  "Kelvin"
    .Time "ns"
    .Current "A"
    .Conductance "Siemens"
    .Capacitance "F"
End With
'----------------------------------------------------------------------------
'set the frequency range
Solver.FrequencyRange "1", "4"
'----------------------------------------------------------------------------
Plot.DrawBox True
With Background
     .Type "Normal"
     .Epsilon "1.0"
     .Mu "1.0"
     .XminSpace "0.0"
     .XmaxSpace "0.0"
     .YminSpace "0.0"
     .YmaxSpace "0.0"
     .ZminSpace "0.0"
     .ZmaxSpace "0.0"
End With
With Boundary
     .Xmin "expanded open"
     .Xmax "expanded open"
     .Ymin "expanded open"
     .Ymax "expanded open"
     .Zmin "expanded open"
     .Zmax "expanded open"
     .Xsymmetry "none"
     .Ysymmetry "none"
     .Zsymmetry "none"
End With
' optimize mesh settings for planar structures
With Mesh
     .MergeThinPECLayerFixpoints "True"
     .RatioLimit "20"
     .AutomeshRefineAtPecLines "True", "6"
     .FPBAAvoidNonRegUnite "True"
     .ConsiderSpaceForLowerMeshLimit "False"
     .MinimumStepNumber "5"
     .AnisotropicCurvatureRefinement "True"
     .AnisotropicCurvatureRefinementFSM "True"
End With
With MeshSettings
     .SetMeshType "Hex"
     .Set "RatioLimitGeometry", "20"
     .Set "EdgeRefinementOn", "1"
     .Set "EdgeRefinementRatio", "6"
End With
With MeshSettings
     .SetMeshType "HexTLM"
     .Set "RatioLimitGeometry", "20"
End With
With MeshSettings
     .SetMeshType "Tet"
     .Set "VolMeshGradation", "1.5"
     .Set "SrfMeshGradation", "1.5"
End With
' change mesh adaption scheme to energy
' 		(planar structures tend to store high energy
'     	 locally at edges rather than globally in volume)
MeshAdaption3D.SetAdaptionStrategy "Energy"
' switch on FD-TET setting for accurate farfields
FDSolver.ExtrudeOpenBC "True"
PostProcess1D.ActivateOperation "vswr", "true"
PostProcess1D.ActivateOperation "yz-matrices", "true"
With FarfieldPlot
	.ClearCuts ' lateral=phi, polar=theta
	.AddCut "lateral", "0", "1"
	.AddCut "lateral", "90", "1"
	.AddCut "polar", "90", "1"
End With
'----------------------------------------------------------------------------
With MeshSettings
     .SetMeshType "Tet"
     .Set "Version", 1%
End With
With Mesh
     .MeshType "Tetrahedral"
End With
'set the solver type
ChangeSolverType("HF Frequency Domain")
'----------------------------------------------------------------------------

'@ import dxf file: C:\Users\Svyatoslav\Desktop\DXF_corr\DXF_corr\KeepOut.dxf

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With DXF
     .Reset 
     .FileName "*KeepOut.dxf" 
     .AddAllShapes "False" 
     .PreserveHoles "True" 
     .CloseShapes "True" 
     .AsCurves "False" 
     .HealSelfIntersections "False" 
     .Id "1" 
     .SetSimplifyActive "True" 
     .SetSimplifyAngle "5.0" 
     .SetSimplifyRadiusTol "5.0" 
     .SetSimplifyEdgeLength "0.0" 
     .ScaleToUnit "False" 
     .ImportFileUnits "m" 
     .UseModelTolerance "False" 
     .ModelTolerance "0.0001" 
     .ConsiderPolylineStartAndEndWidth "True" 
     .Version "11.3" 
     .DiscardElevationsReadFromDXFFile "True" 
     .AddLayer "fr4_lab", "fr4_lab", "0", "0", "0" 
     .Read
End With

'@ import dxf file: C:\Users\Svyatoslav\Desktop\DXF_corr\DXF_corr\Bottom.dxf

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With DXF
     .Reset 
     .FileName "*Bottom.dxf" 
     .AddAllShapes "False" 
     .PreserveHoles "True" 
     .CloseShapes "True" 
     .AsCurves "False" 
     .HealSelfIntersections "False" 
     .Id "1" 
     .SetSimplifyActive "True" 
     .SetSimplifyAngle "5.0" 
     .SetSimplifyRadiusTol "5.0" 
     .SetSimplifyEdgeLength "0.0" 
     .ScaleToUnit "False" 
     .ImportFileUnits "m" 
     .UseModelTolerance "False" 
     .ModelTolerance "0.0001" 
     .ConsiderPolylineStartAndEndWidth "True" 
     .Version "11.3" 
     .DiscardElevationsReadFromDXFFile "True" 
     .AddLayer "copper (annealed)", "copper (annealed)", "0", "0", "0" 
     .Read
End With

'@ import dxf file: C:\Users\Svyatoslav\Desktop\DXF_corr\DXF_corr\Top.dxf

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With DXF
     .Reset 
     .FileName "*Top.dxf" 
     .AddAllShapes "False" 
     .PreserveHoles "True" 
     .CloseShapes "True" 
     .AsCurves "False" 
     .HealSelfIntersections "False" 
     .Id "1" 
     .SetSimplifyActive "True" 
     .SetSimplifyAngle "5.0" 
     .SetSimplifyRadiusTol "5.0" 
     .SetSimplifyEdgeLength "0.0" 
     .ScaleToUnit "False" 
     .ImportFileUnits "m" 
     .UseModelTolerance "False" 
     .ModelTolerance "0.0001" 
     .ConsiderPolylineStartAndEndWidth "True" 
     .Version "11.3" 
     .DiscardElevationsReadFromDXFFile "True" 
     .AddLayer "copper (annealed)", "copper (annealed)", "0", "0", "0" 
     .Read
End With

'@ delete component: copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Component.Delete "copper (annealed)"

'@ import dxf file: C:\Users\Svyatoslav\Desktop\DXF_corr\DXF_corr\Bottom.dxf

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With DXF
     .Reset 
     .FileName "*Bottom.dxf" 
     .AddAllShapes "False" 
     .PreserveHoles "True" 
     .CloseShapes "True" 
     .AsCurves "False" 
     .HealSelfIntersections "False" 
     .Id "2" 
     .SetSimplifyActive "True" 
     .SetSimplifyAngle "5.0" 
     .SetSimplifyRadiusTol "5.0" 
     .SetSimplifyEdgeLength "0.0" 
     .ScaleToUnit "False" 
     .ImportFileUnits "m" 
     .UseModelTolerance "False" 
     .ModelTolerance "0.0001" 
     .ConsiderPolylineStartAndEndWidth "True" 
     .Version "11.3" 
     .DiscardElevationsReadFromDXFFile "True" 
     .AddLayer "copper (annealed)", "copper (annealed)", "0", "0", "0" 
     .Read
End With

'@ rename component: copper (annealed) to: copper (annealed)_top

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Component.Rename "copper (annealed)", "copper (annealed)_top"

'@ import dxf file: C:\Users\Svyatoslav\Desktop\DXF_corr\DXF_corr\Bottom.dxf

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With DXF
     .Reset 
     .FileName "*Bottom.dxf" 
     .AddAllShapes "False" 
     .PreserveHoles "True" 
     .CloseShapes "True" 
     .AsCurves "False" 
     .HealSelfIntersections "False" 
     .Id "3" 
     .SetSimplifyActive "True" 
     .SetSimplifyAngle "5.0" 
     .SetSimplifyRadiusTol "5.0" 
     .SetSimplifyEdgeLength "0.0" 
     .ScaleToUnit "False" 
     .ImportFileUnits "m" 
     .UseModelTolerance "False" 
     .ModelTolerance "0.0001" 
     .ConsiderPolylineStartAndEndWidth "True" 
     .Version "11.3" 
     .DiscardElevationsReadFromDXFFile "True" 
     .AddLayer "copper (annealed)", "copper (annealed)", "0", "0", "0" 
     .Read
End With

'@ delete component: copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Component.Delete "copper (annealed)"

'@ import dxf file: C:\Users\Svyatoslav\Desktop\DXF_corr\DXF_corr\Top.dxf

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With DXF
     .Reset 
     .FileName "*Top.dxf" 
     .AddAllShapes "False" 
     .PreserveHoles "True" 
     .CloseShapes "True" 
     .AsCurves "False" 
     .HealSelfIntersections "False" 
     .Id "2" 
     .SetSimplifyActive "True" 
     .SetSimplifyAngle "5.0" 
     .SetSimplifyRadiusTol "5.0" 
     .SetSimplifyEdgeLength "0.0" 
     .ScaleToUnit "False" 
     .ImportFileUnits "m" 
     .UseModelTolerance "False" 
     .ModelTolerance "0.0001" 
     .ConsiderPolylineStartAndEndWidth "True" 
     .Version "11.3" 
     .DiscardElevationsReadFromDXFFile "True" 
     .AddLayer "copper (annealed)", "copper (annealed)", "0", "0", "0" 
     .Read
End With

'@ define material: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Material
     .Reset
     .Name "Copper (annealed)"
     .Folder ""
.FrqType "static"
.Type "Normal"
.SetMaterialUnit "Hz", "mm"
.Epsilon "1"
.Mu "1.0"
.Kappa "5.8e+007"
.TanD "0.0"
.TanDFreq "0.0"
.TanDGiven "False"
.TanDModel "ConstTanD"
.KappaM "0"
.TanDM "0.0"
.TanDMFreq "0.0"
.TanDMGiven "False"
.TanDMModel "ConstTanD"
.DispModelEps "None"
.DispModelMu "None"
.DispersiveFittingSchemeEps "Nth Order"
.DispersiveFittingSchemeMu "Nth Order"
.UseGeneralDispersionEps "False"
.UseGeneralDispersionMu "False"
.FrqType "all"
.Type "Lossy metal"
.SetMaterialUnit "GHz", "mm"
.Mu "1.0"
.Kappa "5.8e+007"
.Rho "8930.0"
.ThermalType "Normal"
.ThermalConductivity "401.0"
.SpecificHeat "390", "J/K/kg"
.MetabolicRate "0"
.BloodFlow "0"
.VoxelConvection "0"
.MechanicsType "Isotropic"
.YoungsModulus "120"
.PoissonsRatio "0.33"
.ThermalExpansionRate "17"
.Colour "1", "1", "0"
.Wireframe "False"
.Reflection "False"
.Allowoutline "True"
.Transparentoutline "False"
.Transparency "0"
.Create
End With

'@ change material: copper (annealed):import_21 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_21", "Copper (annealed)"

'@ change material: copper (annealed):import_22 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_22", "Copper (annealed)"

'@ change material: copper (annealed):import_23 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_23", "Copper (annealed)"

'@ change material: copper (annealed):import_24 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_24", "Copper (annealed)"

'@ change material: copper (annealed):import_25 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_25", "Copper (annealed)"

'@ change material: copper (annealed):import_26 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_26", "Copper (annealed)"

'@ change material: copper (annealed):import_27 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_27", "Copper (annealed)"

'@ change material: copper (annealed):import_28 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_28", "Copper (annealed)"

'@ change material: copper (annealed):import_29 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_29", "Copper (annealed)"

'@ change material: copper (annealed):import_30 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_30", "Copper (annealed)"

'@ change material: copper (annealed):import_31 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_31", "Copper (annealed)"

'@ change material: copper (annealed):import_32 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_32", "Copper (annealed)"

'@ change material: copper (annealed):import_33 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_33", "Copper (annealed)"

'@ change material: copper (annealed):import_34 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_34", "Copper (annealed)"

'@ change material: copper (annealed):import_35 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_35", "Copper (annealed)"

'@ change material: copper (annealed):import_36 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_36", "Copper (annealed)"

'@ change material: copper (annealed):import_37 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_37", "Copper (annealed)"

'@ change material: copper (annealed):import_38 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_38", "Copper (annealed)"

'@ change material: copper (annealed):import_39 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_39", "Copper (annealed)"

'@ change material: copper (annealed):import_40 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_40", "Copper (annealed)"

'@ change material: copper (annealed):import_41 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):import_41", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_10 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_10", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_11 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_11", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_12 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_12", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_13 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_13", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_14 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_14", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_15 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_15", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_16 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_16", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_17 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_17", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_18 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_18", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_19 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_19", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_2 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_2", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_20 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_20", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_3 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_3", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_4 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_4", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_5 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_5", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_6 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_6", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_7 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_7", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_8 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_8", "Copper (annealed)"

'@ change material: copper (annealed)_top:import_9 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:import_9", "Copper (annealed)"

'@ delete material: copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Material.Delete "copper (annealed)"

'@ define material: FR-4 (lossy)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Material
     .Reset
     .Name "FR-4 (lossy)"
     .Folder ""
.FrqType "all"
.Type "Normal"
.SetMaterialUnit "GHz", "mm"
.Epsilon "4.3"
.Mu "1.0"
.Kappa "0.0"
.TanD "0.025"
.TanDFreq "10.0"
.TanDGiven "True"
.TanDModel "ConstTanD"
.KappaM "0.0"
.TanDM "0.0"
.TanDMFreq "0.0"
.TanDMGiven "False"
.TanDMModel "ConstKappa"
.DispModelEps "None"
.DispModelMu "None"
.DispersiveFittingSchemeEps "General 1st"
.DispersiveFittingSchemeMu "General 1st"
.UseGeneralDispersionEps "False"
.UseGeneralDispersionMu "False"
.Rho "0.0"
.ThermalType "Normal"
.ThermalConductivity "0.3"
.SetActiveMaterial "all"
.Colour "0.94", "0.82", "0.76"
.Wireframe "False"
.Transparency "0"
.Create
End With

'@ change material: fr4_lab:import_1 to: FR-4 (lossy)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "fr4_lab:import_1", "FR-4 (lossy)"

'@ transform: translate copper (annealed)_top

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Transform 
     .Reset 
     .Name "copper (annealed)_top" 
     .Vector "0", "0", "-h_diel/2" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "False" 
     .GroupObjects "False" 
     .Repetitions "1" 
     .MultipleSelection "False" 
     .Transform "Shape", "Translate" 
End With

'@ transform: translate copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Transform 
     .Reset 
     .Name "copper (annealed)" 
     .Vector "0", "0", "h_diel/2" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "False" 
     .GroupObjects "False" 
     .Repetitions "1" 
     .MultipleSelection "False" 
     .Transform "Shape", "Translate" 
End With

'@ clear picks

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.ClearAllPicks

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "fr4_lab:import_1", "2"

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "fr4_lab:import_1", "4"

'@ define brick: fr4_lab:solid1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Brick
     .Reset 
     .Name "solid1" 
     .Component "fr4_lab" 
     .Material "FR-4 (lossy)" 
     .Xrange "-45.5", "45.5" 
     .Yrange "0", "170.88" 
     .Zrange "-h_diel/2", "h_diel/2" 
     .Create
End With

'@ boolean add shapes: fr4_lab:import_1, fr4_lab:solid1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.Add "fr4_lab:import_1", "fr4_lab:solid1"

'@ clear picks

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.ClearAllPicks

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_3", "330"

'@ define extrude: copper (annealed)_top:solid1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Extrude 
     .Reset 
     .Name "solid1" 
     .Component "copper (annealed)_top" 
     .Material "Copper (annealed)" 
     .Mode "Picks" 
     .Height "-h" 
     .Twist "0.0" 
     .Taper "0.0" 
     .UsePicksForHeight "False" 
     .DeleteBaseFaceSolid "False" 
     .KeepMaterials "False" 
     .ClearPickedFace "True" 
     .Create 
End With

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_41", "271"

'@ define extrude: copper (annealed):solid2

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Extrude 
     .Reset 
     .Name "solid2" 
     .Component "copper (annealed)" 
     .Material "Copper (annealed)" 
     .Mode "Picks" 
     .Height "h" 
     .Twist "0.0" 
     .Taper "0.0" 
     .UsePicksForHeight "False" 
     .DeleteBaseFaceSolid "False" 
     .KeepMaterials "False" 
     .ClearPickedFace "True" 
     .Create 
End With

'@ clear picks

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.ClearAllPicks

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_34", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_38", "3"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_37", "3"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_36", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_35", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_33", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_31", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_40", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_39", "3"

'@ define extrude selected

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Extrude 
     .Reset 
     .Name "solid3" 
     .NumberOfPickedFaces "9" 
     .PickHeightDeterminedByFirstFace "True" 
     .Component "copper (annealed)" 
     .Material "Copper (annealed)" 
     .Mode "MultiplePicks" 
     .Height "-h_diel" 
     .Twist "0.0" 
     .Taper "0.0" 
     .UsePicksForHeight "False" 
     .DeleteBaseFaceSolid "False" 
     .KeepMaterials "False" 
     .ClearPickedFace "True" 
     .Create 
End With

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_4", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_2", "2"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_17", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_18", "2"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_6", "2"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_7", "5"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_19", "2"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed)_top:import_20", "3"

'@ define extrude selected

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Extrude 
     .Reset 
     .Name "solid4" 
     .NumberOfPickedFaces "8" 
     .PickHeightDeterminedByFirstFace "True" 
     .Component "copper (annealed)" 
     .Material "Copper (annealed)" 
     .Mode "MultiplePicks" 
     .Height "h_diel" 
     .Twist "0.0" 
     .Taper "0.0" 
     .UsePicksForHeight "False" 
     .DeleteBaseFaceSolid "False" 
     .KeepMaterials "False" 
     .ClearPickedFace "True" 
     .Create 
End With

'@ delete shape: copper (annealed):import_41

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.Delete "copper (annealed):import_41"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_21", "12"

'@ pick face

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickFaceFromId "copper (annealed):import_32", "12"

'@ define extrude selected

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Extrude 
     .Reset 
     .Name "solid5" 
     .NumberOfPickedFaces "2" 
     .PickHeightDeterminedByFirstFace "True" 
     .Component "copper (annealed)" 
     .Material "Copper (annealed)" 
     .Mode "MultiplePicks" 
     .Height "h" 
     .Twist "0.0" 
     .Taper "0.0" 
     .UsePicksForHeight "False" 
     .DeleteBaseFaceSolid "False" 
     .KeepMaterials "False" 
     .ClearPickedFace "True" 
     .Create 
End With

'@ delete shapes

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.Delete "copper (annealed):import_21" 
Solid.Delete "copper (annealed):import_22" 
Solid.Delete "copper (annealed):import_23" 
Solid.Delete "copper (annealed):import_24" 
Solid.Delete "copper (annealed):import_25" 
Solid.Delete "copper (annealed):import_26" 
Solid.Delete "copper (annealed):import_27" 
Solid.Delete "copper (annealed):import_28" 
Solid.Delete "copper (annealed):import_29" 
Solid.Delete "copper (annealed):import_30" 
Solid.Delete "copper (annealed):import_31" 
Solid.Delete "copper (annealed):import_32" 
Solid.Delete "copper (annealed):import_33" 
Solid.Delete "copper (annealed):import_34" 
Solid.Delete "copper (annealed):import_35" 
Solid.Delete "copper (annealed):import_36" 
Solid.Delete "copper (annealed):import_37" 
Solid.Delete "copper (annealed):import_38" 
Solid.Delete "copper (annealed):import_39" 
Solid.Delete "copper (annealed):import_40"

'@ delete shapes

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.Delete "copper (annealed)_top:import_10" 
Solid.Delete "copper (annealed)_top:import_11" 
Solid.Delete "copper (annealed)_top:import_12" 
Solid.Delete "copper (annealed)_top:import_13" 
Solid.Delete "copper (annealed)_top:import_14" 
Solid.Delete "copper (annealed)_top:import_15" 
Solid.Delete "copper (annealed)_top:import_16" 
Solid.Delete "copper (annealed)_top:import_17" 
Solid.Delete "copper (annealed)_top:import_18" 
Solid.Delete "copper (annealed)_top:import_19" 
Solid.Delete "copper (annealed)_top:import_2" 
Solid.Delete "copper (annealed)_top:import_20" 
Solid.Delete "copper (annealed)_top:import_3" 
Solid.Delete "copper (annealed)_top:import_4" 
Solid.Delete "copper (annealed)_top:import_5" 
Solid.Delete "copper (annealed)_top:import_6" 
Solid.Delete "copper (annealed)_top:import_7" 
Solid.Delete "copper (annealed)_top:import_8" 
Solid.Delete "copper (annealed)_top:import_9"

'@ clear picks

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.ClearAllPicks

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "copper (annealed)_top:solid1", "223"

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "copper (annealed)_top:solid1", "225"

'@ pick edge

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEdgeFromId "copper (annealed):solid2", "653", "435"

'@ define port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .PortNumber "1" 
     .Label "" 
     .Folder "" 
     .NumberOfModes "1" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-20", "20" 
     .Yrange "0", "0" 
     .Zrange "-0.75", "0.75" 
     .XrangeAdd "2", "2" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "2", "2" 
     .SingleEnded "False" 
     .WaveguideMonitor "False" 
     .Create 
End With

'@ change solver type

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
ChangeSolverType "HF Time Domain"

'@ set mesh properties (Hexahedral)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Mesh 
     .MeshType "PBA" 
     .SetCreator "High Frequency"
End With 
With MeshSettings 
     .SetMeshType "Hex" 
     .Set "Version", 1%
     'MAX CELL - WAVELENGTH REFINEMENT 
     .Set "StepsPerWaveNear", "25" 
     .Set "StepsPerWaveFar", "25" 
     .Set "WavelengthRefinementSameAsNear", "1" 
     'MAX CELL - GEOMETRY REFINEMENT 
     .Set "StepsPerBoxNear", "30" 
     .Set "StepsPerBoxFar", "1" 
     .Set "MaxStepNear", "0" 
     .Set "MaxStepFar", "0" 
     .Set "ModelBoxDescrNear", "maxedge" 
     .Set "ModelBoxDescrFar", "maxedge" 
     .Set "UseMaxStepAbsolute", "0" 
     .Set "GeometryRefinementSameAsNear", "0" 
     'MIN CELL 
     .Set "UseRatioLimitGeometry", "1" 
     .Set "RatioLimitGeometry", "30" 
     .Set "MinStepGeometryX", "0" 
     .Set "MinStepGeometryY", "0" 
     .Set "MinStepGeometryZ", "0" 
     .Set "UseSameMinStepGeometryXYZ", "1" 
End With 
With MeshSettings 
     .Set "PlaneMergeVersion", "2" 
End With 
With MeshSettings 
     .SetMeshType "Hex" 
     .Set "FaceRefinementOn", "0" 
     .Set "FaceRefinementPolicy", "2" 
     .Set "FaceRefinementRatio", "2" 
     .Set "FaceRefinementStep", "0" 
     .Set "FaceRefinementNSteps", "2" 
     .Set "EllipseRefinementOn", "0" 
     .Set "EllipseRefinementPolicy", "2" 
     .Set "EllipseRefinementRatio", "2" 
     .Set "EllipseRefinementStep", "0" 
     .Set "EllipseRefinementNSteps", "2" 
     .Set "FaceRefinementBufferLines", "3" 
     .Set "EdgeRefinementOn", "1" 
     .Set "EdgeRefinementPolicy", "1" 
     .Set "EdgeRefinementRatio", "6" 
     .Set "EdgeRefinementStep", "0" 
     .Set "EdgeRefinementBufferLines", "3" 
     .Set "RefineEdgeMaterialGlobal", "0" 
     .Set "RefineAxialEdgeGlobal", "0" 
     .Set "BufferLinesNear", "3" 
     .Set "UseDielectrics", "1" 
     .Set "EquilibrateOn", "0" 
     .Set "Equilibrate", "1.5" 
     .Set "IgnoreThinPanelMaterial", "0" 
End With 
With MeshSettings 
     .SetMeshType "Hex" 
     .Set "SnapToAxialEdges", "1"
     .Set "SnapToPlanes", "1"
     .Set "SnapToSpheres", "1"
     .Set "SnapToEllipses", "1"
     .Set "SnapToCylinders", "1"
     .Set "SnapToCylinderCenters", "1"
     .Set "SnapToEllipseCenters", "1"
End With 
With Discretizer 
     .ConnectivityCheck "True"
     .UsePecEdgeModel "True" 
     .PointAccEnhancement "0" 
     .TSTVersion "0"
	  .PBAVersion "2019102120" 
End With

'@ define time domain solver acceleration

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Solver 
     .UseParallelization "True"
     .MaximumNumberOfThreads "128"
     .MaximumNumberOfCPUDevices "2"
     .RemoteCalculation "False"
     .UseDistributedComputing "False"
     .MaxNumberOfDistributedComputingPorts "64"
     .DistributeMatrixCalculation "True"
     .MPIParallelization "False"
     .HardwareAcceleration "True"
     .MaximumNumberOfGPUs "1"
End With
UseDistributedComputingForParameters "False"
MaxNumberOfDistributedComputingParameters "2"
UseDistributedComputingMemorySetting "False"
MinDistributedComputingMemoryLimit "0"
UseDistributedComputingSharedDirectory "False"

'@ define time domain solver parameters

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Mesh.SetCreator "High Frequency" 
With Solver 
     .Method "Hexahedral"
     .CalculationType "TD-S"
     .StimulationPort "All"
     .StimulationMode "All"
     .SteadyStateLimit "-40"
     .MeshAdaption "False"
     .AutoNormImpedance "False"
     .NormingImpedance "50"
     .CalculateModesOnly "False"
     .SParaSymmetry "False"
     .StoreTDResultsInCache  "False"
     .FullDeembedding "False"
     .SuperimposePLWExcitation "False"
     .UseSensitivityAnalysis "False"
End With

'@ define farfield monitor: farfield (f=2.4)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Monitor 
     .Reset 
     .Name "farfield (f=2.4)" 
     .Domain "Frequency" 
     .FieldType "Farfield" 
     .MonitorValue "2.4" 
     .ExportFarfieldSource "False" 
     .UseSubvolume "False" 
     .Coordinates "Structure" 
     .SetSubvolume "-45.5", "45.5", "0", "170.88", "-2.75", "2.75" 
     .SetSubvolumeOffset "10", "10", "10", "10", "10", "10" 
     .SetSubvolumeInflateWithOffset "False" 
     .SetSubvolumeOffsetType "FractionOfWavelength" 
     .EnableNearfieldCalculation "True" 
     .Create 
End With

'@ define monitors (using linear step)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Monitor
          .Reset 
          .Domain "Frequency"
          .FieldType "Farfield"
          .ExportFarfieldSource "False" 
          .UseSubvolume "False" 
          .Coordinates "Structure" 
          .SetSubvolume "-45.5", "45.5", "0", "170.88", "-2.75", "2.75" 
          .SetSubvolumeOffset "10", "10", "10", "10", "10", "10" 
          .SetSubvolumeInflateWithOffset "False" 
          .SetSubvolumeOffsetType "FractionOfWavelength" 
          .EnableNearfieldCalculation "True" 
          .CreateUsingLinearStep "2", "3", "0.1"
End With

'@ define farfield monitor: farfield (f=1)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Monitor 
     .Reset 
     .Name "farfield (f=1)" 
     .Domain "Frequency" 
     .FieldType "Farfield" 
     .MonitorValue "1" 
     .ExportFarfieldSource "False" 
     .UseSubvolume "False" 
     .Coordinates "Structure" 
     .SetSubvolume "-45.5", "45.5", "0", "170.88", "-2.75", "2.75" 
     .SetSubvolumeOffset "10", "10", "10", "10", "10", "10" 
     .SetSubvolumeInflateWithOffset "False" 
     .SetSubvolumeOffsetType "FractionOfWavelength" 
     .EnableNearfieldCalculation "True" 
     .Create 
End With

'@ define monitors (using linear step)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Monitor
          .Reset 
          .Domain "Frequency"
          .FieldType "Farfield"
          .ExportFarfieldSource "False" 
          .UseSubvolume "False" 
          .Coordinates "Structure" 
          .SetSubvolume "-45.5", "45.5", "0", "170.88", "-2.75", "2.75" 
          .SetSubvolumeOffset "10", "10", "10", "10", "10", "10" 
          .SetSubvolumeInflateWithOffset "False" 
          .SetSubvolumeOffsetType "FractionOfWavelength" 
          .EnableNearfieldCalculation "True" 
          .CreateUsingLinearStep "1.5", "3.5", "0.5"
End With

'@ define monitor: h-field (f=2.4)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Monitor 
     .Reset 
     .Name "h-field (f=2.4)" 
     .Dimension "Volume" 
     .Domain "Frequency" 
     .FieldType "Hfield" 
     .MonitorValue "2.4" 
     .UseSubvolume "False" 
     .Coordinates "Structure" 
     .SetSubvolume "-45.5", "45.5", "0", "170.88", "-2.75", "2.75" 
     .SetSubvolumeOffset "0.0", "0.0", "0.0", "0.0", "0.0", "0.0" 
     .SetSubvolumeInflateWithOffset "False" 
     .Create 
End With

'@ clear picks

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.ClearAllPicks

'@ pick center point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickCenterpointFromId "copper (annealed):solid4_4", "2"

'@ transform: translate copper (annealed):solid4

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Transform 
     .Reset 
     .Name "copper (annealed):solid4" 
     .Vector "1.6", "0", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "False" 
     .Repetitions "1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .Transform "Shape", "Translate" 
End With

'@ define material: FR-4 (loss free)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Material
     .Reset
     .Name "FR-4 (loss free)"
     .Folder ""
.FrqType "all"
.Type "Normal"
.SetMaterialUnit "GHz", "mm"
.Epsilon "4.3"
.Mu "1.0"
.Kappa "0.0"
.TanD "0.0"
.TanDFreq "0.0"
.TanDGiven "False"
.TanDModel "ConstTanD"
.KappaM "0.0"
.TanDM "0.0"
.TanDMFreq "0.0"
.TanDMGiven "False"
.TanDMModel "ConstKappa"
.DispModelEps "None"
.DispModelMu "None"
.DispersiveFittingSchemeEps "General 1st"
.DispersiveFittingSchemeMu "General 1st"
.UseGeneralDispersionEps "False"
.UseGeneralDispersionMu "False"
.Rho "0.0"
.ThermalType "Normal"
.ThermalConductivity "0.3"
.SetActiveMaterial "all"
.Colour "0.75", "0.95", "0.85"
.Wireframe "False"
.Transparency "0"
.Create
End With

'@ change material: fr4_lab:import_1 to: FR-4 (loss free)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "fr4_lab:import_1", "FR-4 (loss free)"

'@ clear picks

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.ClearAllPicks

'@ define frequency range

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solver.FrequencyRange "1", "4"

'@ delete port: port1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Port.Delete "1"

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "copper (annealed):solid5", "1"

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "copper (annealed):solid5_1", "1"

'@ pick mid point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickMidpointFromId "copper (annealed)_top:solid1", "335"

'@ define port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .PortNumber "1" 
     .Label "" 
     .Folder "" 
     .NumberOfModes "1" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-7.3", "7.3" 
     .Yrange "0", "0" 
     .Zrange "-0.417", "0.417" 
     .XrangeAdd "1", "1" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "1", "1" 
     .SingleEnded "False" 
     .WaveguideMonitor "False" 
     .Create 
End With

'@ change material: copper (annealed):solid2 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid2", "PEC"

'@ change material: copper (annealed):solid3 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3", "PEC"

'@ change material: copper (annealed):solid3_1 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_1", "PEC"

'@ change material: copper (annealed):solid3_2 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_2", "PEC"

'@ change material: copper (annealed):solid3_3 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_3", "PEC"

'@ change material: copper (annealed):solid3_4 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_4", "PEC"

'@ change material: copper (annealed):solid3_5 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_5", "PEC"

'@ change material: copper (annealed):solid3_6 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_6", "PEC"

'@ change material: copper (annealed):solid3_7 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_7", "PEC"

'@ change material: copper (annealed):solid3_8 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_8", "PEC"

'@ change material: copper (annealed):solid4 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4", "PEC"

'@ change material: copper (annealed):solid4_1 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_1", "PEC"

'@ change material: copper (annealed):solid4_2 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_2", "PEC"

'@ change material: copper (annealed):solid4_3 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_3", "PEC"

'@ change material: copper (annealed):solid4_4 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_4", "PEC"

'@ change material: copper (annealed):solid4_5 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_5", "PEC"

'@ change material: copper (annealed):solid4_6 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_6", "PEC"

'@ change material: copper (annealed):solid4_7 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_7", "PEC"

'@ change material: copper (annealed):solid4_8 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_8", "PEC"

'@ change material: copper (annealed):solid5 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid5", "PEC"

'@ change material: copper (annealed):solid5_1 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid5_1", "PEC"

'@ change material: copper (annealed)_top:solid1 to: PEC

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:solid1", "PEC"

'@ delete port: port1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Port.Delete "1"

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "copper (annealed):solid2", "437"

'@ pick end point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickEndpointFromId "copper (annealed):solid2", "435"

'@ pick mid point

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Pick.PickMidpointFromId "copper (annealed)_top:solid1", "335"

'@ define port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .PortNumber "1" 
     .Label "" 
     .Folder "" 
     .NumberOfModes "1" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-1.2", "1.2" 
     .Yrange "0", "0" 
     .Zrange "-0.417", "0.417" 
     .XrangeAdd "1", "1" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "1", "1" 
     .SingleEnded "False" 
     .WaveguideMonitor "False" 
     .Create 
End With

'@ farfield plot options

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With FarfieldPlot 
     .Plottype "3D" 
     .Vary "angle1" 
     .Theta "90" 
     .Phi "90" 
     .Step "5" 
     .Step2 "5" 
     .SetLockSteps "True" 
     .SetPlotRangeOnly "False" 
     .SetThetaStart "0" 
     .SetThetaEnd "180" 
     .SetPhiStart "0" 
     .SetPhiEnd "360" 
     .SetTheta360 "False" 
     .SymmetricRange "False" 
     .SetTimeDomainFF "False" 
     .SetFrequency "-1" 
     .SetTime "0" 
     .SetColorByValue "True" 
     .DrawStepLines "False" 
     .DrawIsoLongitudeLatitudeLines "False" 
     .ShowStructure "False" 
     .ShowStructureProfile "False" 
     .SetStructureTransparent "False" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Realized Gain" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "0" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1" 
     .SetInverseAxialRatio "False" 
     .SetAxesType "user" 
     .SetAntennaType "unknown" 
     .Phistart "1.000000e+00", "0.000000e+00", "0.000000e+00" 
     .Thetastart "0.000000e+00", "0.000000e+00", "1.000000e+00" 
     .PolarizationVector "0.000000e+00", "1.000000e+00", "0.000000e+00" 
     .SetCoordinateSystemType "spherical" 
     .SetAutomaticCoordinateSystem "True" 
     .SetPolarizationType "Linear" 
     .SlantAngle 0.000000e+00 
     .Origin "bbox" 
     .Userorigin "0.000000e+00", "0.000000e+00", "0.000000e+00" 
     .SetUserDecouplingPlane "False" 
     .UseDecouplingPlane "False" 
     .DecouplingPlaneAxis "X" 
     .DecouplingPlanePosition "0.000000e+00" 
     .LossyGround "False" 
     .GroundEpsilon "1" 
     .GroundKappa "0" 
     .EnablePhaseCenterCalculation "False" 
     .SetPhaseCenterAngularLimit "3.000000e+01" 
     .SetPhaseCenterComponent "boresight" 
     .SetPhaseCenterPlane "both" 
     .ShowPhaseCenter "True" 
     .ClearCuts 
     .AddCut "lateral", "0", "1"  
     .AddCut "lateral", "90", "1"  
     .AddCut "polar", "90", "1"  
     .StoreSettings
End With

'@ change material: copper (annealed):solid2 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid2", "Copper (annealed)"

'@ change material: copper (annealed):solid3 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3", "Copper (annealed)"

'@ change material: copper (annealed):solid3_1 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_1", "Copper (annealed)"

'@ change material: copper (annealed):solid3_2 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_2", "Copper (annealed)"

'@ change material: copper (annealed):solid3_3 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_3", "Copper (annealed)"

'@ change material: copper (annealed):solid3_4 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_4", "Copper (annealed)"

'@ change material: copper (annealed):solid3_5 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_5", "Copper (annealed)"

'@ change material: copper (annealed):solid3_6 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_6", "Copper (annealed)"

'@ change material: copper (annealed):solid3_7 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_7", "Copper (annealed)"

'@ change material: copper (annealed):solid3_8 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid3_8", "Copper (annealed)"

'@ change material: copper (annealed):solid4 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4", "Copper (annealed)"

'@ change material: copper (annealed):solid4_1 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_1", "Copper (annealed)"

'@ change material: copper (annealed):solid4_2 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_2", "Copper (annealed)"

'@ change material: copper (annealed):solid4_3 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_3", "Copper (annealed)"

'@ change material: copper (annealed):solid4_4 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_4", "Copper (annealed)"

'@ change material: copper (annealed):solid4_5 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_5", "Copper (annealed)"

'@ change material: copper (annealed):solid4_6 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_6", "Copper (annealed)"

'@ change material: copper (annealed):solid4_7 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_7", "Copper (annealed)"

'@ change material: copper (annealed):solid4_8 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid4_8", "Copper (annealed)"

'@ change material: copper (annealed):solid5 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid5", "Copper (annealed)"

'@ change material: copper (annealed):solid5_1 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed):solid5_1", "Copper (annealed)"

'@ change material: copper (annealed)_top:solid1 to: Copper (annealed)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "copper (annealed)_top:solid1", "Copper (annealed)"

'@ change material: fr4_lab:import_1 to: FR-4 (lossy)

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solid.ChangeMaterial "fr4_lab:import_1", "FR-4 (lossy)"

'@ define time domain solver parameters

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Mesh.SetCreator "High Frequency" 
With Solver 
     .Method "Hexahedral"
     .CalculationType "TD-S"
     .StimulationPort "All"
     .StimulationMode "All"
     .SteadyStateLimit "-40"
     .MeshAdaption "False"
     .AutoNormImpedance "True"
     .NormingImpedance "50"
     .CalculateModesOnly "False"
     .SParaSymmetry "False"
     .StoreTDResultsInCache  "False"
     .FullDeembedding "False"
     .SuperimposePLWExcitation "False"
     .UseSensitivityAnalysis "False"
End With

'@ farfield plot options

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With FarfieldPlot 
     .Plottype "3D" 
     .Vary "angle1" 
     .Theta "90" 
     .Phi "90" 
     .Step "5" 
     .Step2 "5" 
     .SetLockSteps "True" 
     .SetPlotRangeOnly "False" 
     .SetThetaStart "0" 
     .SetThetaEnd "180" 
     .SetPhiStart "0" 
     .SetPhiEnd "360" 
     .SetTheta360 "False" 
     .SymmetricRange "False" 
     .SetTimeDomainFF "False" 
     .SetFrequency "-1" 
     .SetTime "0" 
     .SetColorByValue "True" 
     .DrawStepLines "False" 
     .DrawIsoLongitudeLatitudeLines "False" 
     .ShowStructure "True" 
     .ShowStructureProfile "True" 
     .SetStructureTransparent "False" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Realized Gain" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "0" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1" 
     .SetInverseAxialRatio "False" 
     .SetAxesType "user" 
     .SetAntennaType "unknown" 
     .Phistart "1.000000e+00", "0.000000e+00", "0.000000e+00" 
     .Thetastart "0.000000e+00", "0.000000e+00", "1.000000e+00" 
     .PolarizationVector "0.000000e+00", "1.000000e+00", "0.000000e+00" 
     .SetCoordinateSystemType "spherical" 
     .SetAutomaticCoordinateSystem "True" 
     .SetPolarizationType "Linear" 
     .SlantAngle 0.000000e+00 
     .Origin "bbox" 
     .Userorigin "0.000000e+00", "0.000000e+00", "0.000000e+00" 
     .SetUserDecouplingPlane "False" 
     .UseDecouplingPlane "False" 
     .DecouplingPlaneAxis "X" 
     .DecouplingPlanePosition "0.000000e+00" 
     .LossyGround "False" 
     .GroundEpsilon "1" 
     .GroundKappa "0" 
     .EnablePhaseCenterCalculation "False" 
     .SetPhaseCenterAngularLimit "3.000000e+01" 
     .SetPhaseCenterComponent "boresight" 
     .SetPhaseCenterPlane "both" 
     .ShowPhaseCenter "True" 
     .ClearCuts 
     .AddCut "lateral", "0", "1"  
     .AddCut "lateral", "90", "1"  
     .AddCut "polar", "90", "1"  
     .StoreSettings
End With

'@ change solver type

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
ChangeSolverType "HF Frequency Domain"

'@ modify port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .LoadContentForModify "1" 
     .Label "" 
     .Folder "" 
     .NumberOfModes "3" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-1.2", "1.2" 
     .Yrange "0", "0" 
     .Zrange "-1.5", "1.5" 
     .XrangeAdd "8", "8" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "1", "7" 
     .SingleEnded "False" 
     .Shield "none" 
     .WaveguideMonitor "False" 
     .Modify 
End With

'@ delete monitors

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Monitor.Delete "farfield (f=1)" 
Monitor.Delete "farfield (f=1.5)" 
Monitor.Delete "farfield (f=2)" 
Monitor.Delete "farfield (f=2.1)" 
Monitor.Delete "farfield (f=2.2)" 
Monitor.Delete "farfield (f=2.3)" 
Monitor.Delete "farfield (f=2.5)" 
Monitor.Delete "farfield (f=2.6)" 
Monitor.Delete "farfield (f=2.7)" 
Monitor.Delete "farfield (f=2.8)" 
Monitor.Delete "farfield (f=2.9)" 
Monitor.Delete "farfield (f=3)" 
Monitor.Delete "farfield (f=3.5)" 
Monitor.Delete "h-field (f=2.4)"

'@ set 3d mesh adaptation properties

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With MeshAdaption3D
    .SetType "HighFrequencyTet" 
    .SetAdaptionStrategy "ExpertSystem" 
    .MinPasses "3" 
    .MaxPasses "12" 
    .ClearStopCriteria 
    .MaxDeltaS "0.02" 
    .NumberOfDeltaSChecks "1" 
    .EnableInnerSParameterAdaptation "True" 
    .PropagationConstantAccuracy "0.005" 
    .NumberOfPropConstChecks "2" 
    .EnablePortPropagationConstantAdaptation "True" 
    .RemoveAllUserDefinedStopCriteria 
    .AddStopCriterion "All S-Parameters", "0.02", "1", "True" 
    .AddStopCriterion "Reflection S-Parameters", "0.02", "1", "False" 
    .AddStopCriterion "Transmission S-Parameters", "0.02", "1", "False" 
    .AddStopCriterion "Portmode kz/k0", "0.005", "2", "True" 
    .AddStopCriterion "All Probes", "0.05", "2", "False" 
    .AddSParameterStopCriterion "True", "", "", "0.02", "1", "False" 
    .MinimumAcceptedCellGrowth "0.5" 
    .RefThetaFactor "" 
    .SetMinimumMeshCellGrowth "5" 
    .ErrorEstimatorType "Automatic" 
    .RefinementType "Automatic" 
    .SnapToGeometry "True" 
    .SubsequentChecksOnlyOnce "False" 
    .WavelengthBasedRefinement "True" 
    .EnableLinearGrowthLimitation "True" 
    .SetLinearGrowthLimitation "" 
    .SingularEdgeRefinement "2" 
    .DDMRefinementType "Automatic" 
End With

'@ define frequency range

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Solver.FrequencyRange "2.3", "2.5"

'@ define frequency domain solver parameters

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Mesh.SetCreator "High Frequency" 
With FDSolver
     .Reset 
     .SetMethod "Tetrahedral", "General purpose" 
     .OrderTet "Second" 
     .OrderSrf "First" 
     .Stimulation "All", "All" 
     .ResetExcitationList 
     .AutoNormImpedance "False" 
     .NormingImpedance "50" 
     .ModesOnly "False" 
     .ConsiderPortLossesTet "True" 
     .SetShieldAllPorts "False" 
     .AccuracyHex "1e-6" 
     .AccuracyTet "1e-4" 
     .AccuracySrf "1e-3" 
     .LimitIterations "False" 
     .MaxIterations "0" 
     .SetCalcBlockExcitationsInParallel "True", "True", "" 
     .StoreAllResults "False" 
     .StoreResultsInCache "False" 
     .UseHelmholtzEquation "True" 
     .LowFrequencyStabilization "True" 
     .Type "Auto" 
     .MeshAdaptionHex "False" 
     .MeshAdaptionTet "True" 
     .AcceleratedRestart "True" 
     .FreqDistAdaptMode "Distributed" 
     .NewIterativeSolver "True" 
     .TDCompatibleMaterials "False" 
     .ExtrudeOpenBC "True" 
     .SetOpenBCTypeHex "Default" 
     .SetOpenBCTypeTet "Default" 
     .AddMonitorSamples "True" 
     .CalcPowerLoss "True" 
     .CalcPowerLossPerComponent "False" 
     .StoreSolutionCoefficients "True" 
     .UseDoublePrecision "False" 
     .UseDoublePrecision_ML "True" 
     .MixedOrderSrf "False" 
     .MixedOrderTet "False" 
     .PreconditionerAccuracyIntEq "0.15" 
     .MLFMMAccuracy "Default" 
     .MinMLFMMBoxSize "0.3" 
     .UseCFIEForCPECIntEq "True" 
     .UseFastRCSSweepIntEq "false" 
     .UseSensitivityAnalysis "False" 
     .RemoveAllStopCriteria "Hex"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Hex", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Hex", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Hex", "False"
     .RemoveAllStopCriteria "Tet"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Tet", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Tet", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Tet", "False"
     .AddStopCriterion "All Probes", "0.05", "2", "Tet", "True"
     .RemoveAllStopCriteria "Srf"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Srf", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Srf", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Srf", "False"
     .SweepMinimumSamples "3" 
     .SetNumberOfResultDataSamples "1001" 
     .SetResultDataSamplingMode "Automatic" 
     .SweepWeightEvanescent "1.0" 
     .AccuracyROM "1e-4" 
     .AddSampleInterval "", "", "1", "Automatic", "True" 
     .AddSampleInterval "", "", "", "Automatic", "False" 
     .MPIParallelization "False"
     .UseDistributedComputing "False"
     .NetworkComputingStrategy "RunRemote"
     .NetworkComputingJobCount "3"
     .UseParallelization "True"
     .MaxCPUs "128"
     .MaximumNumberOfCPUDevices "8"
End With
With MeshSettings
     .SetMeshType "Unstr"
     .Set "UseDC", "0"
End With
UseDistributedComputingForParameters "False"
MaxNumberOfDistributedComputingParameters "2"
UseDistributedComputingMemorySetting "False"
MinDistributedComputingMemoryLimit "0"
UseDistributedComputingSharedDirectory "False"
With IESolver
     .Reset 
     .UseFastFrequencySweep "True" 
     .UseIEGroundPlane "False" 
     .SetRealGroundMaterialName "" 
     .CalcFarFieldInRealGround "False" 
     .RealGroundModelType "Auto" 
     .PreconditionerType "Auto" 
     .ExtendThinWireModelByWireNubs "False" 
End With
With IESolver
     .SetFMMFFCalcStopLevel "0" 
     .SetFMMFFCalcNumInterpPoints "6" 
     .UseFMMFarfieldCalc "True" 
     .SetCFIEAlpha "0.500000" 
     .LowFrequencyStabilization "False" 
     .LowFrequencyStabilizationML "True" 
     .Multilayer "False" 
     .SetiMoMACC_I "0.0001" 
     .SetiMoMACC_M "0.0001" 
     .DeembedExternalPorts "True" 
     .SetOpenBC_XY "True" 
     .OldRCSSweepDefintion "False" 
     .SetRCSOptimizationProperties "True", "100", "0.00001" 
     .SetAccuracySetting "Custom" 
     .CalculateSParaforFieldsources "True" 
     .ModeTrackingCMA "True" 
     .NumberOfModesCMA "3" 
     .StartFrequencyCMA "-1.0" 
     .SetAccuracySettingCMA "Default" 
     .FrequencySamplesCMA "0" 
     .SetMemSettingCMA "Auto" 
     .CalculateModalWeightingCoefficientsCMA "True" 
End With

'@ farfield plot options

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With FarfieldPlot 
     .Plottype "3D" 
     .Vary "angle1" 
     .Theta "90" 
     .Phi "90" 
     .Step "5" 
     .Step2 "5" 
     .SetLockSteps "True" 
     .SetPlotRangeOnly "False" 
     .SetThetaStart "0" 
     .SetThetaEnd "180" 
     .SetPhiStart "0" 
     .SetPhiEnd "360" 
     .SetTheta360 "False" 
     .SymmetricRange "False" 
     .SetTimeDomainFF "False" 
     .SetFrequency "-1" 
     .SetTime "0" 
     .SetColorByValue "True" 
     .DrawStepLines "False" 
     .DrawIsoLongitudeLatitudeLines "False" 
     .ShowStructure "True" 
     .ShowStructureProfile "True" 
     .SetStructureTransparent "False" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Directivity" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "0" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1" 
     .SetInverseAxialRatio "False" 
     .SetAxesType "user" 
     .SetAntennaType "unknown" 
     .Phistart "1.000000e+00", "0.000000e+00", "0.000000e+00" 
     .Thetastart "0.000000e+00", "0.000000e+00", "1.000000e+00" 
     .PolarizationVector "0.000000e+00", "1.000000e+00", "0.000000e+00" 
     .SetCoordinateSystemType "spherical" 
     .SetAutomaticCoordinateSystem "True" 
     .SetPolarizationType "Linear" 
     .SlantAngle 0.000000e+00 
     .Origin "bbox" 
     .Userorigin "0.000000e+00", "0.000000e+00", "0.000000e+00" 
     .SetUserDecouplingPlane "False" 
     .UseDecouplingPlane "False" 
     .DecouplingPlaneAxis "X" 
     .DecouplingPlanePosition "0.000000e+00" 
     .LossyGround "False" 
     .GroundEpsilon "1" 
     .GroundKappa "0" 
     .EnablePhaseCenterCalculation "False" 
     .SetPhaseCenterAngularLimit "3.000000e+01" 
     .SetPhaseCenterComponent "boresight" 
     .SetPhaseCenterPlane "both" 
     .ShowPhaseCenter "True" 
     .ClearCuts 
     .AddCut "lateral", "0", "1"  
     .AddCut "lateral", "90", "1"  
     .AddCut "polar", "90", "1"  
     .StoreSettings
End With

'@ define frequency domain solver parameters

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Mesh.SetCreator "High Frequency" 
With FDSolver
     .Reset 
     .SetMethod "Tetrahedral", "General purpose" 
     .OrderTet "Second" 
     .OrderSrf "First" 
     .Stimulation "All", "All" 
     .ResetExcitationList 
     .AutoNormImpedance "False" 
     .NormingImpedance "50" 
     .ModesOnly "False" 
     .ConsiderPortLossesTet "True" 
     .SetShieldAllPorts "False" 
     .AccuracyHex "1e-6" 
     .AccuracyTet "1e-4" 
     .AccuracySrf "1e-3" 
     .LimitIterations "False" 
     .MaxIterations "0" 
     .SetCalcBlockExcitationsInParallel "True", "True", "" 
     .StoreAllResults "False" 
     .StoreResultsInCache "False" 
     .UseHelmholtzEquation "True" 
     .LowFrequencyStabilization "True" 
     .Type "Auto" 
     .MeshAdaptionHex "False" 
     .MeshAdaptionTet "True" 
     .AcceleratedRestart "True" 
     .FreqDistAdaptMode "Distributed" 
     .NewIterativeSolver "True" 
     .TDCompatibleMaterials "False" 
     .ExtrudeOpenBC "True" 
     .SetOpenBCTypeHex "Default" 
     .SetOpenBCTypeTet "Default" 
     .AddMonitorSamples "True" 
     .CalcPowerLoss "True" 
     .CalcPowerLossPerComponent "False" 
     .StoreSolutionCoefficients "True" 
     .UseDoublePrecision "False" 
     .UseDoublePrecision_ML "True" 
     .MixedOrderSrf "False" 
     .MixedOrderTet "False" 
     .PreconditionerAccuracyIntEq "0.15" 
     .MLFMMAccuracy "Default" 
     .MinMLFMMBoxSize "0.3" 
     .UseCFIEForCPECIntEq "True" 
     .UseFastRCSSweepIntEq "false" 
     .UseSensitivityAnalysis "False" 
     .RemoveAllStopCriteria "Hex"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Hex", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Hex", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Hex", "False"
     .RemoveAllStopCriteria "Tet"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Tet", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Tet", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Tet", "False"
     .AddStopCriterion "All Probes", "0.05", "2", "Tet", "True"
     .RemoveAllStopCriteria "Srf"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Srf", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Srf", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Srf", "False"
     .SweepMinimumSamples "3" 
     .SetNumberOfResultDataSamples "1001" 
     .SetResultDataSamplingMode "Automatic" 
     .SweepWeightEvanescent "1.0" 
     .AccuracyROM "1e-4" 
     .AddSampleInterval "", "", "1", "Automatic", "True" 
     .AddSampleInterval "", "", "", "Automatic", "False" 
     .MPIParallelization "False"
     .UseDistributedComputing "False"
     .NetworkComputingStrategy "RunRemote"
     .NetworkComputingJobCount "3"
     .UseParallelization "True"
     .MaxCPUs "128"
     .MaximumNumberOfCPUDevices "8"
End With
With IESolver
     .Reset 
     .UseFastFrequencySweep "True" 
     .UseIEGroundPlane "False" 
     .SetRealGroundMaterialName "" 
     .CalcFarFieldInRealGround "False" 
     .RealGroundModelType "Auto" 
     .PreconditionerType "Auto" 
     .ExtendThinWireModelByWireNubs "False" 
End With
With IESolver
     .SetFMMFFCalcStopLevel "0" 
     .SetFMMFFCalcNumInterpPoints "6" 
     .UseFMMFarfieldCalc "True" 
     .SetCFIEAlpha "0.500000" 
     .LowFrequencyStabilization "False" 
     .LowFrequencyStabilizationML "True" 
     .Multilayer "False" 
     .SetiMoMACC_I "0.0001" 
     .SetiMoMACC_M "0.0001" 
     .DeembedExternalPorts "True" 
     .SetOpenBC_XY "True" 
     .OldRCSSweepDefintion "False" 
     .SetRCSOptimizationProperties "True", "100", "0.00001" 
     .SetAccuracySetting "Custom" 
     .CalculateSParaforFieldsources "True" 
     .ModeTrackingCMA "True" 
     .NumberOfModesCMA "3" 
     .StartFrequencyCMA "-1.0" 
     .SetAccuracySettingCMA "Default" 
     .FrequencySamplesCMA "0" 
     .SetMemSettingCMA "Auto" 
     .CalculateModalWeightingCoefficientsCMA "True" 
End With

'@ farfield plot options

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With FarfieldPlot 
     .Plottype "3D" 
     .Vary "angle1" 
     .Theta "90" 
     .Phi "90" 
     .Step "5" 
     .Step2 "5" 
     .SetLockSteps "True" 
     .SetPlotRangeOnly "False" 
     .SetThetaStart "0" 
     .SetThetaEnd "180" 
     .SetPhiStart "0" 
     .SetPhiEnd "360" 
     .SetTheta360 "False" 
     .SymmetricRange "False" 
     .SetTimeDomainFF "False" 
     .SetFrequency "-1" 
     .SetTime "0" 
     .SetColorByValue "True" 
     .DrawStepLines "False" 
     .DrawIsoLongitudeLatitudeLines "False" 
     .ShowStructure "True" 
     .ShowStructureProfile "True" 
     .SetStructureTransparent "False" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Realized Gain" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "0" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1" 
     .SetInverseAxialRatio "False" 
     .SetAxesType "user" 
     .SetAntennaType "unknown" 
     .Phistart "1.000000e+00", "0.000000e+00", "0.000000e+00" 
     .Thetastart "0.000000e+00", "0.000000e+00", "1.000000e+00" 
     .PolarizationVector "0.000000e+00", "1.000000e+00", "0.000000e+00" 
     .SetCoordinateSystemType "spherical" 
     .SetAutomaticCoordinateSystem "True" 
     .SetPolarizationType "Linear" 
     .SlantAngle 0.000000e+00 
     .Origin "bbox" 
     .Userorigin "0.000000e+00", "0.000000e+00", "0.000000e+00" 
     .SetUserDecouplingPlane "False" 
     .UseDecouplingPlane "False" 
     .DecouplingPlaneAxis "X" 
     .DecouplingPlanePosition "0.000000e+00" 
     .LossyGround "False" 
     .GroundEpsilon "1" 
     .GroundKappa "0" 
     .EnablePhaseCenterCalculation "False" 
     .SetPhaseCenterAngularLimit "3.000000e+01" 
     .SetPhaseCenterComponent "boresight" 
     .SetPhaseCenterPlane "both" 
     .ShowPhaseCenter "True" 
     .ClearCuts 
     .AddCut "lateral", "0", "1"  
     .AddCut "lateral", "90", "1"  
     .AddCut "polar", "90", "1"  
     .StoreSettings
End With

'@ modify port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .LoadContentForModify "1" 
     .Label "" 
     .Folder "" 
     .NumberOfModes "5" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-1.2", "1.2" 
     .Yrange "0", "0" 
     .Zrange "-0.75", "0.75" 
     .XrangeAdd "8", "8" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "1", "7" 
     .SingleEnded "False" 
     .Shield "none" 
     .WaveguideMonitor "False" 
     .Modify 
End With

'@ modify port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .LoadContentForModify "1" 
     .Label "" 
     .Folder "" 
     .NumberOfModes "3" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-1.2", "1.2" 
     .Yrange "0", "0" 
     .Zrange "-0.75", "0.75" 
     .XrangeAdd "8", "8" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "1", "7" 
     .SingleEnded "False" 
     .AddPotentialEdgePicked "1", "positive", "copper (annealed):solid2", "653" 
     .AddPotentialEdgePicked "2", "negative", "copper (annealed):solid5", "11" 
     .AddPotentialEdgePicked "2", "negative", "copper (annealed):solid5_1", "1" 
     .Shield "none" 
     .WaveguideMonitor "False" 
     .Modify 
End With

'@ modify port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .LoadContentForModify "1" 
     .ClearOldMultipins 
     .Label "" 
     .Folder "" 
     .NumberOfModes "3" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-1.2", "1.2" 
     .Yrange "0", "0" 
     .Zrange "-0.75", "0.75" 
     .XrangeAdd "8", "8" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "1", "7" 
     .SingleEnded "False" 
     .AddPotentialEdgePicked "1", "positive", "copper (annealed):solid2", "653" 
     .AddPotentialEdgePicked "1", "negative", "copper (annealed):solid5", "11" 
     .AddPotentialEdgePicked "1", "negative", "copper (annealed):solid5_1", "1" 
     .Shield "none" 
     .WaveguideMonitor "False" 
     .Modify 
End With

'@ modify port: 1

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With Port 
     .Reset 
     .LoadContentForModify "1" 
     .Label "" 
     .Folder "" 
     .NumberOfModes "3" 
     .AdjustPolarization "False" 
     .PolarizationAngle "0.0" 
     .ReferencePlaneDistance "0" 
     .TextSize "50" 
     .TextMaxLimit "0" 
     .Coordinates "Picks" 
     .Orientation "positive" 
     .PortOnBound "False" 
     .ClipPickedPortToBound "False" 
     .Xrange "-1.2", "1.2" 
     .Yrange "0", "0" 
     .Zrange "-0.75", "0.75" 
     .XrangeAdd "8", "8" 
     .YrangeAdd "0.0", "0.0" 
     .ZrangeAdd "1", "7" 
     .SingleEnded "False" 
     .AddPotentialEdgePicked "1", "negative", "copper (annealed)_top:solid1", "335" 
     .Shield "none" 
     .WaveguideMonitor "False" 
     .Modify 
End With

'@ define frequency domain solver parameters

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
Mesh.SetCreator "High Frequency" 
With FDSolver
     .Reset 
     .SetMethod "Tetrahedral", "General purpose" 
     .OrderTet "Second" 
     .OrderSrf "First" 
     .Stimulation "All", "All" 
     .ResetExcitationList 
     .AutoNormImpedance "True" 
     .NormingImpedance "50" 
     .ModesOnly "False" 
     .ConsiderPortLossesTet "True" 
     .SetShieldAllPorts "False" 
     .AccuracyHex "1e-6" 
     .AccuracyTet "1e-4" 
     .AccuracySrf "1e-3" 
     .LimitIterations "False" 
     .MaxIterations "0" 
     .SetCalcBlockExcitationsInParallel "True", "True", "" 
     .StoreAllResults "False" 
     .StoreResultsInCache "False" 
     .UseHelmholtzEquation "True" 
     .LowFrequencyStabilization "True" 
     .Type "Auto" 
     .MeshAdaptionHex "False" 
     .MeshAdaptionTet "True" 
     .AcceleratedRestart "True" 
     .FreqDistAdaptMode "Distributed" 
     .NewIterativeSolver "True" 
     .TDCompatibleMaterials "False" 
     .ExtrudeOpenBC "True" 
     .SetOpenBCTypeHex "Default" 
     .SetOpenBCTypeTet "Default" 
     .AddMonitorSamples "True" 
     .CalcPowerLoss "True" 
     .CalcPowerLossPerComponent "False" 
     .StoreSolutionCoefficients "True" 
     .UseDoublePrecision "False" 
     .UseDoublePrecision_ML "True" 
     .MixedOrderSrf "False" 
     .MixedOrderTet "False" 
     .PreconditionerAccuracyIntEq "0.15" 
     .MLFMMAccuracy "Default" 
     .MinMLFMMBoxSize "0.3" 
     .UseCFIEForCPECIntEq "True" 
     .UseFastRCSSweepIntEq "false" 
     .UseSensitivityAnalysis "False" 
     .RemoveAllStopCriteria "Hex"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Hex", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Hex", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Hex", "False"
     .RemoveAllStopCriteria "Tet"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Tet", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Tet", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Tet", "False"
     .AddStopCriterion "All Probes", "0.05", "2", "Tet", "True"
     .RemoveAllStopCriteria "Srf"
     .AddStopCriterion "All S-Parameters", "0.01", "2", "Srf", "True"
     .AddStopCriterion "Reflection S-Parameters", "0.01", "2", "Srf", "False"
     .AddStopCriterion "Transmission S-Parameters", "0.01", "2", "Srf", "False"
     .SweepMinimumSamples "3" 
     .SetNumberOfResultDataSamples "1001" 
     .SetResultDataSamplingMode "Automatic" 
     .SweepWeightEvanescent "1.0" 
     .AccuracyROM "1e-4" 
     .AddSampleInterval "", "", "1", "Automatic", "True" 
     .AddSampleInterval "", "", "", "Automatic", "False" 
     .MPIParallelization "False"
     .UseDistributedComputing "False"
     .NetworkComputingStrategy "RunRemote"
     .NetworkComputingJobCount "3"
     .UseParallelization "True"
     .MaxCPUs "128"
     .MaximumNumberOfCPUDevices "8"
End With
With IESolver
     .Reset 
     .UseFastFrequencySweep "True" 
     .UseIEGroundPlane "False" 
     .SetRealGroundMaterialName "" 
     .CalcFarFieldInRealGround "False" 
     .RealGroundModelType "Auto" 
     .PreconditionerType "Auto" 
     .ExtendThinWireModelByWireNubs "False" 
End With
With IESolver
     .SetFMMFFCalcStopLevel "0" 
     .SetFMMFFCalcNumInterpPoints "6" 
     .UseFMMFarfieldCalc "True" 
     .SetCFIEAlpha "0.500000" 
     .LowFrequencyStabilization "False" 
     .LowFrequencyStabilizationML "True" 
     .Multilayer "False" 
     .SetiMoMACC_I "0.0001" 
     .SetiMoMACC_M "0.0001" 
     .DeembedExternalPorts "True" 
     .SetOpenBC_XY "True" 
     .OldRCSSweepDefintion "False" 
     .SetRCSOptimizationProperties "True", "100", "0.00001" 
     .SetAccuracySetting "Custom" 
     .CalculateSParaforFieldsources "True" 
     .ModeTrackingCMA "True" 
     .NumberOfModesCMA "3" 
     .StartFrequencyCMA "-1.0" 
     .SetAccuracySettingCMA "Default" 
     .FrequencySamplesCMA "0" 
     .SetMemSettingCMA "Auto" 
     .CalculateModalWeightingCoefficientsCMA "True" 
End With

'@ farfield plot options

'[VERSION]2020.1|29.0.1|20191021[/VERSION]
With FarfieldPlot 
     .Plottype "3D" 
     .Vary "angle2" 
     .Theta "0" 
     .Phi "0" 
     .Step "1" 
     .Step2 "1" 
     .SetLockSteps "True" 
     .SetPlotRangeOnly "False" 
     .SetThetaStart "0" 
     .SetThetaEnd "180" 
     .SetPhiStart "0" 
     .SetPhiEnd "360" 
     .SetTheta360 "True" 
     .SymmetricRange "True" 
     .SetTimeDomainFF "False" 
     .SetFrequency "2.4" 
     .SetTime "0" 
     .SetColorByValue "True" 
     .DrawStepLines "False" 
     .DrawIsoLongitudeLatitudeLines "False" 
     .ShowStructure "True" 
     .ShowStructureProfile "True" 
     .SetStructureTransparent "False" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Realized Gain" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "0" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1" 
     .SetInverseAxialRatio "False" 
     .SetAxesType "user" 
     .SetAntennaType "isotropic_linear" 
     .Phistart "1.000000e+00", "0.000000e+00", "0.000000e+00" 
     .Thetastart "0.000000e+00", "1.000000e+00", "0.000000e+00" 
     .PolarizationVector "-1.000000e+00", "0.000000e+00", "0.000000e+00" 
     .SetCoordinateSystemType "ludwig2ae" 
     .SetAutomaticCoordinateSystem "True" 
     .SetPolarizationType "Slant" 
     .SlantAngle 0.000000e+00 
     .Origin "bbox" 
     .Userorigin "0.000000e+00", "0.000000e+00", "0.000000e+00" 
     .SetUserDecouplingPlane "False" 
     .UseDecouplingPlane "False" 
     .DecouplingPlaneAxis "X" 
     .DecouplingPlanePosition "0.000000e+00" 
     .LossyGround "False" 
     .GroundEpsilon "1" 
     .GroundKappa "0" 
     .EnablePhaseCenterCalculation "False" 
     .SetPhaseCenterAngularLimit "3.000000e+01" 
     .SetPhaseCenterComponent "boresight" 
     .SetPhaseCenterPlane "both" 
     .ShowPhaseCenter "True" 
     .ClearCuts 
     .AddCut "lateral", "0", "1"  
     .AddCut "lateral", "90", "1"  
     .AddCut "polar", "90", "1"  

     .StoreSettings
End With 


