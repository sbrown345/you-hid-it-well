// Written by art/bake_pictures.py.
import Toybox.Lang;

function portrait(name as String) as ResourceId {
    if (name.equals("cat")) { return Rez.Drawables.FaceCat; }
    if (name.equals("crale")) { return Rez.Drawables.FaceCrale; }
    if (name.equals("dovic")) { return Rez.Drawables.FaceDovic; }
    if (name.equals("hori")) { return Rez.Drawables.FaceHori; }
    if (name.equals("iput")) { return Rez.Drawables.FaceIput; }
    if (name.equals("meret")) { return Rez.Drawables.FaceMeret; }
    if (name.equals("nan")) { return Rez.Drawables.FaceNan; }
    if (name.equals("oan")) { return Rez.Drawables.FaceOan; }
    if (name.equals("pell")) { return Rez.Drawables.FacePell; }
    if (name.equals("pim")) { return Rez.Drawables.FacePim; }
    if (name.equals("sael")) { return Rez.Drawables.FaceSael; }
    if (name.equals("senbi")) { return Rez.Drawables.FaceSenbi; }
    if (name.equals("setna")) { return Rez.Drawables.FaceSetna; }
    if (name.equals("tamsin")) { return Rez.Drawables.FaceTamsin; }
    if (name.equals("teague")) { return Rez.Drawables.FaceTeague; }
    if (name.equals("wat")) { return Rez.Drawables.FaceWat; }
    if (name.equals("wren")) { return Rez.Drawables.FaceWren; }
    return Rez.Drawables.FaceAthren;
}

function plate(name as String) as ResourceId {
    if (name.equals("cuff")) { return Rez.Drawables.PlateCuff; }
    if (name.equals("fell")) { return Rez.Drawables.PlateFell; }
    if (name.equals("fire")) { return Rez.Drawables.PlateFire; }
    if (name.equals("free")) { return Rez.Drawables.PlateFree; }
    if (name.equals("house")) { return Rez.Drawables.PlateHouse; }
    if (name.equals("jars")) { return Rez.Drawables.PlateJars; }
    if (name.equals("keep")) { return Rez.Drawables.PlateKeep; }
    if (name.equals("match")) { return Rez.Drawables.PlateMatch; }
    if (name.equals("nine")) { return Rez.Drawables.PlateNine; }
    if (name.equals("p1")) { return Rez.Drawables.PlateP1; }
    if (name.equals("p2")) { return Rez.Drawables.PlateP2; }
    if (name.equals("p3")) { return Rez.Drawables.PlateP3; }
    if (name.equals("platform")) { return Rez.Drawables.PlatePlatform; }
    if (name.equals("reel")) { return Rez.Drawables.PlateReel; }
    if (name.equals("school")) { return Rez.Drawables.PlateSchool; }
    if (name.equals("sea")) { return Rez.Drawables.PlateSea; }
    if (name.equals("snow")) { return Rez.Drawables.PlateSnow; }
    if (name.equals("tapes")) { return Rez.Drawables.PlateTapes; }
    if (name.equals("title")) { return Rez.Drawables.PlateTitle; }
    return Rez.Drawables.PlateBetween;
}
