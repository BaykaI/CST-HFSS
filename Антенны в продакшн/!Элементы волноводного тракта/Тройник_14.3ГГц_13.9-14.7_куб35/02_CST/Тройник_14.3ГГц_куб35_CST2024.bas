' Double waveguide tee 16x8, 14.3 GHz (13.9-14.7 GHz), cube 35 mm, final version v3

' Model = air (vacuum body 'Vac:Core') inside PEC background; metal posts/block/step are subtracted from air.

' Ports 1..4 (H, E, side -z, side +z) are Lg = 10 mm beyond cube faces (16x8 waveguide stubs).

' Run in CST 2024: File -> New -> MW&RF&Optical (empty MWS project), Macros -> Run -> this file;

' then Simulation -> Mesh: Hexahedral, 20..40 cells per wavelength; start Time Domain solver.

Option Explicit



Sub Main()

  Dim s As String

  StoreParameter "a", "16"

  StoreParameter "b", "8"

  StoreParameter "cube", "35"

  StoreParameter "Lg", "10"

  StoreParameter "Lx", "cube/2+Lg"

  StoreParameter "Ly", "cube/2+Lg"

  StoreParameter "Lz", "cube/2+Lg"

  StoreParameter "xV", "14.3184"

  StoreParameter "yV", "6.279"

  StoreParameter "zV", "34.4"

  StoreParameter "xV2", "4.2679"

  StoreParameter "zV2", "18.2417"

  StoreParameter "xV3", "xV"

  StoreParameter "yV3", "7.3801"

  StoreParameter "zV3", "9.0792"

  StoreParameter "r1", "1.8508"

  StoreParameter "h1", "3.0601"

  StoreParameter "x1", "13.3453"

  StoreParameter "x2", "2.5564"

  StoreParameter "z2", "6.4109"

  StoreParameter "h2", "14.276"

  StoreParameter "hs", "1.1379"

  StoreParameter "ls", "3.5751"

  StoreParameter "xc", "8.195"

  StoreParameter "rc1", "0.8"

  StoreParameter "dh1", "1.1"

  StoreParameter "rc2", "0.5"

  StoreParameter "dh2", "0.8"

  StoreParameter "f_min", "13.3"

  StoreParameter "f_max", "15.3"

  StoreParameter "y0", "(b-yV)/2"

  StoreParameter "y1", "(b+yV)/2"

  s = ""

  s = s & "With Units" & vbLf

  s = s & ".Geometry ""mm""" & vbLf

  s = s & ".Frequency ""GHz""" & vbLf

  s = s & ".Time ""ns""" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "units", s

  s = ""

  s = s & "With Background" & vbLf

  s = s & ".ResetBackground" & vbLf

  s = s & ".Type ""Pec""" & vbLf

  s = s & ".XminSpace ""0""" & vbLf

  s = s & ".XmaxSpace ""0""" & vbLf

  s = s & ".YminSpace ""0""" & vbLf

  s = s & ".YmaxSpace ""0""" & vbLf

  s = s & ".ZminSpace ""0""" & vbLf

  s = s & ".ZmaxSpace ""0""" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "background pec", s

  s = ""

  s = s & "With Boundary" & vbLf

  s = s & ".Xmin ""electric""" & vbLf

  s = s & ".Xmax ""electric""" & vbLf

  s = s & ".Ymin ""electric""" & vbLf

  s = s & ".Ymax ""electric""" & vbLf

  s = s & ".Zmin ""electric""" & vbLf

  s = s & ".Zmax ""electric""" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "boundaries", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""SideM""" & vbLf

  s = s & ".Component ""Vac""" & vbLf

  s = s & ".Material ""Vacuum""" & vbLf

  s = s & ".Xrange ""0"", ""a""" & vbLf

  s = s & ".Yrange ""0"", ""b""" & vbLf

  s = s & ".Zrange ""-Lz"", ""-zV/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "side arm -z", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""SideP""" & vbLf

  s = s & ".Component ""Vac""" & vbLf

  s = s & ".Material ""Vacuum""" & vbLf

  s = s & ".Xrange ""0"", ""a""" & vbLf

  s = s & ".Yrange ""0"", ""b""" & vbLf

  s = s & ".Zrange ""zV/2"", ""Lz""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "side arm +z", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Core""" & vbLf

  s = s & ".Component ""Vac""" & vbLf

  s = s & ".Material ""Vacuum""" & vbLf

  s = s & ".Xrange ""0"", ""xV""" & vbLf

  s = s & ".Yrange ""y0"", ""y1""" & vbLf

  s = s & ".Zrange ""-zV/2"", ""zV/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "central section", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""HWin""" & vbLf

  s = s & ".Component ""Vac""" & vbLf

  s = s & ".Material ""Vacuum""" & vbLf

  s = s & ".Xrange ""xV"", ""xV+xV2""" & vbLf

  s = s & ".Yrange ""y0"", ""y1""" & vbLf

  s = s & ".Zrange ""-zV2/2"", ""zV2/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "H window", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""HArm""" & vbLf

  s = s & ".Component ""Vac""" & vbLf

  s = s & ".Material ""Vacuum""" & vbLf

  s = s & ".Xrange ""xV+xV2"", ""a/2+Lx""" & vbLf

  s = s & ".Yrange ""0"", ""b""" & vbLf

  s = s & ".Zrange ""-a/2"", ""a/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "H arm", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""EStep""" & vbLf

  s = s & ".Component ""Vac""" & vbLf

  s = s & ".Material ""Vacuum""" & vbLf

  s = s & ".Xrange ""a/2-xV3/2"", ""a/2+xV3/2""" & vbLf

  s = s & ".Yrange ""y1"", ""y1+yV3""" & vbLf

  s = s & ".Zrange ""-zV3/2"", ""zV3/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "E step", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""EArm""" & vbLf

  s = s & ".Component ""Vac""" & vbLf

  s = s & ".Material ""Vacuum""" & vbLf

  s = s & ".Xrange ""0"", ""a""" & vbLf

  s = s & ".Yrange ""y1+yV3"", ""b/2+Ly""" & vbLf

  s = s & ".Zrange ""-b/2"", ""b/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "E arm", s

  s = ""

  s = s & "Solid.Add ""Vac:Core"", ""Vac:SideM""" & vbLf

  s = s & "Solid.Add ""Vac:Core"", ""Vac:SideP""" & vbLf

  s = s & "Solid.Add ""Vac:Core"", ""Vac:HWin""" & vbLf

  s = s & "Solid.Add ""Vac:Core"", ""Vac:HArm""" & vbLf

  s = s & "Solid.Add ""Vac:Core"", ""Vac:EStep""" & vbLf

  s = s & "Solid.Add ""Vac:Core"", ""Vac:EArm""" & vbLf

  AddToHistory "unite", s

  s = ""

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Post1""" & vbLf

  s = s & ".Component ""Cut""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".OuterRadius ""r1""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""y""" & vbLf

  s = s & ".Yrange ""y0"", ""h1""" & vbLf

  s = s & ".Xcenter ""x1""" & vbLf

  s = s & ".Zcenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Subtract ""Vac:Core"", ""Cut:Post1""" & vbLf

  AddToHistory "post 1", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Block""" & vbLf

  s = s & ".Component ""Cut""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".Xrange ""0"", ""x2""" & vbLf

  s = s & ".Yrange ""y0"", ""h2""" & vbLf

  s = s & ".Zrange ""-z2/2"", ""z2/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Subtract ""Vac:Core"", ""Cut:Block""" & vbLf

  AddToHistory "block", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""HStep""" & vbLf

  s = s & ".Component ""Cut""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".Xrange ""xV+xV2"", ""xV+xV2+ls""" & vbLf

  s = s & ".Yrange ""0"", ""hs""" & vbLf

  s = s & ".Zrange ""-a/2"", ""a/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Subtract ""Vac:Core"", ""Cut:HStep""" & vbLf

  AddToHistory "H floor step", s

  s = ""

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Cone1""" & vbLf

  s = s & ".Component ""Cut""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".OuterRadius ""rc1""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""y""" & vbLf

  s = s & ".Yrange ""y0"", ""y0+dh1""" & vbLf

  s = s & ".Xcenter ""xc""" & vbLf

  s = s & ".Zcenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Cone2""" & vbLf

  s = s & ".Component ""Cut""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".OuterRadius ""rc2""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""y""" & vbLf

  s = s & ".Yrange ""y0+dh1"", ""y0+dh1+dh2""" & vbLf

  s = s & ".Xcenter ""xc""" & vbLf

  s = s & ".Zcenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Subtract ""Vac:Core"", ""Cut:Cone1""" & vbLf

  s = s & "Solid.Subtract ""Vac:Core"", ""Cut:Cone2""" & vbLf

  AddToHistory "center stepped post", s

  s = ""

  s = s & "With Port" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".PortNumber ""1""" & vbLf

  s = s & ".NumberOfModes ""1""" & vbLf

  s = s & ".Coordinates ""Free""" & vbLf

  s = s & ".Orientation ""xmax""" & vbLf

  s = s & ".PortOnBound ""True""" & vbLf

  s = s & ".ClipPickedPortToBound ""False""" & vbLf

  s = s & ".Xrange ""a/2+Lx"", ""a/2+Lx""" & vbLf

  s = s & ".Yrange ""0"", ""b""" & vbLf

  s = s & ".Zrange ""-a/2"", ""a/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Port" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".PortNumber ""2""" & vbLf

  s = s & ".NumberOfModes ""1""" & vbLf

  s = s & ".Coordinates ""Free""" & vbLf

  s = s & ".Orientation ""ymax""" & vbLf

  s = s & ".PortOnBound ""True""" & vbLf

  s = s & ".ClipPickedPortToBound ""False""" & vbLf

  s = s & ".Xrange ""0"", ""a""" & vbLf

  s = s & ".Yrange ""b/2+Ly"", ""b/2+Ly""" & vbLf

  s = s & ".Zrange ""-b/2"", ""b/2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Port" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".PortNumber ""3""" & vbLf

  s = s & ".NumberOfModes ""1""" & vbLf

  s = s & ".Coordinates ""Free""" & vbLf

  s = s & ".Orientation ""zmin""" & vbLf

  s = s & ".PortOnBound ""True""" & vbLf

  s = s & ".ClipPickedPortToBound ""False""" & vbLf

  s = s & ".Xrange ""0"", ""a""" & vbLf

  s = s & ".Yrange ""0"", ""b""" & vbLf

  s = s & ".Zrange ""-Lz"", ""-Lz""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Port" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".PortNumber ""4""" & vbLf

  s = s & ".NumberOfModes ""1""" & vbLf

  s = s & ".Coordinates ""Free""" & vbLf

  s = s & ".Orientation ""zmax""" & vbLf

  s = s & ".PortOnBound ""True""" & vbLf

  s = s & ".ClipPickedPortToBound ""False""" & vbLf

  s = s & ".Xrange ""0"", ""a""" & vbLf

  s = s & ".Yrange ""0"", ""b""" & vbLf

  s = s & ".Zrange ""Lz"", ""Lz""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "ports", s

  s = ""

  s = s & "Solver.FrequencyRange ""f_min"", ""f_max""" & vbLf

  AddToHistory "freq", s

  s = ""
  s = s & "With MeshSettings" & vbLf
  s = s & ".SetMeshType ""Hex""" & vbLf
  s = s & ".Set ""StepsPerWaveNear"", ""20""" & vbLf
  s = s & ".Set ""StepsPerWaveFar"", ""20""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "mesh hex 20 cells per wavelength", s
  Plot.ZoomToStructure

End Sub

