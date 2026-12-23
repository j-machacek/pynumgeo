# Interaction

```numgeo
*Interaction, Name=<name>, [user]
*Normal,  Mechanical=<>, [no separation], [stiffness_factor=<>], [non constant], [water-filled gap]
<Normal contact model properties>
*Friction, model=<friction model name>, [stiffness_factor=<>]
<Properties of the friction model>
```

This keyword is used to define an interaction between two or more individual bodies for contact analyses. The command is followed by one mandatory keyword (`Name`) and an optional keyword (`user`):

- `Name=<name>`: Set this parameter equal to the name of the interaction (can be chosen freely). This parameter is mandatory.

- The optional `[user]` allows for user defined frictional contact properties (in case `*Friction` is used) which can vary with respect to coordinates or time. No properties for the frictional contact model have to be defined in the input file in this case, but a user defined file for the contact properties have to given in accordance to the routine described [here](../user/index.md).

!!! info "Normal and tangential contact settings"

    Generally the contact condition can be decomposed into a normal and a tangential (or frictional) behaviour. Note that per default, numgeo assumes frictionless contact. Available models and settings are discussed in the sections [Normal contact settings](#normal-contact-settings) and [Tangential contact settings](#tangential-contact-settings).

---

## Normal contact settings

The `*Interaction` command is followed by the definition of the settings of the normal contact using the keyword `*Normal`. If `*Normal` is omitted, the `Penalty` model with the default settings described below is used. The command is followed by the keyword `Mechanical` and optional keywords:

- `Mechanical=<>`: Set this parameter equal to the mechanical model to describe the normal contact constraint enforcement (default: `Penalty`). The following normal contact models are available:

    |Model                |Contact tension possible         |Over-closure relation   
    |---------------------|---------------------------------|-----------------------
    |Penalty              |no/yes with [no separation]      |linear      

- The optional `[no separation]` allows for inseparable contact conditions. Therefore, tension contact conditions are possible. Note that the contact points have to come into contact once before the no separation conditions comes into effect.

- The optional `[stiffness_factor=<>]` allows for a user defined stiffness factor used in the evaluation of the penalty factor. The penalty factor is calculated based on the trace of the stiffness matrix of the adjacent continuum element and multiplied with the given stiffness factor. This option only applies if no user defined penalty factor is given (see the following description of the `<Normal contact model properties>`). The default value of the stiffness factor is 20.

- The optional `[non constant]` allows the penalty factor to change during the analysis based on the change of stiffness of the adjacent material. This is beneficial if the material stiffness changes considerably during the analysis, e.g. by spinning-up of a centrifuge.

- The optional `[water-filled gap]` is meant for contacts of elements with pore water pressure degrees of freedom (e.g. [u-p elements](../element/elements-up-sat.md)) below the water table, where a gap between the surfaces fills with pore water. The penalty law then acts on the effective normal contact pressure $p' = \varepsilon \langle -g_N \rangle$, and the pore water pressure $p_w$ of the adjacent element acts on both surfaces in addition, in the closed and in the open state:

    $$
    \sigma_N = p' + p_w ~~~;~~~ \lVert \boldsymbol{\tau} \rVert \le \tan(\delta)\, p' + c
    $$

    The contact opens when $p'$ vanishes; the wall keeps the pore water pressure of the soil and the soil face keeps a vanishing effective normal stress. Without the option the penalty law acts on the total normal pressure, $\sigma_N = \varepsilon \langle -g_N \rangle$, and the contact opens when $\sigma_N$ vanishes, i.e. when the surfaces separate. With a friction model the pore water pressure then enters only the friction capacity $\max\left(0,\ \tan(\delta)(\sigma_N - p_w) + c\right)$: a closed contact with $\sigma_N < p_w$ keeps its normal pressure but has no friction capacity without adhesion. An open contact transfers no traction at all, so that the soil face is loaded by an effective tension $p_w$ and the wall carries no water pressure. The [Theory Manual](../../theory/contacts/contact-normal.md#pore-water-pressure-in-the-gap) illustrates the difference and its consequences for a wall that separates from saturated soil.

    * Available for `Mechanical=Penalty`, frictionless contact and the friction models `Coulomb` and `Mohr-Coulomb`, with the discretisations `IPS`, `element mortar` and `NTN`. It has no effect for elements without pore water pressure degrees of freedom.
    * Negative pore water pressures (suction) are not considered ($p_w \ge 0$); for `IPS` in implicit dynamic steps see below.
    * `IPS`: the pore water pressure is interpolated at the integration point with the shape functions of the face: those of the slave face if its element has pore water pressure degrees of freedom, otherwise those of the master face at the projection point. The dependence of the traction on the pore water pressure is part of the stiffness matrix. The same water force acts on both surfaces. An open integration point carries the water pressure as long as it has a projection on the master surface within `Check Dist` times the length of its face ([*Contact options](./contact-options.md), by default three face lengths). Where the master surface ends or the gap is wider, apply the water pressure as a load, e.g. with [`*Dsload, HP`](../boundary-conditions/dsload.md#hydrostatic-and-triangular-pressure).
    * `IPS`, implicit dynamic steps ([*Dynamic](../step/dynamic.md)): the water of the gap is part of the mass balance of the pore water. The rate of change of the gap volume is an outflow of the pore water of the face from which $p_w$ is interpolated (linearised in the stiffness matrix). It is the counterpart of the water force in the equilibrium of the two surfaces, as the volume change of the soil skeleton is the counterpart of the pore water pressure in the u-p elements. Whether the gap holds water ($p_w > 0$) is decided at the start of each increment and kept during its iterations; within the increment, the water force of a wet gap uses $p_w$ without the cut-off at zero. On faces of elements whose pore water pressure is carried by the corner nodes only (e.g. `u8p4-sat`, `u6p3-sat`), $p_w$ is then interpolated from the corner nodes. Without it the water force does work that no pore water supplies; in implicit dynamics the contact then oscillated with a growing amplitude at small time increments and little numerical damping (wall against saturated soil). In static, geostatic and transient steps the gap water is not part of the mass balance; their results are unchanged ([IPS contact](../../theory/contacts/contact-ips.md#gap-water-in-implicit-dynamics)).
    * `element mortar`, `NTN`: the pore water pressure is taken at the node of the surface itself, if its element has pore water pressure degrees of freedom, and otherwise at the connected (closest) node of the other surface, not interpolated. The dependence of the traction on the pore water pressure is not linearised, which may cost additional iterations if the pore water pressure changes strongly within an increment. Where a node lies midway between two nodes of the other surface, e.g. the mid-side nodes of quadratic wall elements on linear soil elements, the connected node and with it the pressure may switch between iterations and prevent convergence where the pressure gradient is large; meshes whose nodes coincide on both surfaces avoid this (for quadratic wall elements: one wall element per two soil elements).
    * A wall of finite thickness is lifted by the pore water pressure on its base (buoyancy); give it its weight if it is otherwise held by friction only.
    * The [benchmark water-filled gap](../../benchmark/contacts/water-filled-gap.md) verifies the closed, the sliding and the open state.

- The optional `[viscous]` allows to consider a normal contact viscosity based on the formula
    
    $$
    \vec{F}_{\text{Damping}} = -c_n \cdot v_n \cdot \vec{n}
    $$  

    where:

    - $c_n$: normal damping coefficient  
    - $v_n$: normal relative velocity  
    - $\vec{n}$: unit normal vector  
    The damping coefficient can be defined by the user by `[viscous]`$=c_n$. The is a second option if the user gives no value. In this case, the coefficient is the normal penalty factor divided by $10^4$. 
    
    The impact of contact viscosity is illustrated below. 

    <p align="center">
      <img src="../assets/falling_particle_analysis.png" width=90%/><br>
      <em> A particle falling by gravity and being reflected when hitting the lower surface for different values of damping coefficients  </em>
    </p>

---

The `*Normal` command can be followed by the definition of properties of the normal contact:

- Normal penalty contact. The following parameter can be defined:

      |Parameter        |                |Unit   |Mandatory
      |---------------- |--------------- |------ |-----------
      |Penalty factor   |$\varepsilon$   |F/L³    |no
      |Adhesion   |$c$   |F/L²    |no

- In addition to specifying the (initial) penalty factor, an adhesion acting in the normal direction can also be prescribed. Note that the adhesion is active only if the contact was closed in the previous increment.

*Example:*

The input lines to define an interaction with name `Cont-1` using the `Penalty` method with a penalty factor of $10^6$ to enforce the normal contact (no penetration) condition takes the following form:

```numgeo
*Interaction, Name=Cont-1
*Normal, Mechanical = Penalty
1d6
```

If an adhesion of, for example, 5 kPa is to be prescribed, but nouser defined penalty factor is applied, the contact (no penetration) condition takes the following form:

```numgeo
*Interaction, Name=Cont-1
*Normal, Mechanical = Penalty
,5
```

---

## Tangential contact settings

In order to activate frictional contact, the `*Friction` statement must be placed within the scope of the `*Interaction` definition. The following models for frictional contact are implemented in numgeo:

|Model               | Keyword          | 
|------------------- |----------------- |
| [Coulomb friction](#coulomb-friction)   | `Coulomb`              |           
| [Mohr-Coulomb friction](#mohr-coulomb-friction)   | `MC` , `Mohr-Coulomb`             |

The parameters of the Coulomb and Mohr-Coulomb friction can be changed at the beginning of a step with [`*Model change, friction`](../model-change/friction.md) (e.g. an interface that is frictionless, $\tan(\delta) = 0$, in the first steps).

---

### Coulomb friction

The keyword for frictional contact following the Coulomb's friction model takes the following form:

```numgeo
*Friction, model=Coulomb, [stiffness_factor=<>], [adhesion_pressure=<>]
[ε_T,] tan(δ), c
```

with the parameters:

|Parameter           |                  |Unit    |Mandatory
|------------------- |----------------- |-------|-----------
|$\varepsilon_T$     |Penalty factor tangential  |F/L³  |no
|$\tan(\delta)$      |Wall friction angle   |-           |yes
|$c$                 |Adhesion              |F/A         |yes

### Mobilisation of shear adhesion near opening

The built-in Coulomb law accepts `adhesion_pressure` in stress units. Omit it for constant adhesion $c$ while the interface is closed. A positive, finite value $p_a$ gives the limiting shear traction at effective compressive pressure $p$ as

$$
\tau_{max}=\tan(\delta)\,p + c\min(1,p/p_a),\qquad p\ge 0.
$$

Open contact carries no shear. Below $p_a$ the sliding tangent includes the slope $c/p_a$. This reduces the jump in shear resistance when a lightly compressed interface opens during excavation. The option changes the strength at low compression and leaves the normal contact law unchanged. Choose it from interface behaviour and check sensitivity. It is independent of normal adhesion.

```numgeo
*Friction, model=Coulomb, adhesion_pressure=2
50000, 0.375, 0.65
```

With stresses in kPa, the adhesive contribution is 0.325 kPa at 1 kPa compression and 0.65 kPa from 2 kPa compression onwards.

!!! note "Tangential penalty factor"

    The tangential penalty factor is optional. If it is not specified, it is estimated based on the material stiffness (see [Coulomb friction](../../theory/contacts/contact-tangential.md#coulomb-friction) in the Theory Manual). It is calculated by:
 
    $$
    \epsilon_T = s_T G^{mat} ~~~\text{with:}~~~ G^{mat}=\dfrac{4}{(ndim\cdot2-3)}\sum^{2\cdot ndim}_{i=4} J_{ii}
    $$

    $G^{mat}$ is being determined automatically by numgeo and is calculated based on the constitutive Jacobian $\textbf{J}$ of the adjacent element. The scaling factor $s_T$ has a default value of 1 and can be modified by the user using `[stiffness_factor=<>]`. In general, it is recommended not to define the $\varepsilon_T$ directly.

!!! note "Note on releases before 2026"

    Before the 2026 release, the Coulomb model was named `MC`. This was someqhat misleading as dilatation was not considered in the model. With the 2026 release we renamed the model to `Coulomb` and implemented a proper [Mohr-Coulomb](#mohr-coulomb-friction) type frictional contact model. Note that for backward compatibility reasons, the older keyword `model=MC` is still valid and interpreted as `model=Mohr-Coulomb`.

---

### Mohr-Coulomb friction

The keyword for frictional contact following the Mohr-Coulomb's friction model takes the following form:

```numgeo
*Friction, model=Mohr-Coulomb, [stiffness_factor=<>]
[ε_T,] tan(δ), tan(ϑ), c [, tan(δ_r), u_r]
```

with the parameters:

|Parameter           |                  |Unit    |Mandatory
|------------------- |----------------- |-------|-----------
|$\varepsilon_T$     |Penalty factor tangential  |F/L³  |no
|$\tan(\delta)$      |Wall friction angle (peak value with softening)  |-           |yes
|$\tan(\vartheta)$   |Dilatancy angle (peak value with softening)      |-           |yes
|$c$                 |Adhesion              |F/A         |yes
|$\tan(\delta_r)$    |Residual wall friction angle ([softening](#softening-of-friction-and-dilatancy))  |-           |no
|$u_r$               |Plastic slip up to the residual state ([softening](#softening-of-friction-and-dilatancy)) |L           |no

The data line has 3 or 4 values, with softening 5 or 6 values; any other number of values is an error.

!!! note "Tangential penalty factor"

    The tangential penalty factor is optional. If it is not specified, it is estimated based on the material stiffness (see [Coulomb friction](../../theory/contacts/contact-tangential.md#coulomb-friction) in the Theory Manual). It is calculated by:
 
    $$
    \epsilon_T = s_T G^{mat} ~~~\text{with:}~~~ G^{mat}=\dfrac{4}{(ndim\cdot2-3)}\sum^{2\cdot ndim}_{i=4} J_{ii}
    $$

    $G^{mat}$ is being determined automatically by numgeo and is calculated based on the constitutive Jacobian $\textbf{J}$ of the adjacent element. The scaling factor $s_T$ has a default value of 1 and can be modified by the user using `[stiffness_factor=<>]`. In general, it is recommended not to define the $\varepsilon_T$ directly.

#### Softening of friction and dilatancy

!!! note "Release information"

    The softening of the Mohr-Coulomb friction is part of the [upcoming release](../../release/release_notes_upcoming.md).

If $\tan(\delta_r)$ and $u_r$ are given, the friction and the dilatancy depend on the accumulated plastic slip $\kappa$ and decrease linearly from the peak values to the residual state:

$$
\tan\delta(\kappa) = \tan(\delta_r) + \left(\tan(\delta) - \tan(\delta_r)\right) h(\kappa), \qquad \tan\vartheta(\kappa) = \tan(\vartheta)\, h(\kappa), \qquad h(\kappa) = \max\left(0,\; 1 - \frac{\kappa}{u_r}\right)
$$

The interface is elastic up to the peak shear stress $\tan(\delta)\, t_N + c$. After the plastic slip $u_r$ it behaves as Coulomb friction with $\tan(\delta_r)$ without dilatancy: the plastic normal displacement (dilation) stops at $\tan(\vartheta)\, u_r / 2$. Under a constant normal stress the shear stress drops from the peak to the residual value. Where the surrounding bodies restrain the dilation, the normal stress increases up to the residual state and stays constant after it (the increase acts through the normal penalty factor, in series with the stiffness of the surrounding bodies). The parameters must satisfy $0 \le \tan(\delta_r) \le \tan(\delta)$, $\tan(\vartheta) \ge 0$ and $u_r > 0$.

* The plastic slip is accumulated in both directions of sliding; the peak is not recovered when the sliding is reversed.
* [`*Model change, friction`](../model-change/friction.md) of the interaction resets the plastic slip to zero, e.g. for an interface that is frictionless in the first steps and rough from a later step on (the slip in the frictionless steps does not count). The dilation reached up to the change is kept.
* If the friction capacity decreases with the plastic slip faster than the tangential penalty factor allows, $\varepsilon_T + \varepsilon_N \tan(\delta) \tan(\vartheta) < \left(\tan(\delta) - \tan(\delta_r)\right) t_N / u_r$, the softening cannot be followed at a contact point: the friction drops to the residual value within one increment, and a warning is written to the log file (once per analysis). A larger $u_r$ or $\varepsilon_T$ avoids this.
* Not available with user-defined contact properties ([`*Interaction, user`](#interaction)). In [merged contact pairs](contact-pair.md#several-contact-pairs-on-one-slave-surface) with `discretisation=IPS`, all interactions must be defined with softening or all without.
* The return mapping is described in the [Theory Manual](../../theory/contacts/contact-tangential.md#softening-of-friction-and-dilatancy), the verification in the [benchmark](../../benchmark/contacts/mc-softening.md).

*Example:* peak friction $\tan(\delta) = 0.9325$ with $\tan(\vartheta) = 0.2309$, residual friction $\tan(\delta_r) = 0.6414$ after a plastic slip of 5 mm (units kN and m):

```numgeo
*Interaction, name=grout-soil
*Normal, mechanical=penalty
1.0e6
*Friction, model=Mohr-Coulomb
1.0e6, 0.9325, 0.2309, 0.0, 0.6414, 0.005
```

---

### Hypoplastic friction

The keyword for frictional contact following the hypoplastic friction model as proposed in Staubach et al. (2021)[@Staubach2021_Interface] takes the following form:

```numgeo
d_s, κ, φ, ν, h_s, n, e_d0, e_c0, 
f_ei0, α, β, m_T, m_R, R, β_R, χ, K^w
```

with the parameters:

| Parameter  |                                                  |Unit
|----------- |------------------------------------------------- |--------
|$d_s$       |Shear band thickness                              |Length
|$\kappa$    |Surface roughness                                 |-
|$\varphi$   |Friction angle                                    |rad
|$\nu$       |Poisson's ratio                                   |-
|$h_s$       |Granular hardness                                 |F/A
|$n$         |Exponent                                          |-
|$e_{d0}$    |Minimum void ratio                                |-
|$e_{c0}$    |Maximum void ratio                                |-
|$f_{ei0}$   |Factor $f_{ei0}$ ($e_{i0}=f_{ei0}\cdot e_{c0}$)   |-
|$\alpha$    |Exponent                                          |-
|$\beta$     |Exponent                                          |-
|$m_T$       |Intergranular strain multiplier                   |-
|$m_R$       |Intergranular strain multiplier                   |-
|$R$         |Intergranular strain radius                       |-
|$\beta_R$   |Intergranular strain interpolation                |-
|$\chi$      |Intergranular strain interpolation                |-
|$\bar{K}^w$ |Bulk modulus of pore water (not used in the interface, e.g. 0) |F/A

!!! note "Calculations of shear strain"

    To calculate the shear strain in the interface, specification of a shear band thickness of $d_s$ in m is required. $d_s$ is usually assumed to be related to the grain size of the material, e.g. $d_s \approx 10 d_{10}$. For more information please refer to Staubach et al. (2021)[@Staubach2021_Interface].

!!! note "Initial conditions"

    The hypoplastic interface model requires the initialisation of state variables, namely the void ratio $e_0$ and the intergranular strain tensor $\boldsymbol{h}_0$. Further information is provided in the dedicated section [Initial contact conditions](../initial-conditions/contact.md).

!!! note "Calculation of shear strain"

    To calculate the shear strain in the interface, specification of a shear band thickness of $d_s$ in m is required. $d_s$ is usually assumed to be related to the grain size of the material, e.g. $d_s \approx 10 d_{10}$. For more information please refer to Staubach et al. (2021)[@Staubach2021_Interface].
