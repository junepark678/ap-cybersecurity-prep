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

<p>Use the investigation to decide what really happened. In I the tool warned about harmless activity, a false positive. In II it stayed quiet during an attack, a false negative.</p>

<p>A higher threshold can spare staff some false alarms. It can also suppress warnings about real attacks. With the same scores, moving the cutoff up cannot rescue the attack the tool already missed.</p>

<p><strong>A.</strong> The investigation found routine activity in I, and staff received an alert.</p>

<p><strong>B.</strong> Case II was a real attack that generated no warning.</p>

<p><strong>C.</strong> The model already placed II below the cutoff. A higher cutoff would still exclude it.</p>

<p><strong>D.</strong> The alert on routine activity was unnecessary, but a stricter cutoff makes alerts on real attacks harder to trigger too.</p>

## Question 4 • C

<p>Start with the lab. A signature list cannot identify a pattern that has no entry. Both anomaly and hybrid detection can flag departures from normal traffic. Hybrid combines two methods and costs the most, leaving anomaly detection as the affordable fit.</p>

<p>Loan records need both kinds of checks. Anomaly detection alone could miss a known pattern that blends into ordinary traffic. The loan network can afford hybrid detection, which checks signatures as well as the baseline.</p>

<p><strong>A.</strong> Matching known signatures alone would miss the new patterns the lab needs to flag.</p>

<p><strong>B.</strong> Hybrid covers both tasks but is the most expensive method and exceeds the lab budget.</p>

<p><strong>C.</strong> Anomaly detection fits the lab’s budget and baseline requirement. Hybrid supplies both checks on loan records.</p>

<p><strong>D.</strong> The lab is covered, but loan records also require explicit matching against known signatures.</p>
