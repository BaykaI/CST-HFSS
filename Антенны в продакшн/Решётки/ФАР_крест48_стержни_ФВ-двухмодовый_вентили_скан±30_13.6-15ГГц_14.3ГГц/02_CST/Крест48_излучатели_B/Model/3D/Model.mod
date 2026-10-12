'# MWS Version: Version 2024.1 - Oct 16 2023 - ACIS 33.0.1 -

'# length = mm
'# frequency = GHz
'# time = ns
'# frequency range: fmin = 13.0 fmax = 15.6
'# created = '[VERSION]2024.1|33.0.1|20231016[/VERSION]


'@ 001 units

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Units
.Geometry "mm"
.Frequency "GHz"
.Time "ns"
End With

'@ 002 params

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
MakeSureParameterExists "a", "10.0"
MakeSureParameterExists "b", "5.0"
MakeSureParameterExists "eps_w", "2.55"
MakeSureParameterExists "Nx", "8"
MakeSureParameterExists "Ny", "8"
MakeSureParameterExists "Lw", "16.0"
MakeSureParameterExists "gt", "2.0"
MakeSureParameterExists "eps_r", "2.55"
MakeSureParameterExists "bap", "9.2"
MakeSureParameterExists "Lfl", "6.0"
MakeSureParameterExists "rb", "4.2"
MakeSureParameterExists "rt", "2.8"
MakeSureParameterExists "Lr", "20.0"
MakeSureParameterExists "Lc", "1.0"
MakeSureParameterExists "hi", "0.47"
MakeSureParameterExists "zi", "10.0"
MakeSureParameterExists "ti", "0.5"
MakeSureParameterExists "hi2", "0"
MakeSureParameterExists "dx", "12.0"
MakeSureParameterExists "dy", "10.0"
MakeSureParameterExists "Gx", "20.0"
MakeSureParameterExists "Gy", "20.0"

'@ 003 materials

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Material
 .Reset
 .Name "fill"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_w"
 .Mu "1"
 .TanD "0.0005"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.8", "0.9", "1.0"
 .Create
End With
With Material
 .Reset
 .Name "rod"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_r"
 .Mu "1"
 .TanD "0.0005"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.3", "0.6", "1.0"
 .Create
End With

'@ 004 body

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "housing"
 .Component "body"
 .Material "PEC"
 .Xrange "-Nx*dx/2", "Nx*dx/2"
 .Yrange "-Ny*dy/2", "Ny*dy/2"
 .Zrange "-Lw", "-gt"
 .Create
End With
With Brick
 .Reset
 .Name "flange"
 .Component "body"
 .Material "PEC"
 .Xrange "-Nx*dx/2-Gx", "Nx*dx/2+Gx"
 .Yrange "-Ny*dy/2-Gy", "Ny*dy/2+Gy"
 .Zrange "-gt", "0"
 .Create
End With
Solid.Add "body:housing", "body:flange"

'@ 005 element 1

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg1"
 .Component "el1"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl1_p"
 .Curve "fl1_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl1"
 .Component "el1"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl1_c:fl1_p"
 .Create
End With
Solid.Insert "body:housing", "el1:wg1"
Solid.Insert "body:housing", "el1:fl1"
With Brick
 .Reset
 .Name "irisT1"
 .Component "el1"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)+b/2-hi", "((0-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB1"
 .Component "el1"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)-b/2", "((0-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el1:wg1", "el1:irisT1"
Solid.Insert "el1:wg1", "el1:irisB1"
With Cylinder
 .Reset
 .Name "rodc1"
 .Component "el1"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt1"
 .Component "el1"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el1:rodc1", "el1:rodt1"
With Port
 .Reset
 .PortNumber "1"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 006 element 2

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg2"
 .Component "el2"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl2_p"
 .Curve "fl2_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl2"
 .Component "el2"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl2_c:fl2_p"
 .Create
End With
Solid.Insert "body:housing", "el2:wg2"
Solid.Insert "body:housing", "el2:fl2"
With Brick
 .Reset
 .Name "irisT2"
 .Component "el2"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)+b/2-hi", "((0-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB2"
 .Component "el2"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)-b/2", "((0-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el2:wg2", "el2:irisT2"
Solid.Insert "el2:wg2", "el2:irisB2"
With Cylinder
 .Reset
 .Name "rodc2"
 .Component "el2"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt2"
 .Component "el2"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el2:rodc2", "el2:rodt2"
With Port
 .Reset
 .PortNumber "2"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 007 element 3

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg3"
 .Component "el3"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl3_p"
 .Curve "fl3_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl3"
 .Component "el3"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl3_c:fl3_p"
 .Create
End With
Solid.Insert "body:housing", "el3:wg3"
Solid.Insert "body:housing", "el3:fl3"
With Brick
 .Reset
 .Name "irisT3"
 .Component "el3"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)+b/2-hi", "((0-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB3"
 .Component "el3"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)-b/2", "((0-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el3:wg3", "el3:irisT3"
Solid.Insert "el3:wg3", "el3:irisB3"
With Cylinder
 .Reset
 .Name "rodc3"
 .Component "el3"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt3"
 .Component "el3"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el3:rodc3", "el3:rodt3"
With Port
 .Reset
 .PortNumber "3"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 008 element 4

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg4"
 .Component "el4"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl4_p"
 .Curve "fl4_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((0-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl4"
 .Component "el4"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl4_c:fl4_p"
 .Create
End With
Solid.Insert "body:housing", "el4:wg4"
Solid.Insert "body:housing", "el4:fl4"
With Brick
 .Reset
 .Name "irisT4"
 .Component "el4"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)+b/2-hi", "((0-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB4"
 .Component "el4"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((0-(Ny-1)/2)*dy)-b/2", "((0-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el4:wg4", "el4:irisT4"
Solid.Insert "el4:wg4", "el4:irisB4"
With Cylinder
 .Reset
 .Name "rodc4"
 .Component "el4"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt4"
 .Component "el4"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(0-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el4:rodc4", "el4:rodt4"
With Port
 .Reset
 .PortNumber "4"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(0-(Ny-1)/2)*dy-b/2", "(0-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 009 element 5

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg5"
 .Component "el5"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl5_p"
 .Curve "fl5_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl5"
 .Component "el5"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl5_c:fl5_p"
 .Create
End With
Solid.Insert "body:housing", "el5:wg5"
Solid.Insert "body:housing", "el5:fl5"
With Brick
 .Reset
 .Name "irisT5"
 .Component "el5"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)+b/2-hi", "((1-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB5"
 .Component "el5"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)-b/2", "((1-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el5:wg5", "el5:irisT5"
Solid.Insert "el5:wg5", "el5:irisB5"
With Cylinder
 .Reset
 .Name "rodc5"
 .Component "el5"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt5"
 .Component "el5"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el5:rodc5", "el5:rodt5"
With Port
 .Reset
 .PortNumber "5"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 010 element 6

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg6"
 .Component "el6"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl6_p"
 .Curve "fl6_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl6"
 .Component "el6"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl6_c:fl6_p"
 .Create
End With
Solid.Insert "body:housing", "el6:wg6"
Solid.Insert "body:housing", "el6:fl6"
With Brick
 .Reset
 .Name "irisT6"
 .Component "el6"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)+b/2-hi", "((1-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB6"
 .Component "el6"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)-b/2", "((1-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el6:wg6", "el6:irisT6"
Solid.Insert "el6:wg6", "el6:irisB6"
With Cylinder
 .Reset
 .Name "rodc6"
 .Component "el6"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt6"
 .Component "el6"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el6:rodc6", "el6:rodt6"
With Port
 .Reset
 .PortNumber "6"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 011 element 7

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg7"
 .Component "el7"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl7_p"
 .Curve "fl7_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl7"
 .Component "el7"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl7_c:fl7_p"
 .Create
End With
Solid.Insert "body:housing", "el7:wg7"
Solid.Insert "body:housing", "el7:fl7"
With Brick
 .Reset
 .Name "irisT7"
 .Component "el7"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)+b/2-hi", "((1-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB7"
 .Component "el7"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)-b/2", "((1-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el7:wg7", "el7:irisT7"
Solid.Insert "el7:wg7", "el7:irisB7"
With Cylinder
 .Reset
 .Name "rodc7"
 .Component "el7"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt7"
 .Component "el7"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el7:rodc7", "el7:rodt7"
With Port
 .Reset
 .PortNumber "7"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 012 element 8

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg8"
 .Component "el8"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl8_p"
 .Curve "fl8_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((1-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl8"
 .Component "el8"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl8_c:fl8_p"
 .Create
End With
Solid.Insert "body:housing", "el8:wg8"
Solid.Insert "body:housing", "el8:fl8"
With Brick
 .Reset
 .Name "irisT8"
 .Component "el8"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)+b/2-hi", "((1-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB8"
 .Component "el8"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((1-(Ny-1)/2)*dy)-b/2", "((1-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el8:wg8", "el8:irisT8"
Solid.Insert "el8:wg8", "el8:irisB8"
With Cylinder
 .Reset
 .Name "rodc8"
 .Component "el8"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt8"
 .Component "el8"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(1-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el8:rodc8", "el8:rodt8"
With Port
 .Reset
 .PortNumber "8"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(1-(Ny-1)/2)*dy-b/2", "(1-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 013 element 9

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg9"
 .Component "el9"
 .Material "fill"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl9_p"
 .Curve "fl9_c"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl9"
 .Component "el9"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl9_c:fl9_p"
 .Create
End With
Solid.Insert "body:housing", "el9:wg9"
Solid.Insert "body:housing", "el9:fl9"
With Brick
 .Reset
 .Name "irisT9"
 .Component "el9"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB9"
 .Component "el9"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el9:wg9", "el9:irisT9"
Solid.Insert "el9:wg9", "el9:irisB9"
With Cylinder
 .Reset
 .Name "rodc9"
 .Component "el9"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt9"
 .Component "el9"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el9:rodc9", "el9:rodt9"
With Port
 .Reset
 .PortNumber "9"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 014 element 10

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg10"
 .Component "el10"
 .Material "fill"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl10_p"
 .Curve "fl10_c"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl10"
 .Component "el10"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl10_c:fl10_p"
 .Create
End With
Solid.Insert "body:housing", "el10:wg10"
Solid.Insert "body:housing", "el10:fl10"
With Brick
 .Reset
 .Name "irisT10"
 .Component "el10"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB10"
 .Component "el10"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el10:wg10", "el10:irisT10"
Solid.Insert "el10:wg10", "el10:irisB10"
With Cylinder
 .Reset
 .Name "rodc10"
 .Component "el10"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt10"
 .Component "el10"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el10:rodc10", "el10:rodt10"
With Port
 .Reset
 .PortNumber "10"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 015 element 11

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg11"
 .Component "el11"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl11_p"
 .Curve "fl11_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl11"
 .Component "el11"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl11_c:fl11_p"
 .Create
End With
Solid.Insert "body:housing", "el11:wg11"
Solid.Insert "body:housing", "el11:fl11"
With Brick
 .Reset
 .Name "irisT11"
 .Component "el11"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB11"
 .Component "el11"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el11:wg11", "el11:irisT11"
Solid.Insert "el11:wg11", "el11:irisB11"
With Cylinder
 .Reset
 .Name "rodc11"
 .Component "el11"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt11"
 .Component "el11"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el11:rodc11", "el11:rodt11"
With Port
 .Reset
 .PortNumber "11"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 016 element 12

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg12"
 .Component "el12"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl12_p"
 .Curve "fl12_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl12"
 .Component "el12"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl12_c:fl12_p"
 .Create
End With
Solid.Insert "body:housing", "el12:wg12"
Solid.Insert "body:housing", "el12:fl12"
With Brick
 .Reset
 .Name "irisT12"
 .Component "el12"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB12"
 .Component "el12"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el12:wg12", "el12:irisT12"
Solid.Insert "el12:wg12", "el12:irisB12"
With Cylinder
 .Reset
 .Name "rodc12"
 .Component "el12"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt12"
 .Component "el12"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el12:rodc12", "el12:rodt12"
With Port
 .Reset
 .PortNumber "12"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 017 element 13

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg13"
 .Component "el13"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl13_p"
 .Curve "fl13_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl13"
 .Component "el13"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl13_c:fl13_p"
 .Create
End With
Solid.Insert "body:housing", "el13:wg13"
Solid.Insert "body:housing", "el13:fl13"
With Brick
 .Reset
 .Name "irisT13"
 .Component "el13"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB13"
 .Component "el13"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el13:wg13", "el13:irisT13"
Solid.Insert "el13:wg13", "el13:irisB13"
With Cylinder
 .Reset
 .Name "rodc13"
 .Component "el13"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt13"
 .Component "el13"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el13:rodc13", "el13:rodt13"
With Port
 .Reset
 .PortNumber "13"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 018 element 14

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg14"
 .Component "el14"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl14_p"
 .Curve "fl14_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl14"
 .Component "el14"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl14_c:fl14_p"
 .Create
End With
Solid.Insert "body:housing", "el14:wg14"
Solid.Insert "body:housing", "el14:fl14"
With Brick
 .Reset
 .Name "irisT14"
 .Component "el14"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB14"
 .Component "el14"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el14:wg14", "el14:irisT14"
Solid.Insert "el14:wg14", "el14:irisB14"
With Cylinder
 .Reset
 .Name "rodc14"
 .Component "el14"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt14"
 .Component "el14"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el14:rodc14", "el14:rodt14"
With Port
 .Reset
 .PortNumber "14"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 019 element 15

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg15"
 .Component "el15"
 .Material "fill"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl15_p"
 .Curve "fl15_c"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl15"
 .Component "el15"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl15_c:fl15_p"
 .Create
End With
Solid.Insert "body:housing", "el15:wg15"
Solid.Insert "body:housing", "el15:fl15"
With Brick
 .Reset
 .Name "irisT15"
 .Component "el15"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB15"
 .Component "el15"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el15:wg15", "el15:irisT15"
Solid.Insert "el15:wg15", "el15:irisB15"
With Cylinder
 .Reset
 .Name "rodc15"
 .Component "el15"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt15"
 .Component "el15"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el15:rodc15", "el15:rodt15"
With Port
 .Reset
 .PortNumber "15"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 020 element 16

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg16"
 .Component "el16"
 .Material "fill"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl16_p"
 .Curve "fl16_c"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((2-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl16"
 .Component "el16"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl16_c:fl16_p"
 .Create
End With
Solid.Insert "body:housing", "el16:wg16"
Solid.Insert "body:housing", "el16:fl16"
With Brick
 .Reset
 .Name "irisT16"
 .Component "el16"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)+b/2-hi", "((2-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB16"
 .Component "el16"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((2-(Ny-1)/2)*dy)-b/2", "((2-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el16:wg16", "el16:irisT16"
Solid.Insert "el16:wg16", "el16:irisB16"
With Cylinder
 .Reset
 .Name "rodc16"
 .Component "el16"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt16"
 .Component "el16"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(2-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el16:rodc16", "el16:rodt16"
With Port
 .Reset
 .PortNumber "16"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(2-(Ny-1)/2)*dy-b/2", "(2-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 021 element 17

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg17"
 .Component "el17"
 .Material "fill"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl17_p"
 .Curve "fl17_c"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl17"
 .Component "el17"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl17_c:fl17_p"
 .Create
End With
Solid.Insert "body:housing", "el17:wg17"
Solid.Insert "body:housing", "el17:fl17"
With Brick
 .Reset
 .Name "irisT17"
 .Component "el17"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB17"
 .Component "el17"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el17:wg17", "el17:irisT17"
Solid.Insert "el17:wg17", "el17:irisB17"
With Cylinder
 .Reset
 .Name "rodc17"
 .Component "el17"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt17"
 .Component "el17"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el17:rodc17", "el17:rodt17"
With Port
 .Reset
 .PortNumber "17"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 022 element 18

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg18"
 .Component "el18"
 .Material "fill"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl18_p"
 .Curve "fl18_c"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl18"
 .Component "el18"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl18_c:fl18_p"
 .Create
End With
Solid.Insert "body:housing", "el18:wg18"
Solid.Insert "body:housing", "el18:fl18"
With Brick
 .Reset
 .Name "irisT18"
 .Component "el18"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB18"
 .Component "el18"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el18:wg18", "el18:irisT18"
Solid.Insert "el18:wg18", "el18:irisB18"
With Cylinder
 .Reset
 .Name "rodc18"
 .Component "el18"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt18"
 .Component "el18"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el18:rodc18", "el18:rodt18"
With Port
 .Reset
 .PortNumber "18"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 023 element 19

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg19"
 .Component "el19"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl19_p"
 .Curve "fl19_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl19"
 .Component "el19"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl19_c:fl19_p"
 .Create
End With
Solid.Insert "body:housing", "el19:wg19"
Solid.Insert "body:housing", "el19:fl19"
With Brick
 .Reset
 .Name "irisT19"
 .Component "el19"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB19"
 .Component "el19"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el19:wg19", "el19:irisT19"
Solid.Insert "el19:wg19", "el19:irisB19"
With Cylinder
 .Reset
 .Name "rodc19"
 .Component "el19"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt19"
 .Component "el19"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el19:rodc19", "el19:rodt19"
With Port
 .Reset
 .PortNumber "19"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 024 element 20

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg20"
 .Component "el20"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl20_p"
 .Curve "fl20_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl20"
 .Component "el20"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl20_c:fl20_p"
 .Create
End With
Solid.Insert "body:housing", "el20:wg20"
Solid.Insert "body:housing", "el20:fl20"
With Brick
 .Reset
 .Name "irisT20"
 .Component "el20"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB20"
 .Component "el20"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el20:wg20", "el20:irisT20"
Solid.Insert "el20:wg20", "el20:irisB20"
With Cylinder
 .Reset
 .Name "rodc20"
 .Component "el20"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt20"
 .Component "el20"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el20:rodc20", "el20:rodt20"
With Port
 .Reset
 .PortNumber "20"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 025 element 21

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg21"
 .Component "el21"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl21_p"
 .Curve "fl21_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl21"
 .Component "el21"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl21_c:fl21_p"
 .Create
End With
Solid.Insert "body:housing", "el21:wg21"
Solid.Insert "body:housing", "el21:fl21"
With Brick
 .Reset
 .Name "irisT21"
 .Component "el21"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB21"
 .Component "el21"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el21:wg21", "el21:irisT21"
Solid.Insert "el21:wg21", "el21:irisB21"
With Cylinder
 .Reset
 .Name "rodc21"
 .Component "el21"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt21"
 .Component "el21"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el21:rodc21", "el21:rodt21"
With Port
 .Reset
 .PortNumber "21"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 026 element 22

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg22"
 .Component "el22"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl22_p"
 .Curve "fl22_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl22"
 .Component "el22"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl22_c:fl22_p"
 .Create
End With
Solid.Insert "body:housing", "el22:wg22"
Solid.Insert "body:housing", "el22:fl22"
With Brick
 .Reset
 .Name "irisT22"
 .Component "el22"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB22"
 .Component "el22"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el22:wg22", "el22:irisT22"
Solid.Insert "el22:wg22", "el22:irisB22"
With Cylinder
 .Reset
 .Name "rodc22"
 .Component "el22"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt22"
 .Component "el22"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el22:rodc22", "el22:rodt22"
With Port
 .Reset
 .PortNumber "22"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 027 element 23

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg23"
 .Component "el23"
 .Material "fill"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl23_p"
 .Curve "fl23_c"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl23"
 .Component "el23"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl23_c:fl23_p"
 .Create
End With
Solid.Insert "body:housing", "el23:wg23"
Solid.Insert "body:housing", "el23:fl23"
With Brick
 .Reset
 .Name "irisT23"
 .Component "el23"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB23"
 .Component "el23"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el23:wg23", "el23:irisT23"
Solid.Insert "el23:wg23", "el23:irisB23"
With Cylinder
 .Reset
 .Name "rodc23"
 .Component "el23"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt23"
 .Component "el23"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el23:rodc23", "el23:rodt23"
With Port
 .Reset
 .PortNumber "23"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 028 element 24

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg24"
 .Component "el24"
 .Material "fill"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl24_p"
 .Curve "fl24_c"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((3-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl24"
 .Component "el24"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl24_c:fl24_p"
 .Create
End With
Solid.Insert "body:housing", "el24:wg24"
Solid.Insert "body:housing", "el24:fl24"
With Brick
 .Reset
 .Name "irisT24"
 .Component "el24"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)+b/2-hi", "((3-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB24"
 .Component "el24"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((3-(Ny-1)/2)*dy)-b/2", "((3-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el24:wg24", "el24:irisT24"
Solid.Insert "el24:wg24", "el24:irisB24"
With Cylinder
 .Reset
 .Name "rodc24"
 .Component "el24"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt24"
 .Component "el24"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(3-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el24:rodc24", "el24:rodt24"
With Port
 .Reset
 .PortNumber "24"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(3-(Ny-1)/2)*dy-b/2", "(3-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 029 element 25

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg25"
 .Component "el25"
 .Material "fill"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl25_p"
 .Curve "fl25_c"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl25"
 .Component "el25"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl25_c:fl25_p"
 .Create
End With
Solid.Insert "body:housing", "el25:wg25"
Solid.Insert "body:housing", "el25:fl25"
With Brick
 .Reset
 .Name "irisT25"
 .Component "el25"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB25"
 .Component "el25"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el25:wg25", "el25:irisT25"
Solid.Insert "el25:wg25", "el25:irisB25"
With Cylinder
 .Reset
 .Name "rodc25"
 .Component "el25"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt25"
 .Component "el25"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el25:rodc25", "el25:rodt25"
With Port
 .Reset
 .PortNumber "25"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 030 element 26

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg26"
 .Component "el26"
 .Material "fill"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl26_p"
 .Curve "fl26_c"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl26"
 .Component "el26"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl26_c:fl26_p"
 .Create
End With
Solid.Insert "body:housing", "el26:wg26"
Solid.Insert "body:housing", "el26:fl26"
With Brick
 .Reset
 .Name "irisT26"
 .Component "el26"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB26"
 .Component "el26"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el26:wg26", "el26:irisT26"
Solid.Insert "el26:wg26", "el26:irisB26"
With Cylinder
 .Reset
 .Name "rodc26"
 .Component "el26"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt26"
 .Component "el26"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el26:rodc26", "el26:rodt26"
With Port
 .Reset
 .PortNumber "26"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 031 element 27

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg27"
 .Component "el27"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl27_p"
 .Curve "fl27_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl27"
 .Component "el27"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl27_c:fl27_p"
 .Create
End With
Solid.Insert "body:housing", "el27:wg27"
Solid.Insert "body:housing", "el27:fl27"
With Brick
 .Reset
 .Name "irisT27"
 .Component "el27"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB27"
 .Component "el27"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el27:wg27", "el27:irisT27"
Solid.Insert "el27:wg27", "el27:irisB27"
With Cylinder
 .Reset
 .Name "rodc27"
 .Component "el27"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt27"
 .Component "el27"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el27:rodc27", "el27:rodt27"
With Port
 .Reset
 .PortNumber "27"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 032 element 28

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg28"
 .Component "el28"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl28_p"
 .Curve "fl28_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl28"
 .Component "el28"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl28_c:fl28_p"
 .Create
End With
Solid.Insert "body:housing", "el28:wg28"
Solid.Insert "body:housing", "el28:fl28"
With Brick
 .Reset
 .Name "irisT28"
 .Component "el28"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB28"
 .Component "el28"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el28:wg28", "el28:irisT28"
Solid.Insert "el28:wg28", "el28:irisB28"
With Cylinder
 .Reset
 .Name "rodc28"
 .Component "el28"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt28"
 .Component "el28"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el28:rodc28", "el28:rodt28"
With Port
 .Reset
 .PortNumber "28"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 033 element 29

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg29"
 .Component "el29"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl29_p"
 .Curve "fl29_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl29"
 .Component "el29"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl29_c:fl29_p"
 .Create
End With
Solid.Insert "body:housing", "el29:wg29"
Solid.Insert "body:housing", "el29:fl29"
With Brick
 .Reset
 .Name "irisT29"
 .Component "el29"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB29"
 .Component "el29"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el29:wg29", "el29:irisT29"
Solid.Insert "el29:wg29", "el29:irisB29"
With Cylinder
 .Reset
 .Name "rodc29"
 .Component "el29"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt29"
 .Component "el29"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el29:rodc29", "el29:rodt29"
With Port
 .Reset
 .PortNumber "29"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 034 element 30

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg30"
 .Component "el30"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl30_p"
 .Curve "fl30_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl30"
 .Component "el30"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl30_c:fl30_p"
 .Create
End With
Solid.Insert "body:housing", "el30:wg30"
Solid.Insert "body:housing", "el30:fl30"
With Brick
 .Reset
 .Name "irisT30"
 .Component "el30"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB30"
 .Component "el30"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el30:wg30", "el30:irisT30"
Solid.Insert "el30:wg30", "el30:irisB30"
With Cylinder
 .Reset
 .Name "rodc30"
 .Component "el30"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt30"
 .Component "el30"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el30:rodc30", "el30:rodt30"
With Port
 .Reset
 .PortNumber "30"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 035 element 31

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg31"
 .Component "el31"
 .Material "fill"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl31_p"
 .Curve "fl31_c"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl31"
 .Component "el31"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl31_c:fl31_p"
 .Create
End With
Solid.Insert "body:housing", "el31:wg31"
Solid.Insert "body:housing", "el31:fl31"
With Brick
 .Reset
 .Name "irisT31"
 .Component "el31"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB31"
 .Component "el31"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el31:wg31", "el31:irisT31"
Solid.Insert "el31:wg31", "el31:irisB31"
With Cylinder
 .Reset
 .Name "rodc31"
 .Component "el31"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt31"
 .Component "el31"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el31:rodc31", "el31:rodt31"
With Port
 .Reset
 .PortNumber "31"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 036 element 32

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg32"
 .Component "el32"
 .Material "fill"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl32_p"
 .Curve "fl32_c"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((4-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl32"
 .Component "el32"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl32_c:fl32_p"
 .Create
End With
Solid.Insert "body:housing", "el32:wg32"
Solid.Insert "body:housing", "el32:fl32"
With Brick
 .Reset
 .Name "irisT32"
 .Component "el32"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)+b/2-hi", "((4-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB32"
 .Component "el32"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((4-(Ny-1)/2)*dy)-b/2", "((4-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el32:wg32", "el32:irisT32"
Solid.Insert "el32:wg32", "el32:irisB32"
With Cylinder
 .Reset
 .Name "rodc32"
 .Component "el32"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt32"
 .Component "el32"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(4-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el32:rodc32", "el32:rodt32"
With Port
 .Reset
 .PortNumber "32"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(4-(Ny-1)/2)*dy-b/2", "(4-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 037 element 33

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg33"
 .Component "el33"
 .Material "fill"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl33_p"
 .Curve "fl33_c"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((0-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl33"
 .Component "el33"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl33_c:fl33_p"
 .Create
End With
Solid.Insert "body:housing", "el33:wg33"
Solid.Insert "body:housing", "el33:fl33"
With Brick
 .Reset
 .Name "irisT33"
 .Component "el33"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB33"
 .Component "el33"
 .Material "PEC"
 .Xrange "((0-(Nx-1)/2)*dx)-a/2", "((0-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el33:wg33", "el33:irisT33"
Solid.Insert "el33:wg33", "el33:irisB33"
With Cylinder
 .Reset
 .Name "rodc33"
 .Component "el33"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt33"
 .Component "el33"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(0-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el33:rodc33", "el33:rodt33"
With Port
 .Reset
 .PortNumber "33"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(0-(Nx-1)/2)*dx-a/2", "(0-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 038 element 34

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg34"
 .Component "el34"
 .Material "fill"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl34_p"
 .Curve "fl34_c"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((1-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl34"
 .Component "el34"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl34_c:fl34_p"
 .Create
End With
Solid.Insert "body:housing", "el34:wg34"
Solid.Insert "body:housing", "el34:fl34"
With Brick
 .Reset
 .Name "irisT34"
 .Component "el34"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB34"
 .Component "el34"
 .Material "PEC"
 .Xrange "((1-(Nx-1)/2)*dx)-a/2", "((1-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el34:wg34", "el34:irisT34"
Solid.Insert "el34:wg34", "el34:irisB34"
With Cylinder
 .Reset
 .Name "rodc34"
 .Component "el34"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt34"
 .Component "el34"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(1-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el34:rodc34", "el34:rodt34"
With Port
 .Reset
 .PortNumber "34"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(1-(Nx-1)/2)*dx-a/2", "(1-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 039 element 35

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg35"
 .Component "el35"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl35_p"
 .Curve "fl35_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl35"
 .Component "el35"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl35_c:fl35_p"
 .Create
End With
Solid.Insert "body:housing", "el35:wg35"
Solid.Insert "body:housing", "el35:fl35"
With Brick
 .Reset
 .Name "irisT35"
 .Component "el35"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB35"
 .Component "el35"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el35:wg35", "el35:irisT35"
Solid.Insert "el35:wg35", "el35:irisB35"
With Cylinder
 .Reset
 .Name "rodc35"
 .Component "el35"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt35"
 .Component "el35"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el35:rodc35", "el35:rodt35"
With Port
 .Reset
 .PortNumber "35"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 040 element 36

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg36"
 .Component "el36"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl36_p"
 .Curve "fl36_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl36"
 .Component "el36"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl36_c:fl36_p"
 .Create
End With
Solid.Insert "body:housing", "el36:wg36"
Solid.Insert "body:housing", "el36:fl36"
With Brick
 .Reset
 .Name "irisT36"
 .Component "el36"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB36"
 .Component "el36"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el36:wg36", "el36:irisT36"
Solid.Insert "el36:wg36", "el36:irisB36"
With Cylinder
 .Reset
 .Name "rodc36"
 .Component "el36"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt36"
 .Component "el36"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el36:rodc36", "el36:rodt36"
With Port
 .Reset
 .PortNumber "36"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 041 element 37

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg37"
 .Component "el37"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl37_p"
 .Curve "fl37_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl37"
 .Component "el37"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl37_c:fl37_p"
 .Create
End With
Solid.Insert "body:housing", "el37:wg37"
Solid.Insert "body:housing", "el37:fl37"
With Brick
 .Reset
 .Name "irisT37"
 .Component "el37"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB37"
 .Component "el37"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el37:wg37", "el37:irisT37"
Solid.Insert "el37:wg37", "el37:irisB37"
With Cylinder
 .Reset
 .Name "rodc37"
 .Component "el37"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt37"
 .Component "el37"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el37:rodc37", "el37:rodt37"
With Port
 .Reset
 .PortNumber "37"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 042 element 38

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg38"
 .Component "el38"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl38_p"
 .Curve "fl38_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl38"
 .Component "el38"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl38_c:fl38_p"
 .Create
End With
Solid.Insert "body:housing", "el38:wg38"
Solid.Insert "body:housing", "el38:fl38"
With Brick
 .Reset
 .Name "irisT38"
 .Component "el38"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB38"
 .Component "el38"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el38:wg38", "el38:irisT38"
Solid.Insert "el38:wg38", "el38:irisB38"
With Cylinder
 .Reset
 .Name "rodc38"
 .Component "el38"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt38"
 .Component "el38"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el38:rodc38", "el38:rodt38"
With Port
 .Reset
 .PortNumber "38"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 043 element 39

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg39"
 .Component "el39"
 .Material "fill"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl39_p"
 .Curve "fl39_c"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((6-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl39"
 .Component "el39"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl39_c:fl39_p"
 .Create
End With
Solid.Insert "body:housing", "el39:wg39"
Solid.Insert "body:housing", "el39:fl39"
With Brick
 .Reset
 .Name "irisT39"
 .Component "el39"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB39"
 .Component "el39"
 .Material "PEC"
 .Xrange "((6-(Nx-1)/2)*dx)-a/2", "((6-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el39:wg39", "el39:irisT39"
Solid.Insert "el39:wg39", "el39:irisB39"
With Cylinder
 .Reset
 .Name "rodc39"
 .Component "el39"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt39"
 .Component "el39"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(6-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el39:rodc39", "el39:rodt39"
With Port
 .Reset
 .PortNumber "39"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(6-(Nx-1)/2)*dx-a/2", "(6-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 044 element 40

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg40"
 .Component "el40"
 .Material "fill"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl40_p"
 .Curve "fl40_c"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((7-(Nx-1)/2)*dx)-a/2", "((5-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl40"
 .Component "el40"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl40_c:fl40_p"
 .Create
End With
Solid.Insert "body:housing", "el40:wg40"
Solid.Insert "body:housing", "el40:fl40"
With Brick
 .Reset
 .Name "irisT40"
 .Component "el40"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)+b/2-hi", "((5-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB40"
 .Component "el40"
 .Material "PEC"
 .Xrange "((7-(Nx-1)/2)*dx)-a/2", "((7-(Nx-1)/2)*dx)+a/2"
 .Yrange "((5-(Ny-1)/2)*dy)-b/2", "((5-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el40:wg40", "el40:irisT40"
Solid.Insert "el40:wg40", "el40:irisB40"
With Cylinder
 .Reset
 .Name "rodc40"
 .Component "el40"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt40"
 .Component "el40"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(7-(Nx-1)/2)*dx"
 .Ycenter "(5-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el40:rodc40", "el40:rodt40"
With Port
 .Reset
 .PortNumber "40"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(7-(Nx-1)/2)*dx-a/2", "(7-(Nx-1)/2)*dx+a/2"
 .Yrange "(5-(Ny-1)/2)*dy-b/2", "(5-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 045 element 41

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg41"
 .Component "el41"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl41_p"
 .Curve "fl41_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl41"
 .Component "el41"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl41_c:fl41_p"
 .Create
End With
Solid.Insert "body:housing", "el41:wg41"
Solid.Insert "body:housing", "el41:fl41"
With Brick
 .Reset
 .Name "irisT41"
 .Component "el41"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)+b/2-hi", "((6-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB41"
 .Component "el41"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)-b/2", "((6-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el41:wg41", "el41:irisT41"
Solid.Insert "el41:wg41", "el41:irisB41"
With Cylinder
 .Reset
 .Name "rodc41"
 .Component "el41"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt41"
 .Component "el41"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el41:rodc41", "el41:rodt41"
With Port
 .Reset
 .PortNumber "41"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 046 element 42

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg42"
 .Component "el42"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl42_p"
 .Curve "fl42_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl42"
 .Component "el42"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl42_c:fl42_p"
 .Create
End With
Solid.Insert "body:housing", "el42:wg42"
Solid.Insert "body:housing", "el42:fl42"
With Brick
 .Reset
 .Name "irisT42"
 .Component "el42"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)+b/2-hi", "((6-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB42"
 .Component "el42"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)-b/2", "((6-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el42:wg42", "el42:irisT42"
Solid.Insert "el42:wg42", "el42:irisB42"
With Cylinder
 .Reset
 .Name "rodc42"
 .Component "el42"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt42"
 .Component "el42"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el42:rodc42", "el42:rodt42"
With Port
 .Reset
 .PortNumber "42"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 047 element 43

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg43"
 .Component "el43"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl43_p"
 .Curve "fl43_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl43"
 .Component "el43"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl43_c:fl43_p"
 .Create
End With
Solid.Insert "body:housing", "el43:wg43"
Solid.Insert "body:housing", "el43:fl43"
With Brick
 .Reset
 .Name "irisT43"
 .Component "el43"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)+b/2-hi", "((6-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB43"
 .Component "el43"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)-b/2", "((6-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el43:wg43", "el43:irisT43"
Solid.Insert "el43:wg43", "el43:irisB43"
With Cylinder
 .Reset
 .Name "rodc43"
 .Component "el43"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt43"
 .Component "el43"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el43:rodc43", "el43:rodt43"
With Port
 .Reset
 .PortNumber "43"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 048 element 44

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg44"
 .Component "el44"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl44_p"
 .Curve "fl44_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((6-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl44"
 .Component "el44"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl44_c:fl44_p"
 .Create
End With
Solid.Insert "body:housing", "el44:wg44"
Solid.Insert "body:housing", "el44:fl44"
With Brick
 .Reset
 .Name "irisT44"
 .Component "el44"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)+b/2-hi", "((6-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB44"
 .Component "el44"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((6-(Ny-1)/2)*dy)-b/2", "((6-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el44:wg44", "el44:irisT44"
Solid.Insert "el44:wg44", "el44:irisB44"
With Cylinder
 .Reset
 .Name "rodc44"
 .Component "el44"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt44"
 .Component "el44"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(6-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el44:rodc44", "el44:rodt44"
With Port
 .Reset
 .PortNumber "44"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(6-(Ny-1)/2)*dy-b/2", "(6-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 049 element 45

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg45"
 .Component "el45"
 .Material "fill"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl45_p"
 .Curve "fl45_c"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((2-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl45"
 .Component "el45"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl45_c:fl45_p"
 .Create
End With
Solid.Insert "body:housing", "el45:wg45"
Solid.Insert "body:housing", "el45:fl45"
With Brick
 .Reset
 .Name "irisT45"
 .Component "el45"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)+b/2-hi", "((7-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB45"
 .Component "el45"
 .Material "PEC"
 .Xrange "((2-(Nx-1)/2)*dx)-a/2", "((2-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)-b/2", "((7-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el45:wg45", "el45:irisT45"
Solid.Insert "el45:wg45", "el45:irisB45"
With Cylinder
 .Reset
 .Name "rodc45"
 .Component "el45"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt45"
 .Component "el45"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(2-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el45:rodc45", "el45:rodt45"
With Port
 .Reset
 .PortNumber "45"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(2-(Nx-1)/2)*dx-a/2", "(2-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 050 element 46

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg46"
 .Component "el46"
 .Material "fill"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl46_p"
 .Curve "fl46_c"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((3-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl46"
 .Component "el46"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl46_c:fl46_p"
 .Create
End With
Solid.Insert "body:housing", "el46:wg46"
Solid.Insert "body:housing", "el46:fl46"
With Brick
 .Reset
 .Name "irisT46"
 .Component "el46"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)+b/2-hi", "((7-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB46"
 .Component "el46"
 .Material "PEC"
 .Xrange "((3-(Nx-1)/2)*dx)-a/2", "((3-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)-b/2", "((7-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el46:wg46", "el46:irisT46"
Solid.Insert "el46:wg46", "el46:irisB46"
With Cylinder
 .Reset
 .Name "rodc46"
 .Component "el46"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt46"
 .Component "el46"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(3-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el46:rodc46", "el46:rodt46"
With Port
 .Reset
 .PortNumber "46"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(3-(Nx-1)/2)*dx-a/2", "(3-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 051 element 47

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg47"
 .Component "el47"
 .Material "fill"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl47_p"
 .Curve "fl47_c"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((4-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl47"
 .Component "el47"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl47_c:fl47_p"
 .Create
End With
Solid.Insert "body:housing", "el47:wg47"
Solid.Insert "body:housing", "el47:fl47"
With Brick
 .Reset
 .Name "irisT47"
 .Component "el47"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)+b/2-hi", "((7-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB47"
 .Component "el47"
 .Material "PEC"
 .Xrange "((4-(Nx-1)/2)*dx)-a/2", "((4-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)-b/2", "((7-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el47:wg47", "el47:irisT47"
Solid.Insert "el47:wg47", "el47:irisB47"
With Cylinder
 .Reset
 .Name "rodc47"
 .Component "el47"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt47"
 .Component "el47"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(4-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el47:rodc47", "el47:rodt47"
With Port
 .Reset
 .PortNumber "47"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(4-(Nx-1)/2)*dx-a/2", "(4-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 052 element 48

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Brick
 .Reset
 .Name "wg48"
 .Component "el48"
 .Material "fill"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lfl"
 .Create
End With
With Polygon3D
 .Reset
 .Name "fl48_p"
 .Curve "fl48_c"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+b/2", "(0)-Lfl"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)+bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-bap/2", "0"
 .Point "((5-(Nx-1)/2)*dx)-a/2", "((7-(Ny-1)/2)*dy)-b/2", "(0)-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "fl48"
 .Component "el48"
 .Material "fill"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "fl48_c:fl48_p"
 .Create
End With
Solid.Insert "body:housing", "el48:wg48"
Solid.Insert "body:housing", "el48:fl48"
With Brick
 .Reset
 .Name "irisT48"
 .Component "el48"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)+b/2-hi", "((7-(Ny-1)/2)*dy)+b/2"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
With Brick
 .Reset
 .Name "irisB48"
 .Component "el48"
 .Material "PEC"
 .Xrange "((5-(Nx-1)/2)*dx)-a/2", "((5-(Nx-1)/2)*dx)+a/2"
 .Yrange "((7-(Ny-1)/2)*dy)-b/2", "((7-(Ny-1)/2)*dy)-b/2+hi"
 .Zrange "-zi-ti/2", "-zi+ti/2"
 .Create
End With
Solid.Insert "el48:wg48", "el48:irisT48"
Solid.Insert "el48:wg48", "el48:irisB48"
With Cylinder
 .Reset
 .Name "rodc48"
 .Component "el48"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt48"
 .Component "el48"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "(5-(Nx-1)/2)*dx"
 .Ycenter "(7-(Ny-1)/2)*dy"
 .Segments "0"
 .Create
End With
Solid.Add "el48:rodc48", "el48:rodt48"
With Port
 .Reset
 .PortNumber "48"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "(5-(Nx-1)/2)*dx-a/2", "(5-(Nx-1)/2)*dx+a/2"
 .Yrange "(7-(Ny-1)/2)*dy-b/2", "(7-(Ny-1)/2)*dy+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With

'@ 053 boundaries

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Boundary
 .Xmin "expanded open"
 .Xmax "expanded open"
 .Ymin "expanded open"
 .Ymax "expanded open"
 .Zmin "open"
 .Zmax "expanded open"
End With

'@ 054 farfield monitors

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Monitor
 .Reset
 .Name "farfield (f=13.6)"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "13.6"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With
With Monitor
 .Reset
 .Name "farfield (f=14.3)"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "14.3"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With
With Monitor
 .Reset
 .Name "farfield (f=15.0)"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "15.0"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With

'@ 055 solver

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
Solver.FrequencyRange "13.0", "15.6"
ChangeSolverType "HF Time Domain"
With MeshSettings
 .SetMeshType "Hex"
 .Set "Version", 1%
 .Set "StepsPerWaveNear", "16"
 .Set "StepsPerWaveFar", "16"
 .Set "StepsPerBoxNear", "10"
 .Set "StepsPerBoxFar", "1"
End With
With Solver
 .Method "Hexahedral"
 .SteadyStateLimit "-40"
 .AutoNormImpedance "False"
 .StimulationPort "Selected"
 .ResetExcitationModes
 .SimultaneousExcitation "False"
End With

'@ excite ports 25-48

'[VERSION]2024.1|33.0.1|20231016[/VERSION]
With Solver
 .StimulationPort "Selected"
 .ResetExcitationModes
 .SimultaneousExcitation "False"
 .ExcitationPortMode "25", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "26", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "27", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "28", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "29", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "30", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "31", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "32", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "33", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "34", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "35", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "36", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "37", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "38", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "39", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "40", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "41", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "42", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "43", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "44", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "45", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "46", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "47", "1", "1.0", "0.0", "default", "True"
 .ExcitationPortMode "48", "1", "1.0", "0.0", "default", "True"
End With

