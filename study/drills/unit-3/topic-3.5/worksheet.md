# Topic 3.5 practice

Choose one answer for each question.

## Question 1

<p><em>Thimblerock Press incident record</em></p>

<table>
<thead><tr><th>Source</th><th>Event</th></tr></thead>
<tbody>
<tr><td>Network intrusion detection system (NIDS)</td><td>Warned staff of a flood of requests to the order page.</td></tr>
<tr><td>Order server</td><td>Remained unreachable after the warning.</td></tr>
<tr><td>Analyst</td><td>Blocked the source by hand. The page recovered.</td></tr>
</tbody>
</table>

<p>Which change would let the network tool block the source automatically when it detects the flood?</p>

<p><strong>A.</strong> Use a network intrusion prevention system with automatic intervention enabled.</p>

<p><strong>B.</strong> Add a second network intrusion detection system to confirm the alert.</p>

<p><strong>C.</strong> Use a security information and event management system to correlate logs.</p>

<p><strong>D.</strong> Configure the existing detection system to notify staff at a lower threshold.</p>

## Question 2

<p><em>Firewall observations from pine-edge</em></p>

~~~text
1  May 6 16:04:10 pine-edge kernel: [UFW BLOCK] IN=eth1 OUT= SRC=10.42.3.20 DST=10.42.4.8 PROTO=TCP PORT=443
2  May 6 16:04:12 pine-edge kernel: [UFW BLOCK] IN=eth1 OUT= SRC=10.42.3.32 DST=10.42.4.8 PROTO=TCP PORT=443
3  May 6 16:04:13 pine-edge kernel: [UFW BLOCK] IN=eth1 OUT= SRC=10.42.3.56 DST=10.42.4.8 PROTO=TCP PORT=443
4  May 6 16:04:15 pine-edge kernel: [UFW ALLOW] IN=eth1 OUT= SRC=10.42.3.20 DST=10.42.4.8 PROTO=TCP PORT=8443
5  May 6 16:04:19 pine-edge kernel: [UFW BLOCK] IN=eth1 OUT= SRC=10.42.3.32 DST=10.42.4.8 PROTO=TCP PORT=443
6  May 6 16:04:20 pine-edge kernel: [UFW BLOCK] IN=eth1 OUT= SRC=10.42.3.44 DST=10.42.4.8 PROTO=TCP PORT=443
7  May 6 16:04:23 pine-edge kernel: [UFW BLOCK] IN=eth1 OUT= SRC=10.42.3.32 DST=10.42.4.8 PROTO=TCP PORT=443
8  May 6 16:04:25 pine-edge kernel: [UFW BLOCK] IN=eth1 OUT= SRC=10.42.3.56 DST=10.42.4.8 PROTO=TCP PORT=443
9  May 6 16:04:26 pine-edge kernel: [UFW ALLOW] IN=eth1 OUT= SRC=10.42.3.20 DST=10.42.4.8 PROTO=TCP PORT=8443
10  May 6 16:04:28 pine-edge kernel: [UFW ALLOW] IN=eth1 OUT= SRC=10.42.3.20 DST=10.42.4.8 PROTO=TCP PORT=8443
~~~

<p>Which source address appears in the most firewall entries marked <code>UFW BLOCK</code>?</p>

<p><strong>A.</strong> 10.42.3.20</p>

<p><strong>B.</strong> 10.42.3.32</p>

<p><strong>C.</strong> 10.42.3.44</p>

<p><strong>D.</strong> 10.42.3.56</p>

## Question 3

<p><em>AI detector review</em></p>

<table>
<thead><tr><th>Case</th><th>Model assessment</th><th>Detector response</th><th>Investigation result</th></tr></thead>
<tbody>
<tr><td>I</td><td>Above the alert threshold</td><td>Alert sent</td><td>Routine library activity</td></tr>
<tr><td>II</td><td>Below the alert threshold</td><td>No alert</td><td>Confirmed attack</td></tr>
</tbody>
</table>

<p>The model estimates the probability that an event is malicious. An analyst says that both errors were false alarms because both estimates proved misleading. Which comparison correctly accounts for the detector responses and the investigation results?</p>

<p><strong>A.</strong> Both were false alarms because the detector made the wrong decision in each case.</p>

<p><strong>B.</strong> Both were missed attacks because the detector failed to classify either event correctly.</p>

<p><strong>C.</strong> Case I was a missed attack and case II was a false alarm, based on the model estimates.</p>

<p><strong>D.</strong> Case I was a false alarm on routine activity. Case II was a missed attack with no alert.</p>

## Question 4

<p><em>Kitewater College monitoring requirements</em></p>

<table>
<thead><tr><th>Network</th><th>Required coverage</th><th>Budget</th></tr></thead>
<tbody>
<tr><td>Training lab</td><td>Detect departures from a steady, clean baseline, including activity with no known signature.</td><td>Covers the two less expensive methods.</td></tr>
<tr><td>Loan records</td><td>Check known attack signatures and spot deviations from a clean baseline.</td><td>Covers any of the three methods.</td></tr>
</tbody>
</table>

<p>The college can use one detection method on each network. Which plan satisfies both sets of requirements at a cost each network can afford?</p>

<p><strong>A.</strong> Use signature detection for the lab and hybrid detection for loan records.</p>

<p><strong>B.</strong> Use hybrid detection for the lab and hybrid detection for loan records.</p>

<p><strong>C.</strong> Use anomaly detection for the lab and hybrid detection for loan records.</p>

<p><strong>D.</strong> Use anomaly detection for the lab and anomaly detection for loan records.</p>
