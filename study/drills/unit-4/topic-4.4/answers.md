# Topic 4.4 answers

## Question 1 • D

<p>The folder is part of the program’s file path. Finding an executable at a path linked to malware gives an analyst a lead even before anyone runs it. The path alone cannot establish that the program is malicious.</p>

<p>The other clues concern what a service, account or process did. Activity records or system settings would help investigate those events.</p>

<p><strong>A.</strong> Service timing comes from activity records.</p>

<p><strong>B.</strong> A change in privileges concerns an account.</p>

<p><strong>C.</strong> A settings change is evidence about activity on the host.</p>

<p><strong>D.</strong> The folder is part of the executable’s path, which can link it to malware.</p>

## Question 2 • B

<p>The critical server needs a hybrid detector. Signatures catch known patterns, while anomaly analysis flags activity that differs from the baseline. The trial shows the server can run both at once.</p>

<p>On the routine controller, adding anomaly analysis would interrupt printing. Signature matching alone keeps that device monitored and usable.</p>

<p><strong>A.</strong> The controller would stall and the critical server would lack a check for unusual activity.</p>

<p><strong>B.</strong> Both methods run well together on the server. Signatures alone let the controller keep printing.</p>

<p><strong>C.</strong> Anomaly analysis alone leaves the server without matching against known malware patterns.</p>

<p><strong>D.</strong> Even on its own, anomaly analysis stalls the controller.</p>

## Question 3 • C

<p>Read the threat and harmless-file columns separately. The hybrid detector caught both threats and raised one false alarm. The current scanner caught only one threat. The counts cannot tell you which threat it missed.</p>

<p>The library also limits how long a patron waits for a scan. Four seconds exceeds that limit, so better detection alone cannot justify the switch under this policy.</p>

<p><strong>A.</strong> One second was the current scanner’s time. The hybrid scan took four seconds.</p>

<p><strong>B.</strong> The harmless file was a false positive. The detector still caught both threats.</p>

<p><strong>C.</strong> Both threats triggered alerts, but the wait exceeded the two-second allowance.</p>

<p><strong>D.</strong> The current scanner missed one of the two threats. The hybrid detector caught both.</p>

## Question 4 • A

<p>Group failures by account. Rows 2, 4 and 6 give aflint three failures, enough to lead this review. There are two for mvale and one each for lneri and nbell.</p>

<p>Rows 1, 3 and 5 show a different pattern. One address tried three accounts in seconds, which could indicate password spraying. Both patterns deserve investigation. The log alone cannot tell whether someone guessed a password or a user mistyped it.</p>

<p><strong>A.</strong> Rows 2, 4 and 6 show three failures for aflint.</p>

<p><strong>B.</strong> Only row 3 counts for lneri. Row 7 records a success.</p>

<p><strong>C.</strong> Rows 1 and 8 count for mvale even though the source addresses differ.</p>

<p><strong>D.</strong> Row 5 is the only failure for nbell. Two other names appear at the same address.</p>
