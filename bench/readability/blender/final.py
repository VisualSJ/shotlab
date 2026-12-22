"""Fixed neutral figure tones for the existing Workbench lighting."""


def style(scene):
    shading = scene.display.shading
    set_color = tuple(shading.single_color[:3]) + (1.0,)

    # Lower reflectance increases separation from the pale set while
    # preserving the studio light's existing form and side-plane variation.
    lead_color = (0.60, 0.60, 0.60, 1.0)
    actor_color = (0.195, 0.195, 0.195, 1.0)

    for obj in scene.objects:
        name = obj.name.lower()
        if name.startswith("lead"):
            obj.color = lead_color
        elif name.startswith("actor"):
            obj.color = actor_color
        else:
            obj.color = set_color

    shading.color_type = "OBJECT"
