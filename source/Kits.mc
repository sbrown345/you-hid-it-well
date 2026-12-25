import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

// The mean colour of art/water.py's sea.
const SEA_MEAN = 0x4FB4D4;

// A world's numbers, its paints, its pages of light, its chunks, their heights, and what is seen from everywhere.
function worldKit(world as String) as Array {
    if (world.equals("school")) { return [Rez.JsonData.School, schoolPaints(), schoolLights(), schoolChunks(), schoolGrounds(), Rez.JsonData.SchoolChunks]; }
    if (world.equals("vault")) { return [Rez.JsonData.Vault, vaultPaints(), vaultLights(), vaultChunks(), vaultGrounds(), Rez.JsonData.VaultChunks]; }
    if (world.equals("house")) { return [Rez.JsonData.House, housePaints(), houseLights(), houseChunks(), houseGrounds(), Rez.JsonData.HouseChunks]; }
    if (world.equals("fell")) { return [Rez.JsonData.Fell, fellPaints(), fellLights(), fellChunks(), fellGrounds(), Rez.JsonData.FellChunks]; }
    return [Rez.JsonData.Between, betweenPaints(), betweenLights(), betweenChunks(), betweenGrounds(), Rez.JsonData.BetweenChunks];
}

// What is seen from where, for the worlds that art/sights.py has been run on.
function sightsOf(world as String) as SightRows? {
    return world.equals("house") ? new Lang.Method($, :houseSights) as SightRows : null;
}

// Whether there are stairs, on which the camera has to keep above the steps behind the hero.
function hasStairs(world as String) as Boolean {
    return world.equals("house");
}

// What lies under a world's floor, if it has an edge.
function under(world as String) as Under? {
    if (world.equals("school")) {
        var tints = [0xFFFFFF, 0xE8C0B8, 0x7C6CB0, 0x2C4C80, 0x4A6A5C] as Array<Number>;
        var fills = [] as Array<Number>;
        for (var i = 0; i < tints.size(); i++) { fills.add(times(SEA_MEAN, tints[i])); }
        return new Under(Rez.Drawables.Sea, Rez.Drawables.SeaTop, 18.0, 0.5, [0.32, 0.12, -0.24, 0.26] as Array<Float>, tints, fills, 6.4);
    }
    if (world.equals("vault")) {
        var tints = [0x50C8BC, 0x50C8BC, 0x48BCB4, 0x38A8A4, 0x38A8A4] as Array<Number>;
        var fills = [] as Array<Number>;
        for (var i = 0; i < tints.size(); i++) { fills.add(times(SEA_MEAN, tints[i])); }
        return new Under(Rez.Drawables.Sea, Rez.Drawables.SeaTop, 18.0, 0.35, [0.16, 0.08, -0.14, 0.12] as Array<Float>, tints, fills, 6.4);
    }
    if (world.equals("house")) {
        // The last three by the gain of their hours in art/worlds/house.py.
        var tints = [0xC8F0D8, 0xF0B888, 0xAF80C8, 0x4774C0, 0x896354] as Array<Number>;
        var fills = [] as Array<Number>;
        for (var i = 0; i < tints.size(); i++) { fills.add(times(SEA_MEAN, tints[i])); }
        var nile = new Under(Rez.Drawables.Sea, Rez.Drawables.SeaTop, 14.0, 0.4, [0.05, -0.42, -0.08, -0.7] as Array<Float>, tints, fills, 6.4);
        // As BANK in art/worlds/house.py.
        nile.bank = -28.0;
        return nile;
    }
    if (world.equals("between")) {
        return new Under(Rez.Drawables.Deep, Rez.Drawables.DeepTop, 130.0, 26.0, [0.8, 0.3, -0.5, 0.9] as Array<Float>,
            [0xFFFFFF, 0xFFFFFF, 0xF0D8F0, 0xF8D0C0, 0xFFE0C0] as Array<Number>, [0x070A1E, 0x0C1230, 0x2A2050, 0x7A4A6A, 0xE8A880] as Array<Number>, 3.2);
    }
    return null;
}

function times(a as Number, b as Number) as Number {
    return (a >> 16) * (b >> 16) / 255 << 16 | (a >> 8 & 255) * (b >> 8 & 255) / 255 << 8 | (a & 255) * (b & 255) / 255;
}

// What drifts through the air at each hour, then the sun or moon of each hour, the colour of the lamps' glow, and
// whether there is an aurora. A sun is its heading, its pixels above the horizon, its colour, 1 for a warm glow, its
// radius and 1 for a moon.
function airOf(world as String) as Array {
    if (world.equals("school")) {
        return [[AIR_MOTES, AIR_MOTES, AIR_FIREFLIES, AIR_FIREFLIES, AIR_EMBERS], [null, [-1.8, 128, 0xFFF0C0, 1, 21, 0], [-1.8, 30, 0xFF9A6A, 1, 24, 0], [0.55, 128, 0xEAF2FF, 0, 17, 1], null], 0x1C6A6C, false];
    }
    if (world.equals("vault")) {
        return [[AIR_MOTES, AIR_MOTES, AIR_MOTES, AIR_FIREFLIES, AIR_FIREFLIES], [null, null, null, null, null], 0x7A4A16, false];
    }
    if (world.equals("house")) {
        return [[AIR_SAND, AIR_SAND, AIR_FIREFLIES, AIR_FIREFLIES, AIR_EMBERS], [null, [-1.8, 110, 0xFFE8A0, 1, 24, 0], [-1.8, 22, 0xFF8A50, 1, 27, 0], [0.4, 132, 0xFFF4DC, 0, 16, 1], null], 0x7A4A16, false];
    }
    if (world.equals("fell")) {
        return [[AIR_SNOW, AIR_SNOW, AIR_SNOW, AIR_SNOW, AIR_EMBERS], [null, [-1.8, 78, 0xFFE4C8, 1, 18, 0], null, [0.3, 126, 0xF4F8FF, 0, 22, 1], null], 0x7A4A16, true];
    }
    return [[AIR_FIREFLIES, AIR_FIREFLIES, AIR_FIREFLIES, AIR_MOTES, AIR_MOTES], [null, null, null, [3.14, 24, 0xFFE0B0, 1, 26, 0], [3.14, 60, 0xFFF4D0, 1, 30, 0]], 0x4A5AA0, false];
}

// The colour of footprints, for ground that takes them.
function softOf(world as String) as Number {
    return world.equals("fell") ? 0x50405878 : world.equals("house") ? 0x40684020 : 0;
}
