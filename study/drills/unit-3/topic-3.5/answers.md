# Topic 3.5 answers

## Question 1 • A

<p>The detector already found the flood. The service recovered after the analyst blocked the source. A network intrusion prevention system (NIPS) can perform that step automatically. A second detector or an earlier warning changes what staff hear. A SIEM combines evidence to help staff investigate. Those alerting and analysis measures leave someone else to apply the block.</p>

<p><strong>A.</strong> A network intrusion prevention system (NIPS) can take the blocking action directly.</p>

<p><strong>B.</strong> A second NIDS can issue another warning. A warning leaves the connection in place.</p>

<p><strong>C.</strong> Combining logs in a SIEM helps staff investigate. Correlation alone does not block the source.</p>

<p><strong>D.</strong> An earlier notification would still leave staff responsible for the block.</p>

## Question 2 • B

<p>First keep the rows marked UFW BLOCK. Then tally the SRC field. The address ending in 32 has three blocks, the one ending in 56 has two, and the other two have one apiece. Counting every row would put the address ending in 20 first because rows 4, 9 and 10 were allowed. Repeated blocks warrant investigation, but they do not establish intent.</p>

<p><strong>A.</strong> Four rows name this source, but the firewall allowed three of them.</p>

<p><strong>B.</strong> Rows 2, 5 and 7 each record a block from this address.</p>

<p><strong>C.</strong> Row 6 records the single block from this source.</p>

<p><strong>D.</strong> Rows 3 and 8 record two blocks, one fewer than the leading source.</p>

## Question 3 • D

<p>The model score is an estimate. Use the investigation to establish what actually happened, then check whether the detector warned anyone. In I it flagged routine activity, a false positive. In II it stayed silent during an attack, a false negative. The analyst grouped the errors together and missed the difference between a needless alert and a missing one.</p>

<p><strong>A.</strong> Only I generated an alert. The error in II was silence during a real attack.</p>

<p><strong>B.</strong> Only II involved an attack. The investigation cleared the activity in I.</p>

<p><strong>C.</strong> This reverses the labels. An alert on harmless activity is a false alarm, and silence during an attack is a miss.</p>

<p><strong>D.</strong> In I staff received a warning about routine activity. In II the attack went undetected.</p>

## Question 4 • C

<p>Start with the lab. A signature list cannot identify a pattern that has no entry. Both anomaly and hybrid detection can flag departures from normal traffic. Hybrid combines two methods and costs the most, leaving anomaly detection as the affordable fit.</p>

<p>Loan records need both kinds of checks. Anomaly detection alone could miss a known pattern that blends into ordinary traffic. The loan network can afford hybrid detection, which checks signatures as well as the baseline.</p>

<p><strong>A.</strong> Matching known signatures alone would miss the new patterns the lab needs to flag.</p>

<p><strong>B.</strong> Hybrid covers both tasks but is the most expensive method and exceeds the lab budget.</p>

<p><strong>C.</strong> Anomaly detection fits the lab’s budget and baseline requirement. Hybrid supplies both checks on loan records.</p>

<p><strong>D.</strong> The lab is covered, but loan records also require explicit matching against known signatures.</p>
