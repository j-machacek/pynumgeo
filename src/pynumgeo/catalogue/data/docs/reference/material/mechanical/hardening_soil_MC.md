# Hardening-Soil (MC)

Use `Hardening-Soil-MC` for a hardening soil with a Mohr–Coulomb deviatoric section. The [Bricks variant](./hardening_soil_MC_bricks.md) includes small-strain stiffness and strain reversal. Each model has its own `*Mechanical` name.

## Material input

Enter 14 numbers in the order shown. Use one consistent stress unit for all stiffnesses, cohesion, reference pressure and $H_{pp}$. Specify angles in degrees.

```numgeo
*Mechanical=Hardening-Soil-MC
43000, 22000, 129000, 0.5, 1, 34, 4, 0.2
100, 0.4408070965, 0.9, 0, 0, 0
*Optional mechanical parameter
tangent, 2
```

| Position | Quantity | Meaning |
| --- | --- | --- |
| 1–3 | $E_{50}^{ref}, E_{oed}^{ref}, E_{ur}^{ref}$ | Drained triaxial secant, oedometer and unloading/reloading stiffnesses |
| 4 | $m$ | Stress exponent |
| 5–7 | $c, \varphi, \psi$ | Cohesion, friction angle and dilatancy angle |
| 8 | $\nu_{ur}$ | Poisson ratio for unloading/reloading |
| 9–11 | $p_{ref}, K_0^{nc}, R_f$ | Reference pressure, normally consolidated earth pressure coefficient and failure ratio |
| 12 | $E_i^{ref}$ | Initial reference stiffness. Zero requests calibration to $E_{50}^{ref}$ |
| 13–14 | $\alpha, H_{pp}$ | Cap shape and hardening modulus. Two zeros request calibration to $K_0^{nc}$ and $E_{oed}^{ref}$ |

Enter both cap constants together. The example requests all three internal constants from the MC calibration routines. Review the values reported at input and check the response against the intended triaxial and compression tests.

## Stress paths

The ratio of the MC failure radius to its triaxial compression radius is

$$
\chi(\theta) = \frac{3-\sin\varphi}{2\sqrt{3}\cos\theta-2\sin\varphi\sin\theta},
\qquad \sin 3\theta = -\frac{3\sqrt{3}J_3}{2J_2^{3/2}} .
$$

Here $J_2$ and $J_3$ refer to the tension-positive stress deviator used internally. With this convention $\theta=30^\circ$ is triaxial compression. At failure the ordered compression-positive effective principal stresses satisfy
$\sigma'_1-\sigma'_3=(\sigma'_1+\sigma'_3)\sin\varphi+2c\cos\varphi$.
The [MN model](./hardening_soil_MN.md) shares the compression and extension limits and allows more deviatoric stress between them. The MC shear law uses the difference of the major and minor compressive principal stresses. At a smooth face the intermediate plastic strain from shear vanishes. The cap flow uses all three principal stresses. At a corner the solver can return onto a pair of equal stresses.

## Calibration

Enter `0, 0, 0` in positions 12–14 for a new calibration. The virtual reference paths use zero cohesion and the supplied elastic constants, friction and dilation. Actual simulations use the specified cohesion. The example gives $E_i^{ref}=198069.473$, $\alpha=1.084181339$ and $H_{pp}=37897.835$ in kPa where dimensional. Positive user-supplied constants remain in effect. Recalibrate constants copied from MN or from the earlier MC implementation and start a fresh analysis. Changes in plastic flow and hardening affect previously saved MC states.

## State and integration

`tangent, 1` uses the elastic tangent by default. `tangent, 2` uses numerical differentiation of the stress update. A positive `e_max` switches off dilatancy when the current void ratio reaches this limit and requires an initial `void_ratio`. Zero disables the cut-off. Omit `min_pressure`, which has no effect in this model.

The five state outputs are `void_ratio`, `strain-dev-pl`, `stress-precon`, `stress-p` and `stress-q`. `stress-q` is the usual deviatoric invariant $q$. The automatic shear history starts from $q$ and subsequently evolves with $\sigma'_1-\sigma'_3$. A state with three distinct initial stresses may equilibrate plastically in the first increment. Inspect this increment before resetting any displacement datum. A supplied positive `stress-precon` sets the initial cap pressure. The [state variable input](../../initial-conditions/state-variables.md) uses the same units as the material.
