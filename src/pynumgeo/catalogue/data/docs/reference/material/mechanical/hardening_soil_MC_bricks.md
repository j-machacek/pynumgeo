# Hardening-Soil (MC, Bricks)

`Hardening-Soil-MC-Bricks` combines the [Hardening-Soil-MC surface and hardening laws](./hardening_soil_MC.md) with the [BRICK small-strain formulation](./hardening_soil_MN_bricks.md). Use this model to resolve changes in stiffness on reversal and reloading.

## Material input

Keep the first 14 values in [MC order](./hardening_soil_MC.md#material-input). Append $\gamma_{0.7}$ and $G_0^{ref}$ on the second line for a total of 16 values.

```numgeo
*Mechanical=Hardening-Soil-MC-Bricks
43000, 22000, 129000, 0.5, 1, 34, 4, 0.2
100, 0.4408070965, 0.9, 0, 0, 0, 0.0003, 110000
*Optional mechanical parameter
tangent, 2
```

* **15** is the positive reference shear strain $\gamma_{0.7}$, expressed as a fraction.
* **16** is the initial small-strain shear modulus $G_0^{ref}$ in stress units. It must be at least $G_{ur}^{ref}=E_{ur}^{ref}/[2(1+\nu_{ur})]$. The example gives $G_{ur}^{ref}=53750$. Set $G_0^{ref}=53750$ to check the limiting response without extra small-strain stiffness.

Zero in position 12 requests initial stiffness calibration. Two zeros in positions 13 and 14 request cap calibration. The calibration uses the underlying MC material in the $G_0^{ref}=G_{ur}^{ref}$ limit. The current analysis then uses the specified small-strain parameters. MC Bricks weights the stiffness change by the fraction of strain transferred to the string. The strain history differs from PLAXIS HSsmall. The tangent, dilatancy cut-off and five named state outputs follow [Hardening-Soil-MC](./hardening_soil_MC.md#state-and-integration). The model stores 73 state values including its internal strain history. Use a fresh analysis when changing material type.
