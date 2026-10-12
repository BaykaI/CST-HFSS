' Cross-shaped 48-element rod radiator array (arms of 4 rows, lattice 12 x 10 mm), 14.3 GHz, radiators only
' Run in CST 2024: new empty MWS project, Macros -> Run, then Time Domain solver, excitation of every port.
' Phase shifters / isolators / taper are applied in the network cascade (scripts/rodarr/cascade.py).
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "Gx", "20.0"
  StoreParameter "Gy", "20.0"
  StoreParameter "Lc", "1.0"
  StoreParameter "Lfl", "6.0"
  StoreParameter "Lr", "20.0"
  StoreParameter "Lw", "16.0"
  StoreParameter "Nx", "8"
  StoreParameter "Ny", "8"
  StoreParameter "a", "10.0"
  StoreParameter "b", "5.0"
  StoreParameter "bap", "9.2"
  StoreParameter "dx", "12.0"
  StoreParameter "dy", "10.0"
  StoreParameter "eps_r", "2.55"
  StoreParameter "eps_w", "2.55"
  StoreParameter "gt", "2.0"
  StoreParameter "hi", "0.47"
  StoreParameter "hi2", "0"
  StoreParameter "rb", "4.2"
  StoreParameter "rt", "2.8"
  StoreParameter "ti", "0.5"
  StoreParameter "zi", "10.0"
  s = ""
  s = s & "With Units" & vbLf
  s = s & ".Geometry ""mm""" & vbLf
  s = s & ".Frequency ""GHz""" & vbLf
  s = s & ".Time ""ns""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "001 units", s
  s = ""
  s = s & "MakeSureParameterExists ""a"", ""10.0""" & vbLf
  s = s & "MakeSureParameterExists ""b"", ""5.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_w"", ""2.55""" & vbLf
  s = s & "MakeSureParameterExists ""Nx"", ""8""" & vbLf
  s = s & "MakeSureParameterExists ""Ny"", ""8""" & vbLf
  s = s & "MakeSureParameterExists ""Lw"", ""16.0""" & vbLf
  s = s & "MakeSureParameterExists ""gt"", ""2.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_r"", ""2.55""" & vbLf
  s = s & "MakeSureParameterExists ""bap"", ""9.2""" & vbLf
  s = s & "MakeSureParameterExists ""Lfl"", ""6.0""" & vbLf
  s = s & "MakeSureParameterExists ""rb"", ""4.2""" & vbLf
  s = s & "MakeSureParameterExists ""rt"", ""2.8""" & vbLf
  s = s & "MakeSureParameterExists ""Lr"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lc"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""hi"", ""0.47""" & vbLf
  s = s & "MakeSureParameterExists ""zi"", ""10.0""" & vbLf
  s = s & "MakeSureParameterExists ""ti"", ""0.5""" & vbLf
  s = s & "MakeSureParameterExists ""hi2"", ""0""" & vbLf
  s = s & "MakeSureParameterExists ""dx"", ""12.0""" & vbLf
  s = s & "MakeSureParameterExists ""dy"", ""10.0""" & vbLf
  s = s & "MakeSureParameterExists ""Gx"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Gy"", ""20.0""" & vbLf
  AddToHistory "002 params", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fill""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_w""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0005""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.8"", ""0.9"", ""1.0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rod""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_r""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0005""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.3"", ""0.6"", ""1.0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "003 materials", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""housing""" & vbLf
  s = s & " .Component ""body""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-Nx*dx/2"", ""Nx*dx/2""" & vbLf
  s = s & " .Yrange ""-Ny*dy/2"", ""Ny*dy/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-gt""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""flange""" & vbLf
  s = s & " .Component ""body""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-Nx*dx/2-Gx"", ""Nx*dx/2+Gx""" & vbLf
  s = s & " .Yrange ""-Ny*dy/2-Gy"", ""Ny*dy/2+Gy""" & vbLf
  s = s & " .Zrange ""-gt"", ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""body:housing"", ""body:flange""" & vbLf
  AddToHistory "004 body", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg1""" & vbLf
  s = s & " .Component ""el1""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl1_p""" & vbLf
  s = s & " .Curve ""fl1_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl1""" & vbLf
  s = s & " .Component ""el1""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl1_c:fl1_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el1:wg1""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el1:fl1""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT1""" & vbLf
  s = s & " .Component ""el1""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)+b/2-hi"", ""((0-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB1""" & vbLf
  s = s & " .Component ""el1""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)-b/2"", ""((0-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el1:wg1"", ""el1:irisT1""" & vbLf
  s = s & "Solid.Insert ""el1:wg1"", ""el1:irisB1""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc1""" & vbLf
  s = s & " .Component ""el1""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt1""" & vbLf
  s = s & " .Component ""el1""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el1:rodc1"", ""el1:rodt1""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""1""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "005 element 1", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg2""" & vbLf
  s = s & " .Component ""el2""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl2_p""" & vbLf
  s = s & " .Curve ""fl2_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl2""" & vbLf
  s = s & " .Component ""el2""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl2_c:fl2_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el2:wg2""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el2:fl2""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT2""" & vbLf
  s = s & " .Component ""el2""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)+b/2-hi"", ""((0-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB2""" & vbLf
  s = s & " .Component ""el2""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)-b/2"", ""((0-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el2:wg2"", ""el2:irisT2""" & vbLf
  s = s & "Solid.Insert ""el2:wg2"", ""el2:irisB2""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc2""" & vbLf
  s = s & " .Component ""el2""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt2""" & vbLf
  s = s & " .Component ""el2""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el2:rodc2"", ""el2:rodt2""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""2""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "006 element 2", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg3""" & vbLf
  s = s & " .Component ""el3""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl3_p""" & vbLf
  s = s & " .Curve ""fl3_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl3""" & vbLf
  s = s & " .Component ""el3""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl3_c:fl3_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el3:wg3""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el3:fl3""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT3""" & vbLf
  s = s & " .Component ""el3""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)+b/2-hi"", ""((0-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB3""" & vbLf
  s = s & " .Component ""el3""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)-b/2"", ""((0-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el3:wg3"", ""el3:irisT3""" & vbLf
  s = s & "Solid.Insert ""el3:wg3"", ""el3:irisB3""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc3""" & vbLf
  s = s & " .Component ""el3""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt3""" & vbLf
  s = s & " .Component ""el3""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el3:rodc3"", ""el3:rodt3""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""3""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "007 element 3", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg4""" & vbLf
  s = s & " .Component ""el4""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl4_p""" & vbLf
  s = s & " .Curve ""fl4_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((0-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl4""" & vbLf
  s = s & " .Component ""el4""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl4_c:fl4_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el4:wg4""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el4:fl4""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT4""" & vbLf
  s = s & " .Component ""el4""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)+b/2-hi"", ""((0-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB4""" & vbLf
  s = s & " .Component ""el4""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((0-(Ny-1)/2)*dy)-b/2"", ""((0-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el4:wg4"", ""el4:irisT4""" & vbLf
  s = s & "Solid.Insert ""el4:wg4"", ""el4:irisB4""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc4""" & vbLf
  s = s & " .Component ""el4""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt4""" & vbLf
  s = s & " .Component ""el4""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(0-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el4:rodc4"", ""el4:rodt4""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""4""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(0-(Ny-1)/2)*dy-b/2"", ""(0-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "008 element 4", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg5""" & vbLf
  s = s & " .Component ""el5""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl5_p""" & vbLf
  s = s & " .Curve ""fl5_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl5""" & vbLf
  s = s & " .Component ""el5""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl5_c:fl5_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el5:wg5""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el5:fl5""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT5""" & vbLf
  s = s & " .Component ""el5""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)+b/2-hi"", ""((1-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB5""" & vbLf
  s = s & " .Component ""el5""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)-b/2"", ""((1-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el5:wg5"", ""el5:irisT5""" & vbLf
  s = s & "Solid.Insert ""el5:wg5"", ""el5:irisB5""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc5""" & vbLf
  s = s & " .Component ""el5""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt5""" & vbLf
  s = s & " .Component ""el5""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el5:rodc5"", ""el5:rodt5""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""5""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "009 element 5", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg6""" & vbLf
  s = s & " .Component ""el6""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl6_p""" & vbLf
  s = s & " .Curve ""fl6_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl6""" & vbLf
  s = s & " .Component ""el6""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl6_c:fl6_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el6:wg6""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el6:fl6""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT6""" & vbLf
  s = s & " .Component ""el6""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)+b/2-hi"", ""((1-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB6""" & vbLf
  s = s & " .Component ""el6""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)-b/2"", ""((1-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el6:wg6"", ""el6:irisT6""" & vbLf
  s = s & "Solid.Insert ""el6:wg6"", ""el6:irisB6""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc6""" & vbLf
  s = s & " .Component ""el6""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt6""" & vbLf
  s = s & " .Component ""el6""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el6:rodc6"", ""el6:rodt6""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""6""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "010 element 6", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg7""" & vbLf
  s = s & " .Component ""el7""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl7_p""" & vbLf
  s = s & " .Curve ""fl7_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl7""" & vbLf
  s = s & " .Component ""el7""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl7_c:fl7_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el7:wg7""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el7:fl7""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT7""" & vbLf
  s = s & " .Component ""el7""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)+b/2-hi"", ""((1-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB7""" & vbLf
  s = s & " .Component ""el7""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)-b/2"", ""((1-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el7:wg7"", ""el7:irisT7""" & vbLf
  s = s & "Solid.Insert ""el7:wg7"", ""el7:irisB7""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc7""" & vbLf
  s = s & " .Component ""el7""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt7""" & vbLf
  s = s & " .Component ""el7""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el7:rodc7"", ""el7:rodt7""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""7""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "011 element 7", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg8""" & vbLf
  s = s & " .Component ""el8""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl8_p""" & vbLf
  s = s & " .Curve ""fl8_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((1-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl8""" & vbLf
  s = s & " .Component ""el8""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl8_c:fl8_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el8:wg8""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el8:fl8""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT8""" & vbLf
  s = s & " .Component ""el8""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)+b/2-hi"", ""((1-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB8""" & vbLf
  s = s & " .Component ""el8""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((1-(Ny-1)/2)*dy)-b/2"", ""((1-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el8:wg8"", ""el8:irisT8""" & vbLf
  s = s & "Solid.Insert ""el8:wg8"", ""el8:irisB8""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc8""" & vbLf
  s = s & " .Component ""el8""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt8""" & vbLf
  s = s & " .Component ""el8""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(1-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el8:rodc8"", ""el8:rodt8""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""8""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(1-(Ny-1)/2)*dy-b/2"", ""(1-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "012 element 8", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg9""" & vbLf
  s = s & " .Component ""el9""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl9_p""" & vbLf
  s = s & " .Curve ""fl9_c""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl9""" & vbLf
  s = s & " .Component ""el9""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl9_c:fl9_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el9:wg9""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el9:fl9""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT9""" & vbLf
  s = s & " .Component ""el9""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB9""" & vbLf
  s = s & " .Component ""el9""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el9:wg9"", ""el9:irisT9""" & vbLf
  s = s & "Solid.Insert ""el9:wg9"", ""el9:irisB9""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc9""" & vbLf
  s = s & " .Component ""el9""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt9""" & vbLf
  s = s & " .Component ""el9""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el9:rodc9"", ""el9:rodt9""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""9""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "013 element 9", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg10""" & vbLf
  s = s & " .Component ""el10""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl10_p""" & vbLf
  s = s & " .Curve ""fl10_c""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl10""" & vbLf
  s = s & " .Component ""el10""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl10_c:fl10_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el10:wg10""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el10:fl10""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT10""" & vbLf
  s = s & " .Component ""el10""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB10""" & vbLf
  s = s & " .Component ""el10""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el10:wg10"", ""el10:irisT10""" & vbLf
  s = s & "Solid.Insert ""el10:wg10"", ""el10:irisB10""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc10""" & vbLf
  s = s & " .Component ""el10""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt10""" & vbLf
  s = s & " .Component ""el10""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el10:rodc10"", ""el10:rodt10""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""10""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "014 element 10", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg11""" & vbLf
  s = s & " .Component ""el11""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl11_p""" & vbLf
  s = s & " .Curve ""fl11_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl11""" & vbLf
  s = s & " .Component ""el11""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl11_c:fl11_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el11:wg11""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el11:fl11""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT11""" & vbLf
  s = s & " .Component ""el11""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB11""" & vbLf
  s = s & " .Component ""el11""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el11:wg11"", ""el11:irisT11""" & vbLf
  s = s & "Solid.Insert ""el11:wg11"", ""el11:irisB11""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc11""" & vbLf
  s = s & " .Component ""el11""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt11""" & vbLf
  s = s & " .Component ""el11""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el11:rodc11"", ""el11:rodt11""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""11""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "015 element 11", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg12""" & vbLf
  s = s & " .Component ""el12""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl12_p""" & vbLf
  s = s & " .Curve ""fl12_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl12""" & vbLf
  s = s & " .Component ""el12""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl12_c:fl12_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el12:wg12""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el12:fl12""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT12""" & vbLf
  s = s & " .Component ""el12""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB12""" & vbLf
  s = s & " .Component ""el12""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el12:wg12"", ""el12:irisT12""" & vbLf
  s = s & "Solid.Insert ""el12:wg12"", ""el12:irisB12""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc12""" & vbLf
  s = s & " .Component ""el12""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt12""" & vbLf
  s = s & " .Component ""el12""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el12:rodc12"", ""el12:rodt12""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""12""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "016 element 12", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg13""" & vbLf
  s = s & " .Component ""el13""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl13_p""" & vbLf
  s = s & " .Curve ""fl13_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl13""" & vbLf
  s = s & " .Component ""el13""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl13_c:fl13_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el13:wg13""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el13:fl13""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT13""" & vbLf
  s = s & " .Component ""el13""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB13""" & vbLf
  s = s & " .Component ""el13""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el13:wg13"", ""el13:irisT13""" & vbLf
  s = s & "Solid.Insert ""el13:wg13"", ""el13:irisB13""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc13""" & vbLf
  s = s & " .Component ""el13""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt13""" & vbLf
  s = s & " .Component ""el13""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el13:rodc13"", ""el13:rodt13""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""13""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "017 element 13", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg14""" & vbLf
  s = s & " .Component ""el14""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl14_p""" & vbLf
  s = s & " .Curve ""fl14_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl14""" & vbLf
  s = s & " .Component ""el14""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl14_c:fl14_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el14:wg14""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el14:fl14""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT14""" & vbLf
  s = s & " .Component ""el14""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB14""" & vbLf
  s = s & " .Component ""el14""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el14:wg14"", ""el14:irisT14""" & vbLf
  s = s & "Solid.Insert ""el14:wg14"", ""el14:irisB14""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc14""" & vbLf
  s = s & " .Component ""el14""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt14""" & vbLf
  s = s & " .Component ""el14""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el14:rodc14"", ""el14:rodt14""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""14""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "018 element 14", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg15""" & vbLf
  s = s & " .Component ""el15""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl15_p""" & vbLf
  s = s & " .Curve ""fl15_c""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl15""" & vbLf
  s = s & " .Component ""el15""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl15_c:fl15_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el15:wg15""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el15:fl15""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT15""" & vbLf
  s = s & " .Component ""el15""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB15""" & vbLf
  s = s & " .Component ""el15""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el15:wg15"", ""el15:irisT15""" & vbLf
  s = s & "Solid.Insert ""el15:wg15"", ""el15:irisB15""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc15""" & vbLf
  s = s & " .Component ""el15""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt15""" & vbLf
  s = s & " .Component ""el15""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el15:rodc15"", ""el15:rodt15""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""15""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "019 element 15", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg16""" & vbLf
  s = s & " .Component ""el16""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl16_p""" & vbLf
  s = s & " .Curve ""fl16_c""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((2-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl16""" & vbLf
  s = s & " .Component ""el16""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl16_c:fl16_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el16:wg16""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el16:fl16""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT16""" & vbLf
  s = s & " .Component ""el16""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)+b/2-hi"", ""((2-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB16""" & vbLf
  s = s & " .Component ""el16""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((2-(Ny-1)/2)*dy)-b/2"", ""((2-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el16:wg16"", ""el16:irisT16""" & vbLf
  s = s & "Solid.Insert ""el16:wg16"", ""el16:irisB16""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc16""" & vbLf
  s = s & " .Component ""el16""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt16""" & vbLf
  s = s & " .Component ""el16""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(2-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el16:rodc16"", ""el16:rodt16""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""16""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(2-(Ny-1)/2)*dy-b/2"", ""(2-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "020 element 16", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg17""" & vbLf
  s = s & " .Component ""el17""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl17_p""" & vbLf
  s = s & " .Curve ""fl17_c""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl17""" & vbLf
  s = s & " .Component ""el17""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl17_c:fl17_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el17:wg17""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el17:fl17""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT17""" & vbLf
  s = s & " .Component ""el17""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB17""" & vbLf
  s = s & " .Component ""el17""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el17:wg17"", ""el17:irisT17""" & vbLf
  s = s & "Solid.Insert ""el17:wg17"", ""el17:irisB17""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc17""" & vbLf
  s = s & " .Component ""el17""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt17""" & vbLf
  s = s & " .Component ""el17""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el17:rodc17"", ""el17:rodt17""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""17""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "021 element 17", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg18""" & vbLf
  s = s & " .Component ""el18""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl18_p""" & vbLf
  s = s & " .Curve ""fl18_c""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl18""" & vbLf
  s = s & " .Component ""el18""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl18_c:fl18_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el18:wg18""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el18:fl18""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT18""" & vbLf
  s = s & " .Component ""el18""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB18""" & vbLf
  s = s & " .Component ""el18""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el18:wg18"", ""el18:irisT18""" & vbLf
  s = s & "Solid.Insert ""el18:wg18"", ""el18:irisB18""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc18""" & vbLf
  s = s & " .Component ""el18""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt18""" & vbLf
  s = s & " .Component ""el18""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el18:rodc18"", ""el18:rodt18""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""18""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "022 element 18", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg19""" & vbLf
  s = s & " .Component ""el19""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl19_p""" & vbLf
  s = s & " .Curve ""fl19_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl19""" & vbLf
  s = s & " .Component ""el19""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl19_c:fl19_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el19:wg19""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el19:fl19""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT19""" & vbLf
  s = s & " .Component ""el19""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB19""" & vbLf
  s = s & " .Component ""el19""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el19:wg19"", ""el19:irisT19""" & vbLf
  s = s & "Solid.Insert ""el19:wg19"", ""el19:irisB19""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc19""" & vbLf
  s = s & " .Component ""el19""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt19""" & vbLf
  s = s & " .Component ""el19""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el19:rodc19"", ""el19:rodt19""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""19""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "023 element 19", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg20""" & vbLf
  s = s & " .Component ""el20""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl20_p""" & vbLf
  s = s & " .Curve ""fl20_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl20""" & vbLf
  s = s & " .Component ""el20""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl20_c:fl20_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el20:wg20""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el20:fl20""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT20""" & vbLf
  s = s & " .Component ""el20""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB20""" & vbLf
  s = s & " .Component ""el20""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el20:wg20"", ""el20:irisT20""" & vbLf
  s = s & "Solid.Insert ""el20:wg20"", ""el20:irisB20""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc20""" & vbLf
  s = s & " .Component ""el20""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt20""" & vbLf
  s = s & " .Component ""el20""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el20:rodc20"", ""el20:rodt20""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""20""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "024 element 20", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg21""" & vbLf
  s = s & " .Component ""el21""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl21_p""" & vbLf
  s = s & " .Curve ""fl21_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl21""" & vbLf
  s = s & " .Component ""el21""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl21_c:fl21_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el21:wg21""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el21:fl21""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT21""" & vbLf
  s = s & " .Component ""el21""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB21""" & vbLf
  s = s & " .Component ""el21""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el21:wg21"", ""el21:irisT21""" & vbLf
  s = s & "Solid.Insert ""el21:wg21"", ""el21:irisB21""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc21""" & vbLf
  s = s & " .Component ""el21""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt21""" & vbLf
  s = s & " .Component ""el21""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el21:rodc21"", ""el21:rodt21""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""21""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "025 element 21", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg22""" & vbLf
  s = s & " .Component ""el22""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl22_p""" & vbLf
  s = s & " .Curve ""fl22_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl22""" & vbLf
  s = s & " .Component ""el22""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl22_c:fl22_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el22:wg22""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el22:fl22""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT22""" & vbLf
  s = s & " .Component ""el22""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB22""" & vbLf
  s = s & " .Component ""el22""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el22:wg22"", ""el22:irisT22""" & vbLf
  s = s & "Solid.Insert ""el22:wg22"", ""el22:irisB22""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc22""" & vbLf
  s = s & " .Component ""el22""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt22""" & vbLf
  s = s & " .Component ""el22""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el22:rodc22"", ""el22:rodt22""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""22""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "026 element 22", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg23""" & vbLf
  s = s & " .Component ""el23""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl23_p""" & vbLf
  s = s & " .Curve ""fl23_c""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl23""" & vbLf
  s = s & " .Component ""el23""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl23_c:fl23_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el23:wg23""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el23:fl23""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT23""" & vbLf
  s = s & " .Component ""el23""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB23""" & vbLf
  s = s & " .Component ""el23""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el23:wg23"", ""el23:irisT23""" & vbLf
  s = s & "Solid.Insert ""el23:wg23"", ""el23:irisB23""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc23""" & vbLf
  s = s & " .Component ""el23""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt23""" & vbLf
  s = s & " .Component ""el23""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el23:rodc23"", ""el23:rodt23""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""23""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "027 element 23", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg24""" & vbLf
  s = s & " .Component ""el24""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl24_p""" & vbLf
  s = s & " .Curve ""fl24_c""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((3-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl24""" & vbLf
  s = s & " .Component ""el24""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl24_c:fl24_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el24:wg24""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el24:fl24""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT24""" & vbLf
  s = s & " .Component ""el24""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)+b/2-hi"", ""((3-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB24""" & vbLf
  s = s & " .Component ""el24""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((3-(Ny-1)/2)*dy)-b/2"", ""((3-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el24:wg24"", ""el24:irisT24""" & vbLf
  s = s & "Solid.Insert ""el24:wg24"", ""el24:irisB24""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc24""" & vbLf
  s = s & " .Component ""el24""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt24""" & vbLf
  s = s & " .Component ""el24""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(3-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el24:rodc24"", ""el24:rodt24""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""24""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(3-(Ny-1)/2)*dy-b/2"", ""(3-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "028 element 24", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg25""" & vbLf
  s = s & " .Component ""el25""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl25_p""" & vbLf
  s = s & " .Curve ""fl25_c""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl25""" & vbLf
  s = s & " .Component ""el25""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl25_c:fl25_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el25:wg25""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el25:fl25""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT25""" & vbLf
  s = s & " .Component ""el25""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB25""" & vbLf
  s = s & " .Component ""el25""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el25:wg25"", ""el25:irisT25""" & vbLf
  s = s & "Solid.Insert ""el25:wg25"", ""el25:irisB25""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc25""" & vbLf
  s = s & " .Component ""el25""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt25""" & vbLf
  s = s & " .Component ""el25""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el25:rodc25"", ""el25:rodt25""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""25""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "029 element 25", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg26""" & vbLf
  s = s & " .Component ""el26""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl26_p""" & vbLf
  s = s & " .Curve ""fl26_c""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl26""" & vbLf
  s = s & " .Component ""el26""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl26_c:fl26_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el26:wg26""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el26:fl26""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT26""" & vbLf
  s = s & " .Component ""el26""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB26""" & vbLf
  s = s & " .Component ""el26""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el26:wg26"", ""el26:irisT26""" & vbLf
  s = s & "Solid.Insert ""el26:wg26"", ""el26:irisB26""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc26""" & vbLf
  s = s & " .Component ""el26""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt26""" & vbLf
  s = s & " .Component ""el26""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el26:rodc26"", ""el26:rodt26""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""26""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "030 element 26", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg27""" & vbLf
  s = s & " .Component ""el27""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl27_p""" & vbLf
  s = s & " .Curve ""fl27_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl27""" & vbLf
  s = s & " .Component ""el27""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl27_c:fl27_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el27:wg27""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el27:fl27""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT27""" & vbLf
  s = s & " .Component ""el27""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB27""" & vbLf
  s = s & " .Component ""el27""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el27:wg27"", ""el27:irisT27""" & vbLf
  s = s & "Solid.Insert ""el27:wg27"", ""el27:irisB27""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc27""" & vbLf
  s = s & " .Component ""el27""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt27""" & vbLf
  s = s & " .Component ""el27""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el27:rodc27"", ""el27:rodt27""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""27""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "031 element 27", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg28""" & vbLf
  s = s & " .Component ""el28""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl28_p""" & vbLf
  s = s & " .Curve ""fl28_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl28""" & vbLf
  s = s & " .Component ""el28""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl28_c:fl28_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el28:wg28""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el28:fl28""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT28""" & vbLf
  s = s & " .Component ""el28""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB28""" & vbLf
  s = s & " .Component ""el28""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el28:wg28"", ""el28:irisT28""" & vbLf
  s = s & "Solid.Insert ""el28:wg28"", ""el28:irisB28""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc28""" & vbLf
  s = s & " .Component ""el28""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt28""" & vbLf
  s = s & " .Component ""el28""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el28:rodc28"", ""el28:rodt28""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""28""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "032 element 28", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg29""" & vbLf
  s = s & " .Component ""el29""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl29_p""" & vbLf
  s = s & " .Curve ""fl29_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl29""" & vbLf
  s = s & " .Component ""el29""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl29_c:fl29_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el29:wg29""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el29:fl29""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT29""" & vbLf
  s = s & " .Component ""el29""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB29""" & vbLf
  s = s & " .Component ""el29""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el29:wg29"", ""el29:irisT29""" & vbLf
  s = s & "Solid.Insert ""el29:wg29"", ""el29:irisB29""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc29""" & vbLf
  s = s & " .Component ""el29""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt29""" & vbLf
  s = s & " .Component ""el29""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el29:rodc29"", ""el29:rodt29""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""29""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "033 element 29", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg30""" & vbLf
  s = s & " .Component ""el30""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl30_p""" & vbLf
  s = s & " .Curve ""fl30_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl30""" & vbLf
  s = s & " .Component ""el30""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl30_c:fl30_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el30:wg30""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el30:fl30""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT30""" & vbLf
  s = s & " .Component ""el30""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB30""" & vbLf
  s = s & " .Component ""el30""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el30:wg30"", ""el30:irisT30""" & vbLf
  s = s & "Solid.Insert ""el30:wg30"", ""el30:irisB30""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc30""" & vbLf
  s = s & " .Component ""el30""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt30""" & vbLf
  s = s & " .Component ""el30""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el30:rodc30"", ""el30:rodt30""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""30""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "034 element 30", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg31""" & vbLf
  s = s & " .Component ""el31""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl31_p""" & vbLf
  s = s & " .Curve ""fl31_c""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl31""" & vbLf
  s = s & " .Component ""el31""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl31_c:fl31_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el31:wg31""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el31:fl31""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT31""" & vbLf
  s = s & " .Component ""el31""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB31""" & vbLf
  s = s & " .Component ""el31""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el31:wg31"", ""el31:irisT31""" & vbLf
  s = s & "Solid.Insert ""el31:wg31"", ""el31:irisB31""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc31""" & vbLf
  s = s & " .Component ""el31""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt31""" & vbLf
  s = s & " .Component ""el31""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el31:rodc31"", ""el31:rodt31""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""31""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "035 element 31", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg32""" & vbLf
  s = s & " .Component ""el32""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl32_p""" & vbLf
  s = s & " .Curve ""fl32_c""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((4-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl32""" & vbLf
  s = s & " .Component ""el32""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl32_c:fl32_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el32:wg32""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el32:fl32""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT32""" & vbLf
  s = s & " .Component ""el32""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)+b/2-hi"", ""((4-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB32""" & vbLf
  s = s & " .Component ""el32""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((4-(Ny-1)/2)*dy)-b/2"", ""((4-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el32:wg32"", ""el32:irisT32""" & vbLf
  s = s & "Solid.Insert ""el32:wg32"", ""el32:irisB32""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc32""" & vbLf
  s = s & " .Component ""el32""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt32""" & vbLf
  s = s & " .Component ""el32""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(4-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el32:rodc32"", ""el32:rodt32""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""32""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(4-(Ny-1)/2)*dy-b/2"", ""(4-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "036 element 32", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg33""" & vbLf
  s = s & " .Component ""el33""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl33_p""" & vbLf
  s = s & " .Curve ""fl33_c""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((0-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl33""" & vbLf
  s = s & " .Component ""el33""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl33_c:fl33_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el33:wg33""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el33:fl33""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT33""" & vbLf
  s = s & " .Component ""el33""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB33""" & vbLf
  s = s & " .Component ""el33""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((0-(Nx-1)/2)*dx)-a/2"", ""((0-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el33:wg33"", ""el33:irisT33""" & vbLf
  s = s & "Solid.Insert ""el33:wg33"", ""el33:irisB33""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc33""" & vbLf
  s = s & " .Component ""el33""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt33""" & vbLf
  s = s & " .Component ""el33""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(0-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el33:rodc33"", ""el33:rodt33""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""33""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(0-(Nx-1)/2)*dx-a/2"", ""(0-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "037 element 33", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg34""" & vbLf
  s = s & " .Component ""el34""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl34_p""" & vbLf
  s = s & " .Curve ""fl34_c""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl34""" & vbLf
  s = s & " .Component ""el34""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl34_c:fl34_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el34:wg34""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el34:fl34""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT34""" & vbLf
  s = s & " .Component ""el34""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB34""" & vbLf
  s = s & " .Component ""el34""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(Nx-1)/2)*dx)-a/2"", ""((1-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el34:wg34"", ""el34:irisT34""" & vbLf
  s = s & "Solid.Insert ""el34:wg34"", ""el34:irisB34""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc34""" & vbLf
  s = s & " .Component ""el34""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt34""" & vbLf
  s = s & " .Component ""el34""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(1-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el34:rodc34"", ""el34:rodt34""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""34""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(1-(Nx-1)/2)*dx-a/2"", ""(1-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "038 element 34", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg35""" & vbLf
  s = s & " .Component ""el35""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl35_p""" & vbLf
  s = s & " .Curve ""fl35_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl35""" & vbLf
  s = s & " .Component ""el35""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl35_c:fl35_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el35:wg35""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el35:fl35""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT35""" & vbLf
  s = s & " .Component ""el35""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB35""" & vbLf
  s = s & " .Component ""el35""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el35:wg35"", ""el35:irisT35""" & vbLf
  s = s & "Solid.Insert ""el35:wg35"", ""el35:irisB35""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc35""" & vbLf
  s = s & " .Component ""el35""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt35""" & vbLf
  s = s & " .Component ""el35""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el35:rodc35"", ""el35:rodt35""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""35""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "039 element 35", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg36""" & vbLf
  s = s & " .Component ""el36""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl36_p""" & vbLf
  s = s & " .Curve ""fl36_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl36""" & vbLf
  s = s & " .Component ""el36""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl36_c:fl36_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el36:wg36""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el36:fl36""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT36""" & vbLf
  s = s & " .Component ""el36""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB36""" & vbLf
  s = s & " .Component ""el36""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el36:wg36"", ""el36:irisT36""" & vbLf
  s = s & "Solid.Insert ""el36:wg36"", ""el36:irisB36""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc36""" & vbLf
  s = s & " .Component ""el36""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt36""" & vbLf
  s = s & " .Component ""el36""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el36:rodc36"", ""el36:rodt36""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""36""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "040 element 36", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg37""" & vbLf
  s = s & " .Component ""el37""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl37_p""" & vbLf
  s = s & " .Curve ""fl37_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl37""" & vbLf
  s = s & " .Component ""el37""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl37_c:fl37_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el37:wg37""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el37:fl37""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT37""" & vbLf
  s = s & " .Component ""el37""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB37""" & vbLf
  s = s & " .Component ""el37""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el37:wg37"", ""el37:irisT37""" & vbLf
  s = s & "Solid.Insert ""el37:wg37"", ""el37:irisB37""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc37""" & vbLf
  s = s & " .Component ""el37""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt37""" & vbLf
  s = s & " .Component ""el37""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el37:rodc37"", ""el37:rodt37""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""37""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "041 element 37", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg38""" & vbLf
  s = s & " .Component ""el38""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl38_p""" & vbLf
  s = s & " .Curve ""fl38_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl38""" & vbLf
  s = s & " .Component ""el38""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl38_c:fl38_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el38:wg38""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el38:fl38""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT38""" & vbLf
  s = s & " .Component ""el38""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB38""" & vbLf
  s = s & " .Component ""el38""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el38:wg38"", ""el38:irisT38""" & vbLf
  s = s & "Solid.Insert ""el38:wg38"", ""el38:irisB38""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc38""" & vbLf
  s = s & " .Component ""el38""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt38""" & vbLf
  s = s & " .Component ""el38""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el38:rodc38"", ""el38:rodt38""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""38""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "042 element 38", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg39""" & vbLf
  s = s & " .Component ""el39""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl39_p""" & vbLf
  s = s & " .Curve ""fl39_c""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl39""" & vbLf
  s = s & " .Component ""el39""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl39_c:fl39_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el39:wg39""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el39:fl39""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT39""" & vbLf
  s = s & " .Component ""el39""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB39""" & vbLf
  s = s & " .Component ""el39""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(Nx-1)/2)*dx)-a/2"", ""((6-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el39:wg39"", ""el39:irisT39""" & vbLf
  s = s & "Solid.Insert ""el39:wg39"", ""el39:irisB39""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc39""" & vbLf
  s = s & " .Component ""el39""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt39""" & vbLf
  s = s & " .Component ""el39""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(6-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el39:rodc39"", ""el39:rodt39""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""39""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(6-(Nx-1)/2)*dx-a/2"", ""(6-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "043 element 39", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg40""" & vbLf
  s = s & " .Component ""el40""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl40_p""" & vbLf
  s = s & " .Curve ""fl40_c""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(Nx-1)/2)*dx)-a/2"", ""((5-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl40""" & vbLf
  s = s & " .Component ""el40""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl40_c:fl40_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el40:wg40""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el40:fl40""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT40""" & vbLf
  s = s & " .Component ""el40""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)+b/2-hi"", ""((5-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB40""" & vbLf
  s = s & " .Component ""el40""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(Nx-1)/2)*dx)-a/2"", ""((7-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((5-(Ny-1)/2)*dy)-b/2"", ""((5-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el40:wg40"", ""el40:irisT40""" & vbLf
  s = s & "Solid.Insert ""el40:wg40"", ""el40:irisB40""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc40""" & vbLf
  s = s & " .Component ""el40""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt40""" & vbLf
  s = s & " .Component ""el40""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(7-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(5-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el40:rodc40"", ""el40:rodt40""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""40""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(7-(Nx-1)/2)*dx-a/2"", ""(7-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(5-(Ny-1)/2)*dy-b/2"", ""(5-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "044 element 40", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg41""" & vbLf
  s = s & " .Component ""el41""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl41_p""" & vbLf
  s = s & " .Curve ""fl41_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl41""" & vbLf
  s = s & " .Component ""el41""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl41_c:fl41_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el41:wg41""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el41:fl41""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT41""" & vbLf
  s = s & " .Component ""el41""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)+b/2-hi"", ""((6-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB41""" & vbLf
  s = s & " .Component ""el41""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)-b/2"", ""((6-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el41:wg41"", ""el41:irisT41""" & vbLf
  s = s & "Solid.Insert ""el41:wg41"", ""el41:irisB41""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc41""" & vbLf
  s = s & " .Component ""el41""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt41""" & vbLf
  s = s & " .Component ""el41""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el41:rodc41"", ""el41:rodt41""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""41""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "045 element 41", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg42""" & vbLf
  s = s & " .Component ""el42""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl42_p""" & vbLf
  s = s & " .Curve ""fl42_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl42""" & vbLf
  s = s & " .Component ""el42""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl42_c:fl42_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el42:wg42""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el42:fl42""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT42""" & vbLf
  s = s & " .Component ""el42""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)+b/2-hi"", ""((6-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB42""" & vbLf
  s = s & " .Component ""el42""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)-b/2"", ""((6-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el42:wg42"", ""el42:irisT42""" & vbLf
  s = s & "Solid.Insert ""el42:wg42"", ""el42:irisB42""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc42""" & vbLf
  s = s & " .Component ""el42""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt42""" & vbLf
  s = s & " .Component ""el42""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el42:rodc42"", ""el42:rodt42""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""42""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "046 element 42", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg43""" & vbLf
  s = s & " .Component ""el43""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl43_p""" & vbLf
  s = s & " .Curve ""fl43_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl43""" & vbLf
  s = s & " .Component ""el43""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl43_c:fl43_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el43:wg43""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el43:fl43""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT43""" & vbLf
  s = s & " .Component ""el43""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)+b/2-hi"", ""((6-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB43""" & vbLf
  s = s & " .Component ""el43""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)-b/2"", ""((6-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el43:wg43"", ""el43:irisT43""" & vbLf
  s = s & "Solid.Insert ""el43:wg43"", ""el43:irisB43""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc43""" & vbLf
  s = s & " .Component ""el43""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt43""" & vbLf
  s = s & " .Component ""el43""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el43:rodc43"", ""el43:rodt43""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""43""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "047 element 43", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg44""" & vbLf
  s = s & " .Component ""el44""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl44_p""" & vbLf
  s = s & " .Curve ""fl44_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((6-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl44""" & vbLf
  s = s & " .Component ""el44""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl44_c:fl44_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el44:wg44""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el44:fl44""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT44""" & vbLf
  s = s & " .Component ""el44""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)+b/2-hi"", ""((6-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB44""" & vbLf
  s = s & " .Component ""el44""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((6-(Ny-1)/2)*dy)-b/2"", ""((6-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el44:wg44"", ""el44:irisT44""" & vbLf
  s = s & "Solid.Insert ""el44:wg44"", ""el44:irisB44""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc44""" & vbLf
  s = s & " .Component ""el44""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt44""" & vbLf
  s = s & " .Component ""el44""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(6-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el44:rodc44"", ""el44:rodt44""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""44""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(6-(Ny-1)/2)*dy-b/2"", ""(6-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "048 element 44", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg45""" & vbLf
  s = s & " .Component ""el45""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl45_p""" & vbLf
  s = s & " .Curve ""fl45_c""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl45""" & vbLf
  s = s & " .Component ""el45""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl45_c:fl45_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el45:wg45""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el45:fl45""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT45""" & vbLf
  s = s & " .Component ""el45""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)+b/2-hi"", ""((7-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB45""" & vbLf
  s = s & " .Component ""el45""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(Nx-1)/2)*dx)-a/2"", ""((2-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)-b/2"", ""((7-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el45:wg45"", ""el45:irisT45""" & vbLf
  s = s & "Solid.Insert ""el45:wg45"", ""el45:irisB45""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc45""" & vbLf
  s = s & " .Component ""el45""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt45""" & vbLf
  s = s & " .Component ""el45""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el45:rodc45"", ""el45:rodt45""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""45""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(2-(Nx-1)/2)*dx-a/2"", ""(2-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "049 element 45", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg46""" & vbLf
  s = s & " .Component ""el46""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl46_p""" & vbLf
  s = s & " .Curve ""fl46_c""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl46""" & vbLf
  s = s & " .Component ""el46""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl46_c:fl46_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el46:wg46""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el46:fl46""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT46""" & vbLf
  s = s & " .Component ""el46""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)+b/2-hi"", ""((7-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB46""" & vbLf
  s = s & " .Component ""el46""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(Nx-1)/2)*dx)-a/2"", ""((3-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)-b/2"", ""((7-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el46:wg46"", ""el46:irisT46""" & vbLf
  s = s & "Solid.Insert ""el46:wg46"", ""el46:irisB46""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc46""" & vbLf
  s = s & " .Component ""el46""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt46""" & vbLf
  s = s & " .Component ""el46""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el46:rodc46"", ""el46:rodt46""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""46""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(3-(Nx-1)/2)*dx-a/2"", ""(3-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "050 element 46", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg47""" & vbLf
  s = s & " .Component ""el47""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl47_p""" & vbLf
  s = s & " .Curve ""fl47_c""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl47""" & vbLf
  s = s & " .Component ""el47""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl47_c:fl47_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el47:wg47""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el47:fl47""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT47""" & vbLf
  s = s & " .Component ""el47""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)+b/2-hi"", ""((7-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB47""" & vbLf
  s = s & " .Component ""el47""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(Nx-1)/2)*dx)-a/2"", ""((4-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)-b/2"", ""((7-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el47:wg47"", ""el47:irisT47""" & vbLf
  s = s & "Solid.Insert ""el47:wg47"", ""el47:irisB47""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc47""" & vbLf
  s = s & " .Component ""el47""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt47""" & vbLf
  s = s & " .Component ""el47""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el47:rodc47"", ""el47:rodt47""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""47""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(4-(Nx-1)/2)*dx-a/2"", ""(4-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "051 element 47", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg48""" & vbLf
  s = s & " .Component ""el48""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl48_p""" & vbLf
  s = s & " .Curve ""fl48_c""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(Nx-1)/2)*dx)-a/2"", ""((7-(Ny-1)/2)*dy)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl48""" & vbLf
  s = s & " .Component ""el48""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl48_c:fl48_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el48:wg48""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""el48:fl48""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT48""" & vbLf
  s = s & " .Component ""el48""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)+b/2-hi"", ""((7-(Ny-1)/2)*dy)+b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB48""" & vbLf
  s = s & " .Component ""el48""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(Nx-1)/2)*dx)-a/2"", ""((5-(Nx-1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""((7-(Ny-1)/2)*dy)-b/2"", ""((7-(Ny-1)/2)*dy)-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""el48:wg48"", ""el48:irisT48""" & vbLf
  s = s & "Solid.Insert ""el48:wg48"", ""el48:irisB48""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc48""" & vbLf
  s = s & " .Component ""el48""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt48""" & vbLf
  s = s & " .Component ""el48""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(Nx-1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""(7-(Ny-1)/2)*dy""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""el48:rodc48"", ""el48:rodt48""" & vbLf
  s = s & "With Port" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .PortNumber ""48""" & vbLf
  s = s & " .NumberOfModes ""1""" & vbLf
  s = s & " .AdjustPolarization ""False""" & vbLf
  s = s & " .PolarizationAngle ""0.0""" & vbLf
  s = s & " .ReferencePlaneDistance ""0""" & vbLf
  s = s & " .Coordinates ""Free""" & vbLf
  s = s & " .Orientation ""zmin""" & vbLf
  s = s & " .PortOnBound ""True""" & vbLf
  s = s & " .ClipPickedPortToBound ""False""" & vbLf
  s = s & " .Xrange ""(5-(Nx-1)/2)*dx-a/2"", ""(5-(Nx-1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""(7-(Ny-1)/2)*dy-b/2"", ""(7-(Ny-1)/2)*dy+b/2""" & vbLf
  s = s & " .Zrange ""-Lw"", ""-Lw""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "052 element 48", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & " .Xmin ""expanded open""" & vbLf
  s = s & " .Xmax ""expanded open""" & vbLf
  s = s & " .Ymin ""expanded open""" & vbLf
  s = s & " .Ymax ""expanded open""" & vbLf
  s = s & " .Zmin ""open""" & vbLf
  s = s & " .Zmax ""expanded open""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "053 boundaries", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""farfield (f=13.6)""" & vbLf
  s = s & " .Domain ""Frequency""" & vbLf
  s = s & " .FieldType ""Farfield""" & vbLf
  s = s & " .MonitorValue ""13.6""" & vbLf
  s = s & " .ExportFarfieldSource ""False""" & vbLf
  s = s & " .UseSubvolume ""False""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""farfield (f=14.3)""" & vbLf
  s = s & " .Domain ""Frequency""" & vbLf
  s = s & " .FieldType ""Farfield""" & vbLf
  s = s & " .MonitorValue ""14.3""" & vbLf
  s = s & " .ExportFarfieldSource ""False""" & vbLf
  s = s & " .UseSubvolume ""False""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""farfield (f=15.0)""" & vbLf
  s = s & " .Domain ""Frequency""" & vbLf
  s = s & " .FieldType ""Farfield""" & vbLf
  s = s & " .MonitorValue ""15.0""" & vbLf
  s = s & " .ExportFarfieldSource ""False""" & vbLf
  s = s & " .UseSubvolume ""False""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "054 farfield monitors", s
  s = ""
  s = s & "Solver.FrequencyRange ""13.0"", ""15.6""" & vbLf
  s = s & "ChangeSolverType ""HF Time Domain""" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & " .SetMeshType ""Hex""" & vbLf
  s = s & " .Set ""Version"", 1%" & vbLf
  s = s & " .Set ""StepsPerWaveNear"", ""16""" & vbLf
  s = s & " .Set ""StepsPerWaveFar"", ""16""" & vbLf
  s = s & " .Set ""StepsPerBoxNear"", ""10""" & vbLf
  s = s & " .Set ""StepsPerBoxFar"", ""1""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Solver" & vbLf
  s = s & " .Method ""Hexahedral""" & vbLf
  s = s & " .SteadyStateLimit ""-40""" & vbLf
  s = s & " .AutoNormImpedance ""False""" & vbLf
  s = s & " .StimulationPort ""Selected""" & vbLf
  s = s & " .ResetExcitationModes" & vbLf
  s = s & " .SimultaneousExcitation ""False""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "055 solver", s
  Plot.ZoomToStructure
End Sub
