'# MWS Version: Version 2024.1 - Oct 16 2023 - ACIS 33.0.1 -

'# length = mm
'# frequency = GHz
'# time = ns
'# frequency range: fmin = 32 fmax = 35
'# created = '[VERSION]2024.1|33.0.1|20231016[/VERSION]


'@ use template: Antenna - Waveguide_1.cfg

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
'set the units
With Units
    .SetUnit "Length", "mm"
    .SetUnit "Frequency", "GHz"
    .SetUnit "Voltage", "V"
    .SetUnit "Resistance", "Ohm"
    .SetUnit "Inductance", "nH"
    .SetUnit "Temperature",  "degC"
    .SetUnit "Time", "ns"
    .SetUnit "Current", "A"
    .SetUnit "Conductance", "S"
    .SetUnit "Capacitance", "pF"
End With

ThermalSolver.AmbientTemperature "0"

'----------------------------------------------------------------------------

'set the frequency range
Solver.FrequencyRange "32", "35"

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

' switch on FD-TET setting for accurate farfields

FDSolver.ExtrudeOpenBC "True"

Mesh.FPBAAvoidNonRegUnite "True"
Mesh.ConsiderSpaceForLowerMeshLimit "False"
Mesh.MinimumStepNumber "5"

With MeshSettings
     .SetMeshType "Hex"
     .Set "RatioLimitGeometry", "20"
End With

With MeshSettings
     .SetMeshType "HexTLM"
     .Set "RatioLimitGeometry", "20"
End With

PostProcess1D.ActivateOperation "vswr", "true"
PostProcess1D.ActivateOperation "yz-matrices", "true"

With FarfieldPlot
	.ClearCuts ' lateral=phi, polar=theta
	.AddCut "lateral", "0", "1"
	.AddCut "lateral", "90", "1"
	.AddCut "polar", "90", "1"
End With

'----------------------------------------------------------------------------

Dim sDefineAt As String
sDefineAt = "32;33.5;35"
Dim sDefineAtName As String
sDefineAtName = "32;33.5;35"
Dim sDefineAtToken As String
sDefineAtToken = "f="
Dim aFreq() As String
aFreq = Split(sDefineAt, ";")
Dim aNames() As String
aNames = Split(sDefineAtName, ";")

Dim nIndex As Integer
For nIndex = LBound(aFreq) To UBound(aFreq)

Dim zz_val As String
zz_val = aFreq (nIndex)
Dim zz_name As String
zz_name = sDefineAtToken & aNames (nIndex)

' Define E-Field Monitors
With Monitor
    .Reset
    .Name "e-field ("& zz_name &")"
    .Dimension "Volume"
    .Domain "Frequency"
    .FieldType "Efield"
    .MonitorValue  zz_val
    .Create
End With

' Define Farfield Monitors
With Monitor
    .Reset
    .Name "farfield ("& zz_name &")"
    .Domain "Frequency"
    .FieldType "Farfield"
    .MonitorValue  zz_val
    .ExportFarfieldSource "False"
    .Create
End With

Next

'----------------------------------------------------------------------------

With MeshSettings
     .SetMeshType "Hex"
     .Set "Version", 1%
End With

With Mesh
     .MeshType "PBA"
End With

'set the solver type
ChangeSolverType("HF Time Domain")

'----------------------------------------------------------------------------

'@ new component: component1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Component.New "component1"

'@ define cylinder: component1:v1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cylinder 
     .Reset 
     .Name "v1" 
     .Component "component1" 
     .Material "PEC" 
     .OuterRadius "d1/2" 
     .InnerRadius "0" 
     .Axis "z" 
     .Zrange "0", "-h1" 
     .Xcenter "N*d/2-d/2" 
     .Ycenter "N*d/2-d/2" 
     .Segments "0" 
     .Create 
End With

'@ define cylinder: component1:v2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cylinder 
     .Reset 
     .Name "v2" 
     .Component "component1" 
     .Material "PEC" 
     .OuterRadius "d2/2" 
     .InnerRadius "0" 
     .Axis "z" 
     .Zrange "-h1-h2", "-h1" 
     .Xcenter "N*d/2-d/2" 
     .Ycenter "N*d/2-d/2" 
     .Segments "0" 
     .Create 
End With

'@ define material: die

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material 
     .Reset 
     .Name "die"
     .Folder ""
     .Rho "0"
     .ThermalType "Normal"
     .ThermalConductivity "0"
     .SpecificHeat "0", "J/K/kg"
     .DynamicViscosity "0"
     .UseEmissivity "True"
     .Emissivity "0"
     .MetabolicRate "0.0"
     .VoxelConvection "0.0"
     .BloodFlow "0"
     .Absorptance "0"
     .MechanicsType "Unused"
     .IntrinsicCarrierDensity "0"
     .FrqType "all"
     .Type "Normal"
     .MaterialUnit "Frequency", "GHz"
     .MaterialUnit "Geometry", "mm"
     .MaterialUnit "Time", "ns"
     .MaterialUnit "Temperature", "degC"
     .Epsilon "eps"
     .Mu "1"
     .Sigma "0"
     .TanD "0.0"
     .TanDFreq "0.0"
     .TanDGiven "False"
     .TanDModel "ConstTanD"
     .SetConstTanDStrategyEps "AutomaticOrder"
     .ConstTanDModelOrderEps "3"
     .DjordjevicSarkarUpperFreqEps "0"
     .SetElParametricConductivity "False"
     .ReferenceCoordSystem "Global"
     .CoordSystemType "Cartesian"
     .SigmaM "0"
     .TanDM "0.0"
     .TanDMFreq "0.0"
     .TanDMGiven "False"
     .TanDMModel "ConstTanD"
     .SetConstTanDStrategyMu "AutomaticOrder"
     .ConstTanDModelOrderMu "3"
     .DjordjevicSarkarUpperFreqMu "0"
     .SetMagParametricConductivity "False"
     .DispModelEps  "None"
     .DispModelMu "None"
     .DispersiveFittingSchemeEps "Nth Order"
     .MaximalOrderNthModelFitEps "10"
     .ErrorLimitNthModelFitEps "0.1"
     .UseOnlyDataInSimFreqRangeNthModelEps "False"
     .DispersiveFittingSchemeMu "Nth Order"
     .MaximalOrderNthModelFitMu "10"
     .ErrorLimitNthModelFitMu "0.1"
     .UseOnlyDataInSimFreqRangeNthModelMu "False"
     .UseGeneralDispersionEps "False"
     .UseGeneralDispersionMu "False"
     .NLAnisotropy "False"
     .NLAStackingFactor "1"
     .NLADirectionX "1"
     .NLADirectionY "0"
     .NLADirectionZ "0"
     .Colour "0.968627", "0.768627", "0.435294" 
     .Wireframe "False" 
     .Reflection "False" 
     .Allowoutline "True" 
     .Transparentoutline "False" 
     .Transparency "0" 
     .Create
End With

'@ define cylinder: component1:stupenka

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cylinder 
     .Reset 
     .Name "stupenka" 
     .Component "component1" 
     .Material "die" 
     .OuterRadius "dst/2" 
     .InnerRadius "0" 
     .Axis "z" 
     .Zrange "-h1", "hst-h1" 
     .Xcenter "N*d/2-d/2" 
     .Ycenter "N*d/2-d/2" 
     .Segments "0" 
     .Create 
End With

'@ define cylinder: component1:izl2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cylinder 
     .Reset 
     .Name "izl2" 
     .Component "component1" 
     .Material "die" 
     .OuterRadius "dizl2/2" 
     .InnerRadius "0" 
     .Axis "z" 
     .Zrange "hst-h1", "hst-h1+hiz2" 
     .Xcenter "N*d/2-d/2" 
     .Ycenter "N*d/2-d/2" 
     .Segments "0" 
     .Create 
End With

'@ define cone: component1:izl1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cone 
     .Reset 
     .Name "izl1" 
     .Component "component1" 
     .Material "die" 
     .BottomRadius "d2izl1/2" 
     .TopRadius "d1izl1/2" 
     .Axis "z" 
     .Zrange "-h1+hst+hiz2", "-h1+hst+hiz2+hizl1" 
     .Xcenter "N*d/2-d/2" 
     .Ycenter "N*d/2-d/2" 
     .Segments "0" 
     .Create 
End With

'@ boolean add shapes: component1:v1, component1:v2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Add "component1:v1", "component1:v2"

'@ boolean add shapes: component1:izl1, component1:izl2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Add "component1:izl1", "component1:izl2"

'@ boolean add shapes: component1:izl1, component1:stupenka

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Add "component1:izl1", "component1:stupenka"

'@ transform: translate component1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component1" 
     .Vector "0", "-d", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "N-1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: translate component1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component1" 
     .Vector "d", "0", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "False" 
     .Repetitions "1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: translate component1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component1" 
     .Vector "-d", "0", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "N-1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: translate component1_1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component1_1" 
     .Vector "d", "0", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "Nk-1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: rotate component1_1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component1_1" 
     .Origin "Free" 
     .Center "0", "0", "0" 
     .Angle "0", "0", "90" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "3" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Rotate" 
End With

'@ define curve polygon: curve1:polygon_reshetki

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Polygon 
     .Reset 
     .Name "polygon_reshetki" 
     .Curve "curve1" 
     .Point "-0", "(Nk+N/2)*d+pz" 
     .LineTo "(N/2)*d", "(Nk+N/2)*d+pz" 
     .LineTo "N*d/2+d/2+px", "N*d/2+d/2+py" 
     .LineTo "(Nk+N/2)*d+pz", "(N/2)*d" 
     .LineTo "(Nk+N/2)*d+pz", "-0" 
     .LineTo "(Nk+N/2)*d+pz", "-(N/2)*d" 
     .LineTo "N*d/2+d/2+px", "-(N*d/2+d/2+py)" 
     .LineTo "(N/2)*d", "-((Nk+N/2)*d+pz)" 
     .LineTo "-0", "-((Nk+N/2)*d+pz)" 
     .LineTo "-((N/2)*d)", "-((Nk+N/2)*d+pz)" 
     .LineTo "-(N*d/2+d/2+px)", "-(N*d/2+d/2+py)" 
     .LineTo "-((Nk+N/2)*d+pz)", "-((N/2)*d)" 
     .LineTo "-((Nk+N/2)*d+pz)", "-0" 
     .LineTo "-((Nk+N/2)*d+pz)", "(N/2)*d" 
     .LineTo "-(N*d/2+d/2+px)", "N*d/2+d/2+py" 
     .LineTo "-(N*d/2)", "(Nk+N/2)*d+pz" 
     .LineTo "-0", "(Nk+N/2)*d+pz" 
     .Create 
End With

'@ new component: component2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Component.New "component2"

'@ define extrudeprofile: component2:reshetka

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With ExtrudeCurve
     .Reset 
     .Name "reshetka" 
     .Component "component2" 
     .Material "Vacuum" 
     .Thickness "h1+h2+h3" 
     .Twistangle "0.0" 
     .Taperangle "0.0" 
     .DeleteProfile "True" 
     .Curve "curve1:polygon_reshetki" 
     .Create
End With

'@ boolean subtract shapes: component2:reshetka, component1:v1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Subtract "component2:reshetka", "component1:v1"

'@ boolean subtract shapes: component2:reshetka, component1_1:v1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solid.Subtract "component2:reshetka", "component1_1:v1"

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "163", "151"

'@ define port: 1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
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
     .Xrange "1.1", "6.9"
     .Yrange "17.1", "22.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "161", "149"

'@ define port: 2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "2" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-6.9", "-1.1"
     .Yrange "17.1", "22.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "167", "155"

'@ define port: 3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "3" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "1.1", "6.9"
     .Yrange "9.1", "14.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "165", "153"

'@ define port: 4

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "4" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-6.9", "-1.1"
     .Yrange "9.1", "14.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "153", "141"

'@ define port: 5

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "5" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "17.1", "22.9"
     .Yrange "1.1", "6.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "157", "145"

'@ define port: 6

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "6" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "9.1", "14.9"
     .Yrange "1.1", "6.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "139", "127"

'@ define port: 7

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "7" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "1.1", "6.9"
     .Yrange "1.1", "6.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "143", "131"

'@ define port: 8

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "8" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-6.9", "-1.1"
     .Yrange "1.1", "6.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "145", "133"

'@ define port: 9

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "9" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-14.9", "-9.1"
     .Yrange "1.1", "6.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "149", "137"

'@ define port: 10

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "10" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-22.9", "-17.1"
     .Yrange "1.1", "6.9"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "155", "143"

'@ define port: 11

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "11" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "17.1", "22.9"
     .Yrange "-6.9", "-1.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "159", "147"

'@ define port: 12

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "12" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "9.1", "14.9"
     .Yrange "-6.9", "-1.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "137", "125"

'@ define port: 13

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "13" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "1.1", "6.9"
     .Yrange "-6.9", "-1.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "141", "129"

'@ define port: 14

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "14" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-6.9", "-1.1"
     .Yrange "-6.9", "-1.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "147", "135"

'@ define port: 15

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "15" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-14.9", "-9.1"
     .Yrange "-6.9", "-1.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "151", "139"

'@ define port: 16

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "16" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-22.9", "-17.1"
     .Yrange "-6.9", "-1.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "173", "161"

'@ define port: 17

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "17" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "1.1", "6.9"
     .Yrange "-14.9", "-9.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "175", "163"

'@ define port: 18

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "18" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-6.9", "-1.1"
     .Yrange "-14.9", "-9.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "169", "157"

'@ define port: 19

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "19" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "1.1", "6.9"
     .Yrange "-22.9", "-17.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ pick edge

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Pick.PickEdgeFromId "component2:reshetka", "171", "159"

'@ define port: 20

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Port 
     .Reset 
     .PortNumber "20" 
     .Label ""
     .Folder ""
     .NumberOfModes "1"
     .AdjustPolarization "False"
     .PolarizationAngle "0.0"
     .ReferencePlaneDistance "0"
     .TextSize "50"
     .TextMaxLimit "1"
     .Coordinates "Picks"
     .Orientation "positive"
     .PortOnBound "False"
     .ClipPickedPortToBound "False"
     .Xrange "-6.9", "-1.1"
     .Yrange "-22.9", "-17.1"
     .Zrange "-34.1", "-34.1"
     .XrangeAdd "0.0", "0.0"
     .YrangeAdd "0.0", "0.0"
     .ZrangeAdd "0.0", "0.0"
     .SingleEnded "False"
     .WaveguideMonitor "False"
     .Create 
End With

'@ define time domain solver parameters

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Mesh.SetCreator "High Frequency" 

With Solver 
     .Method "Hexahedral"
     .CalculationType "TD-S"
     .StimulationPort "All"
     .StimulationMode "All"
     .SteadyStateLimit "-30"
     .MeshAdaption "False"
     .AutoNormImpedance "False"
     .NormingImpedance "50"
     .CalculateModesOnly "False"
     .SParaSymmetry "False"
     .StoreTDResultsInCache  "False"
     .RunDiscretizerOnly "False"
     .FullDeembedding "False"
     .SuperimposePLWExcitation "False"
     .UseSensitivityAnalysis "False"
End With

'@ new component: component3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Component.New "component3"

'@ define cylinder: component3:vol1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cylinder 
     .Reset 
     .Name "vol1" 
     .Component "component3" 
     .Material "PEC" 
     .OuterRadius "d1/2+r" 
     .InnerRadius "d1/2" 
     .Axis "z" 
     .Zrange "-h1", "0" 
     .Xcenter "N*d/2-d/2" 
     .Ycenter "N*d/2-d/2" 
     .Segments "0" 
     .Create 
End With

'@ define cylinder: component3:vol2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Cylinder 
     .Reset 
     .Name "vol2" 
     .Component "component3" 
     .Material "PEC" 
     .OuterRadius "d2/ 2+r" 
     .InnerRadius "d2/ 2" 
     .Axis "z" 
     .Zrange "-h1-h2", "-h1" 
     .Xcenter "N*d/2-d/2" 
     .Ycenter "N*d/2-d/2" 
     .Segments "0" 
     .Create 
End With

'@ transform: translate component3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component3" 
     .Vector "0", "-d", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "N-1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: translate component3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component3" 
     .Vector "d", "0", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "False" 
     .Repetitions "1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: translate component3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component3" 
     .Vector "-d", "0", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "N-1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: translate component3_1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component3_1" 
     .Vector "d", "0", "0" 
     .UsePickedPoints "False" 
     .InvertPickedPoints "False" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "Nk-1" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Translate" 
End With

'@ transform: rotate component3_1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Transform 
     .Reset 
     .Name "component3_1" 
     .Origin "Free" 
     .Center "0", "0", "0" 
     .Angle "0", "0", "90" 
     .MultipleObjects "True" 
     .GroupObjects "True" 
     .Repetitions "3" 
     .MultipleSelection "False" 
     .Destination "" 
     .Material "" 
     .AutoDestination "True" 
     .Transform "Shape", "Rotate" 
End With

'@ boolean insert shapes: component2:reshetka, component3:vol2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Solid
     .Version 10
     .Insert "component2:reshetka", "component3:vol2" 
     .Version 1
End With

'@ boolean insert shapes: component2:reshetka, component3_1:vol2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Solid
     .Version 10
     .Insert "component2:reshetka", "component3_1:vol2" 
     .Version 1
End With

'@ set mesh properties (Hexahedral)

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Mesh 
     .MeshType "PBA" 
     .SetCreator "High Frequency"
End With 
With MeshSettings 
     .SetMeshType "Hex" 
     .Set "Version", 1%
     'MAX CELL - WAVELENGTH REFINEMENT 
     .Set "StepsPerWaveNear", "5" 
     .Set "StepsPerWaveFar", "5" 
     .Set "WavelengthRefinementSameAsNear", "1" 
     'MAX CELL - GEOMETRY REFINEMENT 
     .Set "StepsPerBoxNear", "10" 
     .Set "StepsPerBoxFar", "1" 
     .Set "MaxStepNear", "0" 
     .Set "MaxStepFar", "0" 
     .Set "ModelBoxDescrNear", "maxedge" 
     .Set "ModelBoxDescrFar", "maxedge" 
     .Set "UseMaxStepAbsolute", "0" 
     .Set "GeometryRefinementSameAsNear", "0" 
     'MIN CELL 
     .Set "UseRatioLimitGeometry", "1" 
     .Set "RatioLimitGeometry", "20" 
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
     .Set "FaceRefinementType", "NONE" 
     .Set "FaceRefinementRatio", "2" 
     .Set "FaceRefinementStep", "0" 
     .Set "FaceRefinementNSteps", "2" 
     .Set "EllipseRefinementType", "NONE" 
     .Set "EllipseRefinementRatio", "2" 
     .Set "EllipseRefinementStep", "0" 
     .Set "EllipseRefinementNSteps", "2" 
     .Set "FaceRefinementBufferLines", "3" 
     .Set "EdgeRefinementType", "RATIO" 
     .Set "EdgeRefinementRatio", "2" 
     .Set "EdgeRefinementStep", "0" 
     .Set "EdgeRefinementBufferLines", "3" 
     .Set "RefineEdgeMaterialGlobal", "0" 
     .Set "RefineAxialEdgeGlobal", "0" 
     .Set "BufferLinesNear", "3" 
     .Set "UseDielectrics", "1" 
     .Set "EquilibrateOn", "1" 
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
     .Set "SnapToTori", "1"
End With 
With Mesh 
     .ConnectivityCheck "True"
     .UsePecEdgeModel "True" 
     .PointAccEnhancement "0" 
     .TSTVersion "0"
	  .PBAVersion "2023101624" 
     .SetCADProcessingMethod "SingleThread21", "1" 
     .SetGPUForMatrixCalculationDisabled "False" 
End With

'@ define solver excitation modes

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Solver 
     .ResetExcitationModes 
     .SParameterPortExcitation "False" 
     .SimultaneousExcitation "True" 
     .SetSimultaneousExcitAutoLabel "True" 
     .SetSimultaneousExcitationLabel "1[0.347,0.0]+2[0.347,0.0]+3[0.726,0.0]+4[0.726,0.0]+5[0.347,0.0]+6[0.726,0.0]..." 
     .SetSimultaneousExcitationOffset "Phaseshift" 
     .PhaseRefFrequency "33.5" 
     .ExcitationSelectionShowAdditionalSettings "False" 
     .ExcitationPortMode "1", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "2", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "3", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "4", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "5", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "6", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "7", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "8", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "9", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "10", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "11", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "12", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "13", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "14", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "15", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "16", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "17", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "18", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "19", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "20", "1", "0.347", "0.0", "default", "True" 
     .DefineExcitation "simultaneous", "1[1.0,0.0]+2[1.0,0.0]+3[1.0,0.0]+4[1.0,0.0]+5[1.0,0.0]+6[1.0,0.0]+7[1.0,0.0]+...", "1" , "1.0", "0.0", "default", "False" 
End With

'@ define time domain solver parameters

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Mesh.SetCreator "High Frequency" 

With Solver 
     .Method "Hexahedral"
     .CalculationType "TD-S"
     .StimulationPort "Selected"
     .StimulationMode "All"
     .SteadyStateLimit "-30"
     .MeshAdaption "False"
     .AutoNormImpedance "False"
     .NormingImpedance "50"
     .CalculateModesOnly "False"
     .SParaSymmetry "False"
     .StoreTDResultsInCache  "False"
     .RunDiscretizerOnly "False"
     .FullDeembedding "False"
     .SuperimposePLWExcitation "False"
     .UseSensitivityAnalysis "False"
End With

'@ farfield plot options

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With FarfieldPlot 
     .Plottype "3D" 
     .Vary "angle2" 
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
     .InvertAxes "False", "False" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Directivity" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .IncludeUnitCellSidewalls "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "0" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1.0" 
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

'@ define solver excitation modes

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Solver 
     .ResetExcitationModes 
     .SParameterPortExcitation "False" 
     .SimultaneousExcitation "True" 
     .SetSimultaneousExcitAutoLabel "True" 
     .SetSimultaneousExcitationLabel "1[0.347,0.0]+2[0.347,0.0]+3[0.726,0.0]+4[0.726,0.0]+5[0.347,0.0]+6[0.726,0.0]..." 
     .SetSimultaneousExcitationOffset "Phaseshift" 
     .PhaseRefFrequency "33.5" 
     .ExcitationSelectionShowAdditionalSettings "False" 
     .ExcitationPortMode "1", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "2", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "3", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "4", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "5", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "6", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "7", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "8", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "9", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "10", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "11", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "12", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "13", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "14", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "15", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "16", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "17", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "18", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "19", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "20", "1", "0.347", "0.0", "default", "True" 
     .DefineExcitation "simultaneous", "1[0.347,0.0]+2[0.347,0.0]+3[0.726,0.0]+4[0.726,0.0]+5[0.347,0.0]+6[0.726,0.0]...", "1" , "1.0", "0.0", "default", "False" 
     .DefineExcitation "simultaneous", "1[1.0,0.0]+2[1.0,0.0]+3[1.0,0.0]+4[1.0,0.0]+5[1.0,0.0]+6[1.0,0.0]+7[1.0,0.0]+...", "1" , "1.0", "0.0", "default", "False" 
End With

'@ farfield plot options

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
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
     .SetStructureTransparent "True" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .InvertAxes "False", "False" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Directivity" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .IncludeUnitCellSidewalls "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "0" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1.0" 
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

'@ set mesh properties (Hexahedral)

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Mesh 
     .MeshType "PBA" 
     .SetCreator "High Frequency"
End With 
With MeshSettings 
     .SetMeshType "Hex" 
     .Set "Version", 1%
     'MAX CELL - WAVELENGTH REFINEMENT 
     .Set "StepsPerWaveNear", "10" 
     .Set "StepsPerWaveFar", "10" 
     .Set "WavelengthRefinementSameAsNear", "1" 
     'MAX CELL - GEOMETRY REFINEMENT 
     .Set "StepsPerBoxNear", "15" 
     .Set "StepsPerBoxFar", "1" 
     .Set "MaxStepNear", "0" 
     .Set "MaxStepFar", "0" 
     .Set "ModelBoxDescrNear", "maxedge" 
     .Set "ModelBoxDescrFar", "maxedge" 
     .Set "UseMaxStepAbsolute", "0" 
     .Set "GeometryRefinementSameAsNear", "0" 
     'MIN CELL 
     .Set "UseRatioLimitGeometry", "1" 
     .Set "RatioLimitGeometry", "20" 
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
     .Set "FaceRefinementType", "NONE" 
     .Set "FaceRefinementRatio", "2" 
     .Set "FaceRefinementStep", "0" 
     .Set "FaceRefinementNSteps", "2" 
     .Set "EllipseRefinementType", "NONE" 
     .Set "EllipseRefinementRatio", "2" 
     .Set "EllipseRefinementStep", "0" 
     .Set "EllipseRefinementNSteps", "2" 
     .Set "FaceRefinementBufferLines", "3" 
     .Set "EdgeRefinementType", "RATIO" 
     .Set "EdgeRefinementRatio", "2" 
     .Set "EdgeRefinementStep", "0" 
     .Set "EdgeRefinementBufferLines", "3" 
     .Set "RefineEdgeMaterialGlobal", "0" 
     .Set "RefineAxialEdgeGlobal", "0" 
     .Set "BufferLinesNear", "3" 
     .Set "UseDielectrics", "1" 
     .Set "EquilibrateOn", "1" 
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
     .Set "SnapToTori", "1"
End With 
With Mesh 
     .ConnectivityCheck "True"
     .UsePecEdgeModel "True" 
     .PointAccEnhancement "0" 
     .TSTVersion "0"
	  .PBAVersion "2023101624" 
     .SetCADProcessingMethod "SingleThread22", "1" 
     .SetGPUForMatrixCalculationDisabled "False" 
End With

'@ farfield plot options

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With FarfieldPlot 
     .Plottype "Cartesian" 
     .Vary "angle1" 
     .Theta "90" 
     .Phi "90" 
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
     .SetFrequency "32" 
     .SetTime "0" 
     .SetColorByValue "True" 
     .DrawStepLines "False" 
     .DrawIsoLongitudeLatitudeLines "False" 
     .ShowStructure "True" 
     .ShowStructureProfile "True" 
     .SetStructureTransparent "True" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .InvertAxes "False", "False" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Directivity" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .IncludeUnitCellSidewalls "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "19.0383" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1.0" 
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

'@ define time domain solver parameters

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Mesh.SetCreator "High Frequency" 

With Solver 
     .Method "Hexahedral"
     .CalculationType "TD-S"
     .StimulationPort "Selected"
     .StimulationMode "All"
     .SteadyStateLimit "-50"
     .MeshAdaption "False"
     .AutoNormImpedance "False"
     .NormingImpedance "50"
     .CalculateModesOnly "False"
     .SParaSymmetry "False"
     .StoreTDResultsInCache  "False"
     .RunDiscretizerOnly "False"
     .FullDeembedding "False"
     .SuperimposePLWExcitation "False"
     .UseSensitivityAnalysis "False"
End With

'@ delete monitors

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Monitor.Delete "e-field (f=32)" 
Monitor.Delete "e-field (f=33.5)" 
Monitor.Delete "e-field (f=35)"

'@ delete monitor: farfield (f=32)

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Monitor.Delete "farfield (f=32)"

'@ set mesh properties (Hexahedral)

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Mesh 
     .MeshType "PBA" 
     .SetCreator "High Frequency"
End With 
With MeshSettings 
     .SetMeshType "Hex" 
     .Set "Version", 1%
     'MAX CELL - WAVELENGTH REFINEMENT 
     .Set "StepsPerWaveNear", "8" 
     .Set "StepsPerWaveFar", "8" 
     .Set "WavelengthRefinementSameAsNear", "1" 
     'MAX CELL - GEOMETRY REFINEMENT 
     .Set "StepsPerBoxNear", "13" 
     .Set "StepsPerBoxFar", "1" 
     .Set "MaxStepNear", "0" 
     .Set "MaxStepFar", "0" 
     .Set "ModelBoxDescrNear", "maxedge" 
     .Set "ModelBoxDescrFar", "maxedge" 
     .Set "UseMaxStepAbsolute", "0" 
     .Set "GeometryRefinementSameAsNear", "0" 
     'MIN CELL 
     .Set "UseRatioLimitGeometry", "1" 
     .Set "RatioLimitGeometry", "20" 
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
     .Set "FaceRefinementType", "NONE" 
     .Set "FaceRefinementRatio", "2" 
     .Set "FaceRefinementStep", "0" 
     .Set "FaceRefinementNSteps", "2" 
     .Set "EllipseRefinementType", "NONE" 
     .Set "EllipseRefinementRatio", "2" 
     .Set "EllipseRefinementStep", "0" 
     .Set "EllipseRefinementNSteps", "2" 
     .Set "FaceRefinementBufferLines", "3" 
     .Set "EdgeRefinementType", "RATIO" 
     .Set "EdgeRefinementRatio", "2" 
     .Set "EdgeRefinementStep", "0" 
     .Set "EdgeRefinementBufferLines", "3" 
     .Set "RefineEdgeMaterialGlobal", "0" 
     .Set "RefineAxialEdgeGlobal", "0" 
     .Set "BufferLinesNear", "3" 
     .Set "UseDielectrics", "1" 
     .Set "EquilibrateOn", "1" 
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
     .Set "SnapToTori", "1"
End With 
With Mesh 
     .ConnectivityCheck "True"
     .UsePecEdgeModel "True" 
     .PointAccEnhancement "0" 
     .TSTVersion "0"
	  .PBAVersion "2023101624" 
     .SetCADProcessingMethod "SingleThread22", "1" 
     .SetGPUForMatrixCalculationDisabled "False" 
End With

'@ define time domain solver parameters

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Mesh.SetCreator "High Frequency" 

With Solver 
     .Method "Hexahedral"
     .CalculationType "TD-S"
     .StimulationPort "Selected"
     .StimulationMode "All"
     .SteadyStateLimit "-40"
     .MeshAdaption "False"
     .AutoNormImpedance "False"
     .NormingImpedance "50"
     .CalculateModesOnly "False"
     .SParaSymmetry "False"
     .StoreTDResultsInCache  "False"
     .RunDiscretizerOnly "False"
     .FullDeembedding "False"
     .SuperimposePLWExcitation "False"
     .UseSensitivityAnalysis "False"
End With

'@ farfield plot options

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With FarfieldPlot 
     .Plottype "Cartesian" 
     .Vary "angle1" 
     .Theta "90" 
     .Phi "90" 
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
     .SetFrequency "35" 
     .SetTime "0" 
     .SetColorByValue "True" 
     .DrawStepLines "False" 
     .DrawIsoLongitudeLatitudeLines "False" 
     .ShowStructure "True" 
     .ShowStructureProfile "True" 
     .SetStructureTransparent "True" 
     .SetFarfieldTransparent "False" 
     .AspectRatio "Free" 
     .ShowGridlines "True" 
     .InvertAxes "False", "False" 
     .SetSpecials "enablepolarextralines" 
     .SetPlotMode "Directivity" 
     .Distance "1" 
     .UseFarfieldApproximation "True" 
     .IncludeUnitCellSidewalls "True" 
     .SetScaleLinear "False" 
     .SetLogRange "40" 
     .SetLogNorm "20.2292" 
     .DBUnit "0" 
     .SetMaxReferenceMode "abs" 
     .EnableFixPlotMaximum "False" 
     .SetFixPlotMaximumValue "1.0" 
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

'@ исправление 1: порты TE11 E||y (AdjustPolarization)

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Port.Delete "1"
Port.Delete "2"
Port.Delete "3"
Port.Delete "4"
Port.Delete "5"
Port.Delete "6"
Port.Delete "7"
Port.Delete "8"
Port.Delete "9"
Port.Delete "10"
Port.Delete "11"
Port.Delete "12"
Port.Delete "13"
Port.Delete "14"
Port.Delete "15"
Port.Delete "16"
Port.Delete "17"
Port.Delete "18"
Port.Delete "19"
Port.Delete "20"
With Port
.Reset
.PortNumber "1"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "1.1", "6.9"
.Yrange "17.1", "22.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "2"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-6.9", "-1.1"
.Yrange "17.1", "22.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "3"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "1.1", "6.9"
.Yrange "9.1", "14.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "4"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-6.9", "-1.1"
.Yrange "9.1", "14.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "5"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "17.1", "22.9"
.Yrange "1.1", "6.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "6"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "9.1", "14.9"
.Yrange "1.1", "6.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "7"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "1.1", "6.9"
.Yrange "1.1", "6.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "8"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-6.9", "-1.1"
.Yrange "1.1", "6.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "9"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-14.9", "-9.1"
.Yrange "1.1", "6.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "10"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-22.9", "-17.1"
.Yrange "1.1", "6.9"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "11"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "17.1", "22.9"
.Yrange "-6.9", "-1.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "12"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "9.1", "14.9"
.Yrange "-6.9", "-1.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "13"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "1.1", "6.9"
.Yrange "-6.9", "-1.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "14"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-6.9", "-1.1"
.Yrange "-6.9", "-1.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "15"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-14.9", "-9.1"
.Yrange "-6.9", "-1.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "16"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-22.9", "-17.1"
.Yrange "-6.9", "-1.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "17"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "1.1", "6.9"
.Yrange "-14.9", "-9.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "18"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-6.9", "-1.1"
.Yrange "-14.9", "-9.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "19"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "1.1", "6.9"
.Yrange "-22.9", "-17.1"
.Zrange "-34.1", "-34.1"
.Create
End With
With Port
.Reset
.PortNumber "20"
.NumberOfModes "1"
.AdjustPolarization "True"
.PolarizationAngle "90.0"
.ReferencePlaneDistance "0"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "False"
.Xrange "-6.9", "-1.1"
.Yrange "-22.9", "-17.1"
.Zrange "-34.1", "-34.1"
.Create
End With

'@ исправление 2: кольца, закрывающие ступеньку d2 -> d1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Component.New "fix"
With Cylinder
.Reset
.Name "ring1"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "4"
.Ycenter "20"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring2"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-4"
.Ycenter "20"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring3"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "4"
.Ycenter "12"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring4"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-4"
.Ycenter "12"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring5"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "20"
.Ycenter "4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring6"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "12"
.Ycenter "4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring7"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "4"
.Ycenter "4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring8"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-4"
.Ycenter "4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring9"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-12"
.Ycenter "4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring10"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-20"
.Ycenter "4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring11"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "20"
.Ycenter "-4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring12"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "12"
.Ycenter "-4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring13"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "4"
.Ycenter "-4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring14"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-4"
.Ycenter "-4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring15"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-12"
.Ycenter "-4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring16"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-20"
.Ycenter "-4"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring17"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "4"
.Ycenter "-12"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring18"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-4"
.Ycenter "-12"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring19"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "4"
.Ycenter "-20"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "ring20"
.Component "fix"
.Material "PEC"
.OuterRadius "d1/2+r"
.InnerRadius "d2/2"
.Axis "z"
.Zrange "-h1-r", "-h1"
.Xcenter "-4"
.Ycenter "-20"
.Segments "0"
.Create
End With

'@ исправление 3: ABS с потерями

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
.Reset
.Name "ABS"
.FrqType "all"
.Type "Normal"
.Epsilon "eps"
.Mu "1"
.TanD "0.0055"
.TanDFreq "34"
.TanDGiven "True"
.TanDModel "ConstTanD"
.Colour "0.97", "0.77", "0.44"
.Create
End With
Solid.ChangeMaterial "component1:izl1", "ABS"
Solid.ChangeMaterial "component1_1:izl1", "ABS"

'@ исправление 4: сетка 12 на ?, мониторы, возбуждение

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With MeshSettings
.SetMeshType "Hex"
.Set "StepsPerWaveNear", "12"
.Set "StepsPerWaveFar", "12"
End With
With Monitor
.Reset
.Name "farfield (f=32)"
.Domain "Frequency"
.FieldType "Farfield"
.MonitorValue "32"
.Create
End With
With Monitor
.Reset
.Name "farfield (f=33)"
.Domain "Frequency"
.FieldType "Farfield"
.MonitorValue "33"
.Create
End With
With Monitor
.Reset
.Name "farfield (f=34)"
.Domain "Frequency"
.FieldType "Farfield"
.MonitorValue "34"
.Create
End With
With Solver 
     .ResetExcitationModes 
     .SParameterPortExcitation "False" 
     .SimultaneousExcitation "True" 
     .SetSimultaneousExcitAutoLabel "True" 
     .SetSimultaneousExcitationLabel "1[0.347,0.0]+2[0.347,0.0]+3[0.726,0.0]+4[0.726,0.0]+5[0.347,0.0]+6[0.726,0.0]..." 
     .SetSimultaneousExcitationOffset "Phaseshift" 
     .PhaseRefFrequency "33.5" 
     .ExcitationSelectionShowAdditionalSettings "False" 
     .ExcitationPortMode "1", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "2", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "3", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "4", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "5", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "6", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "7", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "8", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "9", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "10", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "11", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "12", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "13", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "14", "1", "0.943", "0.0", "default", "True" 
     .ExcitationPortMode "15", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "16", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "17", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "18", "1", "0.726", "0.0", "default", "True" 
     .ExcitationPortMode "19", "1", "0.347", "0.0", "default", "True" 
     .ExcitationPortMode "20", "1", "0.347", "0.0", "default", "True" 
     .DefineExcitation "simultaneous", "1[0.347,0.0]+2[0.347,0.0]+3[0.726,0.0]+4[0.726,0.0]+5[0.347,0.0]+6[0.726,0.0]...", "1" , "1.0", "0.0", "default", "False" 
     .DefineExcitation "simultaneous", "1[1.0,0.0]+2[1.0,0.0]+3[1.0,0.0]+4[1.0,0.0]+5[1.0,0.0]+6[1.0,0.0]+7[1.0,0.0]+...", "1" , "1.0", "0.0", "default", "False" 
End With

