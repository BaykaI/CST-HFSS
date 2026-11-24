' Антенна Вивальди L-диапазона, вариант 20 (FR4 160 x 223 мм, 1,2-1,81 ГГц при K_стU <= 1,7).
' Строит модель с нуля: параметры, материалы, геометрия, порт, границы, монитор ДН, сетка и решатель FD.
' Запуск: CST Studio Suite 2024/2026, новый проект MWS -> Macros -> Run Macro (или Home -> Macros -> Load VBA Macro).
' Размеры в мм. Геометрия раскрыва задана точками экспоненты x(u) = c1*exp(R*u) + c2 по итоговым параметрам.
Option Explicit

Sub Main ()
  Dim hs As String

  ' --- параметры ---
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

  ' --- units ---
  hs = ""
  hs = hs & "With Units" & vbLf
  hs = hs & ".Geometry ""mm""" & vbLf
  hs = hs & ".Frequency ""GHz""" & vbLf
  hs = hs & ".Time ""ns""" & vbLf
  hs = hs & "End With" & vbLf
  AddToHistory "units", hs

  ' --- materials ---
  hs = ""
  hs = hs & "With Material" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""FR4""" & vbLf
  hs = hs & ".Type ""Normal""" & vbLf
  hs = hs & ".Epsilon ""eps""" & vbLf
  hs = hs & ".Mue ""1""" & vbLf
  hs = hs & ".TanD ""tand""" & vbLf
  hs = hs & ".TanDFreq ""1.5""" & vbLf
  hs = hs & ".TanDGiven ""True""" & vbLf
  hs = hs & ".TanDModel ""ConstTanD""" & vbLf
  hs = hs & ".Colour ""0.3"",""0.6"",""0.3""" & vbLf
  hs = hs & ".Transparency ""50""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Material" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""Cu""" & vbLf
  hs = hs & ".Type ""Lossy metal""" & vbLf
  hs = hs & ".Sigma ""5.8e7""" & vbLf
  hs = hs & ".Mue ""1""" & vbLf
  hs = hs & ".Rho ""8930""" & vbLf
  hs = hs & ".Colour ""1"",""0.6"",""0.2""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  AddToHistory "materials", hs

  ' --- board ---
  hs = ""
  hs = hs & "With Brick" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""Sub""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""FR4""" & vbLf
  hs = hs & ".Xrange ""-B/2"", ""B/2""" & vbLf
  hs = hs & ".Yrange ""0"", ""Lb""" & vbLf
  hs = hs & ".Zrange ""0"", ""h""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  AddToHistory "board", hs

  ' --- top metal ---
  hs = ""
  hs = hs & "With Brick" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""Top""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Xrange ""-B/2"", ""B/2""" & vbLf
  hs = hs & ".Yrange ""0"", ""Lb""" & vbLf
  hs = hs & ".Zrange ""h"", ""h+tcu""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Extrude" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""Taper""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Mode ""Pointlist""" & vbLf
  hs = hs & ".Height ""tcu""" & vbLf
  hs = hs & ".Twist ""0""" & vbLf
  hs = hs & ".Taper ""0""" & vbLf
  hs = hs & ".Origin ""0"", ""0"", ""h""" & vbLf
  hs = hs & ".Uvector ""1"", ""0"", ""0""" & vbLf
  hs = hs & ".Vvector ""0"", ""1"", ""0""" & vbLf
  hs = hs & ".Point ""0.2648"", ""60.0000""" & vbLf
  hs = hs & ".LineTo ""0.2665"", ""62.7645""" & vbLf
  hs = hs & ".LineTo ""0.2685"", ""65.5290""" & vbLf
  hs = hs & ".LineTo ""0.2708"", ""68.2935""" & vbLf
  hs = hs & ".LineTo ""0.2734"", ""71.0580""" & vbLf
  hs = hs & ".LineTo ""0.2765"", ""73.8225""" & vbLf
  hs = hs & ".LineTo ""0.2800"", ""76.5869""" & vbLf
  hs = hs & ".LineTo ""0.2842"", ""79.3514""" & vbLf
  hs = hs & ".LineTo ""0.2890"", ""82.1159""" & vbLf
  hs = hs & ".LineTo ""0.2946"", ""84.8804""" & vbLf
  hs = hs & ".LineTo ""0.3011"", ""87.6449""" & vbLf
  hs = hs & ".LineTo ""0.3086"", ""90.4094""" & vbLf
  hs = hs & ".LineTo ""0.3174"", ""93.1739""" & vbLf
  hs = hs & ".LineTo ""0.3276"", ""95.9384""" & vbLf
  hs = hs & ".LineTo ""0.3395"", ""98.7029""" & vbLf
  hs = hs & ".LineTo ""0.3533"", ""101.4674""" & vbLf
  hs = hs & ".LineTo ""0.3693"", ""104.2319""" & vbLf
  hs = hs & ".LineTo ""0.3880"", ""106.9964""" & vbLf
  hs = hs & ".LineTo ""0.4096"", ""109.7608""" & vbLf
  hs = hs & ".LineTo ""0.4348"", ""112.5253""" & vbLf
  hs = hs & ".LineTo ""0.4641"", ""115.2898""" & vbLf
  hs = hs & ".LineTo ""0.4981"", ""118.0543""" & vbLf
  hs = hs & ".LineTo ""0.5376"", ""120.8188""" & vbLf
  hs = hs & ".LineTo ""0.5836"", ""123.5833""" & vbLf
  hs = hs & ".LineTo ""0.6370"", ""126.3478""" & vbLf
  hs = hs & ".LineTo ""0.6990"", ""129.1123""" & vbLf
  hs = hs & ".LineTo ""0.7712"", ""131.8768""" & vbLf
  hs = hs & ".LineTo ""0.8550"", ""134.6413""" & vbLf
  hs = hs & ".LineTo ""0.9525"", ""137.4058""" & vbLf
  hs = hs & ".LineTo ""1.0658"", ""140.1703""" & vbLf
  hs = hs & ".LineTo ""1.1974"", ""142.9347""" & vbLf
  hs = hs & ".LineTo ""1.3504"", ""145.6992""" & vbLf
  hs = hs & ".LineTo ""1.5283"", ""148.4637""" & vbLf
  hs = hs & ".LineTo ""1.7350"", ""151.2282""" & vbLf
  hs = hs & ".LineTo ""1.9753"", ""153.9927""" & vbLf
  hs = hs & ".LineTo ""2.2545"", ""156.7572""" & vbLf
  hs = hs & ".LineTo ""2.5791"", ""159.5217""" & vbLf
  hs = hs & ".LineTo ""2.9564"", ""162.2862""" & vbLf
  hs = hs & ".LineTo ""3.3948"", ""165.0507""" & vbLf
  hs = hs & ".LineTo ""3.9045"", ""167.8152""" & vbLf
  hs = hs & ".LineTo ""4.4968"", ""170.5797""" & vbLf
  hs = hs & ".LineTo ""5.1853"", ""173.3442""" & vbLf
  hs = hs & ".LineTo ""5.9854"", ""176.1086""" & vbLf
  hs = hs & ".LineTo ""6.9155"", ""178.8731""" & vbLf
  hs = hs & ".LineTo ""7.9965"", ""181.6376""" & vbLf
  hs = hs & ".LineTo ""9.2529"", ""184.4021""" & vbLf
  hs = hs & ".LineTo ""10.7132"", ""187.1666""" & vbLf
  hs = hs & ".LineTo ""12.4105"", ""189.9311""" & vbLf
  hs = hs & ".LineTo ""14.3832"", ""192.6956""" & vbLf
  hs = hs & ".LineTo ""16.6761"", ""195.4601""" & vbLf
  hs = hs & ".LineTo ""19.3411"", ""198.2246""" & vbLf
  hs = hs & ".LineTo ""22.4386"", ""200.9891""" & vbLf
  hs = hs & ".LineTo ""26.0388"", ""203.7536""" & vbLf
  hs = hs & ".LineTo ""30.2232"", ""206.5181""" & vbLf
  hs = hs & ".LineTo ""35.0867"", ""209.2825""" & vbLf
  hs = hs & ".LineTo ""40.7394"", ""212.0470""" & vbLf
  hs = hs & ".LineTo ""47.3095"", ""214.8115""" & vbLf
  hs = hs & ".LineTo ""54.9459"", ""217.5760""" & vbLf
  hs = hs & ".LineTo ""63.8215"", ""220.3405""" & vbLf
  hs = hs & ".LineTo ""74.1375"", ""223.1050""" & vbLf
  hs = hs & ".LineTo ""76.1375"", ""224.1050""" & vbLf
  hs = hs & ".LineTo ""-76.1375"", ""224.1050""" & vbLf
  hs = hs & ".LineTo ""-74.1375"", ""223.1050""" & vbLf
  hs = hs & ".LineTo ""-63.8215"", ""220.3405""" & vbLf
  hs = hs & ".LineTo ""-54.9459"", ""217.5760""" & vbLf
  hs = hs & ".LineTo ""-47.3095"", ""214.8115""" & vbLf
  hs = hs & ".LineTo ""-40.7394"", ""212.0470""" & vbLf
  hs = hs & ".LineTo ""-35.0867"", ""209.2825""" & vbLf
  hs = hs & ".LineTo ""-30.2232"", ""206.5181""" & vbLf
  hs = hs & ".LineTo ""-26.0388"", ""203.7536""" & vbLf
  hs = hs & ".LineTo ""-22.4386"", ""200.9891""" & vbLf
  hs = hs & ".LineTo ""-19.3411"", ""198.2246""" & vbLf
  hs = hs & ".LineTo ""-16.6761"", ""195.4601""" & vbLf
  hs = hs & ".LineTo ""-14.3832"", ""192.6956""" & vbLf
  hs = hs & ".LineTo ""-12.4105"", ""189.9311""" & vbLf
  hs = hs & ".LineTo ""-10.7132"", ""187.1666""" & vbLf
  hs = hs & ".LineTo ""-9.2529"", ""184.4021""" & vbLf
  hs = hs & ".LineTo ""-7.9965"", ""181.6376""" & vbLf
  hs = hs & ".LineTo ""-6.9155"", ""178.8731""" & vbLf
  hs = hs & ".LineTo ""-5.9854"", ""176.1086""" & vbLf
  hs = hs & ".LineTo ""-5.1853"", ""173.3442""" & vbLf
  hs = hs & ".LineTo ""-4.4968"", ""170.5797""" & vbLf
  hs = hs & ".LineTo ""-3.9045"", ""167.8152""" & vbLf
  hs = hs & ".LineTo ""-3.3948"", ""165.0507""" & vbLf
  hs = hs & ".LineTo ""-2.9564"", ""162.2862""" & vbLf
  hs = hs & ".LineTo ""-2.5791"", ""159.5217""" & vbLf
  hs = hs & ".LineTo ""-2.2545"", ""156.7572""" & vbLf
  hs = hs & ".LineTo ""-1.9753"", ""153.9927""" & vbLf
  hs = hs & ".LineTo ""-1.7350"", ""151.2282""" & vbLf
  hs = hs & ".LineTo ""-1.5283"", ""148.4637""" & vbLf
  hs = hs & ".LineTo ""-1.3504"", ""145.6992""" & vbLf
  hs = hs & ".LineTo ""-1.1974"", ""142.9347""" & vbLf
  hs = hs & ".LineTo ""-1.0658"", ""140.1703""" & vbLf
  hs = hs & ".LineTo ""-0.9525"", ""137.4058""" & vbLf
  hs = hs & ".LineTo ""-0.8550"", ""134.6413""" & vbLf
  hs = hs & ".LineTo ""-0.7712"", ""131.8768""" & vbLf
  hs = hs & ".LineTo ""-0.6990"", ""129.1123""" & vbLf
  hs = hs & ".LineTo ""-0.6370"", ""126.3478""" & vbLf
  hs = hs & ".LineTo ""-0.5836"", ""123.5833""" & vbLf
  hs = hs & ".LineTo ""-0.5376"", ""120.8188""" & vbLf
  hs = hs & ".LineTo ""-0.4981"", ""118.0543""" & vbLf
  hs = hs & ".LineTo ""-0.4641"", ""115.2898""" & vbLf
  hs = hs & ".LineTo ""-0.4348"", ""112.5253""" & vbLf
  hs = hs & ".LineTo ""-0.4096"", ""109.7608""" & vbLf
  hs = hs & ".LineTo ""-0.3880"", ""106.9964""" & vbLf
  hs = hs & ".LineTo ""-0.3693"", ""104.2319""" & vbLf
  hs = hs & ".LineTo ""-0.3533"", ""101.4674""" & vbLf
  hs = hs & ".LineTo ""-0.3395"", ""98.7029""" & vbLf
  hs = hs & ".LineTo ""-0.3276"", ""95.9384""" & vbLf
  hs = hs & ".LineTo ""-0.3174"", ""93.1739""" & vbLf
  hs = hs & ".LineTo ""-0.3086"", ""90.4094""" & vbLf
  hs = hs & ".LineTo ""-0.3011"", ""87.6449""" & vbLf
  hs = hs & ".LineTo ""-0.2946"", ""84.8804""" & vbLf
  hs = hs & ".LineTo ""-0.2890"", ""82.1159""" & vbLf
  hs = hs & ".LineTo ""-0.2842"", ""79.3514""" & vbLf
  hs = hs & ".LineTo ""-0.2800"", ""76.5869""" & vbLf
  hs = hs & ".LineTo ""-0.2765"", ""73.8225""" & vbLf
  hs = hs & ".LineTo ""-0.2734"", ""71.0580""" & vbLf
  hs = hs & ".LineTo ""-0.2708"", ""68.2935""" & vbLf
  hs = hs & ".LineTo ""-0.2685"", ""65.5290""" & vbLf
  hs = hs & ".LineTo ""-0.2665"", ""62.7645""" & vbLf
  hs = hs & ".LineTo ""-0.2648"", ""60.0000""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Brick" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""SlotLine""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Xrange ""-s/2"", ""s/2""" & vbLf
  hs = hs & ".Yrange ""yc"", ""y0+0.01""" & vbLf
  hs = hs & ".Zrange ""h"", ""h+tcu""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Cylinder" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""Cav""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".OuterRadius ""Rc""" & vbLf
  hs = hs & ".InnerRadius ""0""" & vbLf
  hs = hs & ".Axis ""z""" & vbLf
  hs = hs & ".Zrange ""h"", ""h+tcu""" & vbLf
  hs = hs & ".Xcenter ""0""" & vbLf
  hs = hs & ".Ycenter ""yc""" & vbLf
  hs = hs & ".Segments ""0""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "Solid.Subtract ""ant:Top"", ""ant:Taper""" & vbLf
  hs = hs & "Solid.Subtract ""ant:Top"", ""ant:SlotLine""" & vbLf
  hs = hs & "Solid.Subtract ""ant:Top"", ""ant:Cav""" & vbLf
  AddToHistory "top metal", hs

  ' --- feed ---
  hs = ""
  hs = hs & "With Extrude" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""Line""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Mode ""Pointlist""" & vbLf
  hs = hs & ".Height ""tcu""" & vbLf
  hs = hs & ".Twist ""0""" & vbLf
  hs = hs & ".Taper ""0""" & vbLf
  hs = hs & ".Origin ""0"", ""0"", ""-tcu""" & vbLf
  hs = hs & ".Uvector ""1"", ""0"", ""0""" & vbLf
  hs = hs & ".Vvector ""0"", ""1"", ""0""" & vbLf
  hs = hs & ".Point ""-26.4250"", ""44.9558""" & vbLf
  hs = hs & ".LineTo ""-23.5750"", ""44.9558""" & vbLf
  hs = hs & ".LineTo ""-23.5750"", ""52.1127""" & vbLf
  hs = hs & ".LineTo ""7.1537"", ""52.1127""" & vbLf
  hs = hs & ".LineTo ""7.1537"", ""54.9627""" & vbLf
  hs = hs & ".LineTo ""-23.8600"", ""54.9627""" & vbLf
  hs = hs & ".LineTo ""-26.4250"", ""52.3977""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Extrude" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""Stub""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Mode ""Pointlist""" & vbLf
  hs = hs & ".Height ""tcu""" & vbLf
  hs = hs & ".Twist ""0""" & vbLf
  hs = hs & ".Taper ""0""" & vbLf
  hs = hs & ".Origin ""0"", ""0"", ""-tcu""" & vbLf
  hs = hs & ".Uvector ""1"", ""0"", ""0""" & vbLf
  hs = hs & ".Vvector ""0"", ""1"", ""0""" & vbLf
  hs = hs & ".Point ""7.1437"", ""53.5377""" & vbLf
  hs = hs & ".LineTo ""15.4102"", ""43.5124""" & vbLf
  hs = hs & ".LineTo ""16.1240"", ""44.1456""" & vbLf
  hs = hs & ".LineTo ""16.7894"", ""44.8296""" & vbLf
  hs = hs & ".LineTo ""17.4027"", ""45.5605""" & vbLf
  hs = hs & ".LineTo ""17.9608"", ""46.3346""" & vbLf
  hs = hs & ".LineTo ""18.4605"", ""47.1475""" & vbLf
  hs = hs & ".LineTo ""18.8991"", ""47.9949""" & vbLf
  hs = hs & ".LineTo ""19.2744"", ""48.8722""" & vbLf
  hs = hs & ".LineTo ""19.5842"", ""49.7747""" & vbLf
  hs = hs & ".LineTo ""19.8270"", ""50.6976""" & vbLf
  hs = hs & ".LineTo ""20.0013"", ""51.6357""" & vbLf
  hs = hs & ".LineTo ""20.1062"", ""52.5841""" & vbLf
  hs = hs & ".LineTo ""20.1413"", ""53.5377""" & vbLf
  hs = hs & ".LineTo ""20.1062"", ""54.4913""" & vbLf
  hs = hs & ".LineTo ""20.0013"", ""55.4397""" & vbLf
  hs = hs & ".LineTo ""19.8270"", ""56.3778""" & vbLf
  hs = hs & ".LineTo ""19.5842"", ""57.3007""" & vbLf
  hs = hs & ".LineTo ""19.2744"", ""58.2032""" & vbLf
  hs = hs & ".LineTo ""18.8991"", ""59.0805""" & vbLf
  hs = hs & ".LineTo ""18.4605"", ""59.9279""" & vbLf
  hs = hs & ".LineTo ""17.9608"", ""60.7408""" & vbLf
  hs = hs & ".LineTo ""17.4027"", ""61.5149""" & vbLf
  hs = hs & ".LineTo ""16.7894"", ""62.2458""" & vbLf
  hs = hs & ".LineTo ""16.1240"", ""62.9298""" & vbLf
  hs = hs & ".LineTo ""15.4102"", ""63.5630""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "Solid.Add ""ant:Line"", ""ant:Stub""" & vbLf
  hs = hs & "With Brick" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""L0""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Xrange ""-26.4250"", ""-23.5750""" & vbLf
  hs = hs & ".Yrange ""0.0000"", ""3.0000""" & vbLf
  hs = hs & ".Zrange ""-tcu"", ""0""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Brick" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""S2""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Xrange ""-26.6194"", ""-23.3806""" & vbLf
  hs = hs & ".Yrange ""3.0000"", ""36.4898""" & vbLf
  hs = hs & ".Zrange ""-tcu"", ""0""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Brick" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""S1""" & vbLf
  hs = hs & ".Component ""ant""" & vbLf
  hs = hs & ".Material ""Cu""" & vbLf
  hs = hs & ".Xrange ""-27.7504"", ""-22.2496""" & vbLf
  hs = hs & ".Yrange ""36.4898"", ""44.9558""" & vbLf
  hs = hs & ".Zrange ""-tcu"", ""0""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "Solid.Add ""ant:Line"", ""ant:L0""" & vbLf
  hs = hs & "Solid.Add ""ant:Line"", ""ant:S2""" & vbLf
  hs = hs & "Solid.Add ""ant:Line"", ""ant:S1""" & vbLf
  AddToHistory "feed", hs

  ' --- boundaries ---
  hs = ""
  hs = hs & "With Boundary" & vbLf
  hs = hs & ".Xmin ""expanded open""" & vbLf
  hs = hs & ".Xmax ""expanded open""" & vbLf
  hs = hs & ".Ymin ""open""" & vbLf
  hs = hs & ".Ymax ""expanded open""" & vbLf
  hs = hs & ".Zmin ""expanded open""" & vbLf
  hs = hs & ".Zmax ""expanded open""" & vbLf
  hs = hs & ".Xsymmetry ""none""" & vbLf
  hs = hs & ".Ysymmetry ""none""" & vbLf
  hs = hs & ".Zsymmetry ""none""" & vbLf
  hs = hs & "End With" & vbLf
  AddToHistory "boundaries", hs

  ' --- port ---
  hs = ""
  hs = hs & "With Port" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".PortNumber ""1""" & vbLf
  hs = hs & ".Label ""line""" & vbLf
  hs = hs & ".NumberOfModes ""1""" & vbLf
  hs = hs & ".AdjustPolarization ""False""" & vbLf
  hs = hs & ".PolarizationAngle ""0.0""" & vbLf
  hs = hs & ".ReferencePlaneDistance ""0""" & vbLf
  hs = hs & ".Coordinates ""Free""" & vbLf
  hs = hs & ".Orientation ""ymin""" & vbLf
  hs = hs & ".PortOnBound ""True""" & vbLf
  hs = hs & ".ClipPickedPortToBound ""False""" & vbLf
  hs = hs & ".Xrange ""xl-3*w-3*h"", ""xl+3*w+3*h""" & vbLf
  hs = hs & ".Yrange ""0"", ""0""" & vbLf
  hs = hs & ".Zrange ""-tcu-5*h"", ""h+tcu""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  AddToHistory "port", hs

  ' --- frequency ---
  hs = ""
  hs = hs & "Solver.FrequencyRange ""fmin"", ""fmax""" & vbLf
  AddToHistory "frequency", hs

  ' --- farfield monitors ---
  hs = ""
  hs = hs & "With Monitor" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""ff1250""" & vbLf
  hs = hs & ".Domain ""Frequency""" & vbLf
  hs = hs & ".FieldType ""Farfield""" & vbLf
  hs = hs & ".MonitorValue ""1.25""" & vbLf
  hs = hs & ".ExportFarfieldSource ""False""" & vbLf
  hs = hs & ".UseSubvolume ""False""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Monitor" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""ff1312""" & vbLf
  hs = hs & ".Domain ""Frequency""" & vbLf
  hs = hs & ".FieldType ""Farfield""" & vbLf
  hs = hs & ".MonitorValue ""1.3125""" & vbLf
  hs = hs & ".ExportFarfieldSource ""False""" & vbLf
  hs = hs & ".UseSubvolume ""False""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Monitor" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""ff1400""" & vbLf
  hs = hs & ".Domain ""Frequency""" & vbLf
  hs = hs & ".FieldType ""Farfield""" & vbLf
  hs = hs & ".MonitorValue ""1.4""" & vbLf
  hs = hs & ".ExportFarfieldSource ""False""" & vbLf
  hs = hs & ".UseSubvolume ""False""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Monitor" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""ff1500""" & vbLf
  hs = hs & ".Domain ""Frequency""" & vbLf
  hs = hs & ".FieldType ""Farfield""" & vbLf
  hs = hs & ".MonitorValue ""1.5""" & vbLf
  hs = hs & ".ExportFarfieldSource ""False""" & vbLf
  hs = hs & ".UseSubvolume ""False""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Monitor" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""ff1600""" & vbLf
  hs = hs & ".Domain ""Frequency""" & vbLf
  hs = hs & ".FieldType ""Farfield""" & vbLf
  hs = hs & ".MonitorValue ""1.6""" & vbLf
  hs = hs & ".ExportFarfieldSource ""False""" & vbLf
  hs = hs & ".UseSubvolume ""False""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Monitor" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""ff1688""" & vbLf
  hs = hs & ".Domain ""Frequency""" & vbLf
  hs = hs & ".FieldType ""Farfield""" & vbLf
  hs = hs & ".MonitorValue ""1.6875""" & vbLf
  hs = hs & ".ExportFarfieldSource ""False""" & vbLf
  hs = hs & ".UseSubvolume ""False""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With Monitor" & vbLf
  hs = hs & ".Reset" & vbLf
  hs = hs & ".Name ""ff1750""" & vbLf
  hs = hs & ".Domain ""Frequency""" & vbLf
  hs = hs & ".FieldType ""Farfield""" & vbLf
  hs = hs & ".MonitorValue ""1.75""" & vbLf
  hs = hs & ".ExportFarfieldSource ""False""" & vbLf
  hs = hs & ".UseSubvolume ""False""" & vbLf
  hs = hs & ".Create" & vbLf
  hs = hs & "End With" & vbLf
  AddToHistory "farfield monitors", hs

  ' --- mesh and solver ---
  hs = ""
  hs = hs & "With Mesh" & vbLf
  hs = hs & ".MeshType ""Tetrahedral""" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With MeshSettings" & vbLf
  hs = hs & ".SetMeshType ""Tet""" & vbLf
  hs = hs & ".Set ""Version"", 1%" & vbLf
  hs = hs & ".Set ""StepsPerWaveNear"", ""10""" & vbLf
  hs = hs & ".Set ""StepsPerWaveFar"", ""10""" & vbLf
  hs = hs & ".Set ""StepsPerBoxNear"", ""18""" & vbLf
  hs = hs & ".Set ""StepsPerBoxFar"", ""1""" & vbLf
  hs = hs & ".Set ""VolMeshGradation"", ""1.5""" & vbLf
  hs = hs & ".Set ""SrfMeshGradation"", ""1.5""" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "With MeshAdaption3D" & vbLf
  hs = hs & ".SetType ""HighFrequencyTet""" & vbLf
  hs = hs & ".SetAdaptionStrategy ""Energy""" & vbLf
  hs = hs & ".MinPasses ""6""" & vbLf
  hs = hs & ".MaxPasses ""25""" & vbLf
  hs = hs & ".MaxDeltaS ""0.002""" & vbLf
  hs = hs & ".NumberOfDeltaSChecks ""1""" & vbLf
  hs = hs & ".MultiFrequencyRefinement ""True""" & vbLf
  hs = hs & "End With" & vbLf
  hs = hs & "ChangeSolverType ""HF Frequency Domain""" & vbLf
  hs = hs & "With FDSolver" & vbLf
  hs = hs & ".SetMethod ""Tetrahedral"", ""General purpose""" & vbLf
  hs = hs & ".Stimulation ""All"", ""1""" & vbLf
  hs = hs & ".MeshAdaptionTet ""True""" & vbLf
  hs = hs & ".AutoNormImpedance ""True""" & vbLf
  hs = hs & ".NormingImpedance ""50""" & vbLf
  hs = hs & ".AddMonitorSamples ""True""" & vbLf
  hs = hs & ".ExtrudeOpenBC ""True""" & vbLf
  hs = hs & ".ResetSampleIntervals ""all""" & vbLf
  hs = hs & ".AddSampleInterval ""1.365"", ""1.635"", ""3"", ""Equidistant"", ""True""" & vbLf
  hs = hs & ".AddSampleInterval """", """", """", ""Automatic"", ""False""" & vbLf
  hs = hs & ".SetNumberOfResultDataSamples ""1001""" & vbLf
  hs = hs & "End With" & vbLf
  AddToHistory "mesh and solver", hs

  RebuildOnParametricChange False, False
End Sub
