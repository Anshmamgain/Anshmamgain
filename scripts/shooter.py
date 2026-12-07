#!/usr/bin/env python3
"""The space shooter, inverted: white space, black stars. Ship, enemies and bullets stay as upstream.

Wraps czl9707/gh-space-shooter (pip: gh-space-shooter). It takes its colours from
RenderContext.darkmode() and draws stars in white, so this file swaps those two things
and then runs the normal CLI.

Run (GitHub Actions does this daily):
  GH_TOKEN=... python scripts/shooter.py Anshmamgain --output assets/space-shooter.webp --strategy random
"""
from gh_space_shooter.game.render_context import RenderContext
from gh_space_shooter.game.drawables import starfield

_upstream = RenderContext.darkmode


def _white_space():
    ctx = _upstream()
    ctx.background_color = (255, 255, 255)
    ctx.grid_color = (235, 237, 240)  # GitHub's own empty-cell grey
    return ctx


RenderContext.darkmode = staticmethod(_white_space)


def _black_stars(self, draw, context):
    for star in self.stars:
        x, y = context.get_cell_position(star["x"], star["y"])
        v = 255 - int(255 * star["brightness"])  # bright star -> near black
        colour = (v, v, v, 255)
        if star["size"] == 1:
            draw.point([(x, y)], fill=colour)
        else:
            draw.rectangle([x, y, x + star["size"] - 1, y + star["size"] - 1], fill=colour)
    # thin near-black frame, so the white game doesn't float on GitHub's white page
    w, h = draw.im.size
    draw.rectangle([0, 0, w - 1, h - 1], outline=(10, 10, 10, 255), width=2)


starfield.Starfield.draw = _black_stars

from gh_space_shooter.cli import app  # noqa: E402  (import after the patch)

if __name__ == "__main__":
    app()
