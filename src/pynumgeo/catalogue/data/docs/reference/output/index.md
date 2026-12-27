# Output definition

```numgeo 
*Output, <type>, <format 1>, <format 2>
*Frequency = <output interval> [, first increment]
*Node, nset = <set name>
<variable 1>, ..., <variable n>
*Element, Elset = < set name>
<variable 1>, ..., <variable n>
*Integration point, Elset = <set name>
<variable 1>, ..., <variable n>
```

This option defines the output for the current step. `<type>` can be `field`, where the specified variables are written to the output file for visualization; `print`, where the variables are written to a text file; or `user`, where the specified variables are written to (initial) user files explained [here](../user/index.md).

The available variables are listed under [Field output](field.md) and [Print output](print.md). For u-T solids, nodal temperature (`TEMP`) is distinct from temperature interpolated to the integration points (`TEMP_IP`); the requested output location determines whether the latter is averaged or written individually.

## Output interval

```numgeo
*Output, field, vtk, binary
*Frequency = 20, first increment
```

`*Frequency` sets the output interval `<output interval>` in increments (integer). The results are written for every increment whose number in the step is a multiple of the interval, and at the end of the step.

With the optional argument `first increment` the first increment of the step is written as well. In a step with 100 increments the example above writes the increments 1, 20, 40, 60, 80 and 100; without the argument the first output is increment 20. Use it if the response at the beginning of the step is of interest but the results of all increments would take too much disk space, e.g. in transient or dynamic steps with many increments.

The argument applies only to the `*Output` request in which it is given (`field`, `print` or `user`) and makes no difference for an interval of 1. In steps with [`*Explicit dynamic`](../step/explicit-dynamic.md) an interval of 1 is replaced by 500 (a warning is written); the argument applies there as well. A step without `*Output, field` continues the field output of the previous step including this argument: its first increment is written, too. Unknown arguments of `*Frequency` stop the analysis with an error message.

## Output location

Output quantities can be requested for different locations in the model:

<p align="center">
  <img src="./images/numgeo_output_location.png" alt="figure 1" width="70%"/><br>
  <em> Figure 1. Graphical representation of the location and calculation of the different output variants </em>
</p>

-   `Node`: Output variables which are to be
    output at the position of the nodes. This option is basically
    available for all variables that are stored and calculated at the
    nodes. This includes, for example, displacement (as well as velocity
    and acceleration), pore water pressure, temperature and heat reactions, but also contact variables.
    For these quantities the output is exact. For output variables which
    are calculated at the integration points (i.e. within the elements
    such as stress, strain and state variables of constitutive
    models), (a) the variables are extrapolated from the integration
    points to the nodes using the shape functions of the element and (b)
    the mean value of all contributions of the integration points of
    elements adjacent to the nodes is calculated. Thus, the node output
    of integration point variables corresponds to an averaged
    extrapolated quantity.

-   `Element:` The element output is available for
    all integration point variables (such as stress, strain, temperature,
    heat flux and state variables of constitutive models). The element output corresponds to
    the mean value of all integration points of the element. Smoothing
    across the element boundaries does not take place.

-   `Integration point:` This form of output is
    available for all quantities which are stored/calculated at the
    integration points (such as stress, strain, temperature, heat flux
    and state variables of constitutive models). Here, the values for each integration point
    are separately given in the output. Thus, no weighting or smoothing
    takes place - the output quantities are therefore exact. The field
    output (VTK) writes them for all elements as the block **Integration points**
    ([`*Integration point` of the field output](field.md#integration-point-output));
    the [print output](print.md#integration-point-output) writes them for an element set.

!!! note "Diagnostic files of the embedded regions"

    Embedded beams with an interaction surface and embedded shells can in addition write the state of every interface point after every converged increment to text files (`<job>-embedded-surface-interactions.res`, `<job>-embedded-plate-interactions.res`, `<job>-embedded-plate-resultants.res`). These files are meant for verification and development and are written only if numgeo is started with the command-line option `diagnostics` ([Running numgeo](../../tutorial/running-numgeo.md)). The regular output of the embedded regions is the VTK output with the variable `embedded`.
