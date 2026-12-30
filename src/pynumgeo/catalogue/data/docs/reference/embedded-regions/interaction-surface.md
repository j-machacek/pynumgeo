# `*Embedded region, interaction-surface`

```text
*Embedded region, interaction-surface [, type=constant | type=mohr-coulomb]
                                      [, section=circular | section=plate]
                                      [, tension=no | tension=yes]
                                      [, sigma=interface | sigma=soil]
                                      [, recovery=idw | recovery=gaussian]
                                      [, lrec=<real>] [, pmax=<real>]
                                      [, baselaw=elastic-plastic | baselaw=hyperbolic]
                                      [, bfac=<real>] [, bexp=<real>]
                                      [, ghost=yes | ghost=shaft | ghost=no]
                                      [, np=<integer>] [, nb=<integer>]
<guest elset>, <host elset>, <base nset | none>, D, k_t, k_n, k_b, <capacity>, sigma_lim [, E_ghost, nu_ghost]
```

The synopsis is wrapped for readability; the keyword and all selected options are written on one input line. The keyword is followed by one or more data lines, each defining one embedded pile (or group of piles sharing the same parameters).

This keyword couples three-dimensional beam elements to a three-dimensional continuum through an implicit cylindrical shaft surface of diameter $D$ and, optionally, a base disk at the pile toe (*embedded beam with implicit interaction surface*). The guest beam retains its translational and rotational degrees of freedom. The shaft and base tractions are integrated over analytically generated coupling points on the physical pile circumference; no surface finite elements are created and the host mesh does not need to conform to the pile. Typical applications are single piles, pile groups and piled rafts for which the pile diameter, the base resistance, bending moments or the separation between pile and soil matter. For slender inclusions with negligible base resistance (anchors, nails, micropiles) the simpler line coupling [`*Embedded region, interaction`](interaction.md) is sufficient.

See the [Theory Manual](../../theory/embedded-regions/interaction-surface.md) for the kinematics, the constitutive response, the stress recovery, the base cubature and the ghost-zone treatment, the [Benchmark Manual](../../benchmark/embedded/index.md#interaction-surface) for verification examples and the [Tutorial](../../tutorial/embedded-beams/pile-interaction-surface.md) for a complete worked example.

## Keyword options

All options are optional. Unknown, duplicated or incompatible options are rejected with an error message.

| Option | Values | Default | Availability and effect |
|---|---|---:|---|
| `type` | `constant`, `Mohr-Coulomb` | `constant` | Tangential shaft capacity: constant skin traction `t_ult` or stress-dependent Mohr-Coulomb capacity $t_{\mathrm{cap}}=\max(c+p_{\mathrm{cap}}\tan\varphi,\,0)$. The selected type also defines the in-plane base cap when separation is active (`tension=no`). |
| `section` | `circular`, `plate` | `circular` | `circular`: cylindrical interaction surface of a beam (this page). `plate`: two-sided interaction surface of embedded shell elements; the options and data lines of this variant are described on the page [`*Embedded region, interaction-surface, section=plate`](interaction-surface-plate.md). |
| `tension` | `no`, `yes` | `no` | `no`: unilateral (compression-only) contact at shaft and base, see [Contact behaviour](#contact-behaviour). `yes`: bilateral linear springs (no separation); retained for comparisons and for hosts without initial stresses. |
| `sigma` | `interface`, `soil` | `interface` | Source of the pressure $p_{\mathrm{cap}}$ entering the Mohr-Coulomb capacity. Only with `type=Mohr-Coulomb`. |
| `recovery` | `idw`, `gaussian` | `idw` | Host-stress recovery operator. Only with `type=Mohr-Coulomb, sigma=soil`. |
| `lrec` | positive real | `1.0` | Gaussian support factor $L_{\mathrm{rec}}$ in $\ell_{\mathrm{rec}}=L_{\mathrm{rec}}\max(R,h)$. Only with `recovery=gaussian`. |
| `pmax` | positive real | none | Upper bound of the pressure entering the shaft Mohr-Coulomb capacity, $p_{\mathrm{cap}}=\min(p_{\mathrm{src}},p_{\max})$. It does not limit the mechanical normal traction or the base resistance. Only with `type=Mohr-Coulomb`. |
| `baselaw` | `elastic-plastic`, `hyperbolic` | `elastic-plastic` | Axial base mobilisation relation. May only be specified if a base node set is given. |
| `bfac` | real $\ge 1$ | `1.0` | Hyperbolic asymptote factor $f$ (asymptote $f\,\sigma_{\lim}$, traction capped at $\sigma_{\lim}$). Only with `baselaw=hyperbolic`. |
| `bexp` | positive real | `1.0` | Hyperbolic mobilisation exponent $m$ (`1`: Kondner hyperbola). Only with `baselaw=hyperbolic`. |
| `ghost` | `yes`, `shaft`, `no` | `yes` | Elastic *ghost zone*: `yes` switches the host integration points inside the swept shaft cylinder **and** a half-sphere of radius $R$ below every active toe to a linear elastic response, `shaft` only those inside the cylinder, `no` keeps the real material everywhere. |
| `np` | integer $\ge 3$ | `8` | Number of coupling points per ring (circumference) at every beam integration station. |
| `nb` | `1` or integer $\ge 4$ | `9` | Number of base-disk points: one centre point and `nb-1` ring points at the moment-preserving radius $R\sqrt{n_b/(2(n_b-1))}$ ($0.75R$ for `nb=9`). `nb=1` transfers a resultant force only, no moment. |

## Data lines

One or more data lines follow the keyword line. Their format depends on `type` and `ghost`:

```text
** type=constant
<guest elset>, <host elset>, <base nset | none>, D, k_t, k_n, k_b, t_ult, sigma_lim [, E_ghost, nu_ghost]
** type=Mohr-Coulomb
<guest elset>, <host elset>, <base nset | none>, D, k_t, k_n, k_b, c, phi, sigma_lim [, E_ghost, nu_ghost]
```

The two ghost parameters `E_ghost, nu_ghost` are present **if and only if** `ghost=yes` or `ghost=shaft` (the default is `ghost=yes`, i.e. they are required unless `ghost=no` is given). A wrong number of entries is rejected.

| Data item | Unit | Requirement and meaning |
|---|---:|---|
| `guest elset` | -- | Element set of the pile: [`u2-beam-3D` or `u3-beam-3D`](../element/elements-beam.md) elements. Every guest node must provide `U1`-`U3` and `R1`-`R3`. Guest nodes and host nodes must be **different nodes** (coincident coordinates are permitted, shared node labels are rejected). |
| `host elset` | -- | Element set of the three-dimensional continuum host region (tetrahedral or hexahedral elements; other element types in the set are ignored). Shaft and base coupling points outside this region are inactive. |
| `base nset` | -- | Node set with the toe node(s) at which a base disk is generated. A member must be an **end node** of a coupled guest beam (node 1 or 2 of the element); other members, and toe nodes whose complete base disk lies outside the host region, are skipped with a warning. Use `none` to omit the base coupling. |
| `D` | L | Diameter of the interaction surface (and of the base disk), $D>0$. |
| `k_t` | F/L³ | Tangential shaft stiffness per unit area, $k_t>0$; used for the axial and the circumferential direction. |
| `k_n` | F/L³ | Normal (radial) shaft stiffness per unit area, $k_n\ge0$. With `k_n=0` the shaft transfers tangential tractions only and never separates. |
| `k_b` | F/L³ | Base stiffness per unit area: initial tangent of the axial base relation and in-plane stiffness of the base disk. Required $>0$ if a base node set is given; ignored (but read) for `none`. |
| `t_ult` | F/L² | `type=constant`: ultimate skin traction. A non-positive value leaves the tangential shaft response elastic. With `tension=no` the same positive value also caps the in-plane base traction. |
| `c` | F/L² | `type=Mohr-Coulomb`: interface cohesion (adhesion), $c\ge0$. |
| `phi` | degree | `type=Mohr-Coulomb`: interface friction angle, $0\le\varphi<90^\circ$; `c` and `phi` must not both be zero. |
| `sigma_lim` | F/L² | Compressive axial base capacity (unit end bearing). For `baselaw=elastic-plastic` a non-positive value leaves the axial base response elastic; `baselaw=hyperbolic` requires a positive value. Ignored for `none`. |
| `E_ghost` | F/L² | Young's modulus of the elastic ghost zone, $E_{\mathrm{ghost}}>0$. |
| `nu_ghost` | -- | Poisson ratio of the elastic ghost zone, $0\le\nu_{\mathrm{ghost}}<0.5$. |

The stiffnesses have the dimension of a *subgrade modulus* (force per area per length). Estimates that scale with the host element size $h$ are given in the [Theory Manual](../../theory/embedded-regions/interaction-surface.md#8-parameter-estimates); the values used in the benchmarks follow these estimates.

## Contact behaviour

### `tension=no` (default): unilateral contact

The pile is *wished in place*: the host material already carries the initial (e.g. geostatic) stress state, and the interface springs transmit only the change of the contact tractions caused by the relative displacement $\Delta\mathbf u$ between pile surface and host. At every shaft point the initial contact pressure $p_{\mathrm{ini}}=\max(-\mathbf n\cdot\boldsymbol\sigma_0\mathbf n,0)$ is recovered once from the host stresses (see below). A shaft point is **closed** as long as the total pressure $p_{\mathrm{ini}}+k_n\Delta u_n$ is compressive; it transmits the normal traction $t_n=k_n\Delta u_n$ and the tangential tractions of the selected capacity law. It **opens** when the total pressure would become tensile: an open point transmits no tangential traction, its tangent stiffness is zero and it releases the initial pressure ($t_n=-p_{\mathrm{ini}}$), i.e. the soil face becomes traction-free and the pile loses the support of that side. The tangential slip reference follows the relative motion while the point is open, so that recontact starts without a traction jump. For a host without initial stresses ($p_{\mathrm{ini}}=0$) this is the compression-only spring $t_n=k_n\langle\Delta u_n\rangle_+$.

A base point opens when its axial constitutive traction becomes tensile; the complete base traction and tangent are then zero. While closed, the in-plane base response is elastic-perfectly plastic with the cap

- `type=constant`: a positive `t_ult` (a non-positive value gives an elastic in-plane response);
- `type=Mohr-Coulomb`: $t_{\mathrm{cap,b}}=\max(c+q_{\mathrm b}\tan\varphi,\,0)$ with the current compressive axial base traction $q_{\mathrm b}$.

### `tension=yes`: bilateral springs

The shaft normal spring transmits tension and compression without limit, tangential transfer is active for both signs of $\Delta u_n$, the axial base relation is bilateral and the in-plane base response is the uncapped linear spring $k_b$. This mode is intended for comparisons and for problems in which separation is known not to occur.

## Capacity-pressure source (`type=Mohr-Coulomb`)

The shaft capacity is $t_{\mathrm{cap}}=\max(c+p_{\mathrm{cap}}\tan\varphi,\,0)$ with $p_{\mathrm{cap}}=\min(p_{\mathrm{src}},p_{\max})$ (or $p_{\mathrm{cap}}=p_{\mathrm{src}}$ without `pmax`). Two sources are available for the pressure $p_{\mathrm{src}}$:

- `sigma=interface`: $p_{\mathrm{src}}=\max(p_{\mathrm{ini}}+k_n\Delta u_n,\,0)$ (zero at an open point), i.e. the initial contact pressure recovered from the host stresses plus the pressure change of the normal spring. Since $k_n$ enters the capacity, the normal stiffness controls both the normal compatibility and the available shaft resistance. `recovery` and `lrec` are not available for this source (the initial pressure uses the inverse-distance map).
- `sigma=soil`: $p_{\mathrm{src}}=\max(-\mathbf n\cdot\boldsymbol\sigma^{\mathrm{rec}}\mathbf n,\,0)$, the compressive normal stress recovered from the current host stress field with the selected `recovery` operator (integration points inside the virtual pile volume are excluded). The normal stiffness then acts primarily as a compatibility penalty.

Both sources use the value **committed at the end of the previous increment**: the capacity is constant within an increment (consistent linearisation of the slider) and lags the host state by one increment. For coupled (u-p) hosts the recovered stress is the effective stress.

## Base mobilisation

For `baselaw=elastic-plastic` the monotonic compressive envelope is $q_{\mathrm b}=\min(k_b s,\,\sigma_{\lim})$ (elastic for $\sigma_{\lim}\le0$). For `baselaw=hyperbolic`,

$$
q_{\mathrm b}=\min\left[\frac{k_b s}{\left(1+\left[\dfrac{k_b s}{f\sigma_{\lim}}\right]^m\right)^{1/m}},\ \sigma_{\lim}\right],
$$

with `bfac` $=f$ and `bexp` $=m$. `bexp=1` is the Kondner hyperbola, large `bexp` approaches the elastic-plastic corner and `bexp<1` gives a gradual mobilisation. For $f>1$ the capacity $\sigma_{\lim}$ is reached at the finite settlement $s^*=\dfrac{f\sigma_{\lim}}{k_b}\left(f^m-1\right)^{-1/m}$; for $f=1$ it is approached asymptotically. Unloading and reloading are linear with slope $k_b$ from the largest converged compressive displacement. The total base capacity is $\sigma_{\lim}\pi R^2$.

## Geometry, host mapping and state

- Two axial integration stations are generated per two-node beam and three per three-node beam; `np` coupling points are distributed uniformly around each station, offset by half a circumferential segment. The tributary areas sum to the shaft area $\pi D L$ if all points are active.
- The default base disk (`nb=9`) consists of one centre point and eight ring points at $0.75R$; area, first and second moments of the disk are integrated exactly.
- Each coupling point is assigned to the host element containing it in the **reference configuration**; host element and shape functions remain fixed throughout the analysis (small relative sliding at a fixed association; no contact search). A point outside the host set is inactive and its tributary area is not redistributed; a guest element without any active point is skipped. Both cases are reported in the log file. A pile installed by `*Model change, add` after earlier steps is mapped once more, in the current configuration of the host, at its installation (see [Construction stages, reset and restart](#construction-stages-reset-and-restart)).
- A guest element is coupled with its **complete** set of nodes; guest nodes must not be shared with host continuum elements.
- Plastic slips, the interface-pressure state, the axial base history and the in-plane base slip are trial quantities during the Newton iterations and are committed only after convergence of an increment. Cutbacks restart from the committed state.

!!! note "Wished-in-place installation and initial pressure"

    The interface acts on the *relative* displacement between pile and host. A pile whose beam elements are present from the beginning follows the host deformation free of interface forces until relative movement occurs. The recommended sequence is: assign a very soft (dummy) material to the pile elements during the initial (geostatic) step(s), switch to the real pile material with [`*Model change, material`](../model-change/material.md) in the installation step and apply the pile loads afterwards.

    This sequence presumes that the host does not deform before the installation: a material change of beam elements acts on their complete deformation relative to their reference state ([beam elements](../element/elements-beam.md#construction-stages-reset-and-restart)), so a pile that follows the settlement of earlier construction stages would be prestressed by it. For a pile installed after earlier construction stages remove the pile elements in the first step and add them in the installation step, see [Construction stages, reset and restart](#construction-stages-reset-and-restart).

    The initial contact pressure $p_{\mathrm{ini}}$ (used by the unilateral contact and by `sigma=interface`) is recovered from the committed host stresses. During a `*Geostatic` step it is refreshed at every assembly; it is frozen at the first assembly of the first subsequent non-geostatic step and not redefined afterwards. If the analysis starts with a `*Static` step (initial stresses prescribed with [`*Initial conditions, type=stress`](../initial-conditions/stress.md)), it is frozen at the first assembly of that step. A pile installed by `*Model change, add` takes $p_{\mathrm{ini}}$ from the host stresses at the beginning of its installation step.

!!! note "Ghost zone"

    The host material inside the virtual pile volume is not removed. To prevent it from yielding under the coupling forces, `ghost=yes|shaft` replaces the mechanical constitutive update at the host integration points inside the swept shaft cylinder (and, for `yes`, the toe half-sphere) by isotropic linear elasticity with `E_ghost` and `nu_ghost`; the original state variables remain frozen. For coupled displacement-pressure elements only the effective-stress update is replaced. Membership is decided at the integration points, hence the realised ghost volume depends on the host mesh and the integration rule: e.g. for 8-point hexahedra centred on the pile axis, integration points lie inside the pile only if $h<1.22D$. The log file reports the number of switched integration points and warns if none was found. Supported host formulations are the single-phase solid and the saturated u-p elements; other formulations keep the real material and a warning is issued.

## Construction stages, reset and restart

The guest elements of an interaction surface can be removed and activated with [`*Model change, remove/add`](../model-change/elements.md), e.g. to install a pile after earlier construction stages (a neighbouring building, an excavation), and the host elements around a pile may be removed (an excavation next to the pile).

- **Region.** The guest elements of one data line (region) are removed and activated together; a step in which only some of them are active stops with an error message.
- **Installation.** A region that is removed at the beginning of the first step and activated later is *installed*: at the beginning of the activation step its shaft and base coupling points, the stress-recovery patches and the ghost zone are mapped in the **current** configuration of the host, so that the pile couples to the soil which is at its position at the installation. The position of the pile follows the option `position` of `*Model change, add`:
    - `position=design` (default): the beam nodes keep their design position; the pile is installed at its design position in space.
    - `position=deformed`: the beam nodes are moved with the host (their translations are interpolated from the host elements containing them); the pile follows the deformation of the ground.

    The log file reports the installation and the largest host displacement at the coupling points relative to the radius $R$. Where it is small compared with the element size and the radius, both positions give practically the same results.
- **Traction-free start.** At its activation a coupling point takes the current relative displacement between pile and host as its reference: the interface starts free of traction, whatever the ground has done before. The initial contact pressure $p_{\mathrm{ini}}$ of an installed pile is recovered from the host stresses at the beginning of the installation step.
- **Ghost zone.** The ghost zone of a region responds elastically only while the region is active; before the installation the soil inside the future pile volume keeps its own material.
- **Removal.** A coupling point is deactivated when its region or its host element is removed. Its converged interface forces are ramped down over the step together with the forces of the removed elements, and its relative displacement beyond the reference is kept. A point that is activated again (a pile removed and added again, a host element added again) returns with the traction it had at its deactivation, as removed elements return with their stress. The coupling points are not mapped again in this case.
- **Reset.** With [`*Reset, displacement`](../reset.md) the interface keeps its tractions and slips: the reference is shifted by the relative displacement which the reset removes.
- **Restart.** The converged state of the interaction surfaces (status of the regions and coupling points, slips, contact pressures, base history and reference) is written to `<job>_restart/_embedded_surfaces_step_<n>.dat` and restored by `*Restart read`. The mapping of a pile installed in the current configuration is not part of the restart files: a restart after such an installation stops with an error message; write the restart files in a step before the installation.

The tutorial [Pile installed next to a raft in 3D](../../tutorial/staged-construction/pile-installation-3d.md#embedded-pile-approach-e) installs an embedded pile after the loading of a raft and compares it with a solid pile with contact.

---

## Output

The interaction-surface results are available in three ways:

1. **VTK field output.** Add the variable `embedded` to a [`*Node output`](../output/field.md#node-output) (or `*Element output`) list of a `*Output, field, vtk` request. Two additional datasets are then written per region and output increment and added to the multiblock file `<job>-all-results-<step>-<n>.vtm` (referenced by the collection `<job>-all-results.pvd`; `<n>`: running number of the field output within the step, restarting at 1 in every step): `<job>-embedded-beam-<region>-<step>-<n>.vtu` with the guest beam elements of the region and the requested nodal and element variables, and `<job>-embedded-surface-<region>-<step>-<n>.vtu` with the reconstructed shaft surface and base disk. The latter carries the point data `Displacement` and, per cell, the coupling-point position `InteractionPoint`, the local axes `AxialDirection` and `NormalDirection`, the traction vector `Traction` and its components `t_ax`, `t_cir`, `t_n` and `t_tan`, the capacity `t_cap`, the mobilisation `Mobilisation` $=\|\boldsymbol t_t\|/t_{\mathrm{cap}}$, the source, capacity and next pressure (`Pressure`, `CapacityPressure`, `PressureNext`), the recovered normal stress `Sigma_n`, the slip magnitude `SlipMagnitude`, the tributary `Area`, for the base cells the axial history `BaseHistory`, the tangent `k_ax`, `SigmaLim` and `BaseMobilisation`, and the integer identifiers `SurfacePart` (0: shaft, 1: base), `ParentLabel`, `CouplingPoint`, `Station`, `Ring` and `CircumferentialPoint`. When `embedded` is requested, the guest beams are omitted from the general 1D dataset and appear in their region block instead.
2. **Diagnostic file** `<job>-embedded-surface-interactions.res`, written only if numgeo is started with the command-line option `diagnostics` (e.g. `numgeo inp=model out=job diagnostics`, see [Running numgeo](../../tutorial/running-numgeo.md)); without the option nothing is written. It is written after every converged increment for all regions, replaced at the start of every analysis and contains one line per shaft coupling point (element, point, coordinates, area, `t_ax`, `t_cir`, `t_n`, `t_cap`, `sigma_n_current`, slips, `p_source`, `p_capacity`, `p_next`) followed by one line per base point (node, point, coordinates, area, traction vector, `t_ax`, `t_inplane`, `sigma_lim`, axial history, `k_ax`, host element). The log file names the file.
3. **Print output** of the pile nodes (`*Output, print` with `U`, `RF`) gives the pile-head load-displacement curve; the pile section forces are available through the beam element output (`S` for beams is the axial stress, see [Beam elements](../element/elements-beam.md)).

The displayed interaction surface is a post-processing reconstruction: one planar quadrilateral per active shaft point, centred at the beam integration station, with the chord width $2R\sin(\pi/n_p)$ and an axial length such that the cell area equals the tributary area. The small gaps between the axial bands have no mechanical meaning.

## Examples

Mohr-Coulomb shaft with Gaussian soil-stress recovery, capped hyperbolic base, unilateral contact and a ghost zone limited to the shaft (benchmark [A3](../../benchmark/embedded/interaction-surface-axial-pile.md)):

```numgeo
*Embedded region, interaction-surface, type=Mohr-Coulomb, sigma=soil, recovery=gaussian, ghost=shaft, nb=1, baselaw=hyperbolic, bfac=18.48, bexp=0.2553
embedded-pile-1-shaft, host, embedded-pile-1-toe, 0.8, 43760, 481357, 264413, 0.75, 25.11, 1691, 75000, 0.3
```

Constant skin traction, no base, no ghost zone (benchmark [A0](../../benchmark/embedded/interaction-surface-fixed-host-pull-out.md)):

```numgeo
*Embedded region, interaction-surface, type=constant, np=4, ghost=no
embedded-pile-1-shaft, host, none, 0.2, 100000, 0, 0, 100, 0
```

With `none`, `k_b` and `sigma_lim` are read but no base contribution is generated.

!!! warning "Limitations"

    - Only three-dimensional models and beam elements with rotational degrees of freedom (`u2-beam-3D`, `u3-beam-3D`) are supported; only circular sections.
    - The coupling is defined in the reference configuration (for a pile installed by `*Model change, add` in the current configuration at its installation) and does not follow large deformations of the host (`nlgeom`); there is no re-search of the host elements (no finite sliding).
    - The same $k_t$ is used for the axial and the circumferential direction; for `type=constant`, `t_ult` also serves as the in-plane base cap.
    - No interface dilatancy, no installation effects, no cyclic degradation.
    - `*Embedded region, interaction-surface` is not available in explicit dynamic steps.
    - The guest elements of a region are removed and activated together; a restart after the installation of a pile in the current configuration is not possible (error message), see [Construction stages, reset and restart](#construction-stages-reset-and-restart).
    - Do not combine different embedded-region methods for the same guest elements.

---

<div class="grid cards" markdown>

-   :material-update:{ .lg .middle } __Theory manual__

    ---

    [:octicons-arrow-right-24: The theory behind it](../../theory/embedded-regions/interaction-surface.md)

-   :material-school:{ .lg .middle } __Tutorial__

    ---

    [:octicons-arrow-right-24: Axially loaded pile step by step](../../tutorial/embedded-beams/pile-interaction-surface.md)

</div>

---
