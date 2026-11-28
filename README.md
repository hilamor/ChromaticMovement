# Chromatic Movement: Design Tool

For the full paper please refer to **Chromatic Movement: Embodied Interactions with Strain-Responsive Color-Changing Materials, TEI 27'** 

Hila Mor, Connie Gu, Rani Sheth, Chenjun Guo, Chia-Jung Kuo, Yutong Liu, Dor Abrahamson, Benjamin Harvey Miller, and Eric
Paulos. 2027. Chromatic Movement: Embodied Interactions with Strain-Responsive Color-Changing Materials. In Proceedings of
Twenty-first International Conference on Tangible, Embedded, and Embodied Interaction (TEI ’27). ACM, New York, NY, USA, 25 pages.
https://doi.org/10.1145/3830006.386441

Chromatic Movement is a design and fabrication system for strain-responsive, structurally-colored wearables. When the material is stretched, its nano-structure deforms and its reflected color changes continuously, with no electronics, external power, or processing. These scripts let designers preview how a pattern recorded into the material will **change color and shape as it is stretched**, before fabricating it.

Each tool takes an input image and writes an animated GIF that runs from relaxed (strain = 1, 0% elongation) to fully stretched (strain = 2, 100% elongation).

| Tool | Input | Use it for |
|---|---|---|
| [`rgbsim.py`](rgbsim.py) | Full-color (RGB) image | Patterns recorded with the three-color (R/G/B) masked projection workflow |
| [`monosim.py`](monosim.py) | Greyscale image | Patterns where grey level is mapped to a continuous range of recorded wavelengths |

### Examples

| Input | Simulated output (relaxed → 100% stretched) |
|---|---|
| <img src="examples/rgb_example.png" width="240" alt="RGB input: wavy red, yellow, green, teal and blue bands"> | <img src="examples/rgb_example_animated.gif" width="480" alt="RGB simulation: bands stretch horizontally and shift towards blue"> |
| `python rgbsim.py examples/rgb_example.png 20 0` | |
| <img src="examples/grey_example.png" width="240" alt="Greyscale input: concentric ripples"> | <img src="examples/grey_example_animated.gif" width="480" alt="Greyscale simulation: ripples stretch and their colours sweep towards blue"> |
| `python monosim.py examples/grey_example.png 20 450 750` | |

## Installation

Requires Python 3.8+.

```bash
git clone https://github.com/hilamor/ChromaticMovement.git
cd ChromaticMovement
pip install -r requirements.txt
```

Dependencies: [Pillow](https://python-pillow.org/), [NumPy](https://numpy.org/) and [Colour](https://www.colour-science.org/) (`colour-science`).

## Usage

### RGB design tool

```bash
python rgbsim.py <image> <frames> <projector_tilt_deg>
```

| Argument | Description |
|---|---|
| `image` | Input image (JPG, PNG, …). Each channel sets how strongly the red, green and blue photonic structures are recorded at that pixel. |
| `frames` | Number of frames in the output animation (≥ 2). |
| `projector_tilt_deg` | Tilt angle of the projector during recording, in degrees (`0` = normal incidence). |

Example:

```bash
python rgbsim.py my_pattern.png 20 0
```

### Greyscale design tool

```bash
python monosim.py <image> <frames> <wavelength_low_nm> <wavelength_high_nm>
```

| Argument | Description |
|---|---|
| `image` | Input image; converted to 8-bit greyscale. Grey level is mapped linearly onto the wavelength range. |
| `frames` | Number of frames in the output animation (≥ 2). |
| `wavelength_low_nm` | Recorded reflection wavelength (nm) for the darkest grey level. |
| `wavelength_high_nm` | Recorded reflection wavelength (nm) for the brightest grey level. |

Example:

```bash
python monosim.py my_gradient.png 20 450 750
```

Both tools save the result next to the input as `<image>_animated.gif`.

## How the simulation works

For each frame, the strain *s* is stepped linearly from 1 to 2.

**Color.** Each photonic structure is modeled as a Gaussian reflectance peak with 15 nm FWHM. Stretching thins the material, which blue-shifts every peak:

  λ(s) = λ₀ / √s

- **RGB tool:** three structures with relaxed peaks at λ₀ = 630 nm (red), 532 nm (green) and 440 nm (blue), scaled by 1 / cos(θ) for projector tilt θ. The input R/G/B values weight the three peaks. Pixels whose R+G+B exceeds 255 are scaled down to sum to 255, because the three structures share the material's recording capacity. Brightness is normalized once, from the relaxed state.
- **Greyscale tool:** grey level *g* (0–254) is mapped to λ₀ = λ_low + g·(λ_high − λ_low)/254. Pixels darker than `black_threshold` (default 10) are rendered black, which suppresses blue banding.

Each spectrum is converted to color under a D65 illuminant with the CIE 1931 2° standard observer, then to sRGB. Narrow-band spectra fall outside the sRGB gamut, so values are clipped.

**Shape.** The material is treated as incompressible. The image is stretched by *s* horizontally and compressed by 1/√*s* vertically, then centered on a white canvas.

## Limitations

- These are perceptual previews, not optical simulations. Displayed colors are approximate, because the real structural colors are more saturated than sRGB can show.
- Brightness normalization in the RGB tool is taken from the first frame and may be off at large projector tilt angles.
- The RGB tool processes pixels one at a time, so large images are slow. Downscale them first (e.g. to ~300 px wide) for quick iteration.

## Citation

If you use this tool, please cite:

```bibtex
@inproceedings{mor2027chromatic,
  title     = {Chromatic Movement: Embodied Interactions with Strain-Responsive Color-Changing Materials},
  author    = {Mor, Hila and Gu, Quan Connie and Sheth, Rani and Guo, Chenjun and Kuo, Chia-Jung and Liu, Yutong and Abrahamson, Dor and Miller, Benjamin Harvey and Paulos, Eric},
  booktitle = {Proceedings of the Twenty-first International Conference on Tangible, Embedded, and Embodied Interaction (TEI '27)},
  year      = {2027},
  publisher = {ACM},
  doi       = {TODO}
}
```

## License

Released under the [MIT License](LICENSE).
