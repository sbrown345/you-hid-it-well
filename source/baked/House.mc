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
    Rez.Drawables.House120, Rez.Drawables.House121, Rez.Drawables.House122, Rez.Drawables.House123, Rez.Drawables.House124, Rez.Drawables.House125, Rez.Drawables.House126, Rez.Drawables.House127,
    Rez.Drawables.House128, Rez.Drawables.House129, Rez.Drawables.House130, Rez.Drawables.House131, Rez.Drawables.House132, Rez.Drawables.House133, Rez.Drawables.House134, Rez.Drawables.House135,
    Rez.Drawables.House136, Rez.Drawables.House137, Rez.Drawables.House138, Rez.Drawables.House139, Rez.Drawables.House140, Rez.Drawables.House141, Rez.Drawables.House142, Rez.Drawables.House143,
    Rez.Drawables.House144, Rez.Drawables.House145, Rez.Drawables.House146, Rez.Drawables.House147, Rez.Drawables.House148, Rez.Drawables.House149, Rez.Drawables.House150, Rez.Drawables.House151,
    Rez.Drawables.House152, Rez.Drawables.House153, Rez.Drawables.House154, Rez.Drawables.House155, Rez.Drawables.House156, Rez.Drawables.House157, Rez.Drawables.House158, Rez.Drawables.House159,
    Rez.Drawables.House160, Rez.Drawables.House161, Rez.Drawables.House162, Rez.Drawables.House163, Rez.Drawables.House164, Rez.Drawables.House165, Rez.Drawables.House166, Rez.Drawables.House167,
    Rez.Drawables.House168, Rez.Drawables.House169, Rez.Drawables.House170, Rez.Drawables.House171, Rez.Drawables.House172, Rez.Drawables.House173, Rez.Drawables.House174, Rez.Drawables.House175,
    Rez.Drawables.House176, Rez.Drawables.House177, Rez.Drawables.House178, Rez.Drawables.House179, Rez.Drawables.House180, Rez.Drawables.House181, Rez.Drawables.House182, Rez.Drawables.House183,
    Rez.Drawables.House184, Rez.Drawables.House185, Rez.Drawables.House186, Rez.Drawables.House187, Rez.Drawables.House188, Rez.Drawables.House189, Rez.Drawables.House190, Rez.Drawables.House191,
    Rez.Drawables.House192, Rez.Drawables.House193, Rez.Drawables.House194, Rez.Drawables.House195, Rez.Drawables.House196, Rez.Drawables.House197, Rez.Drawables.House198, Rez.Drawables.House199,
    Rez.Drawables.House200, Rez.Drawables.House201, Rez.Drawables.House202, Rez.Drawables.House203, Rez.Drawables.House204, Rez.Drawables.House205, Rez.Drawables.House206, Rez.Drawables.House207,
    Rez.Drawables.House208, Rez.Drawables.House209, Rez.Drawables.House210, Rez.Drawables.House211, Rez.Drawables.House212, Rez.Drawables.House213, Rez.Drawables.House214, Rez.Drawables.House215,
    Rez.Drawables.House216, Rez.Drawables.House217, Rez.Drawables.House218, Rez.Drawables.House219, Rez.Drawables.House220, Rez.Drawables.House221, Rez.Drawables.House222, Rez.Drawables.House223,
    Rez.Drawables.House224, Rez.Drawables.House225, Rez.Drawables.House226, Rez.Drawables.House227, Rez.Drawables.House228, Rez.Drawables.House229, Rez.Drawables.House230, Rez.Drawables.House231,
    Rez.Drawables.House232, Rez.Drawables.House233, Rez.Drawables.House234, Rez.Drawables.House235, Rez.Drawables.House236, Rez.Drawables.House237, Rez.Drawables.House238, Rez.Drawables.House239,
    Rez.Drawables.House240, Rez.Drawables.House241, Rez.Drawables.House242, Rez.Drawables.House243, Rez.Drawables.House244, Rez.Drawables.House245, Rez.Drawables.House246, Rez.Drawables.House247,
    Rez.Drawables.House248, Rez.Drawables.House249, Rez.Drawables.House250, Rez.Drawables.House251, Rez.Drawables.House252, Rez.Drawables.House253, Rez.Drawables.House254, Rez.Drawables.House255,
    Rez.Drawables.House256, Rez.Drawables.House257, Rez.Drawables.House258, Rez.Drawables.House259, Rez.Drawables.House260, Rez.Drawables.House261, Rez.Drawables.House262, Rez.Drawables.House263,
    Rez.Drawables.House264, Rez.Drawables.House265, Rez.Drawables.House266, Rez.Drawables.House267, Rez.Drawables.House268, Rez.Drawables.House269, Rez.Drawables.House270, Rez.Drawables.House271,
    Rez.Drawables.House272, Rez.Drawables.House273, Rez.Drawables.House274, Rez.Drawables.House275, Rez.Drawables.House276, Rez.Drawables.House277, Rez.Drawables.House278, Rez.Drawables.House279,
    Rez.Drawables.House280, Rez.Drawables.House281, Rez.Drawables.House282, Rez.Drawables.House283, Rez.Drawables.House284, Rez.Drawables.House285, Rez.Drawables.House286, Rez.Drawables.House287,
    Rez.Drawables.House288, Rez.Drawables.House289, Rez.Drawables.House290, Rez.Drawables.House291, Rez.Drawables.House292, Rez.Drawables.House293, Rez.Drawables.House294, Rez.Drawables.House295,
    Rez.Drawables.House296, Rez.Drawables.House297, Rez.Drawables.House298, Rez.Drawables.House299, Rez.Drawables.House300, Rez.Drawables.House301, Rez.Drawables.House302, Rez.Drawables.House303,
    Rez.Drawables.House304, Rez.Drawables.House305, Rez.Drawables.House306, Rez.Drawables.House307, Rez.Drawables.House308, Rez.Drawables.House309, Rez.Drawables.House310, Rez.Drawables.House311,
    Rez.Drawables.House312, Rez.Drawables.House313, Rez.Drawables.House314, Rez.Drawables.House315, Rez.Drawables.House316, Rez.Drawables.House317, Rez.Drawables.House318, Rez.Drawables.House319,
    Rez.Drawables.House320, Rez.Drawables.House321, Rez.Drawables.House322, Rez.Drawables.House323, Rez.Drawables.House324, Rez.Drawables.House325, Rez.Drawables.House326, Rez.Drawables.House327,
    Rez.Drawables.House328, Rez.Drawables.House329, Rez.Drawables.House330, Rez.Drawables.House331, Rez.Drawables.House332, Rez.Drawables.House333, Rez.Drawables.House334, Rez.Drawables.House335,
    Rez.Drawables.House336, Rez.Drawables.House337, Rez.Drawables.House338, Rez.Drawables.House339, Rez.Drawables.House340, Rez.Drawables.House341, Rez.Drawables.House342, Rez.Drawables.House343,
    Rez.Drawables.House344, Rez.Drawables.House345, Rez.Drawables.House346, Rez.Drawables.House347, Rez.Drawables.House348, Rez.Drawables.House349
    ] as Array<ResourceId>;
}

function houseLights() as Array<ResourceId> {
    return [
    Rez.Drawables.HouseLight0x0, Rez.Drawables.HouseLight0x1, Rez.Drawables.HouseLight0x2, Rez.Drawables.HouseLight0x3, Rez.Drawables.HouseLight0x4, Rez.Drawables.HouseLight0x5, Rez.Drawables.HouseLight0x6, Rez.Drawables.HouseLight0x7,
    Rez.Drawables.HouseLight0x8, Rez.Drawables.HouseLight0x9, Rez.Drawables.HouseLight0x10, Rez.Drawables.HouseLight0x11, Rez.Drawables.HouseLight0x12, Rez.Drawables.HouseLight0x13, Rez.Drawables.HouseLight0x14, Rez.Drawables.HouseLight0x15,
    Rez.Drawables.HouseLight0x16, Rez.Drawables.HouseLight0x17, Rez.Drawables.HouseLight0x18, Rez.Drawables.HouseLight0x19, Rez.Drawables.HouseLight0x20, Rez.Drawables.HouseLight0x21, Rez.Drawables.HouseLight0x22, Rez.Drawables.HouseLight0x23,
    Rez.Drawables.HouseLight0x24, Rez.Drawables.HouseLight0x25, Rez.Drawables.HouseLight0x26, Rez.Drawables.HouseLight1x0, Rez.Drawables.HouseLight1x1, Rez.Drawables.HouseLight1x2, Rez.Drawables.HouseLight1x3, Rez.Drawables.HouseLight1x4,
    Rez.Drawables.HouseLight1x5, Rez.Drawables.HouseLight1x6, Rez.Drawables.HouseLight1x7, Rez.Drawables.HouseLight1x8, Rez.Drawables.HouseLight1x9, Rez.Drawables.HouseLight1x10, Rez.Drawables.HouseLight1x11, Rez.Drawables.HouseLight1x12,
    Rez.Drawables.HouseLight1x13, Rez.Drawables.HouseLight1x14, Rez.Drawables.HouseLight1x15, Rez.Drawables.HouseLight1x16, Rez.Drawables.HouseLight1x17, Rez.Drawables.HouseLight1x18, Rez.Drawables.HouseLight1x19, Rez.Drawables.HouseLight1x20,
    Rez.Drawables.HouseLight1x21, Rez.Drawables.HouseLight1x22, Rez.Drawables.HouseLight1x23, Rez.Drawables.HouseLight1x24, Rez.Drawables.HouseLight1x25, Rez.Drawables.HouseLight1x26, Rez.Drawables.HouseLight2x0, Rez.Drawables.HouseLight2x1,
    Rez.Drawables.HouseLight2x2, Rez.Drawables.HouseLight2x3, Rez.Drawables.HouseLight2x4, Rez.Drawables.HouseLight2x5, Rez.Drawables.HouseLight2x6, Rez.Drawables.HouseLight2x7, Rez.Drawables.HouseLight2x8, Rez.Drawables.HouseLight2x9,
    Rez.Drawables.HouseLight2x10, Rez.Drawables.HouseLight2x11, Rez.Drawables.HouseLight2x12, Rez.Drawables.HouseLight2x13, Rez.Drawables.HouseLight2x14, Rez.Drawables.HouseLight2x15, Rez.Drawables.HouseLight2x16, Rez.Drawables.HouseLight2x17,
    Rez.Drawables.HouseLight2x18, Rez.Drawables.HouseLight2x19, Rez.Drawables.HouseLight2x20, Rez.Drawables.HouseLight2x21, Rez.Drawables.HouseLight2x22, Rez.Drawables.HouseLight2x23, Rez.Drawables.HouseLight2x24, Rez.Drawables.HouseLight2x25,
    Rez.Drawables.HouseLight2x26, Rez.Drawables.HouseLight3x0, Rez.Drawables.HouseLight3x1, Rez.Drawables.HouseLight3x2, Rez.Drawables.HouseLight3x3, Rez.Drawables.HouseLight3x4, Rez.Drawables.HouseLight3x5, Rez.Drawables.HouseLight3x6,
    Rez.Drawables.HouseLight3x7, Rez.Drawables.HouseLight3x8, Rez.Drawables.HouseLight3x9, Rez.Drawables.HouseLight3x10, Rez.Drawables.HouseLight3x11, Rez.Drawables.HouseLight3x12, Rez.Drawables.HouseLight3x13, Rez.Drawables.HouseLight3x14,
    Rez.Drawables.HouseLight3x15, Rez.Drawables.HouseLight3x16, Rez.Drawables.HouseLight3x17, Rez.Drawables.HouseLight3x18, Rez.Drawables.HouseLight3x19, Rez.Drawables.HouseLight3x20, Rez.Drawables.HouseLight3x21, Rez.Drawables.HouseLight3x22,
    Rez.Drawables.HouseLight3x23, Rez.Drawables.HouseLight3x24, Rez.Drawables.HouseLight3x25, Rez.Drawables.HouseLight3x26, Rez.Drawables.HouseLight4x0, Rez.Drawables.HouseLight4x1, Rez.Drawables.HouseLight4x2, Rez.Drawables.HouseLight4x3,
    Rez.Drawables.HouseLight4x4, Rez.Drawables.HouseLight4x5, Rez.Drawables.HouseLight4x6, Rez.Drawables.HouseLight4x7, Rez.Drawables.HouseLight4x8, Rez.Drawables.HouseLight4x9, Rez.Drawables.HouseLight4x10, Rez.Drawables.HouseLight4x11,
    Rez.Drawables.HouseLight4x12, Rez.Drawables.HouseLight4x13, Rez.Drawables.HouseLight4x14, Rez.Drawables.HouseLight4x15, Rez.Drawables.HouseLight4x16, Rez.Drawables.HouseLight4x17, Rez.Drawables.HouseLight4x18, Rez.Drawables.HouseLight4x19,
    Rez.Drawables.HouseLight4x20, Rez.Drawables.HouseLight4x21, Rez.Drawables.HouseLight4x22, Rez.Drawables.HouseLight4x23, Rez.Drawables.HouseLight4x24, Rez.Drawables.HouseLight4x25, Rez.Drawables.HouseLight4x26
    ] as Array<ResourceId>;
}

// By row from the north. The chunks without floor are null.
function houseChunks() as Array<ResourceId?> {
    return [
    null, Rez.JsonData.HouseChunk1x0, Rez.JsonData.HouseChunk2x0, Rez.JsonData.HouseChunk3x0, null, null, Rez.JsonData.HouseChunk1x1, Rez.JsonData.HouseChunk2x1,
    Rez.JsonData.HouseChunk3x1, null, Rez.JsonData.HouseChunk0x2, Rez.JsonData.HouseChunk1x2, Rez.JsonData.HouseChunk2x2, Rez.JsonData.HouseChunk3x2, Rez.JsonData.HouseChunk4x2, null,
    Rez.JsonData.HouseChunk1x3, Rez.JsonData.HouseChunk2x3, Rez.JsonData.HouseChunk3x3, null, null, Rez.JsonData.HouseChunk1x4, Rez.JsonData.HouseChunk2x4, Rez.JsonData.HouseChunk3x4,
    null
    ] as Array<ResourceId?>;
}

// The heights to stand at, and then those for the camera.
function houseGrounds() as Array<ResourceId?> {
    return [
    null, Rez.JsonData.HouseGround1x0, Rez.JsonData.HouseGround2x0, Rez.JsonData.HouseGround3x0, null, null, Rez.JsonData.HouseGround1x1, Rez.JsonData.HouseGround2x1,
    Rez.JsonData.HouseGround3x1, null, Rez.JsonData.HouseGround0x2, Rez.JsonData.HouseGround1x2, Rez.JsonData.HouseGround2x2, Rez.JsonData.HouseGround3x2, Rez.JsonData.HouseGround4x2, null,
    Rez.JsonData.HouseGround1x3, Rez.JsonData.HouseGround2x3, Rez.JsonData.HouseGround3x3, null, null, Rez.JsonData.HouseGround1x4, Rez.JsonData.HouseGround2x4, Rez.JsonData.HouseGround3x4,
    null, null, Rez.JsonData.HouseRoomy1x0, Rez.JsonData.HouseRoomy2x0, Rez.JsonData.HouseRoomy3x0, null, null, Rez.JsonData.HouseRoomy1x1,
    Rez.JsonData.HouseRoomy2x1, Rez.JsonData.HouseRoomy3x1, null, Rez.JsonData.HouseRoomy0x2, Rez.JsonData.HouseRoomy1x2, Rez.JsonData.HouseRoomy2x2, Rez.JsonData.HouseRoomy3x2, Rez.JsonData.HouseRoomy4x2,
    null, Rez.JsonData.HouseRoomy1x3, Rez.JsonData.HouseRoomy2x3, Rez.JsonData.HouseRoomy3x3, null, null, Rez.JsonData.HouseRoomy1x4, Rez.JsonData.HouseRoomy2x4,
    Rez.JsonData.HouseRoomy3x4, null
    ] as Array<ResourceId?>;
}
