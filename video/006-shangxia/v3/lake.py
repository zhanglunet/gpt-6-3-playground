"""A gently rippled water surface with two drifting frequencies."""

from stage import Batch, Nodes, matname, rgb


def water():
    m = matname("Water • 后湖")
    sh = Nodes(m)
    n = sh.node
    l = sh.link
    # Scattered light from the lake bed, with Fresnel-weighted specular reflections.
    geo = n("NewGeometry", -1470, 410)
    bumps = []
    for i, (sc, vel) in enumerate(
        [((0.93, 4.11, 1), (0.048, 0.208, 0)), ((3.9, 13.8, 1), (-0.303, 0.39, 0))]
    ):
        y = 400 - i * 370
        vec = sh.scale(geo.outputs["Position"], sc, -1230, y)
        offset = n("VectorMath", -1010, y, operation="ADD")
        l(vec, offset.inputs[0])
        for frame in (-119, 360):
            offset.inputs[1].default_value = tuple(v * (frame - 1) / 24 for v in vel)
            offset.inputs[1].keyframe_insert("default_value", frame=frame)
        noise = n("TexNoise", -787, y)
        noise.inputs["Scale"].default_value = 1
        noise.inputs["Detail"].default_value = 2.0 if not i else 1.35
        noise.inputs["Roughness"].default_value = 0.46
        noise.inputs["Distortion"].default_value = 0.17
        l(offset.outputs[0], noise.inputs[0])
        bumps.append(noise.outputs[0])
    mixed = sh.tint(bumps[0], bumps[1], 0.18, -530, 300)
    bump = n("Bump", -325, 300)
    bump.inputs["Strength"].default_value = 0.57
    bump.inputs["Distance"].default_value = 0.014
    l(mixed, bump.inputs["Height"])
    fres = n("Fresnel", -44, 610)
    fres.inputs[0].default_value = 1.333
    l(bump.outputs[0], fres.inputs["Normal"])
    weight = n("MapRange", 165, 610)
    weight.inputs[3].default_value = 0.21
    weight.inputs[4].default_value = 0.97
    l(fres.outputs[0], weight.inputs[0])
    reflect = n("BsdfGlossy", 20, 0)
    reflect.inputs["Roughness"].default_value = 0.035
    l(bump.outputs[0], reflect.inputs["Normal"])
    body = n("BsdfDiffuse", 0, 311)
    body.inputs[0].default_value = rgb("24433b")
    mix = n("MixShader", 420, 206)
    l(weight.outputs[0], mix.inputs[0])
    l(body.outputs[0], mix.inputs[1])
    l(reflect.outputs[0], mix.inputs[2])
    l(mix.outputs[0], n("OutputMaterial", 670, 209).inputs[0])
    B = Batch(False)
    B.quad([(-170, -160, 0), (170, -160, 0), (170, 23, 0), (-170, 23, 0)], m.name)
    B.object("湖面 • dual ripples", "04 • Water")
