# Lab: worked answers

[Return to the lab](../sets/regression.md) · [Set index](../sets/README.md)

## 1. Fit

The linear least-squares model is **y = 1.8x + 3.3**: m = 1.8 and b = 3.3. Independently, the means are x̄ = 1.5 and ȳ = 6. The sum of (x − 1.5)(y − 6) is 9 and the sum of (x − 1.5)² is 5, so m = 9/5 = 1.8 and b = 6 − 1.8(1.5) = 3.3. A line through two selected observations need not be the least-squares line. If the app differs, check paired rows and the Linear model.

## 2. Prediction

At x = 2.5, 1.8(2.5) + 3.3 = **7.8 minutes**. This is interpolation because 2.5 is within the observed x range, 0 to 3. The fitted value need not equal an observed measurement. Using 2.5 as y or calling this extrapolation reverses the roles or ignores the observed x range.

## 3. Residual

At x = 2, the model predicts 1.8(2) + 3.3 = 6.9 minutes. Observed minus predicted is 8 − 6.9 = **1.1** minutes. Valid numeric entries include `1.1`, `1.10`, and `11/10`. Reversing the subtraction yields −1.1, the opposite sign; the observation is above the fitted line.

## 4. Interpretation

The fitted drying time increases by **1.8 minutes per gram** of thickener. This association alone does not establish causation; the description does not give a controlled assignment or rule out other differences between batches. The intercept is the predicted time at zero grams, not the rate of change. Predictions far beyond the measured range would be extrapolations and may be unreliable.
