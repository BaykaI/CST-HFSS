' Horn_SquareLens2_11-15G_WaveguideFed — Horn Antenna/11-15G_SquareHorn2_WaveguideFed.cst
' Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)
' CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "L", "110"
  StoreParameter "a", "4"
  StoreParameter "b", "9"
  StoreParameter "ll", "6"
  StoreParameter "lll", "2.3"
  StoreParameter "w", "14.5"
  StoreParameter "z", "-sqr((930.25*2/b/b+1)*a*a)"
  s = ""
  s = s & "Component.New ""component1""" & vbLf
  AddToHistory "new component: component1", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid1"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-w/2"", ""w/2"" " & vbLf
  s = s & "     .Yrange ""-w/2"", ""w/2"" " & vbLf
  s = s & "     .Zrange ""30"", ""30"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid1", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid2"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-30.5"", ""30.5"" " & vbLf
  s = s & "     .Yrange ""-30.5"", ""30.5"" " & vbLf
  s = s & "     .Zrange ""110"", ""110"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid2", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid2"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid1"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Loft " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid3"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Tangency ""0.0"" " & vbLf
  s = s & "     .CreateNew " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define loft: component1:solid3", s
  s = ""
  s = s & "With Units " & vbLf
  s = s & "     .Geometry ""mm"" " & vbLf
  s = s & "     .Frequency ""GHz"" " & vbLf
  s = s & "     .Time ""s"" " & vbLf
  s = s & "     .TemperatureUnit ""Kelvin"" " & vbLf
  s = s & "     .Voltage ""V"" " & vbLf
  s = s & "     .Current ""A"" " & vbLf
  s = s & "     .Resistance ""Ohm"" " & vbLf
  s = s & "     .Conductance ""S"" " & vbLf
  s = s & "     .Capacitance ""PikoF"" " & vbLf
  s = s & "     .Inductance ""NanoH"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define units", s
  s = ""
  s = s & "With Background " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Type ""Normal"" " & vbLf
  s = s & "     .Epsilon ""1.0"" " & vbLf
  s = s & "     .Mue ""1.0"" " & vbLf
  s = s & "     .ElConductivity ""0.0"" " & vbLf
  s = s & "     .ThermalType ""Normal"" " & vbLf
  s = s & "     .ThermalConductivity ""0.0"" " & vbLf
  s = s & "     .HeatCapacity ""0.0"" " & vbLf
  s = s & "     .Rho ""0.0"" " & vbLf
  s = s & "     .XminSpace ""0.0"" " & vbLf
  s = s & "     .XmaxSpace ""0.0"" " & vbLf
  s = s & "     .YminSpace ""0.0"" " & vbLf
  s = s & "     .YmaxSpace ""0.0"" " & vbLf
  s = s & "     .ZminSpace ""0.0"" " & vbLf
  s = s & "     .ZmaxSpace ""0.0"" " & vbLf
  s = s & "     .ApplyInAllDirections ""False"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define background", s
  s = ""
  s = s & "Solver.FrequencyRange ""10"", ""15""" & vbLf
  AddToHistory "define frequency range", s
  s = ""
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
  s = s & "     .XminThermal ""isothermal"" " & vbLf
  s = s & "     .XmaxThermal ""isothermal"" " & vbLf
  s = s & "     .YminThermal ""isothermal"" " & vbLf
  s = s & "     .YmaxThermal ""isothermal"" " & vbLf
  s = s & "     .ZminThermal ""isothermal"" " & vbLf
  s = s & "     .ZmaxThermal ""isothermal"" " & vbLf
  s = s & "     .XsymmetryThermal ""none"" " & vbLf
  s = s & "     .YsymmetryThermal ""none"" " & vbLf
  s = s & "     .ZsymmetryThermal ""none"" " & vbLf
  s = s & "     .ApplyInAllDirections ""False"" " & vbLf
  s = s & "     .XminTemperature """" " & vbLf
  s = s & "     .XminTemperatureType ""None"" " & vbLf
  s = s & "     .XmaxTemperature """" " & vbLf
  s = s & "     .XmaxTemperatureType ""None"" " & vbLf
  s = s & "     .YminTemperature """" " & vbLf
  s = s & "     .YminTemperatureType ""None"" " & vbLf
  s = s & "     .YmaxTemperature """" " & vbLf
  s = s & "     .YmaxTemperatureType ""None"" " & vbLf
  s = s & "     .ZminTemperature """" " & vbLf
  s = s & "     .ZminTemperatureType ""None"" " & vbLf
  s = s & "     .ZmaxTemperature """" " & vbLf
  s = s & "     .ZmaxTemperatureType ""None"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define boundaries", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid4"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""25"", ""30"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid4", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid5"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""7.25-13.4657"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""25-5.6"", ""25"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid5", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid6"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""7.25-11.66601"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""25-5.6*2"", ""25-5.6"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid6", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid7"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""7.25-10.16972"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""25-5.6*3"", ""25-5.6*2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid7", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid8"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""7.25-9.525"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""25-5.6*3-5"", ""25-5.6*3"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid8", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid9"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-31"", ""31"" " & vbLf
  s = s & "     .Yrange ""-31"", ""31"" " & vbLf
  s = s & "     .Zrange ""30-1"", ""110"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid9", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid10"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""8"", ""-8"" " & vbLf
  s = s & "     .Yrange ""-8"", ""8"" " & vbLf
  s = s & "     .Zrange ""25"", ""30"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid10", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid11"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-5/2"", ""5/2"" " & vbLf
  s = s & "     .Yrange ""7.25"", ""8"" " & vbLf
  s = s & "     .Zrange ""25-3.75-11.5/2"", ""25-3.75+11.5/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid11", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid12"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-9.525/2"", ""9.525/2"" " & vbLf
  s = s & "     .Yrange ""8"", ""8+10"" " & vbLf
  s = s & "     .Zrange ""25-3.75-14.5/2"", ""25-3.75+14.5/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid12", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid13"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-9.525/2-0.5"", ""9.525/2+0.5"" " & vbLf
  s = s & "     .Yrange ""8"", ""8+10"" " & vbLf
  s = s & "     .Zrange ""25-3.75-15.5/2"", ""25-3.75+15.5/2"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component1:solid13", s
  s = ""
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""lens""" & vbLf
  s = s & "     .FrqType ""all"" " & vbLf
  s = s & "     .Type ""Normal"" " & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm"" " & vbLf
  s = s & "     .Epsilon ""2.1"" " & vbLf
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
  AddToHistory "define material: lens", s
  s = ""
  s = s & "With AnalyticalFace" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid14"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""lens"" " & vbLf
  s = s & "     .LawX ""u"" " & vbLf
  s = s & "     .LawY ""v"" " & vbLf
  s = s & "     .LawZ ""-sqrt(((v*v+u*u)/b/b+1)*a*a)-z+L"" " & vbLf
  s = s & "     .ParameterRangeU ""-30.5"", ""30.5"" " & vbLf
  s = s & "     .ParameterRangeV ""-30.5"", ""30.5"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define analytical face: component1:solid14", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid9"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid14"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Loft " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid15"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""lens"" " & vbLf
  s = s & "     .Tangency ""0.0"" " & vbLf
  s = s & "     .CreateNew " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define loft: component1:solid15", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid9"", ""component1:solid3"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid9, component1:solid3", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid9"", ""component1:solid4"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid9, component1:solid4", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid8"", ""2""" & vbLf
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
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""-2.275"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""-26.8"", ""-26.8"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid12"", ""5""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""2"" " & vbLf
  s = s & "     .NumberOfModes ""1"" " & vbLf
  s = s & "     .AdjustPolarization False " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-4.7625"", ""4.7625"" " & vbLf
  s = s & "     .Yrange ""18"", ""18"" " & vbLf
  s = s & "     .Zrange ""-16.5"", ""-2.1"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 2", s
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .UseRatioLimit ""True"" " & vbLf
  s = s & "     .RatioLimit ""20"" " & vbLf
  s = s & "     .LinesPerWavelength ""20"" " & vbLf
  s = s & "     .MinimumStepNumber ""20"" " & vbLf
  s = s & "     .Automesh ""True"" " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=12.5)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""12.5"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=12.5)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=14.25)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""14.25"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=14.25)", s
  s = ""
  s = s & "Monitor.Delete ""farfield (f=14.25)""" & vbLf
  AddToHistory "delete monitor: farfield (f=14.25)", s
  s = ""
  s = s & "Monitor.Delete ""farfield (f=12.5)""" & vbLf
  AddToHistory "delete monitor: farfield (f=12.5)", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .TimeBetweenUpdates ""1200""" & vbLf
  s = s & "     .NumberOfPulseWidths ""60""" & vbLf
  s = s & "     .UseArfilter ""False""" & vbLf
  s = s & "     .ArMaxEnergyDeviation ""0.1""" & vbLf
  s = s & "     .ArPulseSkip ""1""" & vbLf
  s = s & "     .WaveguideBroadband ""False""" & vbLf
  s = s & "     .SetBBPSamples ""5""" & vbLf
  s = s & "     .DispEpsFullDeembedding ""False""" & vbLf
  s = s & "     .SetSamplesFullDeembedding ""20""" & vbLf
  s = s & "     .SetSubcycleState ""Automatic""" & vbLf
  s = s & "     .SetSubgridCycleState ""Automatic""" & vbLf
  s = s & "     .SimplifiedPBAMethod ""False""" & vbLf
  s = s & "     .TimeStepStabilityFactor ""1.0""" & vbLf
  s = s & "     .UseOpenBoundaryForHigherModes ""True""" & vbLf
  s = s & "     .SetModeFreqFactor ""0.5""" & vbLf
  s = s & "     .SurfaceImpedanceOrder ""10""" & vbLf
  s = s & "     .SetPortShielding ""False""" & vbLf
  s = s & "     .FrequencySamples ""1001""" & vbLf
  s = s & "     .ConsiderTwoPortReciprocity ""True""" & vbLf
  s = s & "     .EnergyBalanceLimit ""0.03""" & vbLf
  s = s & "     .UseTSTAtPort ""True""" & vbLf
  s = s & "     .SParaAdjustment ""True""" & vbLf
  s = s & "     .AutomaticTimeSignalSampling ""True""" & vbLf
  s = s & "     .NormalizeToRefSignal ""True""" & vbLf
  s = s & "     .RestartAfterInstabilityAbort ""True""" & vbLf
  s = s & "     .AdaptivePortMeshing ""True""" & vbLf
  s = s & "     .AccuracyAdaptivePortMeshing ""1""" & vbLf
  s = s & "     .PassesAdaptivePortMeshing ""4""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define special solver parameters", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""1""" & vbLf
  s = s & "     .StimulationMode ""1""" & vbLf
  s = s & "     .SteadyStateLimit ""-40""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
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
  s = s & "     .AddSparameterWatch ""magdB"", ""1"", ""1"", ""1"", ""1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add watch: |S1,1| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSequence ""Sequence 1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep sequence: Sequence 1", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""w"", ""True"", ""14.5"", ""16"", ""4"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:w", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .TimeBetweenUpdates ""1200""" & vbLf
  s = s & "     .NumberOfPulseWidths ""80""" & vbLf
  s = s & "     .UseArfilter ""False""" & vbLf
  s = s & "     .ArMaxEnergyDeviation ""0.1""" & vbLf
  s = s & "     .ArPulseSkip ""1""" & vbLf
  s = s & "     .WaveguideBroadband ""False""" & vbLf
  s = s & "     .SetBBPSamples ""5""" & vbLf
  s = s & "     .DispEpsFullDeembedding ""False""" & vbLf
  s = s & "     .SetSamplesFullDeembedding ""20""" & vbLf
  s = s & "     .SetSubcycleState ""Automatic""" & vbLf
  s = s & "     .SetSubgridCycleState ""Automatic""" & vbLf
  s = s & "     .SimplifiedPBAMethod ""False""" & vbLf
  s = s & "     .TimeStepStabilityFactor ""1.0""" & vbLf
  s = s & "     .UseOpenBoundaryForHigherModes ""True""" & vbLf
  s = s & "     .SetModeFreqFactor ""0.5""" & vbLf
  s = s & "     .SurfaceImpedanceOrder ""10""" & vbLf
  s = s & "     .SetPortShielding ""False""" & vbLf
  s = s & "     .FrequencySamples ""1001""" & vbLf
  s = s & "     .ConsiderTwoPortReciprocity ""True""" & vbLf
  s = s & "     .EnergyBalanceLimit ""0.03""" & vbLf
  s = s & "     .UseTSTAtPort ""True""" & vbLf
  s = s & "     .SParaAdjustment ""True""" & vbLf
  s = s & "     .AutomaticTimeSignalSampling ""True""" & vbLf
  s = s & "     .NormalizeToRefSignal ""True""" & vbLf
  s = s & "     .RestartAfterInstabilityAbort ""True""" & vbLf
  s = s & "     .AdaptivePortMeshing ""True""" & vbLf
  s = s & "     .AccuracyAdaptivePortMeshing ""1""" & vbLf
  s = s & "     .PassesAdaptivePortMeshing ""4""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define special solver parameters", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid16"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""1"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""x"" " & vbLf
  s = s & "     .Xrange ""9.525/2-2"", ""9.525/2"" " & vbLf
  s = s & "     .Ycenter ""10"" " & vbLf
  s = s & "     .Zcenter ""15-15+3.5+0.5-7.75"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid16", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=12.5)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""12.5"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=12.5)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""farfield (f=14.25)"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Farfield"" " & vbLf
  s = s & "	    .Frequency ""14.25"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define farfield monitor: farfield (f=14.25)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""e-field (f=14.25)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Efield"" " & vbLf
  s = s & "     .Frequency ""14.25"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: e-field (f=14.25)", s
  s = ""
  s = s & "With Monitor " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""e-field (f=12.5)"" " & vbLf
  s = s & "     .Dimension ""Volume"" " & vbLf
  s = s & "     .Domain ""Frequency"" " & vbLf
  s = s & "     .FieldType ""Efield"" " & vbLf
  s = s & "     .Frequency ""12.5"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define monitor: e-field (f=12.5)", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .TimeBetweenUpdates ""1200""" & vbLf
  s = s & "     .NumberOfPulseWidths ""80""" & vbLf
  s = s & "     .UseArfilter ""False""" & vbLf
  s = s & "     .ArMaxEnergyDeviation ""0.1""" & vbLf
  s = s & "     .ArPulseSkip ""1""" & vbLf
  s = s & "     .WaveguideBroadband ""False""" & vbLf
  s = s & "     .SetBBPSamples ""5""" & vbLf
  s = s & "     .DispEpsFullDeembedding ""False""" & vbLf
  s = s & "     .SetSamplesFullDeembedding ""20""" & vbLf
  s = s & "     .SetSubcycleState ""Automatic""" & vbLf
  s = s & "     .SetSubgridCycleState ""Automatic""" & vbLf
  s = s & "     .SimplifiedPBAMethod ""False""" & vbLf
  s = s & "     .TimeStepStabilityFactor ""1.0""" & vbLf
  s = s & "     .UseOpenBoundaryForHigherModes ""True""" & vbLf
  s = s & "     .SetModeFreqFactor ""0.5""" & vbLf
  s = s & "     .SurfaceImpedanceOrder ""10""" & vbLf
  s = s & "     .SetPortShielding ""False""" & vbLf
  s = s & "     .FrequencySamples ""1001""" & vbLf
  s = s & "     .ConsiderTwoPortReciprocity ""True""" & vbLf
  s = s & "     .EnergyBalanceLimit ""0.03""" & vbLf
  s = s & "     .UseTSTAtPort ""True""" & vbLf
  s = s & "     .SParaAdjustment ""True""" & vbLf
  s = s & "     .AutomaticTimeSignalSampling ""True""" & vbLf
  s = s & "     .NormalizeToRefSignal ""True""" & vbLf
  s = s & "     .RestartAfterInstabilityAbort ""True""" & vbLf
  s = s & "     .AdaptivePortMeshing ""True""" & vbLf
  s = s & "     .AccuracyAdaptivePortMeshing ""1""" & vbLf
  s = s & "     .PassesAdaptivePortMeshing ""4""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define special solver parameters", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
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
  s = s & "     .SetFrequency ""14.25"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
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
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""w"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""w"", ""True"", ""14.5"", ""16.5"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:w", s
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .UseRatioLimit ""True"" " & vbLf
  s = s & "     .RatioLimit ""10"" " & vbLf
  s = s & "     .LinesPerWavelength ""10"" " & vbLf
  s = s & "     .MinimumStepNumber ""10"" " & vbLf
  s = s & "     .Automesh ""True"" " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid9"", ""component1:solid1"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid9, component1:solid1", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .TimeBetweenUpdates ""1200""" & vbLf
  s = s & "     .NumberOfPulseWidths ""60""" & vbLf
  s = s & "     .UseArfilter ""False""" & vbLf
  s = s & "     .ArMaxEnergyDeviation ""0.1""" & vbLf
  s = s & "     .ArPulseSkip ""1""" & vbLf
  s = s & "     .WaveguideBroadband ""False""" & vbLf
  s = s & "     .SetBBPSamples ""5""" & vbLf
  s = s & "     .DispEpsFullDeembedding ""False""" & vbLf
  s = s & "     .SetSamplesFullDeembedding ""20""" & vbLf
  s = s & "     .SetSubcycleState ""Automatic""" & vbLf
  s = s & "     .SetSubgridCycleState ""Automatic""" & vbLf
  s = s & "     .SimplifiedPBAMethod ""False""" & vbLf
  s = s & "     .TimeStepStabilityFactor ""1.0""" & vbLf
  s = s & "     .UseOpenBoundaryForHigherModes ""True""" & vbLf
  s = s & "     .SetModeFreqFactor ""0.5""" & vbLf
  s = s & "     .SurfaceImpedanceOrder ""10""" & vbLf
  s = s & "     .SetPortShielding ""False""" & vbLf
  s = s & "     .FrequencySamples ""1001""" & vbLf
  s = s & "     .ConsiderTwoPortReciprocity ""True""" & vbLf
  s = s & "     .EnergyBalanceLimit ""0.03""" & vbLf
  s = s & "     .UseTSTAtPort ""True""" & vbLf
  s = s & "     .SParaAdjustment ""True""" & vbLf
  s = s & "     .AutomaticTimeSignalSampling ""True""" & vbLf
  s = s & "     .NormalizeToRefSignal ""True""" & vbLf
  s = s & "     .RestartAfterInstabilityAbort ""True""" & vbLf
  s = s & "     .AdaptivePortMeshing ""True""" & vbLf
  s = s & "     .AccuracyAdaptivePortMeshing ""1""" & vbLf
  s = s & "     .PassesAdaptivePortMeshing ""4""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define special solver parameters", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""w"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""w"", ""True"", ""14.5"", ""16.5"", ""3"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:w", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With FarfieldPlot " & vbLf
  s = s & "     .Plottype ""Polar"" " & vbLf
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
  s = s & "     .SetTheta360 ""False"" " & vbLf
  s = s & "     .SymmetricRange ""False"" " & vbLf
  s = s & "     .SetTimeDomainFF ""False"" " & vbLf
  s = s & "     .SetFrequency ""14.25"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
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
  s = s & "Pick.ChangeFaceId ""component1:solid9"", ""14-15"", ""35.0.0"" " & vbLf
  s = s & "Pick.ChangeFaceId ""component1:solid9"", ""14-15"", ""25.0.2"" " & vbLf
  s = s & "Pick.PickFaceFromId ""component1:solid9"", ""14""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""w"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""w"", ""True"", ""14.5"", ""17.5"", ""4"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:w", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""w"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:w", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""ll"", ""True"", ""0"", ""10"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:ll", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
  s = s & "     .CalculationType ""TD-S""" & vbLf
  s = s & "     .StimulationPort ""2""" & vbLf
  s = s & "     .StimulationMode ""1""" & vbLf
  s = s & "     .SteadyStateLimit ""-40""" & vbLf
  s = s & "     .MeshAdaption ""False""" & vbLf
  s = s & "     .CalculateModesOnly ""False""" & vbLf
  s = s & "     .SParaSymmetry ""False""" & vbLf
  s = s & "     .StoreTDResultsInCache  ""False""" & vbLf
  s = s & "     .FullDeembedding ""False""" & vbLf
  s = s & "     .SuperimposePLWExcitation ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""ll"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:ll", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteWatch ""|S1,1| in dB"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete watch: |S1,1| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSparameterWatch ""magdB"", ""2"", ""1"", ""2"", ""1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add watch: |S2,2| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""lll"", ""True"", ""1"", ""3"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:lll", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Mesh.SetCreator ""High Frequency"" " & vbLf
  s = s & "With Solver " & vbLf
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
  s = s & "End With" & vbLf
  AddToHistory "define solver parameters", s
  s = ""
  s = s & "With Mesh " & vbLf
  s = s & "     .UseRatioLimit ""True"" " & vbLf
  s = s & "     .RatioLimit ""20"" " & vbLf
  s = s & "     .LinesPerWavelength ""20"" " & vbLf
  s = s & "     .MinimumStepNumber ""20"" " & vbLf
  s = s & "     .Automesh ""True"" " & vbLf
  s = s & "     .MeshType ""PBA"" " & vbLf
  s = s & "     .SetCreator ""High Frequency"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "set mesh properties", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""lll"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:lll", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""zz"", ""True"", ""9"", ""13"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:zz", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""zz"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:zz", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""p"", ""True"", ""6"", ""9"", ""4"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid1"", ""2""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid4"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""p"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:p", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteWatch ""|S2,2| in dB"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete watch: |S2,2| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddUserdefinedWatch" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add watch: userdefined", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteWatch ""Userdefined"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete watch: Userdefined", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSparameterWatch ""magdB"", ""1"", ""1"", ""1"", ""1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add watch: |S1,1| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""w"", ""True"", ""15"", ""19"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:w", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Solid.Delete ""component1:solid16""" & vbLf
  AddToHistory "delete shape: component1:solid16", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""w"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:w", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteWatch ""|S1,1| in dB"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete watch: |S1,1| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddSparameterWatch ""magdB"", ""2"", ""1"", ""2"", ""1"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add watch: |S2,2| in dB", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""zzz"", ""True"", ""-3.75"", ""1.75"", ""5"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:zzz", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""zzz"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""zzz"", ""True"", ""-3.75"", ""-6.75"", ""4"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:zzz", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""zzz"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:zzz", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""ww"", ""True"", ""3"", ""7"", ""3"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:ww", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid16"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .OuterRadius ""1"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""x"" " & vbLf
  s = s & "     .Xrange ""9.525/2-lll"", ""9.525/2"" " & vbLf
  s = s & "     .Ycenter ""11"" " & vbLf
  s = s & "     .Zcenter ""21.25"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component1:solid16", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""ww"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:ww", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""ll"", ""True"", ""0.5"", ""2.5"", ""3"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:ll", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""ll"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""ll"", ""True"", ""2.6"", ""4"", ""3"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:ll", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""ll"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "delete parsweep parameter: Sequence 1:ll", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""yy"", ""True"", ""9"", ""12"", ""4"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "add parsweep parameter: Sequence 1:yy", s
  s = ""
  s = s & "With ParameterSweep" & vbLf
  s = s & "     .DeleteParameter ""Sequence 1"", ""yy"" " & vbLf
  s = s & "     .AddParameter ""Sequence 1"", ""yy"", ""True"", ""5"", ""15"", ""6"" " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "edit parsweep parameter: Sequence 1:yy", s
  s = ""
  s = s & "Pick.ChangeFaceId ""component1:solid9"", ""14-15"", ""35.0.0"" " & vbLf
  s = s & "Pick.ChangeFaceId ""component1:solid9"", ""14-15"", ""25.0.2"" " & vbLf
  s = s & "Pick.PickFaceFromId ""component1:solid9"", ""14""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid17"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Mode ""Picks"" " & vbLf
  s = s & "     .Height ""6"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude: component1:solid17", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component1:solid15"", ""1""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Extrude " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid18"" " & vbLf
  s = s & "     .Component ""component1"" " & vbLf
  s = s & "     .Material ""lens"" " & vbLf
  s = s & "     .Mode ""Picks"" " & vbLf
  s = s & "     .Height ""5"" " & vbLf
  s = s & "     .Twist ""0.0"" " & vbLf
  s = s & "     .Taper ""0.0"" " & vbLf
  s = s & "     .UsePicksForHeight ""False"" " & vbLf
  s = s & "     .DeleteBaseFaceSolid ""False"" " & vbLf
  s = s & "     .ClearPickedFace ""True"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define extrude: component1:solid18", s
  s = ""
  s = s & "Component.New ""component2""" & vbLf
  AddToHistory "new component: component2", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid19"" " & vbLf
  s = s & "     .Component ""component2"" " & vbLf
  s = s & "     .Material ""Vacuum"" " & vbLf
  s = s & "     .Xrange ""-31"", ""31"" " & vbLf
  s = s & "     .Yrange ""27.5-0.5"", ""27.5+0.5"" " & vbLf
  s = s & "     .Zrange ""110-5"", ""110"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component2:solid19", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid19"" " & vbLf
  s = s & "     .Vector ""0"", ""-5"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""11"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid19", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_1""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_1", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_10""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_10", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_11""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_11", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_2""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_2", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_3""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_3", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_4""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_4", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_5""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_5", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_6""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_6", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_7""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_7", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_8""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_8", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_9""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_9", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid19"" " & vbLf
  s = s & "     .Origin ""Free"" " & vbLf
  s = s & "     .Center ""0"", ""0"", ""0"" " & vbLf
  s = s & "     .Angle ""0"", ""0"", ""90"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""1"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .RotateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: rotate component2:solid19", s
  s = ""
  s = s & "Solid.Add ""component2:solid19"", ""component2:solid19_1""" & vbLf
  AddToHistory "boolean add shapes: component2:solid19, component2:solid19_1", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid18"", ""component2:solid19"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid18, component2:solid19", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid18"", ""component1:solid9"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid18, component1:solid9", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component2:solid19"", ""component1:solid9"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component2:solid19, component1:solid9", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid3"", ""component1:solid18"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid3, component1:solid18", s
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
  s = s & "     .SetFrequency ""12.5"" " & vbLf
  s = s & "     .SetTime ""0"" " & vbLf
  s = s & "     .SetColorByValue ""True"" " & vbLf
  s = s & "     .DrawStepLines ""False"" " & vbLf
  s = s & "     .DrawIsoLongitudeLatitudeLines ""False"" " & vbLf
  s = s & "     .ShowStructure ""False"" " & vbLf
  s = s & "     .SetStructureTransparent ""False"" " & vbLf
  s = s & "     .SetFarfieldTransparent ""False"" " & vbLf
  s = s & "     .SetPlotMode ""Gain"" " & vbLf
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
  s = s & "Solid.Delete ""component1:solid5"" " & vbLf
  s = s & "Solid.Delete ""component1:solid6"" " & vbLf
  s = s & "Solid.Delete ""component1:solid7"" " & vbLf
  s = s & "Solid.Delete ""component1:solid8""" & vbLf
  AddToHistory "delete shapes", s
  s = ""
  s = s & "Port.Delete ""1"" " & vbLf
  s = s & "Port.Delete ""2""" & vbLf
  AddToHistory "delete ports", s
  s = ""
  s = s & "Solid.Delete ""component1:solid11"" " & vbLf
  s = s & "Solid.Delete ""component1:solid12"" " & vbLf
  s = s & "Solid.Delete ""component1:solid13""" & vbLf
  AddToHistory "delete shapes", s
  s = ""
  s = s & "Solid.Delete ""component1:solid16""" & vbLf
  AddToHistory "delete shape: component1:solid16", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Insert ""component1:solid10"", ""component1:solid4"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean insert shapes: component1:solid10, component1:solid4", s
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
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""25"", ""25"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Solid.Delete ""component1:solid10""" & vbLf
  AddToHistory "delete shape: component1:solid10", s
  s = ""
  s = s & "Solid.Delete ""component1:solid4""" & vbLf
  AddToHistory "delete shape: component1:solid4", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "Pick.PickEndpointFromId ""component1:solid9"", ""20""" & vbLf
  AddToHistory "pick end point", s
  s = ""
  s = s & "With Material " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""lens""" & vbLf
  s = s & "     .FrqType ""all"" " & vbLf
  s = s & "     .Type ""Normal"" " & vbLf
  s = s & "     .SetMaterialUnit ""GHz"", ""mm"" " & vbLf
  s = s & "     .Epsilon ""2.4"" " & vbLf
  s = s & "     .Mue ""1"" " & vbLf
  s = s & "     .Kappa ""0.0"" " & vbLf
  s = s & "     .TanD ""1.26e-4"" " & vbLf
  s = s & "     .TanDFreq ""11.94"" " & vbLf
  s = s & "     .TanDGiven ""True"" " & vbLf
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
  AddToHistory "define material: lens", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Cylinder " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid20"" " & vbLf
  s = s & "     .Component ""component2"" " & vbLf
  s = s & "     .Material ""lens"" " & vbLf
  s = s & "     .OuterRadius ""2"" " & vbLf
  s = s & "     .InnerRadius ""0"" " & vbLf
  s = s & "     .Axis ""z"" " & vbLf
  s = s & "     .Zrange ""105"", ""110"" " & vbLf
  s = s & "     .Xcenter ""-25"" " & vbLf
  s = s & "     .Ycenter ""25"" " & vbLf
  s = s & "     .Segments ""0"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define cylinder: component2:solid20", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20"" " & vbLf
  s = s & "     .Vector ""5"", ""0"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""11"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20"" " & vbLf
  s = s & "     .Vector ""-5"", ""0"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_1"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_10"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_10", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_11"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_11", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_12"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_12", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_2"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_3"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_3", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_4"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_4", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_5"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_5", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_6"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_6", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_7"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_7", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_8"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_8", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_9"" " & vbLf
  s = s & "     .Vector ""0"", ""5"", ""0"" " & vbLf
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
  AddToHistory "transform: translate component2:solid20_9", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_10"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_10", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_10_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_10_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_11"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_11", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_11_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_11_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_12"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_12", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_12_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_12_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_13"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_13", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_1_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_1_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_2"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_2", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_2_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_2_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_3"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_3", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_3_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_3_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_4"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_4", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_4_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_4_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_5"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_5", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_5_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_5_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_6"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_6", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_6_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_6_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_7"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_7", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_7_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_7_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_8"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_8", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_8_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_8_1", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_9"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""True"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_9", s
  s = ""
  s = s & "With Transform " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""component2:solid20_9_1"" " & vbLf
  s = s & "     .Vector ""0"", ""-10"", ""0"" " & vbLf
  s = s & "     .UsePickedPoints ""False"" " & vbLf
  s = s & "     .InvertPickedPoints ""False"" " & vbLf
  s = s & "     .MultipleObjects ""True"" " & vbLf
  s = s & "     .GroupObjects ""False"" " & vbLf
  s = s & "     .Repetitions ""6"" " & vbLf
  s = s & "     .MultipleSelection ""False"" " & vbLf
  s = s & "     .Component """" " & vbLf
  s = s & "     .Material """" " & vbLf
  s = s & "     .TranslateAdvanced " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "transform: translate component2:solid20_9_1", s
  s = ""
  s = s & "Solid.Delete ""component1:solid18""" & vbLf
  AddToHistory "delete shape: component1:solid18", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid21"" " & vbLf
  s = s & "     .Component ""component2"" " & vbLf
  s = s & "     .Material ""lens"" " & vbLf
  s = s & "     .Xrange ""31"", ""-31"" " & vbLf
  s = s & "     .Yrange ""-31"", ""31"" " & vbLf
  s = s & "     .Zrange ""105"", ""110"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component2:solid21", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_10_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_10_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_11_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_11_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_12_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_12_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_13""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_13", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_13_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_13_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_13_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_13_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_13_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_13_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_13_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_13_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_13_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_13_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_13_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_13_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_14""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_14", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_15""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_15", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_16""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_16", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_17""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_17", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_18""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_18", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_19""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_19", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_1_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_1_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_2_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_2_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_3_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_3_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_4_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_4_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_5_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_5_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_6_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_6_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_7_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_7_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_8_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_8_7", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_1_1""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_1_1", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_1_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_1_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_1_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_1_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_1_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_1_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_1_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_1_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_1_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_1_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_2""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_2", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_3""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_3", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_4""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_4", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_5""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_5", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_6""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_6", s
  s = ""
  s = s & "Solid.Subtract ""component2:solid21"", ""component2:solid20_9_7""" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid21, component2:solid20_9_7", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  AddToHistory "delete port: port1", s
  s = ""
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "clear picks", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid22"" " & vbLf
  s = s & "     .Component ""component2"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Yrange ""-7.25"", ""7.25"" " & vbLf
  s = s & "     .Zrange ""10"", ""29"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component2:solid22", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .Name ""solid23"" " & vbLf
  s = s & "     .Component ""component2"" " & vbLf
  s = s & "     .Material ""PEC"" " & vbLf
  s = s & "     .Xrange ""-7.25-1"", ""7.25+1"" " & vbLf
  s = s & "     .Yrange ""-7.25-1"", ""7.25+1"" " & vbLf
  s = s & "     .Zrange ""10"", ""29"" " & vbLf
  s = s & "     .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define brick: component2:solid23", s
  s = ""
  s = s & "With Solid " & vbLf
  s = s & "     .Version 9" & vbLf
  s = s & "     .Subtract ""component2:solid23"", ""component2:solid22"" " & vbLf
  s = s & "     .Version 1" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "boolean subtract shapes: component2:solid23, component2:solid22", s
  s = ""
  s = s & "Pick.PickFaceFromId ""component2:solid23"", ""8""" & vbLf
  AddToHistory "pick face", s
  s = ""
  s = s & "With Port " & vbLf
  s = s & "     .Reset " & vbLf
  s = s & "     .PortNumber ""1"" " & vbLf
  s = s & "     .NumberOfModes ""2"" " & vbLf
  s = s & "     .AdjustPolarization False " & vbLf
  s = s & "     .PolarizationAngle ""0.0"" " & vbLf
  s = s & "     .ReferencePlaneDistance ""0"" " & vbLf
  s = s & "     .TextSize ""50"" " & vbLf
  s = s & "     .Coordinates ""Picks"" " & vbLf
  s = s & "     .Orientation ""positive"" " & vbLf
  s = s & "     .PortOnBound ""False"" " & vbLf
  s = s & "     .ClipPickedPortToBound ""False"" " & vbLf
  s = s & "     .Xrange ""-8.25"", ""8.25"" " & vbLf
  s = s & "     .Yrange ""-8.25"", ""8.25"" " & vbLf
  s = s & "     .Zrange ""10"", ""10"" " & vbLf
  s = s & "     .XrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .YrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .ZrangeAdd ""0.0"", ""0.0"" " & vbLf
  s = s & "     .SingleEnded ""False"" " & vbLf
  s = s & "     .Create " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define port: 1", s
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
  s = s & "With Material " & vbLf
  s = s & "     .Name ""PEC""" & vbLf
  s = s & "     .Folder """"" & vbLf
  s = s & "     .Colour ""0.8"", ""0.8"", ""0.8"" " & vbLf
  s = s & "     .Wireframe ""False"" " & vbLf
  s = s & "     .Reflection ""True"" " & vbLf
  s = s & "     .Allowoutline ""True"" " & vbLf
  s = s & "     .Transparentoutline ""False"" " & vbLf
  s = s & "     .Transparency ""7"" " & vbLf
  s = s & "     .ChangeColour " & vbLf
  s = s & "End With" & vbLf
  AddToHistory "define material colour: PEC", s
  s = ""
  s = s & "Plot.DrawWorkplane ""false"" " & vbLf
  s = s & "" & vbLf
  AddToHistory "switch working plane", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & "     .PhaseReferenceFrequency ""Center"", ""12.5""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "time domain solver: bwc handling for reference solver frequency", s
  s = ""
  s = s & "Solver.FrequencyRange ""10.4"", ""18""" & vbLf
  AddToHistory "gh: frequency range", s
  s = ""
  s = s & "Port.Delete ""1""" & vbLf
  s = s & "Pick.ClearAllPicks" & vbLf
  s = s & "Pick.PickFaceFromId ""component2:solid23"", ""8""" & vbLf
  s = s & "With Port" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".PortNumber ""1""" & vbLf
  s = s & ".NumberOfModes ""2""" & vbLf
  s = s & ".AdjustPolarization True" & vbLf
  s = s & ".PolarizationAngle ""90.0""" & vbLf
  s = s & ".ReferencePlaneDistance ""0""" & vbLf
  s = s & ".TextSize ""50""" & vbLf
  s = s & ".Coordinates ""Picks""" & vbLf
  s = s & ".Orientation ""positive""" & vbLf
  s = s & ".PortOnBound ""False""" & vbLf
  s = s & ".ClipPickedPortToBound ""False""" & vbLf
  s = s & ".Xrange ""-8.25"", ""8.25""" & vbLf
  s = s & ".Yrange ""-8.25"", ""8.25""" & vbLf
  s = s & ".Zrange ""10"", ""10""" & vbLf
  s = s & ".XrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & ".YrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & ".ZrangeAdd ""0.0"", ""0.0""" & vbLf
  s = s & ".SingleEnded ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Pick.ClearAllPicks" & vbLf
  AddToHistory "gh: port 1 polarization (E || y)", s
  s = ""
  s = s & "With Solver" & vbLf
  s = s & ".StimulationPort ""1""" & vbLf
  s = s & ".StimulationMode ""1""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: stimulate port 1 mode 1", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=10.498)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""10.498""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 10.498", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=11.185)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""11.185""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 11.185", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=11.872)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""11.872""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 11.872", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=12.559)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""12.559""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 12.559", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=13)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""13""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 13", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=13.246)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""13.246""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 13.246", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=13.933)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""13.933""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 13.933", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""farfield (f=14.62)""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""14.62""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "gh: farfield monitor 14.62", s
  Plot.ZoomToStructure
End Sub
