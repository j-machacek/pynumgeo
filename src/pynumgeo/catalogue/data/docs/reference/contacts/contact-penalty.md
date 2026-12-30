# Contact penalty

```numgeo
*Contact penalty, instant | ramp | amplitude=<name> [, shear]
<surface>, <penalty factor>
```

!!! note "Release information"

    `amplitude=<name>` and `shear` work from the [upcoming release](../../release/release_notes_upcoming.md) on. In previous releases, `amplitude=<name>` stopped the analysis and `shear` changed the friction coefficient.

Use this option to change the penalty factor of a [contact pair](./contact-pair.md) in a step, for example to continue with a stiffer contact after the first stages of an analysis. The factors before the change are those of the [interaction](./interaction.md), given by the user or calculated by numgeo. The option is placed inside the [step](../step/index.md).

One of the first three options is mandatory:

| Option | Penalty factor in the step |
|---|---|
| `instant` | $\varepsilon$ from the beginning of the step on |
| `ramp` | $\varepsilon\, t/T$ with the step time $t$ and the duration $T$ of the step |
| `amplitude=<name>` | $\varepsilon\, a(t)$ with the value $a(t)$ of the [amplitude](../amplitude.md) |
| `shear` | The value is the tangential penalty factor $\varepsilon_T$. Without this option it is the normal penalty factor. |

!!! warning "`ramp` starts from zero"

    The ramp does not start from the previous penalty factor. The contact is therefore very soft in the first increment of the step, and the bodies penetrate each other. Use an amplitude for a gradual change from the previous to the new factor.

---

## Data line

* `<surface>`: name of the [surface](../surface.md).
* `<penalty factor>`: $\varepsilon$ or $\varepsilon_T$ (F/L³).

Each `*Contact penalty` has exactly one data line. Repeat the keyword for further surfaces.

**Define the penalty factor for both surfaces of the contact pair:**

| Discretisation | Effect if only one surface is given |
|---|---|
| `IPS` | The slave surface determines the penalty factor. A value for the master surface alone has no effect, and there is no message. |
| `element mortar` | The two surfaces use different normal penalty factors, and the contact forces on both sides are no longer in equilibrium. The tangential penalty factor does not change. |

---

## Behaviour

* **Normal penalty factor:** it acts on the total penetration, $\sigma_N = \varepsilon \langle -g_N \rangle$ ([theory](../../theory/contacts/contact-normal.md)). The contact stress, the penetration and the stresses in the bodies therefore change as soon as the factor changes.
* **Tangential penalty factor:** it acts on the relative displacement from the change on. The shear stress reached before is kept. The option `shear` requires the friction model `Coulomb` or `Mohr-Coulomb`; other models stop the analysis with an error message.
* **Following steps:** repeat the option with `instant` in every step in which the new factor shall act. Otherwise a tangential penalty factor given in the interaction is used again. With `IPS`, the same holds for a normal penalty factor that was increased; a reduced normal penalty factor is kept until it is changed again.

---

## Example

The normal penalty factor between a wall and the soil increases from $10^5$ kN/m³ to $10^6$ kN/m³ during the step `stiffen` and keeps this value in the step `load`:

```numgeo
*Interaction, name=wall-soil
*Normal, mechanical=penalty
1.0e5
*Contact pair, interaction=wall-soil, discretisation=IPS
Soil_surface, Wall_surface
*Amplitude, name=factor, type=tabular
0.0, 0.1, 1.0, 1.0
...
*Step, name=stiffen, inc=100, maxiter=30
*Static
0.1, 1.0, 1e-5, 0.1
*Contact penalty, amplitude=factor
Soil_surface, 1.0e6
*Contact penalty, amplitude=factor
Wall_surface, 1.0e6
...
*End step
*Step, name=load, inc=100, maxiter=30
*Static
0.1, 1.0, 1e-5, 0.1
*Contact penalty, instant
Soil_surface, 1.0e6
*Contact penalty, instant
Wall_surface, 1.0e6
...
*End step
```

<div class="grid cards" markdown>

- __Theory manual__

    ---

    [:octicons-arrow-right-24: Normal contact](../../theory/contacts/contact-normal.md)

    [:octicons-arrow-right-24: Tangential contact](../../theory/contacts/contact-tangential.md)

- __Related options__

    ---

    [:octicons-arrow-right-24: Penalty factors of the interaction](./interaction.md)

    [:octicons-arrow-right-24: Change of the friction](../model-change/friction.md)

</div>
