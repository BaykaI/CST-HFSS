' Patch 2.45 GHz RHCP, air: FR4 1.5 + air 5.0 + FR4 1.5 mm, center short, single coax feed.

' Usage: new empty MW&RF project -> Home -> VBA Macros -> Run (or open in editor and Run).

' Builds a parametric model in the History List. hand = -1 gives LHCP.

Sub Main()

  Dim s As String

  StoreParameter "h", "8.0"

  StoreParameter "G", "55.0"

  StoreParameter "S", "55.0"

  StoreParameter "rp", "0.635"

  StoreParameter "rd", "3.3"

  StoreParameter "td", "1.5"

  StoreParameter "Lx", "40.1"

  StoreParameter "Ly", "40.1"

  StoreParameter "c", "8.9"

  StoreParameter "xf", "9.0"

  StoreParameter "hand", "-1.0"

  StoreParameter "eps", "4.5"

  StoreParameter "tand", "0.022"

  StoreParameter "tcu", "0.035"

  StoreParameter "tgnd", "0.035"

  StoreParameter "ri", "0.635"

  StoreParameter "ro", "2.05"

  StoreParameter "tsh", "0.5"

  StoreParameter "Lcx", "150.0"

  StoreParameter "fmin", "2.0"

  StoreParameter "fmax", "2.9"

  StoreParameter "hw", "0.0"

  StoreParameter "tw", "1.0"

  StoreParameter "wdir", "1.0"

  StoreParameter "ga", "5.0"

  StoreParameter "hb", "1.5"

  StoreParameter "rsh", "0.5"

  StoreParameter "stk", "0.0"

  StoreParameter "Ld", "28.5"

  StoreParameter "cd", "4.0"

  StoreParameter "npar", "0.0"

  StoreParameter "Lsp", "30.0"

  StoreParameter "wsp", "4.0"

  StoreParameter "gsp", "1.5"

  StoreParameter "osp", "0.0"

  StoreParameter "circ", "0.0"

  StoreParameter "ce", "0.05"

  StoreParameter "fl", "12.7"

  StoreParameter "flt", "1.6"

  s = ""

  s = s & "With Units" & vbLf

  s = s & ".Geometry ""mm""" & vbLf

  s = s & ".Frequency ""GHz""" & vbLf

  s = s & ".Time ""ns""" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "units", s

  s = ""

  s = s & "With Material" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""FR4""" & vbLf

  s = s & ".Type ""Normal""" & vbLf

  s = s & ".Epsilon ""eps""" & vbLf

  s = s & ".Mue ""1""" & vbLf

  s = s & ".TanD ""tand""" & vbLf

  s = s & ".TanDFreq ""2.45""" & vbLf

  s = s & ".TanDGiven ""True""" & vbLf

  s = s & ".TanDModel ""ConstTanD""" & vbLf

  s = s & ".Colour ""0.2"",""0.6"",""0.2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Material" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""PTFE""" & vbLf

  s = s & ".Type ""Normal""" & vbLf

  s = s & ".Epsilon ""2.1""" & vbLf

  s = s & ".Mue ""1""" & vbLf

  s = s & ".TanD ""0.0002""" & vbLf

  s = s & ".TanDFreq ""2.45""" & vbLf

  s = s & ".TanDGiven ""True""" & vbLf

  s = s & ".TanDModel ""ConstTanD""" & vbLf

  s = s & ".Colour ""0.9"",""0.9"",""0.9""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Material" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Cu""" & vbLf

  s = s & ".Type ""Lossy metal""" & vbLf

  s = s & ".Sigma ""5.8e7""" & vbLf

  s = s & ".Mue ""1""" & vbLf

  s = s & ".Rho ""8930""" & vbLf

  s = s & ".Colour ""1"",""0.6"",""0.2""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "materials", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Gnd""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""Cu""" & vbLf

  s = s & ".Xrange ""-G/2"", ""G/2""" & vbLf

  s = s & ".Yrange ""-G/2"", ""G/2""" & vbLf

  s = s & ".Zrange ""-tgnd"", ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""GHole""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""Cu""" & vbLf

  s = s & ".OuterRadius ""ro""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""-tgnd"", ""0""" & vbLf

  s = s & ".Xcenter ""xf""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Subtract ""ant:Gnd"", ""ant:GHole""" & vbLf

  AddToHistory "ground", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Sub""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""FR4""" & vbLf

  s = s & ".Xrange ""-S/2"", ""S/2""" & vbLf

  s = s & ".Yrange ""-S/2"", ""S/2""" & vbLf

  s = s & ".Zrange ""0"", ""h""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "substrate", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Gap""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""FR4""" & vbLf

  s = s & ".Xrange ""-S/2"", ""S/2""" & vbLf

  s = s & ".Yrange ""-S/2"", ""S/2""" & vbLf

  s = s & ".Zrange ""hb"", ""hb+ga""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Subtract ""ant:Sub"", ""ant:Gap""" & vbLf

  AddToHistory "air gap", s

  s = ""

  s = s & "With Extrude" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Patch""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""Cu""" & vbLf

  s = s & ".Mode ""Pointlist""" & vbLf

  s = s & ".Height ""tcu""" & vbLf

  s = s & ".Twist ""0""" & vbLf

  s = s & ".Taper ""0""" & vbLf

  s = s & ".Origin ""0"", ""0"", ""h""" & vbLf

  s = s & ".Uvector ""1"", ""0"", ""0""" & vbLf

  s = s & ".Vvector ""0"", ""1"", ""0""" & vbLf

  s = s & ".Point ""-Lx/2"", ""hand*(-Ly/2)""" & vbLf

  s = s & ".LineTo ""Lx/2-c"", ""hand*(-Ly/2)""" & vbLf

  s = s & ".LineTo ""Lx/2"", ""hand*(-Ly/2+c)""" & vbLf

  s = s & ".LineTo ""Lx/2"", ""hand*(Ly/2)""" & vbLf

  s = s & ".LineTo ""-Lx/2+c"", ""hand*(Ly/2)""" & vbLf

  s = s & ".LineTo ""-Lx/2"", ""hand*(Ly/2-c)""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "patch", s

  s = ""

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""PTFE""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""PTFE""" & vbLf

  s = s & ".OuterRadius ""ro""" & vbLf

  s = s & ".InnerRadius ""ri""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""-Lcx"", ""0""" & vbLf

  s = s & ".Xcenter ""xf""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Shield""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".OuterRadius ""ro+tsh""" & vbLf

  s = s & ".InnerRadius ""ro""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""-Lcx"", ""-tgnd""" & vbLf

  s = s & ".Xcenter ""xf""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Pin""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".OuterRadius ""ri""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""-Lcx"", ""0""" & vbLf

  s = s & ".Xcenter ""xf""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Pin2""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".OuterRadius ""rp""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""0"", ""h-td""" & vbLf

  s = s & ".Xcenter ""xf""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Insert ""ant:Sub"", ""ant:Pin2""" & vbLf

  AddToHistory "coax", s

  s = ""

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Disc""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""Cu""" & vbLf

  s = s & ".OuterRadius ""rd""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""h-td"", ""h-td+tcu""" & vbLf

  s = s & ".Xcenter ""xf""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Insert ""ant:Sub"", ""ant:Disc""" & vbLf

  AddToHistory "feed disc", s

  s = ""

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Short""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""PEC""" & vbLf

  s = s & ".OuterRadius ""rsh""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""0"", ""h""" & vbLf

  s = s & ".Xcenter ""0""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Insert ""ant:Sub"", ""ant:Short""" & vbLf

  AddToHistory "center short", s

  s = ""

  s = s & "With Brick" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""Flange""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""Cu""" & vbLf

  s = s & ".Xrange ""xf-fl/2"", ""xf+fl/2""" & vbLf

  s = s & ".Yrange ""-fl/2"", ""fl/2""" & vbLf

  s = s & ".Zrange ""-tgnd-flt"", ""-tgnd""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Cylinder" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""FlHole""" & vbLf

  s = s & ".Component ""ant""" & vbLf

  s = s & ".Material ""Cu""" & vbLf

  s = s & ".OuterRadius ""ro""" & vbLf

  s = s & ".InnerRadius ""0""" & vbLf

  s = s & ".Axis ""z""" & vbLf

  s = s & ".Zrange ""-tgnd-flt"", ""-tgnd""" & vbLf

  s = s & ".Xcenter ""xf""" & vbLf

  s = s & ".Ycenter ""0""" & vbLf

  s = s & ".Segments ""0""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "Solid.Subtract ""ant:Flange"", ""ant:FlHole""" & vbLf

  AddToHistory "sma flange", s

  s = ""

  s = s & "With Boundary" & vbLf

  s = s & ".Xmin ""expanded open""" & vbLf

  s = s & ".Xmax ""expanded open""" & vbLf

  s = s & ".Ymin ""expanded open""" & vbLf

  s = s & ".Ymax ""expanded open""" & vbLf

  s = s & ".Zmin ""open""" & vbLf

  s = s & ".Zmax ""expanded open""" & vbLf

  s = s & ".Xsymmetry ""none""" & vbLf

  s = s & ".Ysymmetry ""none""" & vbLf

  s = s & ".Zsymmetry ""none""" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "boundaries", s

  s = ""

  s = s & "With Port" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".PortNumber ""1""" & vbLf

  s = s & ".Label ""coax""" & vbLf

  s = s & ".NumberOfModes ""1""" & vbLf

  s = s & ".AdjustPolarization ""False""" & vbLf

  s = s & ".PolarizationAngle ""0.0""" & vbLf

  s = s & ".ReferencePlaneDistance ""0""" & vbLf

  s = s & ".Coordinates ""Free""" & vbLf

  s = s & ".Orientation ""zmin""" & vbLf

  s = s & ".PortOnBound ""True""" & vbLf

  s = s & ".ClipPickedPortToBound ""False""" & vbLf

  s = s & ".Xrange ""xf-(ro+tsh)"", ""xf+(ro+tsh)""" & vbLf

  s = s & ".Yrange ""-(ro+tsh)"", ""ro+tsh""" & vbLf

  s = s & ".Zrange ""-Lcx"", ""-Lcx""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "port", s

  s = ""

  s = s & "Solver.FrequencyRange ""fmin"", ""fmax""" & vbLf

  AddToHistory "frequency", s

  s = ""

  s = s & "With Monitor" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""ff2380""" & vbLf

  s = s & ".Domain ""Frequency""" & vbLf

  s = s & ".FieldType ""Farfield""" & vbLf

  s = s & ".MonitorValue ""2.38""" & vbLf

  s = s & ".ExportFarfieldSource ""False""" & vbLf

  s = s & ".UseSubvolume ""False""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Monitor" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""ff2400""" & vbLf

  s = s & ".Domain ""Frequency""" & vbLf

  s = s & ".FieldType ""Farfield""" & vbLf

  s = s & ".MonitorValue ""2.4""" & vbLf

  s = s & ".ExportFarfieldSource ""False""" & vbLf

  s = s & ".UseSubvolume ""False""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Monitor" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""ff2425""" & vbLf

  s = s & ".Domain ""Frequency""" & vbLf

  s = s & ".FieldType ""Farfield""" & vbLf

  s = s & ".MonitorValue ""2.425""" & vbLf

  s = s & ".ExportFarfieldSource ""False""" & vbLf

  s = s & ".UseSubvolume ""False""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Monitor" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""ff2450""" & vbLf

  s = s & ".Domain ""Frequency""" & vbLf

  s = s & ".FieldType ""Farfield""" & vbLf

  s = s & ".MonitorValue ""2.45""" & vbLf

  s = s & ".ExportFarfieldSource ""False""" & vbLf

  s = s & ".UseSubvolume ""False""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Monitor" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""ff2475""" & vbLf

  s = s & ".Domain ""Frequency""" & vbLf

  s = s & ".FieldType ""Farfield""" & vbLf

  s = s & ".MonitorValue ""2.475""" & vbLf

  s = s & ".ExportFarfieldSource ""False""" & vbLf

  s = s & ".UseSubvolume ""False""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Monitor" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""ff2500""" & vbLf

  s = s & ".Domain ""Frequency""" & vbLf

  s = s & ".FieldType ""Farfield""" & vbLf

  s = s & ".MonitorValue ""2.5""" & vbLf

  s = s & ".ExportFarfieldSource ""False""" & vbLf

  s = s & ".UseSubvolume ""False""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Monitor" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".Name ""ff2520""" & vbLf

  s = s & ".Domain ""Frequency""" & vbLf

  s = s & ".FieldType ""Farfield""" & vbLf

  s = s & ".MonitorValue ""2.52""" & vbLf

  s = s & ".ExportFarfieldSource ""False""" & vbLf

  s = s & ".UseSubvolume ""False""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "farfield monitors", s

  s = ""

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""0""" & vbLf

  s = s & ".SetPosition2 ""0""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""0""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""45""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""90""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""135""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""180""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""225""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""270""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  s = s & "With Probe" & vbLf

  s = s & ".Reset" & vbLf

  s = s & ".AutoLabel 1" & vbLf

  s = s & ".Field ""efarfield""" & vbLf

  s = s & ".SetCoordinateSystemType ""Spherical""" & vbLf

  s = s & ".SetPosition1 ""45""" & vbLf

  s = s & ".SetPosition2 ""315""" & vbLf

  s = s & ".SetPosition3 ""100000""" & vbLf

  s = s & ".Orientation ""All""" & vbLf

  s = s & ".Origin ""zero""" & vbLf

  s = s & ".Create" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "farfield probes", s

  s = ""

  s = s & "With Mesh" & vbLf

  s = s & ".MeshType ""PBA""" & vbLf

  s = s & ".SetCreator ""High Frequency""" & vbLf

  s = s & "End With" & vbLf

  s = s & "With MeshSettings" & vbLf

  s = s & ".SetMeshType ""Hex""" & vbLf

  s = s & ".Set ""Version"", 1%" & vbLf

  s = s & ".Set ""StepsPerWaveNear"", ""34""" & vbLf

  s = s & ".Set ""StepsPerWaveFar"", ""34""" & vbLf

  s = s & ".Set ""WavelengthRefinementSameAsNear"", ""1""" & vbLf

  s = s & ".Set ""StepsPerBoxNear"", ""34""" & vbLf

  s = s & ".Set ""StepsPerBoxFar"", ""1""" & vbLf

  s = s & ".Set ""RatioLimitGeometry"", ""30""" & vbLf

  s = s & ".Set ""EquilibrateOn"", ""1""" & vbLf

  s = s & ".Set ""Equilibrate"", ""1.5""" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "mesh", s

  s = ""

  s = s & "ChangeSolverType ""HF Time Domain""" & vbLf

  s = s & "With Solver" & vbLf

  s = s & ".Method ""Hexahedral""" & vbLf

  s = s & ".CalculationType ""TD-S""" & vbLf

  s = s & ".StimulationPort ""1""" & vbLf

  s = s & ".StimulationMode ""1""" & vbLf

  s = s & ".SteadyStateLimit ""-40""" & vbLf

  s = s & ".MeshAdaption ""False""" & vbLf

  s = s & ".AutoNormImpedance ""True""" & vbLf

  s = s & ".NormingImpedance ""50""" & vbLf

  s = s & ".CalculateModesOnly ""False""" & vbLf

  s = s & ".SParaSymmetry ""False""" & vbLf

  s = s & ".StoreTDResultsInCache ""False""" & vbLf

  s = s & ".FullDeembedding ""False""" & vbLf

  s = s & "End With" & vbLf

  AddToHistory "solver", s

  Plot.ZoomToStructure

End Sub

