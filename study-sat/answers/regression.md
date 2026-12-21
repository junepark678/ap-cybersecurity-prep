# Worked key for the calculator lab

[Return to the regression lab.](../sets/regression.md)

## Read the fitted line

Task 1, **Fit:** The calculator shows **m = 0.75** and **b = 1.5**, giving
the model \(y = 0.75x + 1.5\). For each additional gram of mass, the model predicts
an increase of 0.75 centimeters in the pointer position. The intercept is
the model's prediction at 0 grams. The table starts at 1 gram, so the
intercept gives a prediction outside the measured range.

To check the fit independently, the mean mass is 3 grams and the mean
position is 3.75 centimeters. The sum of the squared deviations from 3 is
\(4 + 1 + 1 + 4 = 10\). Multiplying each mass deviation by its paired
position deviation and summing gives \(2.50 + 1 + 0.50 + 3.50 = 7.50\).
The least-squares slope is \(7.50/10 = 0.75\), and the line through the
mean point has intercept \(3.75 - 0.75(3) = 1.5\). For example, using only
the first and third rows gives a different slope, so a two-point line is not
the least-squares fit to all four measurements.

If the fit panel asks for a missing value, check that each started row has
both cells filled and that x holds grams. Picking two observed points and
computing a slope through them can give a different result because the
linear fit uses all four measurements. The intercept is a position in
centimeters. The slope is a rate in centimeters per gram.

Skill for tasks 1–4: **M-PDA-04 Two-variable data (models and scatterplots)**.

## P. Predict a position

Task 3, **P — predict:** **`4.125`, `33/8`, or `66/16`.** Each fits the
five-character numeric-entry width. `33/8` and `66/16` are equivalent to
4.125; the latter is unreduced but has the same value. At 3.5 grams the
model predicts
\(0.75(3.5) + 1.5 = 4.125\) centimeters. This is interpolation because
3.5 lies between the smallest and largest observed masses, 1 and 5 grams.
There does not need to be a row at 3.5 grams for the prediction to be an
interpolation. Use the displayed **Predicted y**, not the input mass 3.5, as
the entry value. A prediction outside the observed 1-to-5-gram range would be
an extrapolation.

## R. Find and interpret the residual

Task 4, **R — residual:** **`-0.25`, `-.25`, or `-1/4`.** Each fits the
six-character width allowed for an entry with a leading minus sign. The model
predicts \(0.75(4) + 1.5 = 4.5\) centimeters at 4 grams. The ruler reading is
4.25 centimeters. Observed minus predicted gives \(4.25 - 4.5 = -0.25\)
centimeters, so the data point is below the fitted line. Subtracting in the
reverse order gives `0.25`, which is predicted minus observed rather than the
residual convention used here. Reading a negative residual as above the line
also reverses the comparison: observed is less than predicted. Leave the
units on your scratch work.

Review [M-PDA-04 Two-variable data](../guides/m-pda.md#m-pda-04-two-variable-data-models-and-scatterplots).
