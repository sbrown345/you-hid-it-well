// Written by art/sights.py.
import Toybox.Lang;

// A row, counted from the north, from west to east, each for the eye at every height in turn. Where nobody can be it is
// null.
function houseSights(row as Number) as Array<ResourceId?> {
    switch (row) {
        case 0: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x0x0, Rez.JsonData.HouseSights3x0x1, Rez.JsonData.HouseSights3x0x2,
            Rez.JsonData.HouseSights4x0x0, Rez.JsonData.HouseSights4x0x1, Rez.JsonData.HouseSights4x0x2, Rez.JsonData.HouseSights5x0x0, Rez.JsonData.HouseSights5x0x1, Rez.JsonData.HouseSights5x0x2,
            Rez.JsonData.HouseSights6x0x0, Rez.JsonData.HouseSights6x0x1, Rez.JsonData.HouseSights6x0x2, Rez.JsonData.HouseSights7x0x0, Rez.JsonData.HouseSights7x0x1, Rez.JsonData.HouseSights7x0x2,
            Rez.JsonData.HouseSights8x0x0, Rez.JsonData.HouseSights8x0x1, Rez.JsonData.HouseSights8x0x2, Rez.JsonData.HouseSights9x0x0, Rez.JsonData.HouseSights9x0x1, Rez.JsonData.HouseSights9x0x2,
            Rez.JsonData.HouseSights10x0x0, Rez.JsonData.HouseSights10x0x1, Rez.JsonData.HouseSights10x0x2, Rez.JsonData.HouseSights11x0x0, Rez.JsonData.HouseSights11x0x1, Rez.JsonData.HouseSights11x0x2,
            Rez.JsonData.HouseSights12x0x0, Rez.JsonData.HouseSights12x0x1, Rez.JsonData.HouseSights12x0x2, Rez.JsonData.HouseSights13x0x0, Rez.JsonData.HouseSights13x0x1, Rez.JsonData.HouseSights13x0x2,
            Rez.JsonData.HouseSights14x0x0, Rez.JsonData.HouseSights14x0x1, Rez.JsonData.HouseSights14x0x2, Rez.JsonData.HouseSights15x0x0, Rez.JsonData.HouseSights15x0x1, Rez.JsonData.HouseSights15x0x2,
            Rez.JsonData.HouseSights16x0x0, Rez.JsonData.HouseSights16x0x1, Rez.JsonData.HouseSights16x0x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 1: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x1x0, Rez.JsonData.HouseSights3x1x1, Rez.JsonData.HouseSights3x1x2,
            Rez.JsonData.HouseSights4x1x0, Rez.JsonData.HouseSights4x1x1, Rez.JsonData.HouseSights4x1x2, Rez.JsonData.HouseSights5x1x0, Rez.JsonData.HouseSights5x1x1, Rez.JsonData.HouseSights5x1x2,
            Rez.JsonData.HouseSights6x1x0, Rez.JsonData.HouseSights6x1x1, Rez.JsonData.HouseSights6x1x2, Rez.JsonData.HouseSights7x1x0, Rez.JsonData.HouseSights7x1x1, Rez.JsonData.HouseSights7x1x2,
            Rez.JsonData.HouseSights8x1x0, Rez.JsonData.HouseSights8x1x1, Rez.JsonData.HouseSights8x1x2, Rez.JsonData.HouseSights9x1x0, Rez.JsonData.HouseSights9x1x1, Rez.JsonData.HouseSights9x1x2,
            Rez.JsonData.HouseSights10x1x0, Rez.JsonData.HouseSights10x1x1, Rez.JsonData.HouseSights10x1x2, Rez.JsonData.HouseSights11x1x0, Rez.JsonData.HouseSights11x1x1, Rez.JsonData.HouseSights11x1x2,
            Rez.JsonData.HouseSights12x1x0, Rez.JsonData.HouseSights12x1x1, Rez.JsonData.HouseSights12x1x2, Rez.JsonData.HouseSights13x1x0, Rez.JsonData.HouseSights13x1x1, Rez.JsonData.HouseSights13x1x2,
            Rez.JsonData.HouseSights14x1x0, Rez.JsonData.HouseSights14x1x1, Rez.JsonData.HouseSights14x1x2, Rez.JsonData.HouseSights15x1x0, Rez.JsonData.HouseSights15x1x1, Rez.JsonData.HouseSights15x1x2,
            Rez.JsonData.HouseSights16x1x0, Rez.JsonData.HouseSights16x1x1, Rez.JsonData.HouseSights16x1x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 2: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x2x0, Rez.JsonData.HouseSights3x2x1, Rez.JsonData.HouseSights3x2x2,
            Rez.JsonData.HouseSights4x2x0, Rez.JsonData.HouseSights4x2x1, Rez.JsonData.HouseSights4x2x2, Rez.JsonData.HouseSights5x2x0, Rez.JsonData.HouseSights5x2x1, Rez.JsonData.HouseSights5x2x2,
            Rez.JsonData.HouseSights6x2x0, Rez.JsonData.HouseSights6x2x1, Rez.JsonData.HouseSights6x2x2, Rez.JsonData.HouseSights7x2x0, Rez.JsonData.HouseSights7x2x1, Rez.JsonData.HouseSights7x2x2,
            Rez.JsonData.HouseSights8x2x0, Rez.JsonData.HouseSights8x2x1, Rez.JsonData.HouseSights8x2x2, Rez.JsonData.HouseSights9x2x0, Rez.JsonData.HouseSights9x2x1, Rez.JsonData.HouseSights9x2x2,
            Rez.JsonData.HouseSights10x2x0, Rez.JsonData.HouseSights10x2x1, Rez.JsonData.HouseSights10x2x2, Rez.JsonData.HouseSights11x2x0, Rez.JsonData.HouseSights11x2x1, Rez.JsonData.HouseSights11x2x2,
            Rez.JsonData.HouseSights12x2x0, Rez.JsonData.HouseSights12x2x1, Rez.JsonData.HouseSights12x2x2, Rez.JsonData.HouseSights13x2x0, Rez.JsonData.HouseSights13x2x1, Rez.JsonData.HouseSights13x2x2,
            Rez.JsonData.HouseSights14x2x0, Rez.JsonData.HouseSights14x2x1, Rez.JsonData.HouseSights14x2x2, Rez.JsonData.HouseSights15x2x0, Rez.JsonData.HouseSights15x2x1, Rez.JsonData.HouseSights15x2x2,
            Rez.JsonData.HouseSights16x2x0, Rez.JsonData.HouseSights16x2x1, Rez.JsonData.HouseSights16x2x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 3: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x3x0, Rez.JsonData.HouseSights3x3x1, Rez.JsonData.HouseSights3x3x2,
            Rez.JsonData.HouseSights4x3x0, Rez.JsonData.HouseSights4x3x1, Rez.JsonData.HouseSights4x3x2, Rez.JsonData.HouseSights5x3x0, Rez.JsonData.HouseSights5x3x1, Rez.JsonData.HouseSights5x3x2,
            Rez.JsonData.HouseSights6x3x0, Rez.JsonData.HouseSights6x3x1, Rez.JsonData.HouseSights6x3x2, Rez.JsonData.HouseSights7x3x0, Rez.JsonData.HouseSights7x3x1, Rez.JsonData.HouseSights7x3x2,
            Rez.JsonData.HouseSights8x3x0, Rez.JsonData.HouseSights8x3x1, Rez.JsonData.HouseSights8x3x2, Rez.JsonData.HouseSights9x3x0, Rez.JsonData.HouseSights9x3x1, Rez.JsonData.HouseSights9x3x2,
            Rez.JsonData.HouseSights10x3x0, Rez.JsonData.HouseSights10x3x1, Rez.JsonData.HouseSights10x3x2, Rez.JsonData.HouseSights11x3x0, Rez.JsonData.HouseSights11x3x1, Rez.JsonData.HouseSights11x3x2,
            Rez.JsonData.HouseSights12x3x0, Rez.JsonData.HouseSights12x3x1, Rez.JsonData.HouseSights12x3x2, Rez.JsonData.HouseSights13x3x0, Rez.JsonData.HouseSights13x3x1, Rez.JsonData.HouseSights13x3x2,
            Rez.JsonData.HouseSights14x3x0, Rez.JsonData.HouseSights14x3x1, Rez.JsonData.HouseSights14x3x2, Rez.JsonData.HouseSights15x3x0, Rez.JsonData.HouseSights15x3x1, Rez.JsonData.HouseSights15x3x2,
            Rez.JsonData.HouseSights16x3x0, Rez.JsonData.HouseSights16x3x1, Rez.JsonData.HouseSights16x3x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 4: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x4x0, Rez.JsonData.HouseSights3x4x1, Rez.JsonData.HouseSights3x4x2,
            Rez.JsonData.HouseSights4x4x0, Rez.JsonData.HouseSights4x4x1, Rez.JsonData.HouseSights4x4x2, Rez.JsonData.HouseSights5x4x0, Rez.JsonData.HouseSights5x4x1, Rez.JsonData.HouseSights5x4x2,
            Rez.JsonData.HouseSights6x4x0, Rez.JsonData.HouseSights6x4x1, Rez.JsonData.HouseSights6x4x2, Rez.JsonData.HouseSights7x4x0, Rez.JsonData.HouseSights7x4x1, Rez.JsonData.HouseSights7x4x2,
            Rez.JsonData.HouseSights8x4x0, Rez.JsonData.HouseSights8x4x1, Rez.JsonData.HouseSights8x4x2, Rez.JsonData.HouseSights9x4x0, Rez.JsonData.HouseSights9x4x1, Rez.JsonData.HouseSights9x4x2,
            Rez.JsonData.HouseSights10x4x0, Rez.JsonData.HouseSights10x4x1, Rez.JsonData.HouseSights10x4x2, Rez.JsonData.HouseSights11x4x0, Rez.JsonData.HouseSights11x4x1, Rez.JsonData.HouseSights11x4x2,
            Rez.JsonData.HouseSights12x4x0, Rez.JsonData.HouseSights12x4x1, Rez.JsonData.HouseSights12x4x2, Rez.JsonData.HouseSights13x4x0, Rez.JsonData.HouseSights13x4x1, Rez.JsonData.HouseSights13x4x2,
            Rez.JsonData.HouseSights14x4x0, Rez.JsonData.HouseSights14x4x1, Rez.JsonData.HouseSights14x4x2, Rez.JsonData.HouseSights15x4x0, Rez.JsonData.HouseSights15x4x1, Rez.JsonData.HouseSights15x4x2,
            Rez.JsonData.HouseSights16x4x0, Rez.JsonData.HouseSights16x4x1, Rez.JsonData.HouseSights16x4x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 5: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x5x0, Rez.JsonData.HouseSights3x5x1, Rez.JsonData.HouseSights3x5x2,
            Rez.JsonData.HouseSights4x5x0, Rez.JsonData.HouseSights4x5x1, Rez.JsonData.HouseSights4x5x2, Rez.JsonData.HouseSights5x5x0, Rez.JsonData.HouseSights5x5x1, Rez.JsonData.HouseSights5x5x2,
            Rez.JsonData.HouseSights6x5x0, Rez.JsonData.HouseSights6x5x1, Rez.JsonData.HouseSights6x5x2, Rez.JsonData.HouseSights7x5x0, Rez.JsonData.HouseSights7x5x1, Rez.JsonData.HouseSights7x5x2,
            Rez.JsonData.HouseSights8x5x0, Rez.JsonData.HouseSights8x5x1, Rez.JsonData.HouseSights8x5x2, Rez.JsonData.HouseSights9x5x0, Rez.JsonData.HouseSights9x5x1, Rez.JsonData.HouseSights9x5x2,
            Rez.JsonData.HouseSights10x5x0, Rez.JsonData.HouseSights10x5x1, Rez.JsonData.HouseSights10x5x2, Rez.JsonData.HouseSights11x5x0, Rez.JsonData.HouseSights11x5x1, Rez.JsonData.HouseSights11x5x2,
            Rez.JsonData.HouseSights12x5x0, Rez.JsonData.HouseSights12x5x1, Rez.JsonData.HouseSights12x5x2, Rez.JsonData.HouseSights13x5x0, Rez.JsonData.HouseSights13x5x1, Rez.JsonData.HouseSights13x5x2,
            Rez.JsonData.HouseSights14x5x0, Rez.JsonData.HouseSights14x5x1, Rez.JsonData.HouseSights14x5x2, Rez.JsonData.HouseSights15x5x0, Rez.JsonData.HouseSights15x5x1, Rez.JsonData.HouseSights15x5x2,
            Rez.JsonData.HouseSights16x5x0, Rez.JsonData.HouseSights16x5x1, Rez.JsonData.HouseSights16x5x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 6: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x6x0, Rez.JsonData.HouseSights3x6x1, Rez.JsonData.HouseSights3x6x2,
            Rez.JsonData.HouseSights4x6x0, Rez.JsonData.HouseSights4x6x1, Rez.JsonData.HouseSights4x6x2, Rez.JsonData.HouseSights5x6x0, Rez.JsonData.HouseSights5x6x1, Rez.JsonData.HouseSights5x6x2,
            Rez.JsonData.HouseSights6x6x0, Rez.JsonData.HouseSights6x6x1, Rez.JsonData.HouseSights6x6x2, Rez.JsonData.HouseSights7x6x0, Rez.JsonData.HouseSights7x6x1, Rez.JsonData.HouseSights7x6x2,
            Rez.JsonData.HouseSights8x6x0, Rez.JsonData.HouseSights8x6x1, Rez.JsonData.HouseSights8x6x2, Rez.JsonData.HouseSights9x6x0, Rez.JsonData.HouseSights9x6x1, Rez.JsonData.HouseSights9x6x2,
            Rez.JsonData.HouseSights10x6x0, Rez.JsonData.HouseSights10x6x1, Rez.JsonData.HouseSights10x6x2, Rez.JsonData.HouseSights11x6x0, Rez.JsonData.HouseSights11x6x1, Rez.JsonData.HouseSights11x6x2,
            Rez.JsonData.HouseSights12x6x0, Rez.JsonData.HouseSights12x6x1, Rez.JsonData.HouseSights12x6x2, Rez.JsonData.HouseSights13x6x0, Rez.JsonData.HouseSights13x6x1, Rez.JsonData.HouseSights13x6x2,
            Rez.JsonData.HouseSights14x6x0, Rez.JsonData.HouseSights14x6x1, Rez.JsonData.HouseSights14x6x2, Rez.JsonData.HouseSights15x6x0, Rez.JsonData.HouseSights15x6x1, Rez.JsonData.HouseSights15x6x2,
            Rez.JsonData.HouseSights16x6x0, Rez.JsonData.HouseSights16x6x1, Rez.JsonData.HouseSights16x6x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 7: return [
            null, null, null, Rez.JsonData.HouseSights1x7x0, Rez.JsonData.HouseSights1x7x1, Rez.JsonData.HouseSights1x7x2,
            Rez.JsonData.HouseSights2x7x0, Rez.JsonData.HouseSights2x7x1, Rez.JsonData.HouseSights2x7x2, Rez.JsonData.HouseSights3x7x0, Rez.JsonData.HouseSights3x7x1, Rez.JsonData.HouseSights3x7x2,
            Rez.JsonData.HouseSights4x7x0, Rez.JsonData.HouseSights4x7x1, Rez.JsonData.HouseSights4x7x2, Rez.JsonData.HouseSights5x7x0, Rez.JsonData.HouseSights5x7x1, Rez.JsonData.HouseSights5x7x2,
            Rez.JsonData.HouseSights6x7x0, Rez.JsonData.HouseSights6x7x1, Rez.JsonData.HouseSights6x7x2, Rez.JsonData.HouseSights7x7x0, Rez.JsonData.HouseSights7x7x1, Rez.JsonData.HouseSights7x7x2,
            Rez.JsonData.HouseSights8x7x0, Rez.JsonData.HouseSights8x7x1, Rez.JsonData.HouseSights8x7x2, Rez.JsonData.HouseSights9x7x0, Rez.JsonData.HouseSights9x7x1, Rez.JsonData.HouseSights9x7x2,
            Rez.JsonData.HouseSights10x7x0, Rez.JsonData.HouseSights10x7x1, Rez.JsonData.HouseSights10x7x2, Rez.JsonData.HouseSights11x7x0, Rez.JsonData.HouseSights11x7x1, Rez.JsonData.HouseSights11x7x2,
            Rez.JsonData.HouseSights12x7x0, Rez.JsonData.HouseSights12x7x1, Rez.JsonData.HouseSights12x7x2, Rez.JsonData.HouseSights13x7x0, Rez.JsonData.HouseSights13x7x1, Rez.JsonData.HouseSights13x7x2,
            Rez.JsonData.HouseSights14x7x0, Rez.JsonData.HouseSights14x7x1, Rez.JsonData.HouseSights14x7x2, Rez.JsonData.HouseSights15x7x0, Rez.JsonData.HouseSights15x7x1, Rez.JsonData.HouseSights15x7x2,
            Rez.JsonData.HouseSights16x7x0, Rez.JsonData.HouseSights16x7x1, Rez.JsonData.HouseSights16x7x2, Rez.JsonData.HouseSights17x7x0, Rez.JsonData.HouseSights17x7x1, Rez.JsonData.HouseSights17x7x2,
            Rez.JsonData.HouseSights18x7x0, Rez.JsonData.HouseSights18x7x1, Rez.JsonData.HouseSights18x7x2, Rez.JsonData.HouseSights19x7x0, Rez.JsonData.HouseSights19x7x1, Rez.JsonData.HouseSights19x7x2
        ] as Array<ResourceId?>;
        case 8: return [
            null, null, null, Rez.JsonData.HouseSights1x8x0, Rez.JsonData.HouseSights1x8x1, Rez.JsonData.HouseSights1x8x2,
            Rez.JsonData.HouseSights2x8x0, Rez.JsonData.HouseSights2x8x1, Rez.JsonData.HouseSights2x8x2, Rez.JsonData.HouseSights3x8x0, Rez.JsonData.HouseSights3x8x1, Rez.JsonData.HouseSights3x8x2,
            Rez.JsonData.HouseSights4x8x0, Rez.JsonData.HouseSights4x8x1, Rez.JsonData.HouseSights4x8x2, Rez.JsonData.HouseSights5x8x0, Rez.JsonData.HouseSights5x8x1, Rez.JsonData.HouseSights5x8x2,
            Rez.JsonData.HouseSights6x8x0, Rez.JsonData.HouseSights6x8x1, Rez.JsonData.HouseSights6x8x2, Rez.JsonData.HouseSights7x8x0, Rez.JsonData.HouseSights7x8x1, Rez.JsonData.HouseSights7x8x2,
            Rez.JsonData.HouseSights8x8x0, Rez.JsonData.HouseSights8x8x1, Rez.JsonData.HouseSights8x8x2, Rez.JsonData.HouseSights9x8x0, Rez.JsonData.HouseSights9x8x1, Rez.JsonData.HouseSights9x8x2,
            Rez.JsonData.HouseSights10x8x0, Rez.JsonData.HouseSights10x8x1, Rez.JsonData.HouseSights10x8x2, Rez.JsonData.HouseSights11x8x0, Rez.JsonData.HouseSights11x8x1, Rez.JsonData.HouseSights11x8x2,
            Rez.JsonData.HouseSights12x8x0, Rez.JsonData.HouseSights12x8x1, Rez.JsonData.HouseSights12x8x2, Rez.JsonData.HouseSights13x8x0, Rez.JsonData.HouseSights13x8x1, Rez.JsonData.HouseSights13x8x2,
            Rez.JsonData.HouseSights14x8x0, Rez.JsonData.HouseSights14x8x1, Rez.JsonData.HouseSights14x8x2, Rez.JsonData.HouseSights15x8x0, Rez.JsonData.HouseSights15x8x1, Rez.JsonData.HouseSights15x8x2,
            Rez.JsonData.HouseSights16x8x0, Rez.JsonData.HouseSights16x8x1, Rez.JsonData.HouseSights16x8x2, Rez.JsonData.HouseSights17x8x0, Rez.JsonData.HouseSights17x8x1, Rez.JsonData.HouseSights17x8x2,
            Rez.JsonData.HouseSights18x8x0, Rez.JsonData.HouseSights18x8x1, Rez.JsonData.HouseSights18x8x2, Rez.JsonData.HouseSights19x8x0, Rez.JsonData.HouseSights19x8x1, Rez.JsonData.HouseSights19x8x2
        ] as Array<ResourceId?>;
        case 9: return [
            null, null, null, Rez.JsonData.HouseSights1x9x0, Rez.JsonData.HouseSights1x9x1, Rez.JsonData.HouseSights1x9x2,
            Rez.JsonData.HouseSights2x9x0, Rez.JsonData.HouseSights2x9x1, Rez.JsonData.HouseSights2x9x2, Rez.JsonData.HouseSights3x9x0, Rez.JsonData.HouseSights3x9x1, Rez.JsonData.HouseSights3x9x2,
            Rez.JsonData.HouseSights4x9x0, Rez.JsonData.HouseSights4x9x1, Rez.JsonData.HouseSights4x9x2, Rez.JsonData.HouseSights5x9x0, Rez.JsonData.HouseSights5x9x1, Rez.JsonData.HouseSights5x9x2,
            Rez.JsonData.HouseSights6x9x0, Rez.JsonData.HouseSights6x9x1, Rez.JsonData.HouseSights6x9x2, Rez.JsonData.HouseSights7x9x0, Rez.JsonData.HouseSights7x9x1, Rez.JsonData.HouseSights7x9x2,
            Rez.JsonData.HouseSights8x9x0, Rez.JsonData.HouseSights8x9x1, Rez.JsonData.HouseSights8x9x2, Rez.JsonData.HouseSights9x9x0, Rez.JsonData.HouseSights9x9x1, Rez.JsonData.HouseSights9x9x2,
            Rez.JsonData.HouseSights10x9x0, Rez.JsonData.HouseSights10x9x1, Rez.JsonData.HouseSights10x9x2, Rez.JsonData.HouseSights11x9x0, Rez.JsonData.HouseSights11x9x1, Rez.JsonData.HouseSights11x9x2,
            Rez.JsonData.HouseSights12x9x0, Rez.JsonData.HouseSights12x9x1, Rez.JsonData.HouseSights12x9x2, Rez.JsonData.HouseSights13x9x0, Rez.JsonData.HouseSights13x9x1, Rez.JsonData.HouseSights13x9x2,
            Rez.JsonData.HouseSights14x9x0, Rez.JsonData.HouseSights14x9x1, Rez.JsonData.HouseSights14x9x2, Rez.JsonData.HouseSights15x9x0, Rez.JsonData.HouseSights15x9x1, Rez.JsonData.HouseSights15x9x2,
            Rez.JsonData.HouseSights16x9x0, Rez.JsonData.HouseSights16x9x1, Rez.JsonData.HouseSights16x9x2, Rez.JsonData.HouseSights17x9x0, Rez.JsonData.HouseSights17x9x1, Rez.JsonData.HouseSights17x9x2,
            Rez.JsonData.HouseSights18x9x0, Rez.JsonData.HouseSights18x9x1, Rez.JsonData.HouseSights18x9x2, Rez.JsonData.HouseSights19x9x0, Rez.JsonData.HouseSights19x9x1, Rez.JsonData.HouseSights19x9x2
        ] as Array<ResourceId?>;
        case 10: return [
            null, null, null, Rez.JsonData.HouseSights1x10x0, Rez.JsonData.HouseSights1x10x1, Rez.JsonData.HouseSights1x10x2,
            Rez.JsonData.HouseSights2x10x0, Rez.JsonData.HouseSights2x10x1, Rez.JsonData.HouseSights2x10x2, Rez.JsonData.HouseSights3x10x0, Rez.JsonData.HouseSights3x10x1, Rez.JsonData.HouseSights3x10x2,
            Rez.JsonData.HouseSights4x10x0, Rez.JsonData.HouseSights4x10x1, Rez.JsonData.HouseSights4x10x2, Rez.JsonData.HouseSights5x10x0, Rez.JsonData.HouseSights5x10x1, Rez.JsonData.HouseSights5x10x2,
            Rez.JsonData.HouseSights6x10x0, Rez.JsonData.HouseSights6x10x1, Rez.JsonData.HouseSights6x10x2, Rez.JsonData.HouseSights7x10x0, Rez.JsonData.HouseSights7x10x1, Rez.JsonData.HouseSights7x10x2,
            Rez.JsonData.HouseSights8x10x0, Rez.JsonData.HouseSights8x10x1, Rez.JsonData.HouseSights8x10x2, Rez.JsonData.HouseSights9x10x0, Rez.JsonData.HouseSights9x10x1, Rez.JsonData.HouseSights9x10x2,
            Rez.JsonData.HouseSights10x10x0, Rez.JsonData.HouseSights10x10x1, Rez.JsonData.HouseSights10x10x2, Rez.JsonData.HouseSights11x10x0, Rez.JsonData.HouseSights11x10x1, Rez.JsonData.HouseSights11x10x2,
            Rez.JsonData.HouseSights12x10x0, Rez.JsonData.HouseSights12x10x1, Rez.JsonData.HouseSights12x10x2, Rez.JsonData.HouseSights13x10x0, Rez.JsonData.HouseSights13x10x1, Rez.JsonData.HouseSights13x10x2,
            Rez.JsonData.HouseSights14x10x0, Rez.JsonData.HouseSights14x10x1, Rez.JsonData.HouseSights14x10x2, Rez.JsonData.HouseSights15x10x0, Rez.JsonData.HouseSights15x10x1, Rez.JsonData.HouseSights15x10x2,
            Rez.JsonData.HouseSights16x10x0, Rez.JsonData.HouseSights16x10x1, Rez.JsonData.HouseSights16x10x2, Rez.JsonData.HouseSights17x10x0, Rez.JsonData.HouseSights17x10x1, Rez.JsonData.HouseSights17x10x2,
            Rez.JsonData.HouseSights18x10x0, Rez.JsonData.HouseSights18x10x1, Rez.JsonData.HouseSights18x10x2, Rez.JsonData.HouseSights19x10x0, Rez.JsonData.HouseSights19x10x1, Rez.JsonData.HouseSights19x10x2
        ] as Array<ResourceId?>;
        case 11: return [
            null, null, null, Rez.JsonData.HouseSights1x11x0, Rez.JsonData.HouseSights1x11x1, Rez.JsonData.HouseSights1x11x2,
            Rez.JsonData.HouseSights2x11x0, Rez.JsonData.HouseSights2x11x1, Rez.JsonData.HouseSights2x11x2, Rez.JsonData.HouseSights3x11x0, Rez.JsonData.HouseSights3x11x1, Rez.JsonData.HouseSights3x11x2,
            Rez.JsonData.HouseSights4x11x0, Rez.JsonData.HouseSights4x11x1, Rez.JsonData.HouseSights4x11x2, Rez.JsonData.HouseSights5x11x0, Rez.JsonData.HouseSights5x11x1, Rez.JsonData.HouseSights5x11x2,
            Rez.JsonData.HouseSights6x11x0, Rez.JsonData.HouseSights6x11x1, Rez.JsonData.HouseSights6x11x2, Rez.JsonData.HouseSights7x11x0, Rez.JsonData.HouseSights7x11x1, Rez.JsonData.HouseSights7x11x2,
            Rez.JsonData.HouseSights8x11x0, Rez.JsonData.HouseSights8x11x1, Rez.JsonData.HouseSights8x11x2, Rez.JsonData.HouseSights9x11x0, Rez.JsonData.HouseSights9x11x1, Rez.JsonData.HouseSights9x11x2,
            Rez.JsonData.HouseSights10x11x0, Rez.JsonData.HouseSights10x11x1, Rez.JsonData.HouseSights10x11x2, Rez.JsonData.HouseSights11x11x0, Rez.JsonData.HouseSights11x11x1, Rez.JsonData.HouseSights11x11x2,
            Rez.JsonData.HouseSights12x11x0, Rez.JsonData.HouseSights12x11x1, Rez.JsonData.HouseSights12x11x2, Rez.JsonData.HouseSights13x11x0, Rez.JsonData.HouseSights13x11x1, Rez.JsonData.HouseSights13x11x2,
            Rez.JsonData.HouseSights14x11x0, Rez.JsonData.HouseSights14x11x1, Rez.JsonData.HouseSights14x11x2, Rez.JsonData.HouseSights15x11x0, Rez.JsonData.HouseSights15x11x1, Rez.JsonData.HouseSights15x11x2,
            Rez.JsonData.HouseSights16x11x0, Rez.JsonData.HouseSights16x11x1, Rez.JsonData.HouseSights16x11x2, Rez.JsonData.HouseSights17x11x0, Rez.JsonData.HouseSights17x11x1, Rez.JsonData.HouseSights17x11x2,
            Rez.JsonData.HouseSights18x11x0, Rez.JsonData.HouseSights18x11x1, Rez.JsonData.HouseSights18x11x2, Rez.JsonData.HouseSights19x11x0, Rez.JsonData.HouseSights19x11x1, Rez.JsonData.HouseSights19x11x2
        ] as Array<ResourceId?>;
        case 12: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x12x0, Rez.JsonData.HouseSights3x12x1, Rez.JsonData.HouseSights3x12x2,
            Rez.JsonData.HouseSights4x12x0, Rez.JsonData.HouseSights4x12x1, Rez.JsonData.HouseSights4x12x2, Rez.JsonData.HouseSights5x12x0, Rez.JsonData.HouseSights5x12x1, Rez.JsonData.HouseSights5x12x2,
            Rez.JsonData.HouseSights6x12x0, Rez.JsonData.HouseSights6x12x1, Rez.JsonData.HouseSights6x12x2, Rez.JsonData.HouseSights7x12x0, Rez.JsonData.HouseSights7x12x1, Rez.JsonData.HouseSights7x12x2,
            Rez.JsonData.HouseSights8x12x0, Rez.JsonData.HouseSights8x12x1, Rez.JsonData.HouseSights8x12x2, Rez.JsonData.HouseSights9x12x0, Rez.JsonData.HouseSights9x12x1, Rez.JsonData.HouseSights9x12x2,
            Rez.JsonData.HouseSights10x12x0, Rez.JsonData.HouseSights10x12x1, Rez.JsonData.HouseSights10x12x2, Rez.JsonData.HouseSights11x12x0, Rez.JsonData.HouseSights11x12x1, Rez.JsonData.HouseSights11x12x2,
            Rez.JsonData.HouseSights12x12x0, Rez.JsonData.HouseSights12x12x1, Rez.JsonData.HouseSights12x12x2, Rez.JsonData.HouseSights13x12x0, Rez.JsonData.HouseSights13x12x1, Rez.JsonData.HouseSights13x12x2,
            Rez.JsonData.HouseSights14x12x0, Rez.JsonData.HouseSights14x12x1, Rez.JsonData.HouseSights14x12x2, Rez.JsonData.HouseSights15x12x0, Rez.JsonData.HouseSights15x12x1, Rez.JsonData.HouseSights15x12x2,
            Rez.JsonData.HouseSights16x12x0, Rez.JsonData.HouseSights16x12x1, Rez.JsonData.HouseSights16x12x2, Rez.JsonData.HouseSights17x12x0, Rez.JsonData.HouseSights17x12x1, Rez.JsonData.HouseSights17x12x2,
            Rez.JsonData.HouseSights18x12x0, Rez.JsonData.HouseSights18x12x1, Rez.JsonData.HouseSights18x12x2, Rez.JsonData.HouseSights19x12x0, Rez.JsonData.HouseSights19x12x1, Rez.JsonData.HouseSights19x12x2
        ] as Array<ResourceId?>;
        case 13: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x13x0, Rez.JsonData.HouseSights3x13x1, Rez.JsonData.HouseSights3x13x2,
            Rez.JsonData.HouseSights4x13x0, Rez.JsonData.HouseSights4x13x1, Rez.JsonData.HouseSights4x13x2, Rez.JsonData.HouseSights5x13x0, Rez.JsonData.HouseSights5x13x1, Rez.JsonData.HouseSights5x13x2,
            Rez.JsonData.HouseSights6x13x0, Rez.JsonData.HouseSights6x13x1, Rez.JsonData.HouseSights6x13x2, Rez.JsonData.HouseSights7x13x0, Rez.JsonData.HouseSights7x13x1, Rez.JsonData.HouseSights7x13x2,
            Rez.JsonData.HouseSights8x13x0, Rez.JsonData.HouseSights8x13x1, Rez.JsonData.HouseSights8x13x2, Rez.JsonData.HouseSights9x13x0, Rez.JsonData.HouseSights9x13x1, Rez.JsonData.HouseSights9x13x2,
            Rez.JsonData.HouseSights10x13x0, Rez.JsonData.HouseSights10x13x1, Rez.JsonData.HouseSights10x13x2, Rez.JsonData.HouseSights11x13x0, Rez.JsonData.HouseSights11x13x1, Rez.JsonData.HouseSights11x13x2,
            Rez.JsonData.HouseSights12x13x0, Rez.JsonData.HouseSights12x13x1, Rez.JsonData.HouseSights12x13x2, Rez.JsonData.HouseSights13x13x0, Rez.JsonData.HouseSights13x13x1, Rez.JsonData.HouseSights13x13x2,
            Rez.JsonData.HouseSights14x13x0, Rez.JsonData.HouseSights14x13x1, Rez.JsonData.HouseSights14x13x2, Rez.JsonData.HouseSights15x13x0, Rez.JsonData.HouseSights15x13x1, Rez.JsonData.HouseSights15x13x2,
            Rez.JsonData.HouseSights16x13x0, Rez.JsonData.HouseSights16x13x1, Rez.JsonData.HouseSights16x13x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 14: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x14x0, Rez.JsonData.HouseSights3x14x1, Rez.JsonData.HouseSights3x14x2,
            Rez.JsonData.HouseSights4x14x0, Rez.JsonData.HouseSights4x14x1, Rez.JsonData.HouseSights4x14x2, Rez.JsonData.HouseSights5x14x0, Rez.JsonData.HouseSights5x14x1, Rez.JsonData.HouseSights5x14x2,
            Rez.JsonData.HouseSights6x14x0, Rez.JsonData.HouseSights6x14x1, Rez.JsonData.HouseSights6x14x2, Rez.JsonData.HouseSights7x14x0, Rez.JsonData.HouseSights7x14x1, Rez.JsonData.HouseSights7x14x2,
            Rez.JsonData.HouseSights8x14x0, Rez.JsonData.HouseSights8x14x1, Rez.JsonData.HouseSights8x14x2, Rez.JsonData.HouseSights9x14x0, Rez.JsonData.HouseSights9x14x1, Rez.JsonData.HouseSights9x14x2,
            Rez.JsonData.HouseSights10x14x0, Rez.JsonData.HouseSights10x14x1, Rez.JsonData.HouseSights10x14x2, Rez.JsonData.HouseSights11x14x0, Rez.JsonData.HouseSights11x14x1, Rez.JsonData.HouseSights11x14x2,
            Rez.JsonData.HouseSights12x14x0, Rez.JsonData.HouseSights12x14x1, Rez.JsonData.HouseSights12x14x2, Rez.JsonData.HouseSights13x14x0, Rez.JsonData.HouseSights13x14x1, Rez.JsonData.HouseSights13x14x2,
            Rez.JsonData.HouseSights14x14x0, Rez.JsonData.HouseSights14x14x1, Rez.JsonData.HouseSights14x14x2, Rez.JsonData.HouseSights15x14x0, Rez.JsonData.HouseSights15x14x1, Rez.JsonData.HouseSights15x14x2,
            Rez.JsonData.HouseSights16x14x0, Rez.JsonData.HouseSights16x14x1, Rez.JsonData.HouseSights16x14x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 15: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x15x0, Rez.JsonData.HouseSights3x15x1, Rez.JsonData.HouseSights3x15x2,
            Rez.JsonData.HouseSights4x15x0, Rez.JsonData.HouseSights4x15x1, Rez.JsonData.HouseSights4x15x2, Rez.JsonData.HouseSights5x15x0, Rez.JsonData.HouseSights5x15x1, Rez.JsonData.HouseSights5x15x2,
            Rez.JsonData.HouseSights6x15x0, Rez.JsonData.HouseSights6x15x1, Rez.JsonData.HouseSights6x15x2, Rez.JsonData.HouseSights7x15x0, Rez.JsonData.HouseSights7x15x1, Rez.JsonData.HouseSights7x15x2,
            Rez.JsonData.HouseSights8x15x0, Rez.JsonData.HouseSights8x15x1, Rez.JsonData.HouseSights8x15x2, Rez.JsonData.HouseSights9x15x0, Rez.JsonData.HouseSights9x15x1, Rez.JsonData.HouseSights9x15x2,
            Rez.JsonData.HouseSights10x15x0, Rez.JsonData.HouseSights10x15x1, Rez.JsonData.HouseSights10x15x2, Rez.JsonData.HouseSights11x15x0, Rez.JsonData.HouseSights11x15x1, Rez.JsonData.HouseSights11x15x2,
            Rez.JsonData.HouseSights12x15x0, Rez.JsonData.HouseSights12x15x1, Rez.JsonData.HouseSights12x15x2, Rez.JsonData.HouseSights13x15x0, Rez.JsonData.HouseSights13x15x1, Rez.JsonData.HouseSights13x15x2,
            Rez.JsonData.HouseSights14x15x0, Rez.JsonData.HouseSights14x15x1, Rez.JsonData.HouseSights14x15x2, Rez.JsonData.HouseSights15x15x0, Rez.JsonData.HouseSights15x15x1, Rez.JsonData.HouseSights15x15x2,
            Rez.JsonData.HouseSights16x15x0, Rez.JsonData.HouseSights16x15x1, Rez.JsonData.HouseSights16x15x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 16: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x16x0, Rez.JsonData.HouseSights3x16x1, Rez.JsonData.HouseSights3x16x2,
            Rez.JsonData.HouseSights4x16x0, Rez.JsonData.HouseSights4x16x1, Rez.JsonData.HouseSights4x16x2, Rez.JsonData.HouseSights5x16x0, Rez.JsonData.HouseSights5x16x1, Rez.JsonData.HouseSights5x16x2,
            Rez.JsonData.HouseSights6x16x0, Rez.JsonData.HouseSights6x16x1, Rez.JsonData.HouseSights6x16x2, Rez.JsonData.HouseSights7x16x0, Rez.JsonData.HouseSights7x16x1, Rez.JsonData.HouseSights7x16x2,
            Rez.JsonData.HouseSights8x16x0, Rez.JsonData.HouseSights8x16x1, Rez.JsonData.HouseSights8x16x2, Rez.JsonData.HouseSights9x16x0, Rez.JsonData.HouseSights9x16x1, Rez.JsonData.HouseSights9x16x2,
            Rez.JsonData.HouseSights10x16x0, Rez.JsonData.HouseSights10x16x1, Rez.JsonData.HouseSights10x16x2, Rez.JsonData.HouseSights11x16x0, Rez.JsonData.HouseSights11x16x1, Rez.JsonData.HouseSights11x16x2,
            Rez.JsonData.HouseSights12x16x0, Rez.JsonData.HouseSights12x16x1, Rez.JsonData.HouseSights12x16x2, Rez.JsonData.HouseSights13x16x0, Rez.JsonData.HouseSights13x16x1, Rez.JsonData.HouseSights13x16x2,
            Rez.JsonData.HouseSights14x16x0, Rez.JsonData.HouseSights14x16x1, Rez.JsonData.HouseSights14x16x2, Rez.JsonData.HouseSights15x16x0, Rez.JsonData.HouseSights15x16x1, Rez.JsonData.HouseSights15x16x2,
            Rez.JsonData.HouseSights16x16x0, Rez.JsonData.HouseSights16x16x1, Rez.JsonData.HouseSights16x16x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 17: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x17x0, Rez.JsonData.HouseSights3x17x1, Rez.JsonData.HouseSights3x17x2,
            Rez.JsonData.HouseSights4x17x0, Rez.JsonData.HouseSights4x17x1, Rez.JsonData.HouseSights4x17x2, Rez.JsonData.HouseSights5x17x0, Rez.JsonData.HouseSights5x17x1, Rez.JsonData.HouseSights5x17x2,
            Rez.JsonData.HouseSights6x17x0, Rez.JsonData.HouseSights6x17x1, Rez.JsonData.HouseSights6x17x2, Rez.JsonData.HouseSights7x17x0, Rez.JsonData.HouseSights7x17x1, Rez.JsonData.HouseSights7x17x2,
            Rez.JsonData.HouseSights8x17x0, Rez.JsonData.HouseSights8x17x1, Rez.JsonData.HouseSights8x17x2, Rez.JsonData.HouseSights9x17x0, Rez.JsonData.HouseSights9x17x1, Rez.JsonData.HouseSights9x17x2,
            Rez.JsonData.HouseSights10x17x0, Rez.JsonData.HouseSights10x17x1, Rez.JsonData.HouseSights10x17x2, Rez.JsonData.HouseSights11x17x0, Rez.JsonData.HouseSights11x17x1, Rez.JsonData.HouseSights11x17x2,
            Rez.JsonData.HouseSights12x17x0, Rez.JsonData.HouseSights12x17x1, Rez.JsonData.HouseSights12x17x2, Rez.JsonData.HouseSights13x17x0, Rez.JsonData.HouseSights13x17x1, Rez.JsonData.HouseSights13x17x2,
            Rez.JsonData.HouseSights14x17x0, Rez.JsonData.HouseSights14x17x1, Rez.JsonData.HouseSights14x17x2, Rez.JsonData.HouseSights15x17x0, Rez.JsonData.HouseSights15x17x1, Rez.JsonData.HouseSights15x17x2,
            Rez.JsonData.HouseSights16x17x0, Rez.JsonData.HouseSights16x17x1, Rez.JsonData.HouseSights16x17x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 18: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x18x0, Rez.JsonData.HouseSights3x18x1, Rez.JsonData.HouseSights3x18x2,
            Rez.JsonData.HouseSights4x18x0, Rez.JsonData.HouseSights4x18x1, Rez.JsonData.HouseSights4x18x2, Rez.JsonData.HouseSights5x18x0, Rez.JsonData.HouseSights5x18x1, Rez.JsonData.HouseSights5x18x2,
            Rez.JsonData.HouseSights6x18x0, Rez.JsonData.HouseSights6x18x1, Rez.JsonData.HouseSights6x18x2, Rez.JsonData.HouseSights7x18x0, Rez.JsonData.HouseSights7x18x1, Rez.JsonData.HouseSights7x18x2,
            Rez.JsonData.HouseSights8x18x0, Rez.JsonData.HouseSights8x18x1, Rez.JsonData.HouseSights8x18x2, Rez.JsonData.HouseSights9x18x0, Rez.JsonData.HouseSights9x18x1, Rez.JsonData.HouseSights9x18x2,
            Rez.JsonData.HouseSights10x18x0, Rez.JsonData.HouseSights10x18x1, Rez.JsonData.HouseSights10x18x2, Rez.JsonData.HouseSights11x18x0, Rez.JsonData.HouseSights11x18x1, Rez.JsonData.HouseSights11x18x2,
            Rez.JsonData.HouseSights12x18x0, Rez.JsonData.HouseSights12x18x1, Rez.JsonData.HouseSights12x18x2, Rez.JsonData.HouseSights13x18x0, Rez.JsonData.HouseSights13x18x1, Rez.JsonData.HouseSights13x18x2,
            Rez.JsonData.HouseSights14x18x0, Rez.JsonData.HouseSights14x18x1, Rez.JsonData.HouseSights14x18x2, Rez.JsonData.HouseSights15x18x0, Rez.JsonData.HouseSights15x18x1, Rez.JsonData.HouseSights15x18x2,
            Rez.JsonData.HouseSights16x18x0, Rez.JsonData.HouseSights16x18x1, Rez.JsonData.HouseSights16x18x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
        case 19: return [
            null, null, null, null, null, null,
            null, null, null, Rez.JsonData.HouseSights3x19x0, Rez.JsonData.HouseSights3x19x1, Rez.JsonData.HouseSights3x19x2,
            Rez.JsonData.HouseSights4x19x0, Rez.JsonData.HouseSights4x19x1, Rez.JsonData.HouseSights4x19x2, Rez.JsonData.HouseSights5x19x0, Rez.JsonData.HouseSights5x19x1, Rez.JsonData.HouseSights5x19x2,
            Rez.JsonData.HouseSights6x19x0, Rez.JsonData.HouseSights6x19x1, Rez.JsonData.HouseSights6x19x2, Rez.JsonData.HouseSights7x19x0, Rez.JsonData.HouseSights7x19x1, Rez.JsonData.HouseSights7x19x2,
            Rez.JsonData.HouseSights8x19x0, Rez.JsonData.HouseSights8x19x1, Rez.JsonData.HouseSights8x19x2, Rez.JsonData.HouseSights9x19x0, Rez.JsonData.HouseSights9x19x1, Rez.JsonData.HouseSights9x19x2,
            Rez.JsonData.HouseSights10x19x0, Rez.JsonData.HouseSights10x19x1, Rez.JsonData.HouseSights10x19x2, Rez.JsonData.HouseSights11x19x0, Rez.JsonData.HouseSights11x19x1, Rez.JsonData.HouseSights11x19x2,
            Rez.JsonData.HouseSights12x19x0, Rez.JsonData.HouseSights12x19x1, Rez.JsonData.HouseSights12x19x2, Rez.JsonData.HouseSights13x19x0, Rez.JsonData.HouseSights13x19x1, Rez.JsonData.HouseSights13x19x2,
            Rez.JsonData.HouseSights14x19x0, Rez.JsonData.HouseSights14x19x1, Rez.JsonData.HouseSights14x19x2, Rez.JsonData.HouseSights15x19x0, Rez.JsonData.HouseSights15x19x1, Rez.JsonData.HouseSights15x19x2,
            Rez.JsonData.HouseSights16x19x0, Rez.JsonData.HouseSights16x19x1, Rez.JsonData.HouseSights16x19x2, null, null, null,
            null, null, null, null, null, null
        ] as Array<ResourceId?>;
    }
    return [];
}
