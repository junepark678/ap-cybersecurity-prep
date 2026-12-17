# Topic 4.4 practice

Choose one answer for each question.

## Question 1

<p>Which observation would an analyst record as a file-based indicator of compromise during an inspection of a device?</p>

<p><strong>A.</strong> A service began running outside its scheduled hours.</p>

<p><strong>B.</strong> A user account acquired unexpected administrative rights.</p>

<p><strong>C.</strong> A process made an unapproved change to a device setting.</p>

<p><strong>D.</strong> A program appeared in a folder associated with malware.</p>

## Question 2

<p><em>Local monitoring at Alderplait Gardens</em></p>

<table>
<thead><tr><th>Device</th><th>Importance</th><th>Local monitoring trial</th></tr></thead>
<tbody>
<tr><td>Collection server</td><td>Critical</td><td>Runs both methods together without slowing requests</td></tr>
<tr><td>Label controller</td><td>Routine</td><td>Prints on time with signature matching but stalls whenever anomaly analysis runs</td></tr>
</tbody>
</table>

<p><strong>Operating policy</strong></p>

<p>Every device must keep working normally with a local detector running. Critical devices must detect known malware patterns and departures from normal activity.</p>

<p>Which combination of signature matching and anomaly analysis meets the policy on both devices?</p>

<p><strong>A.</strong> Use signatures on the server and both methods on the controller.</p>

<p><strong>B.</strong> Use both methods on the server and signatures on the controller.</p>

<p><strong>C.</strong> Use anomaly detection on the server and signatures on the controller.</p>

<p><strong>D.</strong> Use both methods on the server and anomaly detection on the controller.</p>

## Question 3

<p><strong>Pinecross Library pilot notice</strong></p>

<p>The library will replace its signature scanner only if the new detector flags both confirmed threats and takes at most two seconds per scan. Checkout waits for scanning to finish. Both trials used the same two threats and ten harmless files.</p>

<p><em>Pilot results on the same device</em></p>

<table>
<thead><tr><th>Detector</th><th>Threats flagged</th><th>Harmless files flagged</th><th>Scan time per checkout</th></tr></thead>
<tbody>
<tr><td>Signature</td><td>1</td><td>0</td><td>1 second</td></tr>
<tr><td>Hybrid</td><td>2</td><td>1</td><td>4 seconds</td></tr>
</tbody>
</table>

<p>Which finding should the team report about the proposed switch to the hybrid detector?</p>

<p><strong>A.</strong> It met both targets with a scan time of one second per checkout.</p>

<p><strong>B.</strong> It missed the detection target because it flagged a harmless file.</p>

<p><strong>C.</strong> It met the detection target but exceeded the checkout delay limit.</p>

<p><strong>D.</strong> It slowed checkout without catching any additional threat.</p>

## Question 4

<p><strong>Review policy</strong></p>

<p>Flag the account with the most failed sign-ins in the excerpt. Exclude successful sign-ins.</p>

<p><em>Authentication events on study-02</em></p>

~~~text
1  Mar 18 16:24:12 study-02 sshd[3201]: Failed password for mvale from 10.42.5.35 port 45120 ssh2
2  Mar 18 16:24:15 study-02 sshd[3202]: Failed password for aflint from 10.42.5.41 port 45121 ssh2
3  Mar 18 16:24:18 study-02 sshd[3203]: Failed password for lneri from 10.42.5.35 port 45122 ssh2
4  Mar 18 16:24:21 study-02 sshd[3204]: Failed password for aflint from 10.42.5.41 port 45123 ssh2
5  Mar 18 16:24:24 study-02 sshd[3205]: Failed password for nbell from 10.42.5.35 port 45124 ssh2
6  Mar 18 16:24:27 study-02 sshd[3206]: Failed password for aflint from 10.42.5.41 port 45125 ssh2
7  Mar 18 16:24:30 study-02 sshd[3207]: Accepted password for lneri from 10.42.5.52 port 45126 ssh2
8  Mar 18 16:24:33 study-02 sshd[3208]: Failed password for mvale from 10.42.5.54 port 45127 ssh2
~~~

<p>The technician is following the review policy for possible online guessing. Using entries marked <code>Failed password</code>, which account should the technician flag for follow-up?</p>

<p><strong>A.</strong> aflint</p>

<p><strong>B.</strong> lneri</p>

<p><strong>C.</strong> mvale</p>

<p><strong>D.</strong> nbell</p>
