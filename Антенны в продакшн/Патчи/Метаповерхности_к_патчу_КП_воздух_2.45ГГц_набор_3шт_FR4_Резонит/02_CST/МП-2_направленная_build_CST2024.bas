' Antenna 2.45 GHz RHCP with ring metasurface MP-2 "directive" (MGTU.464656.544-01, MS boards MGTU.758754.542 (lower) and MGTU.758754.547 (upper))
' Patch as made (MGTU.464656.281): ground board FR4 1.5 mm, air 5.0 mm, patch board FR4 1.5 mm (patch copper at h = 8.0 mm),
'   patch 40.1 x 40.1 mm, corners cut 8.9 mm, center short, feed disc D6.6 mm, SMA + 150 mm coax to the port.
' Metasurface, lower board (component msl): FR4 60 x 60 x 0.8 mm (eps 4.5, tanD 0.022), bottom 20.0 mm above the patch copper,
'   one copper square ring 28 x 28 mm, strip 1.5 mm, centred on the board, corners cut 7 mm, top side.
' Metasurface, upper board (component ms): FR4 60 x 60 x 0.8 mm (eps 4.5, tanD 0.022), bottom 45.0 mm above the patch copper,
'   one copper square ring 26 x 26 mm, strip 1.5 mm, centred on the board, corners cut 6 mm, top side.
' Polyamide (nylon) spacers, screws, studs and nuts of the mounting are not modelled.
' Usage (CST Studio Suite 2024 or newer): File -> New project (empty, MW & RF & Optical) ->
'   Home -> Macros -> Run VBA Macro (or open this file in the VBA editor and press Run).
' Builds the full parametric model in the History List: 39 parameters, 18 history steps
'   (units, materials, ground, substrate, air gap, patch, coax, feed disc, center short, sma flange, boundaries,
'   port, frequency, farfield monitors, farfield probes, mesh, solver, metasurface).
' Then start the solver: Simulation -> Start (Time Domain). Units: mm, GHz, ns.
' Patch dimensions are CST parameters; the metasurface is written in numbers (hand = -1 mirrors the patch only).
' Mesh: hexahedral, 50 steps per wavelength (near/far), 50 per box, ratio limit 40.
' The history steps are identical to the source CST 2026 project in this folder.
' GPU acceleration is off here: set useGPU = True below to add it (the source project ran on a GPU).
Sub Main()
  Dim sHist As String
  Dim useGPU As Boolean
  ' True: adds the GPU acceleration step of the TD solver (as in the source project)
  useGPU = False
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
  StoreParameter "hand", "1.0"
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
  sHist = ""
  sHist = sHist & "With Units" & vbLf
  sHist = sHist & ".Geometry ""mm""" & vbLf
  sHist = sHist & ".Frequency ""GHz""" & vbLf
  sHist = sHist & ".Time ""ns""" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "units", sHist
  sHist = ""
  sHist = sHist & "With Material" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""FR4""" & vbLf
  sHist = sHist & ".Type ""Normal""" & vbLf
  sHist = sHist & ".Epsilon ""eps""" & vbLf
  sHist = sHist & ".Mue ""1""" & vbLf
  sHist = sHist & ".TanD ""tand""" & vbLf
  sHist = sHist & ".TanDFreq ""2.45""" & vbLf
  sHist = sHist & ".TanDGiven ""True""" & vbLf
  sHist = sHist & ".TanDModel ""ConstTanD""" & vbLf
  sHist = sHist & ".Colour ""0.2"",""0.6"",""0.2""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Material" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""PTFE""" & vbLf
  sHist = sHist & ".Type ""Normal""" & vbLf
  sHist = sHist & ".Epsilon ""2.1""" & vbLf
  sHist = sHist & ".Mue ""1""" & vbLf
  sHist = sHist & ".TanD ""0.0002""" & vbLf
  sHist = sHist & ".TanDFreq ""2.45""" & vbLf
  sHist = sHist & ".TanDGiven ""True""" & vbLf
  sHist = sHist & ".TanDModel ""ConstTanD""" & vbLf
  sHist = sHist & ".Colour ""0.9"",""0.9"",""0.9""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Material" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Cu""" & vbLf
  sHist = sHist & ".Type ""Lossy metal""" & vbLf
  sHist = sHist & ".Sigma ""5.8e7""" & vbLf
  sHist = sHist & ".Mue ""1""" & vbLf
  sHist = sHist & ".Rho ""8930""" & vbLf
  sHist = sHist & ".Colour ""1"",""0.6"",""0.2""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "materials", sHist
  sHist = ""
  sHist = sHist & "With Brick" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Gnd""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".Xrange ""-G/2"", ""G/2""" & vbLf
  sHist = sHist & ".Yrange ""-G/2"", ""G/2""" & vbLf
  sHist = sHist & ".Zrange ""-tgnd"", ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""GHole""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".OuterRadius ""ro""" & vbLf
  sHist = sHist & ".InnerRadius ""0""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""-tgnd"", ""0""" & vbLf
  sHist = sHist & ".Xcenter ""xf""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Subtract ""ant:Gnd"", ""ant:GHole""" & vbLf
  AddToHistory "ground", sHist
  sHist = ""
  sHist = sHist & "With Brick" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Sub""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""FR4""" & vbLf
  sHist = sHist & ".Xrange ""-S/2"", ""S/2""" & vbLf
  sHist = sHist & ".Yrange ""-S/2"", ""S/2""" & vbLf
  sHist = sHist & ".Zrange ""0"", ""h""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "substrate", sHist
  sHist = ""
  sHist = sHist & "With Brick" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Gap""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""FR4""" & vbLf
  sHist = sHist & ".Xrange ""-S/2"", ""S/2""" & vbLf
  sHist = sHist & ".Yrange ""-S/2"", ""S/2""" & vbLf
  sHist = sHist & ".Zrange ""hb"", ""hb+ga""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Subtract ""ant:Sub"", ""ant:Gap""" & vbLf
  AddToHistory "air gap", sHist
  sHist = ""
  sHist = sHist & "With Extrude" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Patch""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".Mode ""Pointlist""" & vbLf
  sHist = sHist & ".Height ""tcu""" & vbLf
  sHist = sHist & ".Twist ""0""" & vbLf
  sHist = sHist & ".Taper ""0""" & vbLf
  sHist = sHist & ".Origin ""0"", ""0"", ""h""" & vbLf
  sHist = sHist & ".Uvector ""1"", ""0"", ""0""" & vbLf
  sHist = sHist & ".Vvector ""0"", ""1"", ""0""" & vbLf
  sHist = sHist & ".Point ""-Lx/2"", ""hand*(-Ly/2)""" & vbLf
  sHist = sHist & ".LineTo ""Lx/2-c"", ""hand*(-Ly/2)""" & vbLf
  sHist = sHist & ".LineTo ""Lx/2"", ""hand*(-Ly/2+c)""" & vbLf
  sHist = sHist & ".LineTo ""Lx/2"", ""hand*(Ly/2)""" & vbLf
  sHist = sHist & ".LineTo ""-Lx/2+c"", ""hand*(Ly/2)""" & vbLf
  sHist = sHist & ".LineTo ""-Lx/2"", ""hand*(Ly/2-c)""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "patch", sHist
  sHist = ""
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""PTFE""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""PTFE""" & vbLf
  sHist = sHist & ".OuterRadius ""ro""" & vbLf
  sHist = sHist & ".InnerRadius ""ri""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""-Lcx"", ""0""" & vbLf
  sHist = sHist & ".Xcenter ""xf""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Shield""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""PEC""" & vbLf
  sHist = sHist & ".OuterRadius ""ro+tsh""" & vbLf
  sHist = sHist & ".InnerRadius ""ro""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""-Lcx"", ""-tgnd""" & vbLf
  sHist = sHist & ".Xcenter ""xf""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Pin""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""PEC""" & vbLf
  sHist = sHist & ".OuterRadius ""ri""" & vbLf
  sHist = sHist & ".InnerRadius ""0""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""-Lcx"", ""0""" & vbLf
  sHist = sHist & ".Xcenter ""xf""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Pin2""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""PEC""" & vbLf
  sHist = sHist & ".OuterRadius ""rp""" & vbLf
  sHist = sHist & ".InnerRadius ""0""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""0"", ""h-td""" & vbLf
  sHist = sHist & ".Xcenter ""xf""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Insert ""ant:Sub"", ""ant:Pin2""" & vbLf
  AddToHistory "coax", sHist
  sHist = ""
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Disc""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".OuterRadius ""rd""" & vbLf
  sHist = sHist & ".InnerRadius ""0""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""h-td"", ""h-td+tcu""" & vbLf
  sHist = sHist & ".Xcenter ""xf""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Insert ""ant:Sub"", ""ant:Disc""" & vbLf
  AddToHistory "feed disc", sHist
  sHist = ""
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Short""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""PEC""" & vbLf
  sHist = sHist & ".OuterRadius ""rsh""" & vbLf
  sHist = sHist & ".InnerRadius ""0""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""0"", ""h""" & vbLf
  sHist = sHist & ".Xcenter ""0""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Insert ""ant:Sub"", ""ant:Short""" & vbLf
  AddToHistory "center short", sHist
  sHist = ""
  sHist = sHist & "With Brick" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Flange""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".Xrange ""xf-fl/2"", ""xf+fl/2""" & vbLf
  sHist = sHist & ".Yrange ""-fl/2"", ""fl/2""" & vbLf
  sHist = sHist & ".Zrange ""-tgnd-flt"", ""-tgnd""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Cylinder" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""FlHole""" & vbLf
  sHist = sHist & ".Component ""ant""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".OuterRadius ""ro""" & vbLf
  sHist = sHist & ".InnerRadius ""0""" & vbLf
  sHist = sHist & ".Axis ""z""" & vbLf
  sHist = sHist & ".Zrange ""-tgnd-flt"", ""-tgnd""" & vbLf
  sHist = sHist & ".Xcenter ""xf""" & vbLf
  sHist = sHist & ".Ycenter ""0""" & vbLf
  sHist = sHist & ".Segments ""0""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Subtract ""ant:Flange"", ""ant:FlHole""" & vbLf
  AddToHistory "sma flange", sHist
  sHist = ""
  sHist = sHist & "With Boundary" & vbLf
  sHist = sHist & ".Xmin ""expanded open""" & vbLf
  sHist = sHist & ".Xmax ""expanded open""" & vbLf
  sHist = sHist & ".Ymin ""expanded open""" & vbLf
  sHist = sHist & ".Ymax ""expanded open""" & vbLf
  sHist = sHist & ".Zmin ""open""" & vbLf
  sHist = sHist & ".Zmax ""expanded open""" & vbLf
  sHist = sHist & ".Xsymmetry ""none""" & vbLf
  sHist = sHist & ".Ysymmetry ""none""" & vbLf
  sHist = sHist & ".Zsymmetry ""none""" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "boundaries", sHist
  sHist = ""
  sHist = sHist & "With Port" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".PortNumber ""1""" & vbLf
  sHist = sHist & ".Label ""coax""" & vbLf
  sHist = sHist & ".NumberOfModes ""1""" & vbLf
  sHist = sHist & ".AdjustPolarization ""False""" & vbLf
  sHist = sHist & ".PolarizationAngle ""0.0""" & vbLf
  sHist = sHist & ".ReferencePlaneDistance ""0""" & vbLf
  sHist = sHist & ".Coordinates ""Free""" & vbLf
  sHist = sHist & ".Orientation ""zmin""" & vbLf
  sHist = sHist & ".PortOnBound ""True""" & vbLf
  sHist = sHist & ".ClipPickedPortToBound ""False""" & vbLf
  sHist = sHist & ".Xrange ""xf-(ro+tsh)"", ""xf+(ro+tsh)""" & vbLf
  sHist = sHist & ".Yrange ""-(ro+tsh)"", ""ro+tsh""" & vbLf
  sHist = sHist & ".Zrange ""-Lcx"", ""-Lcx""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "port", sHist
  sHist = ""
  sHist = sHist & "Solver.FrequencyRange ""fmin"", ""fmax""" & vbLf
  AddToHistory "frequency", sHist
  sHist = ""
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2250""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.25""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2300""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.3""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2350""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.35""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2400""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.4""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2425""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.425""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2450""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.45""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2475""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.475""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2500""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.5""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2550""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.55""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2600""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.6""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Monitor" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""ff2650""" & vbLf
  sHist = sHist & ".Domain ""Frequency""" & vbLf
  sHist = sHist & ".FieldType ""Farfield""" & vbLf
  sHist = sHist & ".MonitorValue ""2.65""" & vbLf
  sHist = sHist & ".ExportFarfieldSource ""False""" & vbLf
  sHist = sHist & ".UseSubvolume ""False""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "farfield monitors", sHist
  sHist = ""
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""0""" & vbLf
  sHist = sHist & ".SetPosition2 ""0""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""0""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""45""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""90""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""135""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""180""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""225""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""270""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Probe" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".AutoLabel 1" & vbLf
  sHist = sHist & ".Field ""efarfield""" & vbLf
  sHist = sHist & ".SetCoordinateSystemType ""Spherical""" & vbLf
  sHist = sHist & ".SetPosition1 ""45""" & vbLf
  sHist = sHist & ".SetPosition2 ""315""" & vbLf
  sHist = sHist & ".SetPosition3 ""100000""" & vbLf
  sHist = sHist & ".Orientation ""All""" & vbLf
  sHist = sHist & ".Origin ""zero""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "farfield probes", sHist
  sHist = ""
  sHist = sHist & "With Mesh" & vbLf
  sHist = sHist & ".MeshType ""PBA""" & vbLf
  sHist = sHist & ".SetCreator ""High Frequency""" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With MeshSettings" & vbLf
  sHist = sHist & ".SetMeshType ""Hex""" & vbLf
  sHist = sHist & ".Set ""Version"", 1%" & vbLf
  sHist = sHist & ".Set ""StepsPerWaveNear"", ""50""" & vbLf
  sHist = sHist & ".Set ""StepsPerWaveFar"", ""50""" & vbLf
  sHist = sHist & ".Set ""WavelengthRefinementSameAsNear"", ""1""" & vbLf
  sHist = sHist & ".Set ""StepsPerBoxNear"", ""50""" & vbLf
  sHist = sHist & ".Set ""StepsPerBoxFar"", ""1""" & vbLf
  sHist = sHist & ".Set ""RatioLimitGeometry"", ""40""" & vbLf
  sHist = sHist & ".Set ""EquilibrateOn"", ""1""" & vbLf
  sHist = sHist & ".Set ""Equilibrate"", ""1.5""" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "mesh", sHist
  sHist = ""
  sHist = sHist & "ChangeSolverType ""HF Time Domain""" & vbLf
  sHist = sHist & "With Solver" & vbLf
  sHist = sHist & ".Method ""Hexahedral""" & vbLf
  sHist = sHist & ".CalculationType ""TD-S""" & vbLf
  sHist = sHist & ".StimulationPort ""1""" & vbLf
  sHist = sHist & ".StimulationMode ""1""" & vbLf
  sHist = sHist & ".SteadyStateLimit ""-40""" & vbLf
  sHist = sHist & ".MeshAdaption ""False""" & vbLf
  sHist = sHist & ".AutoNormImpedance ""True""" & vbLf
  sHist = sHist & ".NormingImpedance ""50""" & vbLf
  sHist = sHist & ".CalculateModesOnly ""False""" & vbLf
  sHist = sHist & ".SParaSymmetry ""False""" & vbLf
  sHist = sHist & ".StoreTDResultsInCache ""False""" & vbLf
  sHist = sHist & ".FullDeembedding ""False""" & vbLf
  sHist = sHist & "End With" & vbLf
  AddToHistory "solver", sHist
  sHist = ""
  sHist = sHist & "With Material" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""FR4m""" & vbLf
  sHist = sHist & ".Type ""Normal""" & vbLf
  sHist = sHist & ".Epsilon ""4.5""" & vbLf
  sHist = sHist & ".Mue ""1""" & vbLf
  sHist = sHist & ".TanD ""0.022""" & vbLf
  sHist = sHist & ".TanDFreq ""2.45""" & vbLf
  sHist = sHist & ".TanDGiven ""True""" & vbLf
  sHist = sHist & ".TanDModel ""ConstTanD""" & vbLf
  sHist = sHist & ".Colour ""0.3"",""0.7"",""0.3""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Brick" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""MSB""" & vbLf
  sHist = sHist & ".Component ""ms""" & vbLf
  sHist = sHist & ".Material ""FR4m""" & vbLf
  sHist = sHist & ".Xrange ""-30"", ""30""" & vbLf
  sHist = sHist & ".Yrange ""-30"", ""30""" & vbLf
  sHist = sHist & ".Zrange ""53.035"", ""53.835""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Extrude" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""R0_0""" & vbLf
  sHist = sHist & ".Component ""ms""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".Mode ""Pointlist""" & vbLf
  sHist = sHist & ".Height ""0.035""" & vbLf
  sHist = sHist & ".Twist ""0""" & vbLf
  sHist = sHist & ".Taper ""0""" & vbLf
  sHist = sHist & ".Origin ""0"", ""0"", ""53.835""" & vbLf
  sHist = sHist & ".Uvector ""1"", ""0"", ""0""" & vbLf
  sHist = sHist & ".Vvector ""0"", ""1"", ""0""" & vbLf
  sHist = sHist & ".Point ""-13.00000"", ""-13.00000""" & vbLf
  sHist = sHist & ".LineTo ""7.00000"", ""-13.00000""" & vbLf
  sHist = sHist & ".LineTo ""13.00000"", ""-7.00000""" & vbLf
  sHist = sHist & ".LineTo ""13.00000"", ""13.00000""" & vbLf
  sHist = sHist & ".LineTo ""-7.00000"", ""13.00000""" & vbLf
  sHist = sHist & ".LineTo ""-13.00000"", ""7.00000""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Extrude" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""R0_0_h""" & vbLf
  sHist = sHist & ".Component ""ms""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".Mode ""Pointlist""" & vbLf
  sHist = sHist & ".Height ""0.055""" & vbLf
  sHist = sHist & ".Twist ""0""" & vbLf
  sHist = sHist & ".Taper ""0""" & vbLf
  sHist = sHist & ".Origin ""0"", ""0"", ""53.825""" & vbLf
  sHist = sHist & ".Uvector ""1"", ""0"", ""0""" & vbLf
  sHist = sHist & ".Vvector ""0"", ""1"", ""0""" & vbLf
  sHist = sHist & ".Point ""-11.50000"", ""-11.50000""" & vbLf
  sHist = sHist & ".LineTo ""6.37868"", ""-11.50000""" & vbLf
  sHist = sHist & ".LineTo ""11.50000"", ""-6.37868""" & vbLf
  sHist = sHist & ".LineTo ""11.50000"", ""11.50000""" & vbLf
  sHist = sHist & ".LineTo ""-6.37868"", ""11.50000""" & vbLf
  sHist = sHist & ".LineTo ""-11.50000"", ""6.37868""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Subtract ""ms:R0_0"", ""ms:R0_0_h""" & vbLf
  sHist = sHist & "With Brick" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""MSL""" & vbLf
  sHist = sHist & ".Component ""msl""" & vbLf
  sHist = sHist & ".Material ""FR4m""" & vbLf
  sHist = sHist & ".Xrange ""-30"", ""30""" & vbLf
  sHist = sHist & ".Yrange ""-30"", ""30""" & vbLf
  sHist = sHist & ".Zrange ""28.035"", ""28.835""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Extrude" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Q0_0""" & vbLf
  sHist = sHist & ".Component ""msl""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".Mode ""Pointlist""" & vbLf
  sHist = sHist & ".Height ""0.035""" & vbLf
  sHist = sHist & ".Twist ""0""" & vbLf
  sHist = sHist & ".Taper ""0""" & vbLf
  sHist = sHist & ".Origin ""0"", ""0"", ""28.835""" & vbLf
  sHist = sHist & ".Uvector ""1"", ""0"", ""0""" & vbLf
  sHist = sHist & ".Vvector ""0"", ""1"", ""0""" & vbLf
  sHist = sHist & ".Point ""-14.00000"", ""-14.00000""" & vbLf
  sHist = sHist & ".LineTo ""7.00000"", ""-14.00000""" & vbLf
  sHist = sHist & ".LineTo ""14.00000"", ""-7.00000""" & vbLf
  sHist = sHist & ".LineTo ""14.00000"", ""14.00000""" & vbLf
  sHist = sHist & ".LineTo ""-7.00000"", ""14.00000""" & vbLf
  sHist = sHist & ".LineTo ""-14.00000"", ""7.00000""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "With Extrude" & vbLf
  sHist = sHist & ".Reset" & vbLf
  sHist = sHist & ".Name ""Q0_0_h""" & vbLf
  sHist = sHist & ".Component ""msl""" & vbLf
  sHist = sHist & ".Material ""Cu""" & vbLf
  sHist = sHist & ".Mode ""Pointlist""" & vbLf
  sHist = sHist & ".Height ""0.055""" & vbLf
  sHist = sHist & ".Twist ""0""" & vbLf
  sHist = sHist & ".Taper ""0""" & vbLf
  sHist = sHist & ".Origin ""0"", ""0"", ""28.825""" & vbLf
  sHist = sHist & ".Uvector ""1"", ""0"", ""0""" & vbLf
  sHist = sHist & ".Vvector ""0"", ""1"", ""0""" & vbLf
  sHist = sHist & ".Point ""-12.50000"", ""-12.50000""" & vbLf
  sHist = sHist & ".LineTo ""6.37868"", ""-12.50000""" & vbLf
  sHist = sHist & ".LineTo ""12.50000"", ""-6.37868""" & vbLf
  sHist = sHist & ".LineTo ""12.50000"", ""12.50000""" & vbLf
  sHist = sHist & ".LineTo ""-6.37868"", ""12.50000""" & vbLf
  sHist = sHist & ".LineTo ""-12.50000"", ""6.37868""" & vbLf
  sHist = sHist & ".Create" & vbLf
  sHist = sHist & "End With" & vbLf
  sHist = sHist & "Solid.Subtract ""msl:Q0_0"", ""msl:Q0_0_h""" & vbLf
  AddToHistory "metasurface", sHist
  If useGPU Then
    sHist = ""
    sHist = sHist & "With Solver" & vbLf
    sHist = sHist & ".HardwareAcceleration ""True""" & vbLf
    sHist = sHist & ".MaximumNumberOfGPUs ""1""" & vbLf
    sHist = sHist & "End With" & vbLf
    AddToHistory "gpu", sHist
  End If
  Plot.ZoomToStructure
End Sub
