# Unit 8 practice answer key

[Return to the worksheet](../practice/unit-8.md) · [Unit 8 guide](../guides/unit-8.md)

## Net change and accumulated amount

The net change is \(\int_0^2(3t-2)dt=[1.5t^2-2t]_0^2=2\) \(\text{m}^3\). The final amount is \(40+2=42\) \(\text{m}^3\).

**Calculator lab — Net inflow over a time interval**

The antiderivative is \(\tfrac32t^2-2t\); evaluating from 0 to 2 gives
\(6-4=2\,\text{m}^3\). The calculator row
`integral(3*x-2,0,2)` gives \(2\). The rate is negative from 0 to \(2/3\) and
positive from \(2/3\) to 2, but the positive signed area is larger, so the net
change is positive. Adding the starting volume gives \(42\,\text{m}^3\).

## Motion from velocity by integration

Displacement is \(\int_0^4(3-t)dt=[3t-t^2/2]_0^4=4\) m. Thus \(s(4)=-2+4=2\) m.

## Area between curves

Solve \(x^2=x+2\), giving \(x=-1,2\). At \(x=0\), the line is above the parabola. Therefore \(A=\int_{-1}^2(x+2-x^2)dx=[x^2/2+2x-x^3/3]_{-1}^2=9/2\) square units.

## Volumes of revolution

Washers have outer radius 3 and inner radius 1. Thus \(V=\pi\int_0^2(3^2-1^2)dx=16\pi\) cubic units.

## Volumes by cross sections

A semicircle with diameter \(x\) has radius \(x/2\) and area \(\tfrac12\pi(x/2)^2=\pi x^2/8\). Therefore \(V=\int_0^2\pi x^2/8\,dx=\pi/3\) cubic units.

## Average value of a function

\(g_{avg}=\frac13\int_1^4(2t+1)dt=\frac13[t^2+t]_1^4=\frac{20-2}{3}=6\). This is the midpoint value \(g(2.5)=6\) for this linear function.

## Arc length of a smooth planar curve

Since \(y'=x^2/2-1/(2x^2)\), the expression \(1+(y')^2\) equals
\((x^2/2+1/(2x^2))^2\). The quantity squared is positive throughout the interval.
\[L=\int_1^2\left(\frac{x^2}{2}+\frac{1}{2x^2}\right)dx
=\left[\frac{x^3}{6}-\frac{1}{2x}\right]_1^2=\frac{17}{12}.\]
The rise is \(19/12-2/3=11/12\) and the run is \(1\). The chord length
\(\sqrt{265}/12\) is smaller than the arc length, as expected.
