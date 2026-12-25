# Dehancer Pro v7 controls

Read from Dehancer Pro 7.3.4 and 7.0.1 in Resolve Studio 21.2.2. Differences between the two are noted. The names in the second column are the ones that Dehancer shows on screen. A switch takes `true` or `false`.

Contents: [Dropdowns](#dropdowns) · [Film stocks](#film-stocks) · [Sliders and switches](#sliders-and-switches)

## Dropdowns

| Id | On screen | Values |
|---|---|---|
| `inputSource` | Input Source | `rec_709_g22`, `rec_2020_g22`, `apple_gamma`, `aces_cct_ap1`, `dvr_wg_rec709`, `dvr_wg_intermediate`, `cineon_log`, `camera` |
| `printProfileList` | Print Profile | `linear`, `cineon:film-log`, `fujifilm:fujifilm-3513-print-film:fujifilm:color-print-film`, `kodak:2383:kodak:print-film`, `kodak:endura-glossy:paper` |
| `grainProfileSelector` | Film Grain Profile | `custom`, `8mm50`, `8mm250`, `8mm500`, `16mm50`, `16mm250`, `16mm500`, `35mm50`, `35mm250`, `35mm500`, `65mm50`, `65mm250`, `65mm500` |
| `halationProfileSelector` | Halation Profile | `custom`, `8mm`, `8mm_no_remjet`, `16mm`, `16mm_no_remjet`, `35mm`, `35mm_no_remjet`, `65mm`, `65mm_no_remjet` |
| `bloomProfileSelector` | Bloom Profile | `custom`, `8mm`, `16mm`, `35mm`, `65mm` |
| `precisionComputation` | Quality | `half`, `normal` |
| `overscanGateSelector` | Overscan Gate Type (not in 7.0.1) | `film_gates_super_8mm_133`, `film_gates_standard_16mm_137`, `film_gates_super_16mm_166`, `film_gates_ultra_16mm_185`, `film_gates_academy_super_35mm_137`, `film_gates_widescreen_35mm_185`, `film_gates_ultra_panavision_65mm_276` |
| `overscanGateShapeShapeSelector` | Overscan Gate Shape (not in 7.0.1) | `film_gate_neat_normal`, `film_gate_neat_sharp`, `film_gate_neat_rounded`, `film_gate_empty` |
| `colorMode` | Expand Color Mode | `Normal`, `Luma` |
| `grainResolutionType` | Film Grain Film Type | `Negative`, `Positive` |
| `grainTypeGenerator` | Film Grain Mode | `Analogue`, `Noise` |
| `overscanPerforationType` | Overscan Perforation Mode (not in 7.0.1) | `Negative`, `Positive`, `OFF` |
| `overscanOrientation` | Overscan Film Orientation (not in 7.0.1) | `Vertical`, `Horizontal` |
| `profileList` | Film Profile | see below |

`filmBreathProfileSelector` and `gateWeaveProfileSelector` take the same values as the bloom profile. `filmDamageGlobalPresetSelector` takes `custom`, `super_8mm`, `super_16mm`, `super_35mm` or `65_70mm`.

## Film stocks

The 63 values for `profileList`. The list depends on which profiles Dehancer has downloaded, so a misspelt or missing name is not caught by the scripts.

- `adox-color-implosion-100`
- `agfa-agfacolor-100`
- `agfa-agfacolor-portrait-xps-160`
- `agfa-agfacolor-xrs-200--exp.-1991-`
- `agfa-chrome-rsx-ii-200--exp.-2006-`
- `agfa-scala-200x`
- `ambrotype-anatole-green`
- `astrum-color-negative-125`
- `cinestill-50d`
- `cinestill-800t`
- `fuji-eterna-vivid-500-2013`
- `fuji-reala-500d--exp.2013-`
- `fujichrome-cdu-ii--cross-`
- `fujichrome-provia-100f`
- `fujichrome-velvia-100`
- `fujichrome-velvia-50`
- `fujicolor-100`
- `fujicolor-c200`
- `fujicolor-natura-1600`
- `fujicolor-print-industrial-100`
- `fujicolor-print-industrial-400`
- `fujicolor-pro-400h`
- `fujicolor-superia-1600`
- `fujicolor-superia-200`
- `fujifilm-fp-100c`
- `fujifilm-instax`
- `fujifilm-instax--digital-intermediate-`
- `fujifilm-neopan-acros-100`
- `ilford-hp5-plus-400`
- `ilford-xp2-super-400`
- `kodak-aerocolor-iv-125`
- `kodak-color-plus-200`
- `kodak-eastman-double-x-5222`
- `kodak-ektachrome-e100-2017`
- `kodak-ektar-100`
- `kodak-ektar-25-exp-1996`
- `kodak-gold-200`
- `kodak-kodachrome-64-experimental`
- `kodak-plus-x-pan-125--exp.-1979-`
- `kodak-portra-160`
- `kodak-portra-160nc`
- `kodak-portra-160vc`
- `kodak-portra-400`
- `kodak-portra-800`
- `kodak-pro-image-100`
- `kodak-supra-100`
- `kodak-ultramax-400`
- `kodak-vision3-200t`
- `kodak-vision3-250d`
- `kodak-vision3-500t`
- `kodak-vision3-50d`
- `konica-centuria-100-dnp`
- `konica-impresa-50-exp.-2006`
- `konica-minolta-vx400-super`
- `lomochrome-metropolis-xr-100-400`
- `lomochrome-purple-xr-100-400`
- `orwo-chrom-ut21-daylight--exp.-1992-`
- `polaroid-polachrome-35-mm-exp-1986`
- `polaroid-type-100-sepia-exp-2009`
- `prokudin-gorskiy-1906-experimental`
- `rollei-cn200`
- `rollei-ortho-25`
- `svema-type-42-exp-1991`

## Sliders and switches

### Input

| Id | On screen | Range | Default |
|---|---|---|---|
| `cameraExposureComp` | Exposure Comp. (stops) | -3 to 3 | 0 |
| `inputTemperature` | Temperature Comp. | -100 to 100 | 0 |
| `inputTint` | Tint Comp. | -100 to 100 | 0 |
| `cameraCAReductionAmount` | Defringe | 0 to 100 | 50 |
| `cameraCAReductionDetails` | Defringe Radius | 0 to 100 | 50 |
| `inputEnabled` | Defringe on | switch | off |

### Film

| Id | On screen | Range | Default |
|---|---|---|---|
| `profileEnabled` | Film on | switch | on |
| `indexISO` | Push/Pull (stops) | -2 to 2 | 0 |

### Film Developer

| Id | On screen | Range | Default |
|---|---|---|---|
| `developerEnabled` | Film Developer on | switch | off |
| `developerContrastGain` | Contrast Boost | -100 to 100 | 0 |
| `developerContrastBase` | Gamma Correction | -50 to 50 | 0 |
| `developerContrastColor` | Color Separation | 0 to 100 | 100 |
| `developerColorBoost` | Color Boost | -100 to 100 | 0 |

### Film Compression

| Id | On screen | Range | Default |
|---|---|---|---|
| `filmCompressionGroupEnabled` | Film Compression on | switch | off |
| `compressionLevel` | Impact | 0 to 100 | 60 |
| `compressionWhitePoint` | White Point | 50 to 120 | 100 |
| `compressionToneRange` | Tonal Range | 0 to 100 | 30 |
| `compressionPreserveSaturation` | Color Density | 0 to 100 | 50 |

### Expand

| Id | On screen | Range | Default |
|---|---|---|---|
| `expandEnabled` | Expand on | switch | on |
| `blackPoint` | Black Point | -20 to 30 | 0 |
| `whitePoint` | White Point | 30 to 120 | 100 |

### Print

| Id | On screen | Range | Default |
|---|---|---|---|
| `printCorrectionEnabled` | Print on | switch | on |
| `printIndexISO` | Target White | -2 to 2 | 0 |
| `printCorrectionExposure` | Exposure (stops) | -3 to 3 | 0 |
| `printCorrectionContrast` | Tonal Contrast | -50 to 50 | 0 |
| `printCorrectionColorDensity` | Color Density | -100 to 100 | 0 |
| `printCorrectionSaturation` | Saturation | 0 to 100 | 100 |
| `printCorrectionFilmEmulation` | Analogue Range Limiter | switch | off |

### Color Head

| Id | On screen | Range | Default |
|---|---|---|---|
| `colorHeadEnabled` | Color Head on | switch | off |
| `slideColorHeadYellow` | Yellow - Blue | -50 to 50 | 0 |
| `slideColorHeadMagenta` | Magenta - Green | -50 to 50 | 0 |
| `slideColorHeadCyan` | Cyan - Red | -50 to 50 | 0 |
| `colorHeadShadowsHue` | Shadows Tone | -100 to 100 | 0 |
| `colorHeadMidtonesHue` | Midtones Tone | -100 to 100 | 0 |
| `colorHeadHighlightsHue` | Highlights Tone | -100 to 100 | 0 |
| `colorHeadPreserveExposure` | Preserve Exposure | 0 to 100 | 100 |
| `colorHeadImpact` | Impact | 0 to 100 | 100 |

### Film Grain

| Id | On screen | Range | Default |
|---|---|---|---|
| `grainEnabled` | Grain on | switch | on |
| `grainSizeScale` | Size | 1 to 48 | 1 |
| `grainAmount` | Amount | 0 to 100 | 20 |
| `grainResolutionFactor` | Film Resolution | 0 to 100 | 75 (50 in 7.0.1) |
| `grainShadows` | Shadows | 0 to 100 | 50 |
| `grainMidtones` | Midtones | 0 to 100 | 75 |
| `grainHighlights` | Highlights | 0 to 100 | 50 |
| `grainColorAmount` | Chroma | 0 to 100 | 50 |
| `grainClusterSize` | Uniformity | 0.4 to 3 | 1.6 |
| `grainIsClustered` | Clustered | switch | on |

### Halation

| Id | On screen | Range | Default |
|---|---|---|---|
| `halationEnabled` | Halation on | switch | off |
| `halationOpacity` | Impact | 0 to 100 | 80 |
| `halationPower` | Amplify | 0 to 100 | 40 |
| `halationDiffusion` | Local Diffusion | 0 to 100 | 15 |
| `halationSaveLights` | Global Diffusion | 0 to 100 | 15 |
| `halationExposureThresholdLow` | Source Limiter | 0 to 100 | 0 |
| `halationExposureThresholdHigh` | Background Gain | 0 to 100 | 80 |
| `halationEdgeBlending` | Smoothness | 0 to 100 | 0 |
| `halationHue` | Hue | 0 to 100 | 50 |
| `halationDefringe` | Blue Comp. | 0 to 100 | 0 |
| `halationMaskMode` | Mask Mode | switch | off |

### Bloom

| Id | On screen | Range | Default |
|---|---|---|---|
| `bloomCorrectionEnabled` | Bloom on | switch | off |
| `bloomImpact` | Impact | 0 to 100 | 60 |
| `bloomHighlightsThreshold` | Highlights | 0 to 100 | 80 |
| `bloomFalloff` | Source Limiter | 0 to 100 | 30 |
| `bloomDetails` | Details | 0 to 100 | 50 |
| `bloomDiffusionDepth` | Diffusion | 0 to 100 | 70 |
| `bloomAmplifyBrightness` | Amplify | 0 to 100 | 50 |
| `bloomLightsMaskLevel` | Save Lights | 0 to 100 | 100 |
| `bloomSaturation` | Saturation | 0 to 100 | 100 |
| `bloomMaskMode` | Mask Mode | switch | off |

### Vignette

| Id | On screen | Range | Default |
|---|---|---|---|
| `vignetteEnabled` | Vignette on | switch | off |
| `vignetteExposure` | Exposure (stops) | -2 to 2 | -0.25 |
| `vignetteGradientSize` | Size | 0 to 100 | 50 |
| `vignetteGradientFeather` | Feather | 0 to 100 | 100 |
| `vignetteRatio` | Aspect Ratio | -100 to 100 | 0 |
| `vignetteMaskMode` | Mask Mode (not in 7.0.1) | switch | off |

### Film Breath

| Id | On screen | Range | Default |
|---|---|---|---|
| `filmBreathEnabled` | Film Breath on | switch | off |
| `filmBreathPeriod` | Period (whole number) | 1 to 120 | 3 |
| `filmBreathExposure` | Exposure | 0 to 100 | 10 |
| `filmBreathContrast` | Tonal Contrast | 0 to 100 | 10 |
| `filmBreathColor` | Color | 0 to 100 | 10 |
| `filmBreathImpact` | Impact | 0 to 100 | 100 |

### Gate Weave

| Id | On screen | Range | Default |
|---|---|---|---|
| `gateWeaveEnabled` | Gate Weave on | switch | off |
| `gateWeavePeriod` | Period (whole number) | 1 to 120 | 3 |
| `gateWeaveOffset_x` | Translation X | 0 to 100 | 10 |
| `gateWeaveOffset_y` | Translation Y | 0 to 100 | 10 |
| `gateWeaveRotate` | Rotation | 0 to 100 | 5 |
| `gateWeaveImpact` | Impact | 0 to 100 | 100 |
| `gateWeaveKeepSize` | Auto Zoom | switch | on |

### Film Damage

| Id | On screen | Range | Default |
|---|---|---|---|
| `filmDamageEnabled` | Film Damage on | switch | off |
| `amountImpactDamageGroup` | Total Amount | -50 to 50 | 0 |
| `filmDamageGroupDust_amount` | Dust Amount (whole number) | 0 to 128 | 4 |
| `filmDamageGroupHairs_amount` | Hairs Amount (whole number) | 0 to 128 | 4 |
| `filmDamageGroupScratches_amount` | Scratches Amount (whole number) | 0 to 128 | 2 |
| `filmDamageGlobalPeriod` | Global Period (whole number) | 1 to 120 | 1 |
| `filmDamageGlobalOpacity` | Global Opacity | 0 to 100 | 100 |
| `filmDamageGlobalChromaticity` | Global Chromaticity | 0 to 100 | 100 |
| `filmDamageAmountJitter` | Amount Jitter (not in 7.0.1) | switch | on |

### Overscan

Shows the picture inside a film gate, with the frame edge, sprocket holes and parts of the frames next to it. Not in 7.0.1, which ignores these settings.

| Id | On screen | Range | Default |
|---|---|---|---|
| `overscanEnabled` | Overscan on | switch | off |
| `overscanScale` | Scale | 0 to 100 | 0 |
| `overscanExposure` | Exposure | -2 to 2 | 0 |
| `overscanLensZoom` | Lens Zoom | 0 to 100 | 100 |
| `overscanLensOffsetX` | Offset X | -100 to 100 | 0 |
| `overscanLensOffsetY` | Offset Y | -100 to 100 | 0 |
| `overscanGateDefocus` | Gate Defocus | 0 to 100 | 0 |
| `overscanGateChangingOn` | Static Gate | switch | on |
| `overscanFlip` | Flip | switch | off |

At `overscanScale` 0 the whole gate and its surroundings show. Higher values zoom in: around 55 the frame nearly fills a 4:3 picture, and at 100 the gate is almost out of sight.

### Output

| Id | On screen | Range | Default |
|---|---|---|---|
| `outputImpact` | Total Impact | 0 to 100 | 100 |
| `falseColorEnabled` | False Color | switch | off |
| `clippingColorsEnabled` | Clipping Indication | switch | off |
