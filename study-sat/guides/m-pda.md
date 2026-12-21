# Problem-Solving and Data Analysis

[Study plan](../plan.md) · [Timed set 2](../sets/mixed-two.md) · [Regression lab](../sets/regression.md) · [Practice](../practice/m-pda.md)

**Scope:** the seven M-PDA skills in `profiles/sat/1.json`. All situations and data in these lessons are original invented examples.

## M-PDA-01 Ratios, rates, proportional relationships, and units

A ratio compares quantities; a rate compares quantities with different units. Keep units attached and divide in the direction that answers the question.

### Worked example

A packing line fills 96 cartons in 8 minutes. Its rate is 96 cartons / 8 minutes = 12 cartons per minute. In 7 minutes at that constant rate it fills 12 × 7 = 84 cartons. The units cancel in (12 cartons/minute)(7 minutes), leaving cartons.

### Error check

Using 8/96 gives minutes per carton, not cartons per minute. If a question asks for the production rate, write the requested unit first and choose the division that yields it. The constant-rate assumption is what permits scaling to 7 minutes.

[Practice](../practice/m-pda.md#m-pda-01--label-printer)

## M-PDA-02 Percentages

A percent is a part per 100. For a percent change, divide the change by the original amount. For two percentages, subtraction gives percentage points; relative percent change uses the original percentage as the base.

### Worked example

A library recorded 150 visits one week and 132 the next. It lost 18 visits.
Divide by the original count to get 18/150 = 0.12, a 12% decrease.
Check the result by finding 12% of 150 and subtracting those 18 visits from 150 to recover 132.

For a share rising from 20% to 32%, the difference is 12 percentage points.
Relative to the original share, the increase is 12/20 = 60%.

### Error check

Calling 32% − 20% a 12% increase confuses percentage points with relative change. Name the base before dividing: a relative increase is change/original. Check 20% × 1.6 = 32%.

[Practice](../practice/m-pda.md#m-pda-02--price-change)

## M-PDA-03 One-variable data (distributions and measures of center and spread)

The mean is total divided by count; the median is the middle after sorting. The range is maximum minus minimum. Choose a measure that fits the question and notice how extreme values affect it.

### Worked example

For daily deliveries 2, 5, 6, 8, 14, the mean is 35/5 = 7 deliveries, the median is 6, and the range is 14 − 2 = 12 deliveries. The unusually high 14 pulls the mean above the median.

### Error check

Taking the middle value before sorting can give a wrong median. Sort first, then locate position (n + 1)/2 for odd n. Do not treat range as a typical value: it uses only the two extremes.

[Practice](../practice/m-pda.md#m-pda-03--package-weights)

## M-PDA-04 Two-variable data (models and scatterplots)

A scatterplot pairs each x-value with a y-value. A linear model y = mx + b has slope m, the change in predicted y per one-unit increase in x, and intercept b, the predicted y when x = 0. Association does not by itself establish cause.

### Worked example

A plant-height model is h = 2.5d + 4, where d is days and h is centimeters. The slope is 2.5 cm/day; the model predicts h = 2.5(6) + 4 = 19 cm after 6 days. The intercept is 4 cm at day 0.

### Error check

The 19 cm prediction is not the slope. Slope is the coefficient of d and has units cm/day; substitute the specified d to get a predicted height in cm. Treat predictions outside the observed range cautiously.

[Practice](../practice/m-pda.md#m-pda-04--cooling-model)

## M-PDA-05 Probability and conditional probability

For equally likely outcomes, probability is favorable outcomes divided by total outcomes. Conditional probability restricts the denominator to the outcomes meeting the condition.

### Worked example

A bag has 6 blue and 4 yellow counters. A counter is drawn at random and kept out, then a second is drawn at random. Given that the first was blue, the probability the second is blue is 5/9: five blue remain among nine counters.

### Error check

After the first blue counter is kept, the original 6/10 no longer applies. Update both the favorable count and total count to 5 and 9. If the first counter is returned, the counts would instead stay 6 and 10; state which process occurs.

[Practice](../practice/m-pda.md#m-pda-05--colored-tokens)

## M-PDA-06 Inference from sample statistics and margin of error

A sample statistic estimates a population value. A reported estimate plus or minus a margin of error gives an interval of plausible values under the stated method and confidence level. Larger representative samples generally reduce sampling variability, but do not fix biased sampling.

### Worked example

A survey estimates that 52% of residents support a proposal, with a margin of error of 3 percentage points. The interval is 49% to 55%. Since it includes 50%, the result alone does not establish that a majority supports it.

### Error check

Do not subtract 3 percent of 52 to get the stated interval: the margin is 3 percentage points. Calculate 52 − 3 = 49 and 52 + 3 = 55. Also do not read the interval as a guarantee that every individual response lies inside it; it describes uncertainty about the population estimate.

[Practice](../practice/m-pda.md#m-pda-06--neighborhood-survey)

## M-PDA-07 Evaluating statistical claims (observational studies and experiments)

An observational study records existing conditions; it can show association but may be affected by confounding variables. A randomized experiment assigns treatments and can better support a causal conclusion when conducted appropriately.

### Worked example

People who choose a walking group report more weekly exercise than people who do not. Because participants chose their group, motivation or schedule could explain some of the difference. This observational comparison supports an association, not a claim that joining caused more exercise.

### Error check

A large difference alone does not remove confounding. Ask how groups were formed and whether other factors could explain the outcome. Random assignment to walking and comparison groups would strengthen a causal test; random sampling instead helps represent a population.

[Practice](../practice/m-pda.md#m-pda-07--study-method-and-quiz-scores)
