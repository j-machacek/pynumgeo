# Contact

To define the interaction between two or more bodies in numgeo

1. First define [the interaction](./interaction.md) type:

    ```numgeo
    *Interaction, Name=<name>, [user]
    *Normal, Mechanical=<>, [no separation], [stiffness_factor=<>], [non constant], [water-filled gap]
    <Normal contact model properties>
    *Friction, model=<friction model name>, [stiffness_factor=<>]
    <Properties of the friction model>
    ```

2. Use the defined interaction in a [contact pair](./contact-pair.md):

    ```numgeo
    *Contact pair, Interaction=<interaction name>, Discretisation=<Discretisation type> [,Adjust] [, Perturbation] [,General] [,nigp=<n>]
    <Slave Surface>, <Master Surface>
    ```

3. Optionally define special [contact options](./contact-options.md):

    ```numgeo
    *Contact options, Name=<interaction name>, [clearance=<normal contact distance>], [ Check Disp = <Fraction of contact length>], [ Check Dist = <Fraction of contact length>]
    ```

4. Optionally change the [penalty factors](./contact-penalty.md) in a step:

    ```numgeo
    *Contact penalty, instant | ramp | amplitude=<name> [, shear]
    <surface>, <penalty factor>
    ```

!!! note "Partially saturated soils"
    Models with contact pairs use the [saturation profile between the nodes](../../theory/solution-method/unsaturated-flow.md#saturation-profile-between-the-nodes) only in 4-node quadrilaterals and 8-node hexahedra whose edges are inclined by up to 45° to the direction of gravity. The other elements are evaluated at the nodes or at the integration points, and the log file contains a warning ([`*Hydraulic evaluation`](../material/hydraulic/index.md#optional-settings)).

The sub-keywords following are given in the following Sections.
