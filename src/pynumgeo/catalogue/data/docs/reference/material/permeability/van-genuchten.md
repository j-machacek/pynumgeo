#Van Genuchten - Mualem model

The input line for the van Genuchten-Mualem model takes the following form:
		
	*Relative permeability = van Genuchten 
	k^w_min, k^a_min,  n
		
The material parameters are given in the following:

* $k^{\beta}_{min}$ is the minimum relative permeability of pore water ($\beta = w$) and pore air ($\beta = a$), respectively.
    A small value $k^w_{min} > 0$ helps the iteration when a steady state with very large time increments is calculated in coarse soil high above the water table, where the relative permeability is otherwise nearly zero. Example: excavation with twelve wells in sand (36 750 nodes, one thread) with 32 increments without rejection for $k^w_{min} = 10^{-4}$; with $k^w_{min} = 0$ increments were rejected repeatedly. The water levels in the wells differ by less than 1 mm. The water conducted through the dry soil increases with $k^w_{min}$; keep $k^w_{min} = 0$ for the infiltration into dry soil, or check its influence.
* $n$ is the van Genuchten parameter, see the [hydraulic model](../hydraulic/van-genuchten.md).

---

<div class="grid cards" markdown>

-   :material-update:{ .lg .middle } __Theory manual__

    ---

    [:octicons-arrow-right-24: The theory behind the implementation](../../../theory/constitutive-models/rel-permeability-models/van-genuchten.md)

</div>

