"""Fixed neutral figure tones for the existing Workbench lighting."""


def style(scene):
    shading = scene.display.shading
    set_color = tuple(shading.single_color[:3]) + (1.0,)

    # Values are linear. Retain enough reflectance for the locked studio
    # lighting to describe both figures' side planes and rounded surfaces.
    lead_color = (0.69, 0.69, 0.69, 1.0)
    actor_color = (0.255, 0.255, 0.255, 1.0)

    for obj in scene.objects:
        name = obj.name.lower()
        if name.startswith("lead"):
            obj.color = lead_color
        elif name.startswith("actor"):
            obj.color = actor_color
        else:
            # OBJECT replaces SINGLE globally; explicitly preserve the
            # original set tint on every remaining object.
            obj.color = set_color

    shading.color_type = "OBJECT"
