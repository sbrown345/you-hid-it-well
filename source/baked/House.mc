// Written by art/bake.py.
import Toybox.Lang;

function housePaints() as Array<ResourceId> {
    return [
    Rez.Drawables.House000, Rez.Drawables.House001, Rez.Drawables.House002, Rez.Drawables.House003, Rez.Drawables.House004, Rez.Drawables.House005, Rez.Drawables.House006, Rez.Drawables.House007,
    Rez.Drawables.House008, Rez.Drawables.House009, Rez.Drawables.House010, Rez.Drawables.House011, Rez.Drawables.House012, Rez.Drawables.House013, Rez.Drawables.House014, Rez.Drawables.House015,
    Rez.Drawables.House016, Rez.Drawables.House017, Rez.Drawables.House018, Rez.Drawables.House019, Rez.Drawables.House020, Rez.Drawables.House021, Rez.Drawables.House022, Rez.Drawables.House023,
    Rez.Drawables.House024, Rez.Drawables.House025, Rez.Drawables.House026, Rez.Drawables.House027, Rez.Drawables.House028, Rez.Drawables.House029, Rez.Drawables.House030, Rez.Drawables.House031,
    Rez.Drawables.House032, Rez.Drawables.House033, Rez.Drawables.House034, Rez.Drawables.House035, Rez.Drawables.House036, Rez.Drawables.House037, Rez.Drawables.House038, Rez.Drawables.House039,
    Rez.Drawables.House040, Rez.Drawables.House041, Rez.Drawables.House042, Rez.Drawables.House043, Rez.Drawables.House044, Rez.Drawables.House045, Rez.Drawables.House046, Rez.Drawables.House047,
    Rez.Drawables.House048, Rez.Drawables.House049, Rez.Drawables.House050, Rez.Drawables.House051, Rez.Drawables.House052, Rez.Drawables.House053, Rez.Drawables.House054, Rez.Drawables.House055,
    Rez.Drawables.House056, Rez.Drawables.House057, Rez.Drawables.House058, Rez.Drawables.House059, Rez.Drawables.House060, Rez.Drawables.House061, Rez.Drawables.House062, Rez.Drawables.House063,
    Rez.Drawables.House064, Rez.Drawables.House065, Rez.Drawables.House066, Rez.Drawables.House067, Rez.Drawables.House068, Rez.Drawables.House069, Rez.Drawables.House070, Rez.Drawables.House071,
    Rez.Drawables.House072, Rez.Drawables.House073, Rez.Drawables.House074, Rez.Drawables.House075, Rez.Drawables.House076, Rez.Drawables.House077, Rez.Drawables.House078, Rez.Drawables.House079,
    Rez.Drawables.House080, Rez.Drawables.House081, Rez.Drawables.House082, Rez.Drawables.House083, Rez.Drawables.House084, Rez.Drawables.House085, Rez.Drawables.House086, Rez.Drawables.House087,
    Rez.Drawables.House088, Rez.Drawables.House089, Rez.Drawables.House090, Rez.Drawables.House091, Rez.Drawables.House092, Rez.Drawables.House093, Rez.Drawables.House094, Rez.Drawables.House095,
    Rez.Drawables.House096, Rez.Drawables.House097, Rez.Drawables.House098, Rez.Drawables.House099, Rez.Drawables.House100, Rez.Drawables.House101, Rez.Drawables.House102, Rez.Drawables.House103,
    Rez.Drawables.House104, Rez.Drawables.House105, Rez.Drawables.House106, Rez.Drawables.House107, Rez.Drawables.House108, Rez.Drawables.House109, Rez.Drawables.House110, Rez.Drawables.House111,
    Rez.Drawables.House112, Rez.Drawables.House113, Rez.Drawables.House114, Rez.Drawables.House115, Rez.Drawables.House116, Rez.Drawables.House117, Rez.Drawables.House118, Rez.Drawables.House119,
    Rez.Drawables.House120, Rez.Drawables.House121, Rez.Drawables.House122, Rez.Drawables.House123
    ] as Array<ResourceId>;
}

function houseLights() as Array<ResourceId> {
    return [
    Rez.Drawables.HouseLight0x0, Rez.Drawables.HouseLight0x1, Rez.Drawables.HouseLight0x2, Rez.Drawables.HouseLight0x3, Rez.Drawables.HouseLight0x4, Rez.Drawables.HouseLight0x5, Rez.Drawables.HouseLight1x0, Rez.Drawables.HouseLight1x1,
    Rez.Drawables.HouseLight1x2, Rez.Drawables.HouseLight1x3, Rez.Drawables.HouseLight1x4, Rez.Drawables.HouseLight1x5, Rez.Drawables.HouseLight2x0, Rez.Drawables.HouseLight2x1, Rez.Drawables.HouseLight2x2, Rez.Drawables.HouseLight2x3,
    Rez.Drawables.HouseLight2x4, Rez.Drawables.HouseLight2x5, Rez.Drawables.HouseLight3x0, Rez.Drawables.HouseLight3x1, Rez.Drawables.HouseLight3x2, Rez.Drawables.HouseLight3x3, Rez.Drawables.HouseLight3x4, Rez.Drawables.HouseLight3x5,
    Rez.Drawables.HouseLight4x0, Rez.Drawables.HouseLight4x1, Rez.Drawables.HouseLight4x2, Rez.Drawables.HouseLight4x3, Rez.Drawables.HouseLight4x4, Rez.Drawables.HouseLight4x5
    ] as Array<ResourceId>;
}

// By row from the north. The chunks without floor are null.
function houseChunks() as Array<ResourceId?> {
    return [
    Rez.JsonData.HouseChunk0x0, Rez.JsonData.HouseChunk1x0, Rez.JsonData.HouseChunk0x1, Rez.JsonData.HouseChunk1x1
    ] as Array<ResourceId?>;
}

function houseGrounds() as Array<ResourceId?> {
    return [
    Rez.JsonData.HouseGround0x0, Rez.JsonData.HouseGround1x0, Rez.JsonData.HouseGround0x1, Rez.JsonData.HouseGround1x1
    ] as Array<ResourceId?>;
}
