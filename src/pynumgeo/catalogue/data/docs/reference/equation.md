# Equation

```numgeo
*Equation [, <type>] [, <formulation>]
[*Penalty = <penalty multiplier>]
<equation data>
```

<div class="grid cards" markdown>
-   :material-lightbulb-on-outline:{ .lg .middle } __Theory Manual__

    ---

    [:octicons-arrow-right-24: Multi-point constraints and penalty formulation](../theory/solution-method/multi-point-constraints.md)
</div>

The `*Equation` command defines homogeneous linear constraints between active degrees of freedom (DOFs). It is a step-level command. Depending on the selected type, the constrained DOFs may belong to paired nodes from two node sets or to the same node. All equation types are imposed by the penalty method.

Temperature (`tt`) constraints are not supported by `*Equation`. Prescribe temperature with [`*Boundary`](boundary-conditions/boundary.md#temperature).

A user-defined constant term is not supported; all terms must be written on the left-hand side of the equation. With the optional `<formulation>` = `relative` the equation holds for the DOFs relative to their values at the beginning of the step in which it becomes active, see [Relative formulation](#relative-formulation). The default `total` is the homogeneous equation in the total values of the DOFs.

## Penalty multiplier

The optional line

```numgeo
*Penalty = <penalty multiplier>
```

must immediately follow the `*Equation` command. The prescribed value is the multiplier $\alpha_0$ used to scale the equation penalty with the local tangent stiffness. The default value is $\alpha_0=10^3$. The resulting penalty formulation and its stiffness scaling are described in the [Theory Manual](../theory/solution-method/multi-point-constraints.md#penalty-scaling-in-numgeo).

!!! warning "Explicit dynamic steps"

    [Explicit dynamic steps](step/explicit-dynamic.md) solve the equations of motion with a lumped mass matrix and without a stiffness matrix. The penalty is therefore scaled with the lumped mass $m$ of the constrained DOFs, $\alpha_0\,m$. For two equal masses this spring has the angular frequency $\omega=\sqrt{2\alpha_0}$, independent of the stiffness of the model: with the default $\alpha_0=10^3$ the constraint can be too soft. Choose $\alpha_0$ according to the time increment $\Delta t$ of the step, e.g. $\alpha_0 = 0.1/\Delta t^2$ (the explicit time integration requires $\omega\,\Delta t<2$), and check the constraint in the results.

## General two-set equation

If no type is specified, the command constrains one DOF of a node set to equal one, possibly different, DOF of another node set:

```numgeo
*Equation
[*Penalty = <penalty multiplier>]
<node set 1>, <DOF 1>, <node set 2>, <DOF 2>
```

For every generated node pair, numgeo imposes

$$
d_1-d_2=0.
$$

Both node sets must contain at least one node. If their sizes differ, every node of the larger set is paired with the closest node of the smaller set; a node of the smaller set may therefore participate in more than one equation. If both sets have the same size, the second set is matched to the first set according to the shortest nodal distance.

## EqualDOF

The `EqualDOF` type constrains the same DOF in two node sets:

```numgeo
*Equation, EqualDOF
[*Penalty = <penalty multiplier>]
<node set 1>, <node set 2>, <DOF>
```

The two node sets must contain the same number of nodes. The nodes of the second set are reordered according to their shortest distance from the nodes of the first set, and numgeo imposes

$$
d^{(1)}-d^{(2)}=0
$$

for every generated pair.

## Linear equations with user-defined coefficients

The `linear` type applies the same homogeneous linear equation independently to every node in one node set:

```numgeo
*Equation, linear
[*Penalty = <penalty multiplier>]
<node set>, <DOF 1>, <factor 1>, <DOF 2>, <factor 2> [, ..., <DOF n>, <factor n>]
```

At least two DOF/factor pairs must be specified. For every node $m$ in the named set, numgeo generates

$$
\sum_{k=1}^{n} a_k d_k^{(m)}=0,
$$

where $a_k$ is `<factor k>` and $d_k^{(m)}$ is `<DOF k>` at node $m$. The definition does not pair different nodes with each other. All listed DOFs must be active at every node in the set.

The syntax uses coefficient pairs while retaining numgeo's set-based input: all terms refer to the same node, and the equation is replicated over the complete node set. All DOF/factor pairs must be given on the same input record.

For example,

```numgeo
*Equation, linear
*Penalty = 1.0e+04
Soil.left-free, u1, -3.8268343236508978e-01, u2, 9.2387953251128674e-01
```

imposes, at every node in `Soil.left-free`,

$$
-0.38268343236508978\,u_1
+0.92387953251128674\,u_2=0.
$$

This can be used, for example, to suppress displacement in a prescribed direction on an inclined boundary.

!!! note "Coefficient scaling"

    The factors are used exactly as entered and are not normalised internally. Multiplying every factor by a common value leaves the exact homogeneous equation unchanged, but changes the numerical penalty contribution by the square of that value. Coefficients of comparable magnitude, preferably of order unity, should therefore be used. An equation for which all factors are zero is rejected.

## Relative formulation

By default an equation constrains the **total** values of the DOFs, e.g. $d^{(1)}-d^{(2)}=0$ for `EqualDOF`. If such an equation becomes active in a later step, in which the two DOFs already differ, the constraint removes this difference within the first increment of the step: the nodes are pulled together. This is not intended for a connection that is **installed during the analysis**, e.g. the head of an anchor that is tied to a wall after an excavation step has already displaced the wall, while the anchor is activated in its design position.

The optional keyword `<formulation>` on the command line selects the formulation. It is available for the general two-set equation, `EqualDOF` and `linear`:

```numgeo
*Equation [, <type>], relative
*Equation [, <type>], total
```

- `total` (default; omitting the keyword is equivalent): $\sum_k a_k d_k = 0$.

- `relative`: $\sum_k a_k \left(d_k-d_k^{ref}\right)=0$. The reference values $d_k^{ref}$ are the converged values of the DOFs at the beginning of the first step of the definition, i.e. the state at the end of the previous step, after a [`*Reset`](reset.md) of this step and after the positioning of activated nodes ([`*Model change, add, position=deformed`](model-change/elements.md#position-of-the-new-nodes-position)). The activation of the equation does not move the DOFs and causes no constraint forces; from then on the *changes* of the DOFs are coupled. For `EqualDOF` and the general two-set equation the two DOFs keep their difference.

`*Equation` is a step-level command and has to be repeated in every step in which it acts. If the same relative equation (same type, node sets, DOFs and factors) is defined in the following step, it **keeps its reference values**; they are not captured anew at the beginning of every step. If the equation is missing in a step, it is released in this step, and a later definition captures a new reference state.

!!! example "Anchor head tied to a wall after an excavation step"

    ```numgeo
    ** step 2: excavation, the anchor is not active (removed in step 1)
    *Step, name=Excavation
    ...
    *End step
    ** step 3: the anchor is activated strain-free and its head is tied to the displaced wall
    *Step, name=Anchor_installation
    ...
    *Model change, add, position=deformed
    Anchor
    *Equation, EqualDOF, relative
    Wall_at_anchor, Anchor_head, u1
    *Equation, EqualDOF, relative
    Wall_at_anchor, Anchor_head, u2
    *End step
    ** step 4: the same equations keep the reference state of step 3
    *Step, name=Excavation_2
    ...
    *Equation, EqualDOF, relative
    Wall_at_anchor, Anchor_head, u1
    *Equation, EqualDOF, relative
    Wall_at_anchor, Anchor_head, u2
    *End step
    ```

    Define the equation from the step in which the anchor is activated, not in the steps before: the DOFs of a node without active elements are frozen ([restrictions of `*Model change`](model-change/elements.md#restrictions)), and an equation on such a node holds the other node against the frozen values.

The log file lists for every step the relative equations whose reference state was captured or kept.

* [`*Reset`](reset.md) of the displacements shifts the reference values by the removed displacements; the constraint and its forces are unchanged.
* The reference values are not part of the [restart files](restart.md). An analysis can be continued with a step in which a relative equation becomes active. If the first step of the continued analysis repeats a relative equation of the previous step, numgeo stops with an error. A step that is continued after a PFEM remeshing cannot contain relative equations (error).
* A node of an activated element that is held only by a relative equation is not connected to the active mesh for `position=deformed` and keeps its design position. Its displacement output therefore does not contain the displacement of the node it is tied to at the time of the installation; forces and deformations of the elements are not affected.
* The keyword is not available for rigid bodies.

!!! note "Prescribed DOFs"

    A generated equation is inactive if all of its DOFs are already prescribed by boundary conditions. If no active equation remains for an `*Equation` definition, numgeo terminates the analysis with an input error.

## Available degrees of freedom

Degrees of freedom that can be constrained using the `*Equation` keyword are listed below. A DOF can only be used at nodes for which it is active.

| Degree of freedom | `numgeo` key |
|---|---|
| Solid displacement in the $x_1$, $x_2$ and $x_3$ directions | `u1`, `u2`, `u3` |
| Water displacement in the $x_1$, $x_2$ and $x_3$ directions | `w1`, `w2`, `w3` |
| Pore-water pressure | `pw` |
| Pore-air pressure | `pa` |
