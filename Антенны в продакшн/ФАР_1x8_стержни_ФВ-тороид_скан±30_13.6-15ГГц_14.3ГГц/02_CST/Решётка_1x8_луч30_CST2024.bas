' 1x8 rod array with 8 latching toroid ferrite phase shifters inside (full wave), 14.3 GHz, beam 30 deg
' Run in CST 2024: new empty MWS project, Macros -> Run, then Time Domain solver (simultaneous excitation 'equal').
' States: mlevN / msignN per channel (N = 1..8).
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "Gx", "20.0"
  StoreParameter "Gy", "24.0"
  StoreParameter "Hin", "1.0"
  StoreParameter "L1", "3.2"
  StoreParameter "L2", "1.8"
  StoreParameter "Lc", "1.0"
  StoreParameter "Lf", "48.0"
  StoreParameter "Lfl", "6.0"
  StoreParameter "Lin", "6.0"
  StoreParameter "Lr", "20.0"
  StoreParameter "Lw", "16.0"
  StoreParameter "M4pi", "2200.0"
  StoreParameter "N", "8"
  StoreParameter "a", "10.0"
  StoreParameter "b", "5.0"
  StoreParameter "bap", "9.2"
  StoreParameter "dHf", "20.0"
  StoreParameter "dx", "12.0"
  StoreParameter "dy", "12.0"
  StoreParameter "eps_c", "20.0"
  StoreParameter "eps_f", "15.0"
  StoreParameter "eps_r", "2.55"
  StoreParameter "eps_t1", "4.0"
  StoreParameter "eps_t2", "11.0"
  StoreParameter "eps_w", "2.55"
  StoreParameter "gL", "2.0"
  StoreParameter "gt", "2.0"
  StoreParameter "hi", "0.6"
  StoreParameter "mlev1", "1.0"
  StoreParameter "mlev2", "0.5445"
  StoreParameter "mlev3", "0.0797"
  StoreParameter "mlev4", "0.5624"
  StoreParameter "mlev5", "0.7342"
  StoreParameter "mlev6", "0.325"
  StoreParameter "mlev7", "0.2151"
  StoreParameter "mlev8", "0.9052"
  StoreParameter "msign1", "1.0"
  StoreParameter "msign2", "-1.0"
  StoreParameter "msign3", "-1.0"
  StoreParameter "msign4", "1.0"
  StoreParameter "msign5", "-1.0"
  StoreParameter "msign6", "-1.0"
  StoreParameter "msign7", "1.0"
  StoreParameter "msign8", "-1.0"
  StoreParameter "rb", "5.0"
  StoreParameter "rt", "2.3"
  StoreParameter "th", "0.8"
  StoreParameter "ti", "0.5"
  StoreParameter "tw", "1.2"
  StoreParameter "wt", "5.0"
  StoreParameter "zi", "11.0"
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
  s = s & "MakeSureParameterExists ""dx"", ""12.0""" & vbLf
  s = s & "MakeSureParameterExists ""dy"", ""12.0""" & vbLf
  s = s & "MakeSureParameterExists ""wt"", ""5.0""" & vbLf
  s = s & "MakeSureParameterExists ""tw"", ""1.2""" & vbLf
  s = s & "MakeSureParameterExists ""th"", ""0.8""" & vbLf
  s = s & "MakeSureParameterExists ""Lf"", ""48.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_f"", ""15.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_c"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""L1"", ""3.2""" & vbLf
  s = s & "MakeSureParameterExists ""eps_t1"", ""4.0""" & vbLf
  s = s & "MakeSureParameterExists ""L2"", ""1.8""" & vbLf
  s = s & "MakeSureParameterExists ""eps_t2"", ""11.0""" & vbLf
  s = s & "MakeSureParameterExists ""gL"", ""2.0""" & vbLf
  s = s & "MakeSureParameterExists ""M4pi"", ""2200.0""" & vbLf
  s = s & "MakeSureParameterExists ""dHf"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Hin"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""N"", ""8""" & vbLf
  s = s & "MakeSureParameterExists ""Lin"", ""6.0""" & vbLf
  s = s & "MakeSureParameterExists ""Gx"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Gy"", ""24.0""" & vbLf
  s = s & "MakeSureParameterExists ""gt"", ""2.0""" & vbLf
  s = s & "MakeSureParameterExists ""eps_r"", ""2.55""" & vbLf
  s = s & "MakeSureParameterExists ""bap"", ""9.2""" & vbLf
  s = s & "MakeSureParameterExists ""Lfl"", ""6.0""" & vbLf
  s = s & "MakeSureParameterExists ""rb"", ""5.0""" & vbLf
  s = s & "MakeSureParameterExists ""rt"", ""2.3""" & vbLf
  s = s & "MakeSureParameterExists ""Lr"", ""20.0""" & vbLf
  s = s & "MakeSureParameterExists ""Lc"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""hi"", ""0.6""" & vbLf
  s = s & "MakeSureParameterExists ""zi"", ""11.0""" & vbLf
  s = s & "MakeSureParameterExists ""ti"", ""0.5""" & vbLf
  s = s & "MakeSureParameterExists ""Lw"", ""16.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev1"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign1"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev2"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign2"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev3"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign3"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev4"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign4"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev5"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign5"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev6"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign6"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev7"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign7"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""mlev8"", ""1.0""" & vbLf
  s = s & "MakeSureParameterExists ""msign8"", ""1.0""" & vbLf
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
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_c""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.9"", ""0.9"", ""0.5""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_t1""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.6"", ""0.6"", ""0.9""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_t2""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .Colour ""0.4"", ""0.4"", ""0.8""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "003 materials", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev1*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign1)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev1*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign1)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev1*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign1)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer1_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev1*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign1)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "004 ferrite ch1", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer2_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev2*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign2)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer2_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev2*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign2)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer2_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev2*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign2)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer2_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev2*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign2)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "005 ferrite ch2", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer3_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev3*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign3)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer3_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev3*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign3)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer3_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev3*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign3)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer3_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev3*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign3)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "006 ferrite ch3", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer4_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev4*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign4)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer4_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev4*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign4)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer4_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev4*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign4)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer4_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev4*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign4)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "007 ferrite ch4", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer5_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev5*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign5)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer5_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev5*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign5)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer5_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev5*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign5)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer5_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev5*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign5)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "008 ferrite ch5", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer6_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev6*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign6)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer6_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev6*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign6)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer6_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev6*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign6)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer6_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev6*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign6)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "009 ferrite ch6", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer7_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev7*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign7)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer7_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev7*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign7)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer7_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev7*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign7)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer7_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev7*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign7)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "010 ferrite ch7", s
  s = ""
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer8_L""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev8*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""(msign8)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer8_R""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev8*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""0""" & vbLf
  s = s & " .DispCoeff4MuY ""-(msign8)*Hin""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer8_T""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev8*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""(msign8)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Material" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fer8_B""" & vbLf
  s = s & " .FrqType ""all""" & vbLf
  s = s & " .Type ""Normal""" & vbLf
  s = s & " .Epsilon ""eps_f""" & vbLf
  s = s & " .Mu ""1""" & vbLf
  s = s & " .TanD ""0.0003""" & vbLf
  s = s & " .TanDFreq ""14.3""" & vbLf
  s = s & " .TanDGiven ""True""" & vbLf
  s = s & " .TanDModel ""ConstTanD""" & vbLf
  s = s & " .DispModelMu ""Gyrotropic""" & vbLf
  s = s & " .UseSISystem ""False""" & vbLf
  s = s & " .GyroMuFreq ""14.3""" & vbLf
  s = s & " .DispCoeff1Mu ""gL""" & vbLf
  s = s & " .DispCoeff2Mu ""mlev8*M4pi""" & vbLf
  s = s & " .DispCoeff3Mu ""dHf""" & vbLf
  s = s & " .DispCoeff4MuX ""-(msign8)*Hin""" & vbLf
  s = s & " .DispCoeff4MuY ""0""" & vbLf
  s = s & " .DispCoeff4MuZ ""0""" & vbLf
  s = s & " .Colour ""0.55"", ""0.25"", ""0.25""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "011 ferrite ch8", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""housing""" & vbLf
  s = s & " .Component ""body""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-N*dx/2"", ""N*dx/2""" & vbLf
  s = s & " .Yrange ""-dy/2"", ""dy/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-gt""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""flange""" & vbLf
  s = s & " .Component ""body""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""-N*dx/2-Gx"", ""N*dx/2+Gx""" & vbLf
  s = s & " .Yrange ""-dy/2-Gy"", ""dy/2+Gy""" & vbLf
  s = s & " .Zrange ""-gt"", ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "012 housing", s
  s = ""
  s = s & "Solid.Add ""body:housing"", ""body:flange""" & vbLf
  AddToHistory "013 merge body", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(1-(N+1)/2)*dx-a/2"", ""(1-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl1_p""" & vbLf
  s = s & " .Curve ""fl1_c""" & vbLf
  s = s & " .Point ""((1-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((1-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((1-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl1_c:fl1_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch1:wg1""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch1:fl1""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-a/2"", ""((1-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-a/2"", ""((1-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:irisT1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:irisB1""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2"", ""((1-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2"", ""((1-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2"", ""((1-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2"", ""((1-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""fer1_L""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2"", ""((1-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""fer1_R""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)+wt/2-tw"", ""((1-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""fer1_T""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2+tw"", ""((1-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""fer1_B""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2+tw"", ""((1-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((1-(N+1)/2)*dx)-wt/2+tw"", ""((1-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:tr1a1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:tr2a1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:tr2b1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:tr1b1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:torL1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:torR1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:torT1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:torB1""" & vbLf
  s = s & "Solid.Insert ""ch1:wg1"", ""ch1:win1""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(1-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt1""" & vbLf
  s = s & " .Component ""ch1""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(1-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch1:rodc1"", ""ch1:rodt1""" & vbLf
  AddToHistory "014 channel 1", s
  s = ""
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
  s = s & " .Xrange ""(1-(N+1)/2)*dx-a/2"", ""(1-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "015 port 1", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(2-(N+1)/2)*dx-a/2"", ""(2-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl2_p""" & vbLf
  s = s & " .Curve ""fl2_c""" & vbLf
  s = s & " .Point ""((2-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((2-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((2-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl2_c:fl2_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch2:wg2""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch2:fl2""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-a/2"", ""((2-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-a/2"", ""((2-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:irisT2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:irisB2""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2"", ""((2-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2"", ""((2-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2"", ""((2-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2"", ""((2-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""fer2_L""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2"", ""((2-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""fer2_R""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)+wt/2-tw"", ""((2-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""fer2_T""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2+tw"", ""((2-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""fer2_B""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2+tw"", ""((2-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((2-(N+1)/2)*dx)-wt/2+tw"", ""((2-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:tr1a2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:tr2a2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:tr2b2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:tr1b2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:torL2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:torR2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:torT2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:torB2""" & vbLf
  s = s & "Solid.Insert ""ch2:wg2"", ""ch2:win2""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(2-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt2""" & vbLf
  s = s & " .Component ""ch2""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(2-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch2:rodc2"", ""ch2:rodt2""" & vbLf
  AddToHistory "016 channel 2", s
  s = ""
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
  s = s & " .Xrange ""(2-(N+1)/2)*dx-a/2"", ""(2-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "017 port 2", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(3-(N+1)/2)*dx-a/2"", ""(3-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl3_p""" & vbLf
  s = s & " .Curve ""fl3_c""" & vbLf
  s = s & " .Point ""((3-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((3-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((3-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl3_c:fl3_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch3:wg3""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch3:fl3""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-a/2"", ""((3-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-a/2"", ""((3-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:irisT3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:irisB3""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2"", ""((3-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2"", ""((3-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2"", ""((3-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2"", ""((3-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""fer3_L""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2"", ""((3-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""fer3_R""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)+wt/2-tw"", ""((3-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""fer3_T""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2+tw"", ""((3-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""fer3_B""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2+tw"", ""((3-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((3-(N+1)/2)*dx)-wt/2+tw"", ""((3-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:tr1a3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:tr2a3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:tr2b3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:tr1b3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:torL3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:torR3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:torT3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:torB3""" & vbLf
  s = s & "Solid.Insert ""ch3:wg3"", ""ch3:win3""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(3-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt3""" & vbLf
  s = s & " .Component ""ch3""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(3-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch3:rodc3"", ""ch3:rodt3""" & vbLf
  AddToHistory "018 channel 3", s
  s = ""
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
  s = s & " .Xrange ""(3-(N+1)/2)*dx-a/2"", ""(3-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "019 port 3", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(4-(N+1)/2)*dx-a/2"", ""(4-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl4_p""" & vbLf
  s = s & " .Curve ""fl4_c""" & vbLf
  s = s & " .Point ""((4-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((4-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((4-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl4_c:fl4_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch4:wg4""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch4:fl4""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-a/2"", ""((4-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-a/2"", ""((4-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:irisT4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:irisB4""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2"", ""((4-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2"", ""((4-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2"", ""((4-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2"", ""((4-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""fer4_L""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2"", ""((4-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""fer4_R""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)+wt/2-tw"", ""((4-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""fer4_T""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2+tw"", ""((4-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""fer4_B""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2+tw"", ""((4-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((4-(N+1)/2)*dx)-wt/2+tw"", ""((4-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:tr1a4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:tr2a4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:tr2b4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:tr1b4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:torL4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:torR4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:torT4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:torB4""" & vbLf
  s = s & "Solid.Insert ""ch4:wg4"", ""ch4:win4""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(4-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt4""" & vbLf
  s = s & " .Component ""ch4""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(4-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch4:rodc4"", ""ch4:rodt4""" & vbLf
  AddToHistory "020 channel 4", s
  s = ""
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
  s = s & " .Xrange ""(4-(N+1)/2)*dx-a/2"", ""(4-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "021 port 4", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(5-(N+1)/2)*dx-a/2"", ""(5-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl5_p""" & vbLf
  s = s & " .Curve ""fl5_c""" & vbLf
  s = s & " .Point ""((5-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((5-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((5-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl5_c:fl5_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch5:wg5""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch5:fl5""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-a/2"", ""((5-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-a/2"", ""((5-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:irisT5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:irisB5""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2"", ""((5-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2"", ""((5-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2"", ""((5-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2"", ""((5-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""fer5_L""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2"", ""((5-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""fer5_R""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)+wt/2-tw"", ""((5-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""fer5_T""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2+tw"", ""((5-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""fer5_B""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2+tw"", ""((5-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((5-(N+1)/2)*dx)-wt/2+tw"", ""((5-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:tr1a5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:tr2a5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:tr2b5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:tr1b5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:torL5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:torR5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:torT5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:torB5""" & vbLf
  s = s & "Solid.Insert ""ch5:wg5"", ""ch5:win5""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(5-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt5""" & vbLf
  s = s & " .Component ""ch5""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(5-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch5:rodc5"", ""ch5:rodt5""" & vbLf
  AddToHistory "022 channel 5", s
  s = ""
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
  s = s & " .Xrange ""(5-(N+1)/2)*dx-a/2"", ""(5-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "023 port 5", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(6-(N+1)/2)*dx-a/2"", ""(6-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl6_p""" & vbLf
  s = s & " .Curve ""fl6_c""" & vbLf
  s = s & " .Point ""((6-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((6-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((6-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl6_c:fl6_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch6:wg6""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch6:fl6""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-a/2"", ""((6-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-a/2"", ""((6-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:irisT6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:irisB6""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2"", ""((6-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2"", ""((6-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2"", ""((6-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2"", ""((6-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""fer6_L""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2"", ""((6-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""fer6_R""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)+wt/2-tw"", ""((6-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""fer6_T""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2+tw"", ""((6-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""fer6_B""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2+tw"", ""((6-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((6-(N+1)/2)*dx)-wt/2+tw"", ""((6-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:tr1a6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:tr2a6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:tr2b6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:tr1b6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:torL6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:torR6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:torT6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:torB6""" & vbLf
  s = s & "Solid.Insert ""ch6:wg6"", ""ch6:win6""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(6-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt6""" & vbLf
  s = s & " .Component ""ch6""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(6-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch6:rodc6"", ""ch6:rodt6""" & vbLf
  AddToHistory "024 channel 6", s
  s = ""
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
  s = s & " .Xrange ""(6-(N+1)/2)*dx-a/2"", ""(6-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "025 port 6", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(7-(N+1)/2)*dx-a/2"", ""(7-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl7_p""" & vbLf
  s = s & " .Curve ""fl7_c""" & vbLf
  s = s & " .Point ""((7-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((7-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((7-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl7_c:fl7_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch7:wg7""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch7:fl7""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-a/2"", ""((7-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-a/2"", ""((7-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:irisT7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:irisB7""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2"", ""((7-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2"", ""((7-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2"", ""((7-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2"", ""((7-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""fer7_L""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2"", ""((7-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""fer7_R""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)+wt/2-tw"", ""((7-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""fer7_T""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2+tw"", ""((7-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""fer7_B""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2+tw"", ""((7-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((7-(N+1)/2)*dx)-wt/2+tw"", ""((7-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:tr1a7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:tr2a7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:tr2b7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:tr1b7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:torL7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:torR7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:torT7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:torB7""" & vbLf
  s = s & "Solid.Insert ""ch7:wg7"", ""ch7:win7""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(7-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt7""" & vbLf
  s = s & " .Component ""ch7""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(7-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch7:rodc7"", ""ch7:rodt7""" & vbLf
  AddToHistory "026 channel 7", s
  s = ""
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
  s = s & " .Xrange ""(7-(N+1)/2)*dx-a/2"", ""(7-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "027 port 7", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""wg8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Xrange ""(8-(N+1)/2)*dx-a/2"", ""(8-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Polygon3D" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl8_p""" & vbLf
  s = s & " .Curve ""fl8_c""" & vbLf
  s = s & " .Point ""((8-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((8-(N+1)/2)*dx)-a/2"", ""(0)+b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Point ""((8-(N+1)/2)*dx)-a/2"", ""(0)+bap/2"", ""0""" & vbLf
  s = s & " .Point ""((8-(N+1)/2)*dx)-a/2"", ""(0)-bap/2"", ""0""" & vbLf
  s = s & " .Point ""((8-(N+1)/2)*dx)-a/2"", ""(0)-b/2"", ""(0)-Lfl""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With ExtrudeCurve" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""fl8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""fill""" & vbLf
  s = s & " .Thickness ""a""" & vbLf
  s = s & " .Twistangle ""0.0""" & vbLf
  s = s & " .Taperangle ""0.0""" & vbLf
  s = s & " .DeleteProfile ""True""" & vbLf
  s = s & " .Curve ""fl8_c:fl8_p""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch8:wg8""" & vbLf
  s = s & "Solid.Insert ""body:housing"", ""ch8:fl8""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisT8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-a/2"", ""((8-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""b/2-hi"", ""b/2""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""irisB8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""PEC""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-a/2"", ""((8-(N+1)/2)*dx)+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""-b/2+hi""" & vbLf
  s = s & " .Zrange ""-zi-ti/2"", ""-zi+ti/2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:irisT8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:irisB8""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1a8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2"", ""((8-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))"", ""(-Lw-(2*(L1+L2)+Lf))+L1""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2a8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2"", ""((8-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr2b8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""tr2""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2"", ""((8-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""tr1b8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""tr1""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2"", ""((8-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+2*L2+Lf"", ""(-Lw-(2*(L1+L2)+Lf))+2*(L1+L2)+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torL8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""fer8_L""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2"", ""((8-(N+1)/2)*dx)-wt/2+tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torR8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""fer8_R""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)+wt/2-tw"", ""((8-(N+1)/2)*dx)+wt/2""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torT8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""fer8_T""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2+tw"", ""((8-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)+b/2)-th"", ""(0)+b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""torB8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""fer8_B""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2+tw"", ""((8-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""(0)-b/2"", ""((0)-b/2)+th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""win8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""win""" & vbLf
  s = s & " .Xrange ""((8-(N+1)/2)*dx)-wt/2+tw"", ""((8-(N+1)/2)*dx)+wt/2-tw""" & vbLf
  s = s & " .Yrange ""((0)-b/2)+th"", ""((0)+b/2)-th""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf))+L1+L2"", ""(-Lw-(2*(L1+L2)+Lf))+L1+L2+Lf""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:tr1a8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:tr2a8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:tr2b8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:tr1b8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:torL8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:torR8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:torT8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:torB8""" & vbLf
  s = s & "Solid.Insert ""ch8:wg8"", ""ch8:win8""" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodc8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .OuterRadius ""rb""" & vbLf
  s = s & " .InnerRadius ""0.0""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""0"", ""Lc""" & vbLf
  s = s & " .Xcenter ""(8-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cone" & vbLf
  s = s & " .Reset" & vbLf
  s = s & " .Name ""rodt8""" & vbLf
  s = s & " .Component ""ch8""" & vbLf
  s = s & " .Material ""rod""" & vbLf
  s = s & " .BottomRadius ""rb""" & vbLf
  s = s & " .TopRadius ""rt""" & vbLf
  s = s & " .Axis ""z""" & vbLf
  s = s & " .Zrange ""Lc"", ""Lc+Lr""" & vbLf
  s = s & " .Xcenter ""(8-(N+1)/2)*dx""" & vbLf
  s = s & " .Ycenter ""0""" & vbLf
  s = s & " .Segments ""0""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ch8:rodc8"", ""ch8:rodt8""" & vbLf
  AddToHistory "028 channel 8", s
  s = ""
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
  s = s & " .Xrange ""(8-(N+1)/2)*dx-a/2"", ""(8-(N+1)/2)*dx+a/2""" & vbLf
  s = s & " .Yrange ""-b/2"", ""b/2""" & vbLf
  s = s & " .Zrange ""(-Lw-(2*(L1+L2)+Lf)-Lin)"", ""(-Lw-(2*(L1+L2)+Lf)-Lin)""" & vbLf
  s = s & " .Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "029 port 8", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & " .Xmin ""expanded open""" & vbLf
  s = s & " .Xmax ""expanded open""" & vbLf
  s = s & " .Ymin ""expanded open""" & vbLf
  s = s & " .Ymax ""expanded open""" & vbLf
  s = s & " .Zmin ""open""" & vbLf
  s = s & " .Zmax ""expanded open""" & vbLf
  s = s & " .Xsymmetry ""none""" & vbLf
  s = s & " .Ysymmetry ""none""" & vbLf
  s = s & " .Zsymmetry ""none""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "030 boundaries", s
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
  AddToHistory "031 farfield monitors", s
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
  s = s & " .SteadyStateLimit ""-35""" & vbLf
  s = s & " .AutoNormImpedance ""False""" & vbLf
  s = s & " .StimulationPort ""Selected""" & vbLf
  s = s & " .ResetExcitationModes" & vbLf
  s = s & " .SimultaneousExcitation ""True""" & vbLf
  s = s & " .SetSimultaneousExcitAutoLabel ""False""" & vbLf
  s = s & " .SetSimultaneousExcitationLabel ""equal""" & vbLf
  s = s & " .SetSimultaneousExcitationOffset ""Phaseshift""" & vbLf
  s = s & " .PhaseRefFrequency ""14.3""" & vbLf
  s = s & " .ExcitationPortMode ""1"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & " .ExcitationPortMode ""2"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & " .ExcitationPortMode ""3"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & " .ExcitationPortMode ""4"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & " .ExcitationPortMode ""5"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & " .ExcitationPortMode ""6"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & " .ExcitationPortMode ""7"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & " .ExcitationPortMode ""8"", ""1"", ""1.0"", ""0.0"", ""default"", ""True""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Solver" & vbLf
  s = s & " .HardwareAcceleration ""True""" & vbLf
  s = s & " .MaximumNumberOfGPUs ""1""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "032 solver", s
  s = ""
  s = s & "Discretizer.PBAVersion ""2023101624""" & vbLf
  AddToHistory "set PBA version", s
  Plot.ZoomToStructure
End Sub
