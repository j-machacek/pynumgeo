# Mechanical viscosity:

```numgeo 
*Material, ...
*Mechanical viscosity = <mechanical viscosity model>
<parameter 1>, ... , <parameter n>
``` 

This parameter is used to overlay the mechanical model with an additional viscous constitutive model. This can improve the numerical stability for very fast deformations at vanishing mean effective stress (e.g. $p = |\text{tr}(\boldsymbol{\sigma})/3| > -1$ kPa). The subsequent lines `<parameter 1>, ... , <parameter n>` depend on the model chosen:

- `*Mechanical viscosity=linear`: for the linear viscosity model, the viscous stress is calculated from $\boldsymbol{\sigma}^{{\scriptsize vis}} = \lambda \boldsymbol{1} \text{tr}(\dot{\boldsymbol{\varepsilon}}) + 2\mu \dot{\boldsymbol{\varepsilon}}$. To ensure a smooth transition, $\lambda$ and $\mu$ are assumed to increase linearly with vanishing mean effective stress $p$. Details are provided in the [Theory Manual](../../theory/constitutive-models/mechanical-models/linear-viscosity.md). The command takes the following arguments:

    ```numgeo
    *Mechanical viscosity=linear
    p_0, p_1, lambda_0, lambda_1, mu_0, mu_1
    ```

    where $\lambda_{0}$ and $\lambda_{1}$ in (F/A$\cdot$s), $\mu_{0}$ and $\mu_{1}$ in (F/A$\cdot$s) are material parameters.

- `*Mechanical viscosity=bagnold`: the viscous stress is $\boldsymbol{\sigma}^{{\scriptsize vis}} = \eta\left(\dot{\boldsymbol e} - \tfrac{k}{\sqrt 3}\|\dot{\boldsymbol e}\|\boldsymbol{1}\right)$ with the deviatoric strain rate $\dot{\boldsymbol e}$: a shear stress and a pressure, both proportional to the rate of shearing. Details are provided in the [Theory Manual](../../theory/constitutive-models/mechanical-models/bagnold-viscosity.md). The command takes the following arguments:

    ```numgeo
    *Mechanical viscosity=bagnold
    eta, k
    ```

    with the viscosity $\eta$ in (F/A$\cdot$s) and the dimensionless ratio $k$ of the isotropic part to the deviatoric part of the viscous stress. $k = 1.63$ corresponds to the ratio 0.75 of shear stress and pressure in simple shear.

- `*Mechanical viscosity=bulk_rate`: bulk viscosity for [explicit dynamic steps](../step/explicit-dynamic.md). It damps the highest modes of the mesh, e.g. oscillations behind a wave front, by a viscous mean stress proportional to the volumetric strain rate. Details are provided in the [Theory Manual](../../theory/constitutive-models/mechanical-models/bulk-viscosity.md). The command takes the following arguments:

    ```numgeo
    *Mechanical viscosity=bulk_rate
    b_1, b_2
    ```

    with the dimensionless coefficients $b_1$ of the linear part and $b_2$ of the quadratic part (compression only). Both must not be negative. Common values are $b_1 = 0.06$ and $b_2 = 1.2$. $b_1$ is the damping ratio of the highest mode of an element; $\Delta t_{crit}$ is reduced accordingly (by 6 % for $b_1=0.06$). The model has no effect in other steps and in elements that are integrated implicitly.

- `*Mechanical viscosity=bulk_explicit`: former version of the bulk viscosity with two parameters $a,b$. It uses the strain increment instead of the strain rate and gives [practically no damping](../../theory/constitutive-models/mechanical-models/bulk-viscosity.md#version-with-the-strain-increment). It is active in explicit steps with $a=0.06$ and $b=1.2$ for every material without `*Mechanical viscosity`. Use `bulk_rate` if oscillations have to be damped.

---

## Notes

- The viscous stress is part of the output variable `S`. It can be requested separately with the variable `PHANTOM-VISCOSITY`. In Paraview these stresses are labeled `Stress-Vis 11`, ... Together with [Maxwell damping](./damping.md#maxwell-damping) the variable contains the sum of both stresses.
- The linear and the Bagnold viscosity act in all steps with a time increment, also in static steps. There the time is part of the result; use a step time that corresponds to the real duration.
- With [Rayleigh damping](./damping.md) the stiffness-proportional part refers to the stiffness of the constitutive model without that of the viscosity.
- A constant shear viscosity $\mu$ gives the damping ratio $\xi = \mu\,\omega/(2G)$, which increases with the frequency $\omega$. Use [`*Damping`](./damping.md) for material damping.

The [benchmark](../../benchmark/dynamics/mechanical-viscosity.md) compares the viscous stresses of the linear and the Bagnold viscosity with closed-form solutions, a [second one](../../benchmark/dynamics/bulk-viscosity.md) verifies the bulk viscosity.
