# Initial conditions, Type=velocity / acceleration

```numgeo
*Initial conditions, Type=velocity [, default]
<node set name>, <u1 | u2 | u3>, <initial velocity>
...
*Initial conditions, Type=acceleration [, default]
<node set name>, <u1 | u2 | u3>, <initial acceleration>
...
```

These keywords define the initial time derivatives of translational degrees of freedom for a regular implicit [`*Dynamic`](../step/dynamic.md) analysis. Either field may be supplied independently. Only the `default` option is available; it may be omitted. Place the definitions before the analysis steps, after the referenced global node sets have been defined.

* `<node set name>`: name of a previously defined global node set. The value is assigned to every node of the set.
* `<u1 | u2 | u3>`: translational degree of freedom whose initial derivative is assigned. The selected degree of freedom must exist at every node in the set. Rotational and other degrees of freedom are not supported.
* `<initial velocity>` or `<initial acceleration>`: finite, signed value in the units of the model (m/s or m/s² in SI units).

Specify each keyword at most once and list all required sets and components below it. A node/component can only be assigned once per field, including through overlapping node sets. Nonzero initial values on prescribed degrees of freedom are rejected; zero values are permitted. Unspecified components retain their existing values, which are zero at a fresh start.

For a body whose node set is `BALL`, with positive $y$ upwards:

```numgeo
*Initial conditions, Type=velocity
BALL, u2, -0.5
*Initial conditions, Type=acceleration
BALL, u2, -9.81
```

This gives the whole body a downward initial velocity of 0.5 m/s and a downward initial acceleration of 9.81 m/s². These are starting values; subsequent velocities and accelerations follow from the solution. Loads such as gravity still need to be defined in the step.

---

## Application and supported procedures

The fields initialize the current and committed velocity and acceleration once, at the beginning of the first regular implicit dynamic step. Static preparation steps may precede it. Later dynamic steps continue the computed state, and restart values take precedence over these input fields.

HHT/Newmark and backward Euler time integration are supported. The fields are not supported with explicit integration or IMEX; attempting to initialize them in these procedures produces an error. The option `*Dynamic, INITIAL` is not available and stops the analysis with an error message.

---

## Consistent initial acceleration

numgeo does not automatically solve an initial mass-matrix equilibrium problem. Supply an initial acceleration consistent with the initial stresses, loads, contact, damping and constraints when the zero initial value is inappropriate. For a stress-free body in free flight under constant gravity, the initial acceleration equals gravity. An acceleration field does not apply the corresponding body force or prescribe the acceleration for the rest of the step.

With HHT $\alpha\neq0$, each increment uses $(1+\alpha)\,f(t_{n+1})-\alpha\,f(t_n)$, where the force history $f(t_n)$ is the force of the last converged increment. In the step in which the initial acceleration is applied, the history of the first increment is the force of the initial state: the element forces of the initial displacements, pore pressures, velocity and acceleration with the body forces at step time 0, and the concentrated and distributed loads at step time 0 (`instant` loads in full, `ramp` loads zero, amplitudes at $t=0$). A body falling under gravity therefore accelerates with $g$ from the first increment on. Forces of contact pairs, embedded regions and Robin conditions are not part of this history: they have to vanish at $t=0$, as for a contact that closes only later, and a warning in the message file points this out. Amplitudes of the laboratory types (`lab-...`) cannot be evaluated at $t=0$ in this case and stop the analysis with an error message. The same applies to `*Modify` of state variables in this step and, in the first step of the analysis, to elements with the degree of freedom J (e.g. `U4J4-SOLID`), whose values are set only within the element assembly of the increment.

Without an initial acceleration, the force history of a fresh analysis is zero: loads applied at the beginning of the step act from the first increment on. Earlier versions also used the zero history with an initial acceleration; the first increment then applied $(1+\alpha)$ times the loads present at $t=0$ (for the ball $-8.829\,\mathrm{m/s^2}$ instead of $-9.81\,\mathrm{m/s^2}$ with $\alpha=-0.1$). The tutorial [Bouncing ball: initial velocity](../../tutorial/dynamics/bouncing-ball.md) demonstrates the initial fields, including the load, contact, analytical free-flight check and rebound; its [HHT parameter study](../../tutorial/dynamics/bouncing-ball.md#8-vary-the-hht-alpha-parameter) compares $\alpha=0$, $-0.05$ and $-0.1$.
