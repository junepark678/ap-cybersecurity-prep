# Unit 8 practice worksheet

Write a setup, a reason for the method and a check for each result. Give exact values unless you choose a decimal to check your work. Use a separate sheet for your calculations.

[Unit 8 guide](../guides/unit-8.md) · [Open the separate answer key after attempting the worksheet](../answers/unit-8.md)

## Net change and accumulated amount

A reservoir starts with \(40\) \(\text{m}^3\). Its net inflow rate is \(3t-2\) \(\text{m}^3\)/hour for \(0\le t\le2\). Find the net change and final amount.

**Calculator lab — Net inflow over a time interval**

Use the reservoir rate above. Predict the signed net change by integrating by
hand, then check it with a definite integral. Decide whether a negative rate at
some times forces the total change to be negative. The output is a volume in
\(\text{m}^3\).

Open **Calculator** in a section that allows graphing, select **Graphing** under
**Mode** if needed, begin with an empty workspace, choose **Radians**, and press
**Reset view**. Type each row and press **Enter** after each.

```text
integral(3*x-2,0,2)
```

Read the scalar result and its accessible text label; report the sign and units,
then add the initial amount to interpret the final reservoir amount.

**Paper route.** Evaluate \([\tfrac32t^2-2t]_0^2\). Its signed area is the
net volume change; add that value to \(40\,\text{m}^3\).

## Motion from velocity by integration

A particle has \(s(0)=-2\) m and \(v(t)=3-t\) m/s. Find \(s(4)\) and its displacement on \([0,4]\).

## Area between curves

Find the area enclosed by \(y=x+2\) and \(y=x^2\) between their intersections.

## Volumes of revolution

Rotate the region between \(y=3\) and \(y=1\), for \(0\le x\le2\), about the \(x\)-axis. Find the volume.

## Volumes by cross sections

A solid has semicircular cross sections perpendicular to the \(x\)-axis with diameter \(d(x)=x\), \(0\le x\le2\). Find its volume.

## Average value of a function

Find the average value of \(g(t)=2t+1\) on \([1,4]\).

## Arc length of a smooth planar curve

Find the exact arc length of \(y=x^3/6+1/(2x)\) for \(1\le x\le2\).
Simplify the radical before integrating. Check your result against the
distance between the endpoints.
