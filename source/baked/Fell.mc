// Written by art/bake.py.
import Toybox.Lang;

function fellPaints() as Array<ResourceId> {
    return [
    Rez.Drawables.Fell000, Rez.Drawables.Fell001, Rez.Drawables.Fell002, Rez.Drawables.Fell003, Rez.Drawables.Fell004, Rez.Drawables.Fell005, Rez.Drawables.Fell006, Rez.Drawables.Fell007,
    Rez.Drawables.Fell008, Rez.Drawables.Fell009, Rez.Drawables.Fell010, Rez.Drawables.Fell011, Rez.Drawables.Fell012, Rez.Drawables.Fell013, Rez.Drawables.Fell014, Rez.Drawables.Fell015,
    Rez.Drawables.Fell016, Rez.Drawables.Fell017, Rez.Drawables.Fell018, Rez.Drawables.Fell019, Rez.Drawables.Fell020, Rez.Drawables.Fell021, Rez.Drawables.Fell022, Rez.Drawables.Fell023,
    Rez.Drawables.Fell024, Rez.Drawables.Fell025, Rez.Drawables.Fell026, Rez.Drawables.Fell027, Rez.Drawables.Fell028, Rez.Drawables.Fell029, Rez.Drawables.Fell030, Rez.Drawables.Fell031,
    Rez.Drawables.Fell032, Rez.Drawables.Fell033, Rez.Drawables.Fell034, Rez.Drawables.Fell035, Rez.Drawables.Fell036, Rez.Drawables.Fell037, Rez.Drawables.Fell038, Rez.Drawables.Fell039,
    Rez.Drawables.Fell040, Rez.Drawables.Fell041, Rez.Drawables.Fell042, Rez.Drawables.Fell043, Rez.Drawables.Fell044, Rez.Drawables.Fell045, Rez.Drawables.Fell046, Rez.Drawables.Fell047,
    Rez.Drawables.Fell048, Rez.Drawables.Fell049, Rez.Drawables.Fell050, Rez.Drawables.Fell051, Rez.Drawables.Fell052, Rez.Drawables.Fell053, Rez.Drawables.Fell054, Rez.Drawables.Fell055,
    Rez.Drawables.Fell056, Rez.Drawables.Fell057, Rez.Drawables.Fell058, Rez.Drawables.Fell059, Rez.Drawables.Fell060, Rez.Drawables.Fell061, Rez.Drawables.Fell062, Rez.Drawables.Fell063,
    Rez.Drawables.Fell064, Rez.Drawables.Fell065, Rez.Drawables.Fell066, Rez.Drawables.Fell067, Rez.Drawables.Fell068, Rez.Drawables.Fell069, Rez.Drawables.Fell070, Rez.Drawables.Fell071,
    Rez.Drawables.Fell072, Rez.Drawables.Fell073, Rez.Drawables.Fell074, Rez.Drawables.Fell075, Rez.Drawables.Fell076, Rez.Drawables.Fell077, Rez.Drawables.Fell078, Rez.Drawables.Fell079,
    Rez.Drawables.Fell080, Rez.Drawables.Fell081, Rez.Drawables.Fell082, Rez.Drawables.Fell083, Rez.Drawables.Fell084, Rez.Drawables.Fell085, Rez.Drawables.Fell086, Rez.Drawables.Fell087,
    Rez.Drawables.Fell088, Rez.Drawables.Fell089, Rez.Drawables.Fell090, Rez.Drawables.Fell091, Rez.Drawables.Fell092, Rez.Drawables.Fell093, Rez.Drawables.Fell094, Rez.Drawables.Fell095,
    Rez.Drawables.Fell096, Rez.Drawables.Fell097, Rez.Drawables.Fell098, Rez.Drawables.Fell099, Rez.Drawables.Fell100, Rez.Drawables.Fell101, Rez.Drawables.Fell102, Rez.Drawables.Fell103,
    Rez.Drawables.Fell104, Rez.Drawables.Fell105
    ] as Array<ResourceId>;
}

function fellLights() as Array<ResourceId> {
    return [
    Rez.Drawables.FellLight0x0, Rez.Drawables.FellLight0x1, Rez.Drawables.FellLight0x2, Rez.Drawables.FellLight0x3, Rez.Drawables.FellLight0x4, Rez.Drawables.FellLight0x5, Rez.Drawables.FellLight0x6, Rez.Drawables.FellLight1x0,
    Rez.Drawables.FellLight1x1, Rez.Drawables.FellLight1x2, Rez.Drawables.FellLight1x3, Rez.Drawables.FellLight1x4, Rez.Drawables.FellLight1x5, Rez.Drawables.FellLight1x6, Rez.Drawables.FellLight2x0, Rez.Drawables.FellLight2x1,
    Rez.Drawables.FellLight2x2, Rez.Drawables.FellLight2x3, Rez.Drawables.FellLight2x4, Rez.Drawables.FellLight2x5, Rez.Drawables.FellLight2x6, Rez.Drawables.FellLight3x0, Rez.Drawables.FellLight3x1, Rez.Drawables.FellLight3x2,
    Rez.Drawables.FellLight3x3, Rez.Drawables.FellLight3x4, Rez.Drawables.FellLight3x5, Rez.Drawables.FellLight3x6, Rez.Drawables.FellLight4x0, Rez.Drawables.FellLight4x1, Rez.Drawables.FellLight4x2, Rez.Drawables.FellLight4x3,
    Rez.Drawables.FellLight4x4, Rez.Drawables.FellLight4x5, Rez.Drawables.FellLight4x6
    ] as Array<ResourceId>;
}

// By row from the north. The chunks without floor are null.
function fellChunks() as Array<ResourceId?> {
    return [
    Rez.JsonData.FellChunk0x0, Rez.JsonData.FellChunk1x0, Rez.JsonData.FellChunk0x1, Rez.JsonData.FellChunk1x1
    ] as Array<ResourceId?>;
}

function fellGrounds() as Array<ResourceId?> {
    return [
    Rez.JsonData.FellGround0x0, Rez.JsonData.FellGround1x0, Rez.JsonData.FellGround0x1, Rez.JsonData.FellGround1x1
    ] as Array<ResourceId?>;
}
