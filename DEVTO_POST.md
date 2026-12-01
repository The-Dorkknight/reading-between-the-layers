---
title: "Reading between the layers: turning G-code back into a smooth CAD solid"
published: false
tags: 3dprinting, cad, opensource, python
---

Everyone who prints has G-code whose model is gone. A sliced file still knows the shape of every layer: the outer
wall is the surface, moved in by half a line width. So you can rebuild the part. The catch is the bit between
layers: stack the layers and every slope comes back as a staircase.

The trick in this write-up: a printed layer isn't a brick, it's a **sample** of the designed surface, taken at the
middle of the layer. Follow each corner of the outline up through the layers, fit a smooth curve through the samples,
and the stairs go. Whatever the print lacks more than 0.3 mm below that smooth surface is real (engraving, text), and
it gets cut back in. On my test print (a curved arm with numbers engraved up it) the depths fell into two clean groups
with nothing between 0.2 and 0.4 mm.

![keep, fill, recognise](https://raw.githubusercontent.com/The-Dorkknight/reading-between-the-layers/v1.0/paper/figures/fig-three-modes-arm.jpg)

The full paper, with the mistakes, the numbers and a defensive disclosure (so nobody can patent this and charge
hobbyists for it): https://github.com/The-Dorkknight/reading-between-the-layers

The software is Unslice, a plug-in for my Twoo STEP CAD Toolbox: https://github.com/The-Dorkknight/unslice
Only one real print has been through the new method so far, so test files and bug reports are very welcome.
