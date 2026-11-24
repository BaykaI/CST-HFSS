' Vivaldi L-band printed antenna, variant 20 (FR4 160 x 223.105 x 1.5 mm, exponential taper,
' stripline-to-slot transition with circular cavity and radial stub, two-section matching network).
' Builds the final model from scratch in CST Studio Suite 2024 or newer: parameters + 10 history items
' (copied 1:1 from the final project Model\3D\ModelHistory.json, CST 2026).
' Usage: File -> New -> MW&RF&OPTICAL project (empty), save it, then Home -> Macros -> Run VBA macro -> this file.
' Solver: Frequency Domain, tetrahedral mesh with adaptation, 1.0-2.2 GHz, waveguide port 1 at y = 0.
Option Explicit

Sub Main()
  Dim s As String
  StoreParameter "eps", "4.5"
  StoreParameter "tand", "0.022"
  StoreParameter "h", "1.5"
  StoreParameter "tcu", "0.035"
  StoreParameter "B", "160.0"
  StoreParameter "Lb", "223.105"
  StoreParameter "s", "0.5297"
  StoreParameter "Rc", "9.6401"
  StoreParameter "yc", "29.5024"
  StoreParameter "y0", "60.0"
  StoreParameter "Wa", "148.275"
  StoreParameter "R", "0.0544"
  StoreParameter "w", "2.85"
  StoreParameter "xl", "-25.0"
  StoreParameter "yx", "53.5377"
  StoreParameter "xs", "7.1537"
  StoreParameter "rs", "12.9876"
  StoreParameter "ast", "101.0527"
  StoreParameter "lp", "3.0"
  StoreParameter "w1", "5.500851286658471"
  StoreParameter "l1", "8.465955534928272"
  StoreParameter "w2", "3.2387647210099706"
  StoreParameter "l2", "33.489821599103735"
  StoreParameter "fmin", "1.0"
  StoreParameter "fmax", "2.2"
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
  s = s & ".TanDFreq ""1.5""" & vbLf
  s = s & ".TanDGiven ""True""" & vbLf
  s = s & ".TanDModel ""ConstTanD""" & vbLf
  s = s & ".Colour ""0.3"",""0.6"",""0.3""" & vbLf
  s = s & ".Transparency ""50""" & vbLf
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
  s = s & ".Name ""Sub""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""FR4""" & vbLf
  s = s & ".Xrange ""-B/2"", ""B/2""" & vbLf
  s = s & ".Yrange ""0"", ""Lb""" & vbLf
  s = s & ".Zrange ""0"", ""h""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "board", s
  s = ""
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Top""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""-B/2"", ""B/2""" & vbLf
  s = s & ".Yrange ""0"", ""Lb""" & vbLf
  s = s & ".Zrange ""h"", ""h+tcu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Extrude" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Taper""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Mode ""Pointlist""" & vbLf
  s = s & ".Height ""tcu""" & vbLf
  s = s & ".Twist ""0""" & vbLf
  s = s & ".Taper ""0""" & vbLf
  s = s & ".Origin ""0"", ""0"", ""h""" & vbLf
  s = s & ".Uvector ""1"", ""0"", ""0""" & vbLf
  s = s & ".Vvector ""0"", ""1"", ""0""" & vbLf
  s = s & ".Point ""0.2648"", ""60.0000""" & vbLf
  s = s & ".LineTo ""0.2665"", ""62.7645""" & vbLf
  s = s & ".LineTo ""0.2685"", ""65.5290""" & vbLf
  s = s & ".LineTo ""0.2708"", ""68.2935""" & vbLf
  s = s & ".LineTo ""0.2734"", ""71.0580""" & vbLf
  s = s & ".LineTo ""0.2765"", ""73.8225""" & vbLf
  s = s & ".LineTo ""0.2800"", ""76.5869""" & vbLf
  s = s & ".LineTo ""0.2842"", ""79.3514""" & vbLf
  s = s & ".LineTo ""0.2890"", ""82.1159""" & vbLf
  s = s & ".LineTo ""0.2946"", ""84.8804""" & vbLf
  s = s & ".LineTo ""0.3011"", ""87.6449""" & vbLf
  s = s & ".LineTo ""0.3086"", ""90.4094""" & vbLf
  s = s & ".LineTo ""0.3174"", ""93.1739""" & vbLf
  s = s & ".LineTo ""0.3276"", ""95.9384""" & vbLf
  s = s & ".LineTo ""0.3395"", ""98.7029""" & vbLf
  s = s & ".LineTo ""0.3533"", ""101.4674""" & vbLf
  s = s & ".LineTo ""0.3693"", ""104.2319""" & vbLf
  s = s & ".LineTo ""0.3880"", ""106.9964""" & vbLf
  s = s & ".LineTo ""0.4096"", ""109.7608""" & vbLf
  s = s & ".LineTo ""0.4348"", ""112.5253""" & vbLf
  s = s & ".LineTo ""0.4641"", ""115.2898""" & vbLf
  s = s & ".LineTo ""0.4981"", ""118.0543""" & vbLf
  s = s & ".LineTo ""0.5376"", ""120.8188""" & vbLf
  s = s & ".LineTo ""0.5836"", ""123.5833""" & vbLf
  s = s & ".LineTo ""0.6370"", ""126.3478""" & vbLf
  s = s & ".LineTo ""0.6990"", ""129.1123""" & vbLf
  s = s & ".LineTo ""0.7712"", ""131.8768""" & vbLf
  s = s & ".LineTo ""0.8550"", ""134.6413""" & vbLf
  s = s & ".LineTo ""0.9525"", ""137.4058""" & vbLf
  s = s & ".LineTo ""1.0658"", ""140.1703""" & vbLf
  s = s & ".LineTo ""1.1974"", ""142.9347""" & vbLf
  s = s & ".LineTo ""1.3504"", ""145.6992""" & vbLf
  s = s & ".LineTo ""1.5283"", ""148.4637""" & vbLf
  s = s & ".LineTo ""1.7350"", ""151.2282""" & vbLf
  s = s & ".LineTo ""1.9753"", ""153.9927""" & vbLf
  s = s & ".LineTo ""2.2545"", ""156.7572""" & vbLf
  s = s & ".LineTo ""2.5791"", ""159.5217""" & vbLf
  s = s & ".LineTo ""2.9564"", ""162.2862""" & vbLf
  s = s & ".LineTo ""3.3948"", ""165.0507""" & vbLf
  s = s & ".LineTo ""3.9045"", ""167.8152""" & vbLf
  s = s & ".LineTo ""4.4968"", ""170.5797""" & vbLf
  s = s & ".LineTo ""5.1853"", ""173.3442""" & vbLf
  s = s & ".LineTo ""5.9854"", ""176.1086""" & vbLf
  s = s & ".LineTo ""6.9155"", ""178.8731""" & vbLf
  s = s & ".LineTo ""7.9965"", ""181.6376""" & vbLf
  s = s & ".LineTo ""9.2529"", ""184.4021""" & vbLf
  s = s & ".LineTo ""10.7132"", ""187.1666""" & vbLf
  s = s & ".LineTo ""12.4105"", ""189.9311""" & vbLf
  s = s & ".LineTo ""14.3832"", ""192.6956""" & vbLf
  s = s & ".LineTo ""16.6761"", ""195.4601""" & vbLf
  s = s & ".LineTo ""19.3411"", ""198.2246""" & vbLf
  s = s & ".LineTo ""22.4386"", ""200.9891""" & vbLf
  s = s & ".LineTo ""26.0388"", ""203.7536""" & vbLf
  s = s & ".LineTo ""30.2232"", ""206.5181""" & vbLf
  s = s & ".LineTo ""35.0867"", ""209.2825""" & vbLf
  s = s & ".LineTo ""40.7394"", ""212.0470""" & vbLf
  s = s & ".LineTo ""47.3095"", ""214.8115""" & vbLf
  s = s & ".LineTo ""54.9459"", ""217.5760""" & vbLf
  s = s & ".LineTo ""63.8215"", ""220.3405""" & vbLf
  s = s & ".LineTo ""74.1375"", ""223.1050""" & vbLf
  s = s & ".LineTo ""76.1375"", ""224.1050""" & vbLf
  s = s & ".LineTo ""-76.1375"", ""224.1050""" & vbLf
  s = s & ".LineTo ""-74.1375"", ""223.1050""" & vbLf
  s = s & ".LineTo ""-63.8215"", ""220.3405""" & vbLf
  s = s & ".LineTo ""-54.9459"", ""217.5760""" & vbLf
  s = s & ".LineTo ""-47.3095"", ""214.8115""" & vbLf
  s = s & ".LineTo ""-40.7394"", ""212.0470""" & vbLf
  s = s & ".LineTo ""-35.0867"", ""209.2825""" & vbLf
  s = s & ".LineTo ""-30.2232"", ""206.5181""" & vbLf
  s = s & ".LineTo ""-26.0388"", ""203.7536""" & vbLf
  s = s & ".LineTo ""-22.4386"", ""200.9891""" & vbLf
  s = s & ".LineTo ""-19.3411"", ""198.2246""" & vbLf
  s = s & ".LineTo ""-16.6761"", ""195.4601""" & vbLf
  s = s & ".LineTo ""-14.3832"", ""192.6956""" & vbLf
  s = s & ".LineTo ""-12.4105"", ""189.9311""" & vbLf
  s = s & ".LineTo ""-10.7132"", ""187.1666""" & vbLf
  s = s & ".LineTo ""-9.2529"", ""184.4021""" & vbLf
  s = s & ".LineTo ""-7.9965"", ""181.6376""" & vbLf
  s = s & ".LineTo ""-6.9155"", ""178.8731""" & vbLf
  s = s & ".LineTo ""-5.9854"", ""176.1086""" & vbLf
  s = s & ".LineTo ""-5.1853"", ""173.3442""" & vbLf
  s = s & ".LineTo ""-4.4968"", ""170.5797""" & vbLf
  s = s & ".LineTo ""-3.9045"", ""167.8152""" & vbLf
  s = s & ".LineTo ""-3.3948"", ""165.0507""" & vbLf
  s = s & ".LineTo ""-2.9564"", ""162.2862""" & vbLf
  s = s & ".LineTo ""-2.5791"", ""159.5217""" & vbLf
  s = s & ".LineTo ""-2.2545"", ""156.7572""" & vbLf
  s = s & ".LineTo ""-1.9753"", ""153.9927""" & vbLf
  s = s & ".LineTo ""-1.7350"", ""151.2282""" & vbLf
  s = s & ".LineTo ""-1.5283"", ""148.4637""" & vbLf
  s = s & ".LineTo ""-1.3504"", ""145.6992""" & vbLf
  s = s & ".LineTo ""-1.1974"", ""142.9347""" & vbLf
  s = s & ".LineTo ""-1.0658"", ""140.1703""" & vbLf
  s = s & ".LineTo ""-0.9525"", ""137.4058""" & vbLf
  s = s & ".LineTo ""-0.8550"", ""134.6413""" & vbLf
  s = s & ".LineTo ""-0.7712"", ""131.8768""" & vbLf
  s = s & ".LineTo ""-0.6990"", ""129.1123""" & vbLf
  s = s & ".LineTo ""-0.6370"", ""126.3478""" & vbLf
  s = s & ".LineTo ""-0.5836"", ""123.5833""" & vbLf
  s = s & ".LineTo ""-0.5376"", ""120.8188""" & vbLf
  s = s & ".LineTo ""-0.4981"", ""118.0543""" & vbLf
  s = s & ".LineTo ""-0.4641"", ""115.2898""" & vbLf
  s = s & ".LineTo ""-0.4348"", ""112.5253""" & vbLf
  s = s & ".LineTo ""-0.4096"", ""109.7608""" & vbLf
  s = s & ".LineTo ""-0.3880"", ""106.9964""" & vbLf
  s = s & ".LineTo ""-0.3693"", ""104.2319""" & vbLf
  s = s & ".LineTo ""-0.3533"", ""101.4674""" & vbLf
  s = s & ".LineTo ""-0.3395"", ""98.7029""" & vbLf
  s = s & ".LineTo ""-0.3276"", ""95.9384""" & vbLf
  s = s & ".LineTo ""-0.3174"", ""93.1739""" & vbLf
  s = s & ".LineTo ""-0.3086"", ""90.4094""" & vbLf
  s = s & ".LineTo ""-0.3011"", ""87.6449""" & vbLf
  s = s & ".LineTo ""-0.2946"", ""84.8804""" & vbLf
  s = s & ".LineTo ""-0.2890"", ""82.1159""" & vbLf
  s = s & ".LineTo ""-0.2842"", ""79.3514""" & vbLf
  s = s & ".LineTo ""-0.2800"", ""76.5869""" & vbLf
  s = s & ".LineTo ""-0.2765"", ""73.8225""" & vbLf
  s = s & ".LineTo ""-0.2734"", ""71.0580""" & vbLf
  s = s & ".LineTo ""-0.2708"", ""68.2935""" & vbLf
  s = s & ".LineTo ""-0.2685"", ""65.5290""" & vbLf
  s = s & ".LineTo ""-0.2665"", ""62.7645""" & vbLf
  s = s & ".LineTo ""-0.2648"", ""60.0000""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""SlotLine""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""-s/2"", ""s/2""" & vbLf
  s = s & ".Yrange ""yc"", ""y0+0.01""" & vbLf
  s = s & ".Zrange ""h"", ""h+tcu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Cylinder" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Cav""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".OuterRadius ""Rc""" & vbLf
  s = s & ".InnerRadius ""0""" & vbLf
  s = s & ".Axis ""z""" & vbLf
  s = s & ".Zrange ""h"", ""h+tcu""" & vbLf
  s = s & ".Xcenter ""0""" & vbLf
  s = s & ".Ycenter ""yc""" & vbLf
  s = s & ".Segments ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Subtract ""ant:Top"", ""ant:Taper""" & vbLf
  s = s & "Solid.Subtract ""ant:Top"", ""ant:SlotLine""" & vbLf
  s = s & "Solid.Subtract ""ant:Top"", ""ant:Cav""" & vbLf
  AddToHistory "top metal", s
  s = ""
  s = s & "With Extrude" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Line""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Mode ""Pointlist""" & vbLf
  s = s & ".Height ""tcu""" & vbLf
  s = s & ".Twist ""0""" & vbLf
  s = s & ".Taper ""0""" & vbLf
  s = s & ".Origin ""0"", ""0"", ""-tcu""" & vbLf
  s = s & ".Uvector ""1"", ""0"", ""0""" & vbLf
  s = s & ".Vvector ""0"", ""1"", ""0""" & vbLf
  s = s & ".Point ""-26.4250"", ""44.9558""" & vbLf
  s = s & ".LineTo ""-23.5750"", ""44.9558""" & vbLf
  s = s & ".LineTo ""-23.5750"", ""52.1127""" & vbLf
  s = s & ".LineTo ""7.1537"", ""52.1127""" & vbLf
  s = s & ".LineTo ""7.1537"", ""54.9627""" & vbLf
  s = s & ".LineTo ""-23.8600"", ""54.9627""" & vbLf
  s = s & ".LineTo ""-26.4250"", ""52.3977""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Extrude" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""Stub""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Mode ""Pointlist""" & vbLf
  s = s & ".Height ""tcu""" & vbLf
  s = s & ".Twist ""0""" & vbLf
  s = s & ".Taper ""0""" & vbLf
  s = s & ".Origin ""0"", ""0"", ""-tcu""" & vbLf
  s = s & ".Uvector ""1"", ""0"", ""0""" & vbLf
  s = s & ".Vvector ""0"", ""1"", ""0""" & vbLf
  s = s & ".Point ""7.1437"", ""53.5377""" & vbLf
  s = s & ".LineTo ""15.4102"", ""43.5124""" & vbLf
  s = s & ".LineTo ""16.1240"", ""44.1456""" & vbLf
  s = s & ".LineTo ""16.7894"", ""44.8296""" & vbLf
  s = s & ".LineTo ""17.4027"", ""45.5605""" & vbLf
  s = s & ".LineTo ""17.9608"", ""46.3346""" & vbLf
  s = s & ".LineTo ""18.4605"", ""47.1475""" & vbLf
  s = s & ".LineTo ""18.8991"", ""47.9949""" & vbLf
  s = s & ".LineTo ""19.2744"", ""48.8722""" & vbLf
  s = s & ".LineTo ""19.5842"", ""49.7747""" & vbLf
  s = s & ".LineTo ""19.8270"", ""50.6976""" & vbLf
  s = s & ".LineTo ""20.0013"", ""51.6357""" & vbLf
  s = s & ".LineTo ""20.1062"", ""52.5841""" & vbLf
  s = s & ".LineTo ""20.1413"", ""53.5377""" & vbLf
  s = s & ".LineTo ""20.1062"", ""54.4913""" & vbLf
  s = s & ".LineTo ""20.0013"", ""55.4397""" & vbLf
  s = s & ".LineTo ""19.8270"", ""56.3778""" & vbLf
  s = s & ".LineTo ""19.5842"", ""57.3007""" & vbLf
  s = s & ".LineTo ""19.2744"", ""58.2032""" & vbLf
  s = s & ".LineTo ""18.8991"", ""59.0805""" & vbLf
  s = s & ".LineTo ""18.4605"", ""59.9279""" & vbLf
  s = s & ".LineTo ""17.9608"", ""60.7408""" & vbLf
  s = s & ".LineTo ""17.4027"", ""61.5149""" & vbLf
  s = s & ".LineTo ""16.7894"", ""62.2458""" & vbLf
  s = s & ".LineTo ""16.1240"", ""62.9298""" & vbLf
  s = s & ".LineTo ""15.4102"", ""63.5630""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ant:Line"", ""ant:Stub""" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""L0""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""-26.4250"", ""-23.5750""" & vbLf
  s = s & ".Yrange ""0.0000"", ""3.0000""" & vbLf
  s = s & ".Zrange ""-tcu"", ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""S2""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""-26.6194"", ""-23.3806""" & vbLf
  s = s & ".Yrange ""3.0000"", ""36.4898""" & vbLf
  s = s & ".Zrange ""-tcu"", ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Brick" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""S1""" & vbLf
  s = s & ".Component ""ant""" & vbLf
  s = s & ".Material ""Cu""" & vbLf
  s = s & ".Xrange ""-27.7504"", ""-22.2496""" & vbLf
  s = s & ".Yrange ""36.4898"", ""44.9558""" & vbLf
  s = s & ".Zrange ""-tcu"", ""0""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "Solid.Add ""ant:Line"", ""ant:L0""" & vbLf
  s = s & "Solid.Add ""ant:Line"", ""ant:S2""" & vbLf
  s = s & "Solid.Add ""ant:Line"", ""ant:S1""" & vbLf
  AddToHistory "feed", s
  s = ""
  s = s & "With Boundary" & vbLf
  s = s & ".Xmin ""expanded open""" & vbLf
  s = s & ".Xmax ""expanded open""" & vbLf
  s = s & ".Ymin ""open""" & vbLf
  s = s & ".Ymax ""expanded open""" & vbLf
  s = s & ".Zmin ""expanded open""" & vbLf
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
  s = s & ".Label ""line""" & vbLf
  s = s & ".NumberOfModes ""1""" & vbLf
  s = s & ".AdjustPolarization ""False""" & vbLf
  s = s & ".PolarizationAngle ""0.0""" & vbLf
  s = s & ".ReferencePlaneDistance ""0""" & vbLf
  s = s & ".Coordinates ""Free""" & vbLf
  s = s & ".Orientation ""ymin""" & vbLf
  s = s & ".PortOnBound ""True""" & vbLf
  s = s & ".ClipPickedPortToBound ""False""" & vbLf
  s = s & ".Xrange ""xl-3*w-3*h"", ""xl+3*w+3*h""" & vbLf
  s = s & ".Yrange ""0"", ""0""" & vbLf
  s = s & ".Zrange ""-tcu-5*h"", ""h+tcu""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "port", s
  s = ""
  s = s & "Solver.FrequencyRange ""fmin"", ""fmax""" & vbLf
  AddToHistory "frequency", s
  s = ""
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1250""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.25""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1312""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.3125""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1400""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.4""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1500""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.5""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1600""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.6""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1688""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.6875""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  s = s & "With Monitor" & vbLf
  s = s & ".Reset" & vbLf
  s = s & ".Name ""ff1750""" & vbLf
  s = s & ".Domain ""Frequency""" & vbLf
  s = s & ".FieldType ""Farfield""" & vbLf
  s = s & ".MonitorValue ""1.75""" & vbLf
  s = s & ".ExportFarfieldSource ""False""" & vbLf
  s = s & ".UseSubvolume ""False""" & vbLf
  s = s & ".Create" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "farfield monitors", s
  s = ""
  s = s & "With Mesh" & vbLf
  s = s & ".MeshType ""Tetrahedral""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshSettings" & vbLf
  s = s & ".SetMeshType ""Tet""" & vbLf
  s = s & ".Set ""Version"", 1%" & vbLf
  s = s & ".Set ""StepsPerWaveNear"", ""10""" & vbLf
  s = s & ".Set ""StepsPerWaveFar"", ""10""" & vbLf
  s = s & ".Set ""StepsPerBoxNear"", ""18""" & vbLf
  s = s & ".Set ""StepsPerBoxFar"", ""1""" & vbLf
  s = s & ".Set ""VolMeshGradation"", ""1.5""" & vbLf
  s = s & ".Set ""SrfMeshGradation"", ""1.5""" & vbLf
  s = s & "End With" & vbLf
  s = s & "With MeshAdaption3D" & vbLf
  s = s & ".SetType ""HighFrequencyTet""" & vbLf
  s = s & ".SetAdaptionStrategy ""Energy""" & vbLf
  s = s & ".MinPasses ""6""" & vbLf
  s = s & ".MaxPasses ""25""" & vbLf
  s = s & ".MaxDeltaS ""0.002""" & vbLf
  s = s & ".NumberOfDeltaSChecks ""1""" & vbLf
  s = s & ".MultiFrequencyRefinement ""True""" & vbLf
  s = s & "End With" & vbLf
  s = s & "ChangeSolverType ""HF Frequency Domain""" & vbLf
  s = s & "With FDSolver" & vbLf
  s = s & ".SetMethod ""Tetrahedral"", ""General purpose""" & vbLf
  s = s & ".Stimulation ""All"", ""1""" & vbLf
  s = s & ".MeshAdaptionTet ""True""" & vbLf
  s = s & ".AutoNormImpedance ""True""" & vbLf
  s = s & ".NormingImpedance ""50""" & vbLf
  s = s & ".AddMonitorSamples ""True""" & vbLf
  s = s & ".ExtrudeOpenBC ""True""" & vbLf
  s = s & ".ResetSampleIntervals ""all""" & vbLf
  s = s & ".AddSampleInterval ""1.365"", ""1.635"", ""3"", ""Equidistant"", ""True""" & vbLf
  s = s & ".AddSampleInterval """", """", """", ""Automatic"", ""False""" & vbLf
  s = s & ".SetNumberOfResultDataSamples ""1001""" & vbLf
  s = s & "End With" & vbLf
  AddToHistory "mesh and solver", s
  Dim nS As Long, msg As String, v As Double
  nS = Solid.GetNumberOfShapes
  msg = ""
  If nS <> 3 Then msg = msg & "solids: " & nS & " (expected 3); "
  If msg <> "" Then MsgBox "Model check FAILED: " & msg, vbExclamation
  Plot.ZoomToStructure
End Sub
