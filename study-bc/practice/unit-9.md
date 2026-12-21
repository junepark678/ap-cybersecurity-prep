# Unit 9 practice worksheet

Write a setup, a reason for the method and a check for each result. Give exact
values unless you choose a decimal to check your work. Use a separate sheet for
your calculations.

[Unit 9 guide](../guides/unit-9.md) · [Open the separate answer key after attempting the worksheet](../answers/unit-9.md)

## Derivatives of parametric curves

A sensor head moves along \(x=3t+2,\ y=t^2-2t\). At \(t=2\), give the point
and the equation of the tangent. Explain why the slope formula applies.

## Second derivatives of parametric curves

For \(x=t^3,\ y=t^2\) near \(t=1\), find \(d^2y/dx^2\) at \(t=1\).
Use its sign to state the concavity there.

## Arc length of a parametric curve

Find the exact length of \(x=t,\ y=\tfrac23(t+1)^{3/2}\) on \(0\le t\le2\).
Write the length integral in \(t\) before evaluating it.

## Vector-valued functions

A cart has velocity \(\vec{v}(t)=\langle4,2t+1\rangle\) in meters per second
and position \(\vec{p}(2)=\langle1,-3\rangle\) in meters. Find its acceleration
and its position at \(t=3\).

## Planar motion (velocity, speed and distance)

A trolley has velocity \(\vec{v}(t)=\langle3(t-1),4(t-1)\rangle\) in meters
per second for \(0\le t\le3\) seconds. Find its displacement and total distance.
Identify the time when it reverses direction.

## Slopes of polar curves

For \(r=1+\sin\theta\), find the Cartesian point and tangent slope at \(\theta=0\).
Show both Cartesian rates.

## Area enclosed by a polar curve

Find the total area inside \(r=2+\cos\theta\). State an interval that traces the
boundary once and explain your choice.

## Area between polar curves

Find the area inside \(r=1+\cos\theta\) and outside \(r=1\). State the angles
where the boundaries meet and identify the outer radius between them.

**Offline calculator lab: a garden border.** A garden's outer boundary is
\(r=2+\cos\theta\) meters, measured from a central stake. A circular path
of radius 2 meters is centered on the same stake. Find the area inside the
garden and outside the path. Treat both boundaries as ideal curves.

1. By hand, explain why the outer boundary is traced once on a full turn and
   find the angles at which its radius equals 2. Identify the interval of rays
   where the garden boundary is farther from the stake, and sketch the region.
2. In the offline calculator, select **Graphing** and **Radians**. Enter
   `r = 2 + cos(theta)` in one expression and
   `r = 2 + 0*theta` in another (press Enter between rows). Under **Bounds**
   enter -4, 4, -4, 4 for x min, x max, y min, y max and select **Apply bounds**.
   Compare the graph with your sketch. The second row includes theta so it is
   drawn as a polar path. In **Trace a path or sequence**, select the first
   path and enter `pi/2` for **Value of theta**; record its radius and Cartesian
   coordinates. Explain how this point relates to the circular path.
3. Polar paths are not searched for intersections. To check the angle using a
   Cartesian root instead, hide both polar rows with their **Show expression**
   controls, enter `cos(x)` in a new row, and choose **Points**, **Show**,
   **Roots**. Interpret the roots in this view as angles in radians, not as
   Cartesian coordinates of the garden. Explain why these roots solve the
   equal-radius equation and why a graph alone does not prove all intersections.
4. Set up and evaluate the desired area by hand. Then enter
   `integral(((2+cos(x))^2-4)/2,-pi/2,pi/2)` in a new row. Here `x` is the
   integration variable representing the angle in radians. Report an exact
   area and a numerical check in square meters. Give a reasonableness check
   and identify a mistake that would change the result.
