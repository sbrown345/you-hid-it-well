// Written by art/bake_cast.py.
import Toybox.Lang;

const CAST_SHEET = 4;

// A model's numbers and its sheets of pictures, by view and then by pose.
function castKit(name as String) as Array<ResourceId or Array<ResourceId>> {
    if (name.equals("athren")) { return [Rez.JsonData.CastAthren, [Rez.Drawables.CastAthrenx00, Rez.Drawables.CastAthrenx01, Rez.Drawables.CastAthrenx02, Rez.Drawables.CastAthrenx03, Rez.Drawables.CastAthrenx04, Rez.Drawables.CastAthrenx05, Rez.Drawables.CastAthrenx06, Rez.Drawables.CastAthrenx07, Rez.Drawables.CastAthrenx08, Rez.Drawables.CastAthrenx09] as Array<ResourceId>]; }
    if (name.equals("cat")) { return [Rez.JsonData.CastCat, [Rez.Drawables.CastCatx00, Rez.Drawables.CastCatx01, Rez.Drawables.CastCatx02, Rez.Drawables.CastCatx03, Rez.Drawables.CastCatx04, Rez.Drawables.CastCatx05, Rez.Drawables.CastCatx06] as Array<ResourceId>]; }
    if (name.equals("crale")) { return [Rez.JsonData.CastCrale, [Rez.Drawables.CastCralex00, Rez.Drawables.CastCralex01, Rez.Drawables.CastCralex02, Rez.Drawables.CastCralex03, Rez.Drawables.CastCralex04, Rez.Drawables.CastCralex05, Rez.Drawables.CastCralex06, Rez.Drawables.CastCralex07, Rez.Drawables.CastCralex08, Rez.Drawables.CastCralex09] as Array<ResourceId>]; }
    if (name.equals("dovic")) { return [Rez.JsonData.CastDovic, [Rez.Drawables.CastDovicx00, Rez.Drawables.CastDovicx01, Rez.Drawables.CastDovicx02, Rez.Drawables.CastDovicx03] as Array<ResourceId>]; }
    if (name.equals("goose")) { return [Rez.JsonData.CastGoose, [Rez.Drawables.CastGoosex00, Rez.Drawables.CastGoosex01, Rez.Drawables.CastGoosex02, Rez.Drawables.CastGoosex03] as Array<ResourceId>]; }
    if (name.equals("hori")) { return [Rez.JsonData.CastHori, [Rez.Drawables.CastHorix00, Rez.Drawables.CastHorix01, Rez.Drawables.CastHorix02, Rez.Drawables.CastHorix03] as Array<ResourceId>]; }
    if (name.equals("iput")) { return [Rez.JsonData.CastIput, [Rez.Drawables.CastIputx00, Rez.Drawables.CastIputx01, Rez.Drawables.CastIputx02, Rez.Drawables.CastIputx03] as Array<ResourceId>]; }
    if (name.equals("meret")) { return [Rez.JsonData.CastMeret, [Rez.Drawables.CastMeretx00, Rez.Drawables.CastMeretx01, Rez.Drawables.CastMeretx02, Rez.Drawables.CastMeretx03] as Array<ResourceId>]; }
    if (name.equals("nan")) { return [Rez.JsonData.CastNan, [Rez.Drawables.CastNanx00, Rez.Drawables.CastNanx01, Rez.Drawables.CastNanx02, Rez.Drawables.CastNanx03, Rez.Drawables.CastNanx04, Rez.Drawables.CastNanx05, Rez.Drawables.CastNanx06, Rez.Drawables.CastNanx07, Rez.Drawables.CastNanx08, Rez.Drawables.CastNanx09, Rez.Drawables.CastNanx10, Rez.Drawables.CastNanx11, Rez.Drawables.CastNanx12, Rez.Drawables.CastNanx13] as Array<ResourceId>]; }
    if (name.equals("oan")) { return [Rez.JsonData.CastOan, [Rez.Drawables.CastOanx00, Rez.Drawables.CastOanx01, Rez.Drawables.CastOanx02, Rez.Drawables.CastOanx03] as Array<ResourceId>]; }
    if (name.equals("pell")) { return [Rez.JsonData.CastPell, [Rez.Drawables.CastPellx00, Rez.Drawables.CastPellx01, Rez.Drawables.CastPellx02, Rez.Drawables.CastPellx03] as Array<ResourceId>]; }
    if (name.equals("pim")) { return [Rez.JsonData.CastPim, [Rez.Drawables.CastPimx00, Rez.Drawables.CastPimx01, Rez.Drawables.CastPimx02, Rez.Drawables.CastPimx03] as Array<ResourceId>]; }
    if (name.equals("sael")) { return [Rez.JsonData.CastSael, [Rez.Drawables.CastSaelx00, Rez.Drawables.CastSaelx01, Rez.Drawables.CastSaelx02, Rez.Drawables.CastSaelx03, Rez.Drawables.CastSaelx04, Rez.Drawables.CastSaelx05, Rez.Drawables.CastSaelx06, Rez.Drawables.CastSaelx07, Rez.Drawables.CastSaelx08, Rez.Drawables.CastSaelx09, Rez.Drawables.CastSaelx10, Rez.Drawables.CastSaelx11, Rez.Drawables.CastSaelx12, Rez.Drawables.CastSaelx13] as Array<ResourceId>]; }
    if (name.equals("senbi")) { return [Rez.JsonData.CastSenbi, [Rez.Drawables.CastSenbix00, Rez.Drawables.CastSenbix01, Rez.Drawables.CastSenbix02, Rez.Drawables.CastSenbix03, Rez.Drawables.CastSenbix04, Rez.Drawables.CastSenbix05, Rez.Drawables.CastSenbix06, Rez.Drawables.CastSenbix07, Rez.Drawables.CastSenbix08, Rez.Drawables.CastSenbix09, Rez.Drawables.CastSenbix10, Rez.Drawables.CastSenbix11, Rez.Drawables.CastSenbix12, Rez.Drawables.CastSenbix13] as Array<ResourceId>]; }
    if (name.equals("setna")) { return [Rez.JsonData.CastSetna, [Rez.Drawables.CastSetnax00, Rez.Drawables.CastSetnax01, Rez.Drawables.CastSetnax02, Rez.Drawables.CastSetnax03, Rez.Drawables.CastSetnax04, Rez.Drawables.CastSetnax05, Rez.Drawables.CastSetnax06, Rez.Drawables.CastSetnax07, Rez.Drawables.CastSetnax08, Rez.Drawables.CastSetnax09] as Array<ResourceId>]; }
    if (name.equals("sheep")) { return [Rez.JsonData.CastSheep, [Rez.Drawables.CastSheepx00, Rez.Drawables.CastSheepx01, Rez.Drawables.CastSheepx02, Rez.Drawables.CastSheepx03] as Array<ResourceId>]; }
    if (name.equals("tamsin")) { return [Rez.JsonData.CastTamsin, [Rez.Drawables.CastTamsinx00, Rez.Drawables.CastTamsinx01, Rez.Drawables.CastTamsinx02, Rez.Drawables.CastTamsinx03] as Array<ResourceId>]; }
    if (name.equals("teague")) { return [Rez.JsonData.CastTeague, [Rez.Drawables.CastTeaguex00, Rez.Drawables.CastTeaguex01, Rez.Drawables.CastTeaguex02, Rez.Drawables.CastTeaguex03] as Array<ResourceId>]; }
    if (name.equals("wat")) { return [Rez.JsonData.CastWat, [Rez.Drawables.CastWatx00, Rez.Drawables.CastWatx01, Rez.Drawables.CastWatx02, Rez.Drawables.CastWatx03] as Array<ResourceId>]; }
    if (name.equals("wren")) { return [Rez.JsonData.CastWren, [Rez.Drawables.CastWrenx00, Rez.Drawables.CastWrenx01, Rez.Drawables.CastWrenx02, Rez.Drawables.CastWrenx03, Rez.Drawables.CastWrenx04, Rez.Drawables.CastWrenx05, Rez.Drawables.CastWrenx06, Rez.Drawables.CastWrenx07, Rez.Drawables.CastWrenx08, Rez.Drawables.CastWrenx09, Rez.Drawables.CastWrenx10, Rez.Drawables.CastWrenx11, Rez.Drawables.CastWrenx12, Rez.Drawables.CastWrenx13] as Array<ResourceId>]; }
    if (name.equals("shell")) { return [Rez.JsonData.CastShell, [Rez.Drawables.CastShellx00, Rez.Drawables.CastShellx01] as Array<ResourceId>]; }
    if (name.equals("whistle")) { return [Rez.JsonData.CastWhistle, [Rez.Drawables.CastWhistlex00, Rez.Drawables.CastWhistlex01] as Array<ResourceId>]; }
    if (name.equals("bell")) { return [Rez.JsonData.CastBell, [Rez.Drawables.CastBellx00, Rez.Drawables.CastBellx01] as Array<ResourceId>]; }
    if (name.equals("tag")) { return [Rez.JsonData.CastTag, [Rez.Drawables.CastTagx00, Rez.Drawables.CastTagx01] as Array<ResourceId>]; }
    if (name.equals("echo")) { return [Rez.JsonData.CastEcho, [Rez.Drawables.CastEchox00, Rez.Drawables.CastEchox01] as Array<ResourceId>]; }
    if (name.equals("fire")) { return [Rez.JsonData.CastFire, [Rez.Drawables.CastFirex00, Rez.Drawables.CastFirex01] as Array<ResourceId>]; }
    if (name.equals("lamp")) { return [Rez.JsonData.CastLamp, [Rez.Drawables.CastLampx00] as Array<ResourceId>]; }
    throw new Lang.InvalidValueException("no model " + name);
}
