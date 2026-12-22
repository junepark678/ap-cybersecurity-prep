# Unit 8 · Applications of integration

**Scope** Shared AB/BC, with BC-only extension marked below. [Study checklist](../checklist.md) · [Unit 8 reference](../reference/unit-8.md)

## Prerequisites

- Evaluate definite integrals and interpret them as signed accumulation.
- Find intersections and compare two functions on an interval.
- Use geometric formulas for disks, washers, squares and circles.

## Net change and accumulated amount

The integral of a rate over an interval gives net change. Add the initial amount to recover the ending amount.

### Worked example

A tank contains \(18\) L and receives water at \(r(t)=4-t\) L/min for \(0\le t\le3\). The net change is \(\int_0^3(4-t)dt=12-4.5=7.5\) L, so the final amount is \(25.5\) L.

### Why it works

The Fundamental Theorem of Calculus says integrating the derivative accumulates the change in the original quantity. A negative rate would subtract from the amount.

### Error check

The rate stays positive on this interval, so the tank amount must increase. The units \(\text{L/min}\cdot\text{min}\) reduce to liters.

[Practice net change and accumulated amount](../practice/unit-8.md#net-change-and-accumulated-amount)

## Motion from velocity by integration

Velocity integrates to displacement. Position at the end equals starting position plus that displacement.

### Worked example

A runner is at \(s(1)=5\) m and has velocity \(v(t)=2t-1\) m/s. Then \(s(3)=5+\int_1^3(2t-1)\,dt=5+[t^2-t]_1^3=5+(6-0)=11\) m.

### Why it works

Since \(s'=v\), the Fundamental Theorem accumulates signed velocity. A negative part of velocity decreases position.

### Error check

The displacement is \(11-5=6\) m over two seconds, so the average velocity is \(6/2=3\) m/s, matching the average of the endpoint velocities \((1+5)/2=3\) m/s.

[Practice motion from velocity by integration](../practice/unit-8.md#motion-from-velocity-by-integration)

## Area between curves

For vertical slices, area is the integral of top minus bottom. Find intersections first and split the interval if the curves switch order.

### Worked example

Find the area between \(y=2x\) and \(y=x^2\) on \(0\le x\le2\). Their difference is \(2x-x^2\ge0\), so \(A=\int_0^2(2x-x^2)dx=[x^2-x^3/3]_0^2=4/3\) square units.

### Why it works

Each vertical slice has height \(y_{top}-y_{bottom}\). Integrating those heights sums the area without counting signed cancellation.

### Error check

The curves meet at both endpoints, and \(2x>x^2\) at \(x=1\), confirming the chosen order throughout the interior.

[Practice area between curves](../practice/unit-8.md#area-between-curves)

## Volumes of revolution

A cross section perpendicular to the axis of revolution creates a disk or washer. Integrate its area, including the squared radii.

### Worked example

Rotate the region under \(y=x\) from \(x=0\) to \(x=2\) around the \(x\)-axis. Each disk has radius \(x\), so \(V=\pi\int_0^2x^2dx=8\pi/3\) cubic units.

### Why it works

The disk area is \(\pi r^2\). Summing these cross sections along the axis gives the volume integral.

### Error check

The radius ranges from 0 to 2, so the volume is between 0 and the cylinder volume \(4\pi\cdot2=8\pi\). The computed \(8\pi/3\) is plausible.

[Practice volumes of revolution](../practice/unit-8.md#volumes-of-revolution)

## Volumes by cross sections

When slices perpendicular to an axis have a specified shape, find one cross-sectional area from its dimensions, then integrate.

### Worked example

A solid has square cross sections perpendicular to the \(x\)-axis. The base extends from \(y=0\) to \(y=2-x\), for \(0\le x\le2\). The square side is \(2-x\), so \(V=\int_0^2(2-x)^2dx=8/3\) cubic units.

### Why it works

The side length comes from the base segment at each \(x\). A square of side \(s\) has area \(s^2\), and integration adds the areas along the length of the solid.

### Error check

The side shrinks from 2 to 0, so the volume is positive and less than the \(2\times 2^2=8\) bounding prism.

[Practice volumes by cross sections](../practice/unit-8.md#volumes-by-cross-sections)

## Average value of a function

The average value of \(f\) on \([a,b]\) is its accumulated signed value divided by interval length: \(f_{avg}=\frac1{b-a}\int_a^bf(x)dx\).

### Worked example

For \(f(x)=x^2\) on \([0,3]\), \(f_{avg}=\frac13\int_0^3x^2dx=3\). The continuous function reaches this value at \(x=\sqrt3\), since \(x^2=3\).

### Why it works

The average is the constant height of a rectangle with the same signed area and width \(b-a\). For continuous functions it lies between the minimum and maximum values.

### Error check

Here \(0\le x^2\le9\), so an average of 3 lies within the function's range. The area \(9\) divided by width \(3\) is 3.

[Practice average value of a function](../practice/unit-8.md#average-value-of-a-function)

## Arc length of a smooth planar curve

For a smooth graph \(y=f(x)\), its length from \(a\) to \(b\) is \(\int_a^b\sqrt{1+(f'(x))^2}\,dx\). **BC-only extension.**

### Worked example

Find the length of \(y=-\ln(\cos x)\) for \(0\le x\le\pi/4\). Since \(y'=\tan x\),
\[
L=\int_0^{\pi/4}\sqrt{1+\tan^2x}\,dx
=\int_0^{\pi/4}\sec x\,dx
=\left[\ln(\sec x+\tan x)\right]_0^{\pi/4}
=\ln(1+\sqrt2).
\]

### Why it works

A small horizontal change \(dx\) and vertical change \(dy=f'(x)\,dx\) form a segment of length \(\sqrt{dx^2+dy^2}=\sqrt{1+(f')^2}\,dx\). Integration accumulates those lengths.

### Error check

The endpoint chord has length \(\sqrt{(\pi/4)^2+(\ln\sqrt2)^2}\), about \(0.86\), which is less than \(L=\ln(1+\sqrt2)\), about \(0.88\), as it should. (More precisely, squaring gives chord squared about \(0.737\) and arc length squared about \(0.777\).)

[Practice arc length of a smooth planar curve](../practice/unit-8.md#arc-length-of-a-smooth-planar-curve)
