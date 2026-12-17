# Topic 4.3 practice

Choose one answer for each question.

## Question 1

<p>Asha Flint is drafting handbook guidance on keeping login credentials safe. Which instruction belongs in that section?</p>

<p><strong>A.</strong> Use an approved password manager.</p>

<p><strong>B.</strong> Request permission to install a new editor.</p>

<p><strong>C.</strong> Use approved drives for transferring files.</p>

<p><strong>D.</strong> Apply device updates by the end of the week.</p>

## Question 2

<p><em>Signature scanner history for one unchanged file at the same location</em></p>

<table>
<thead><tr><th>Time</th><th>Event</th></tr></thead>
<tbody>
<tr><td>08:00</td><td>Scan completed without a match</td></tr>
<tr><td>09:10</td><td>Signature database updated</td></tr>
<tr><td>09:30</td><td>Scan reported a match</td></tr>
<tr><td>09:31</td><td>File moved to quarantine</td></tr>
</tbody>
</table>

<p>Which change explains why the second scan identified the file as suspicious?</p>

<p><strong>A.</strong> The scanner found a new version of the file on disk.</p>

<p><strong>B.</strong> The second scan examined a location the earlier scan skipped.</p>

<p><strong>C.</strong> The scanner gained a pattern that matched the file.</p>

<p><strong>D.</strong> The file had already been isolated before the second scan.</p>

## Question 3

<p><strong>Editor maintenance notice</strong></p>

<p>The June edition of the editor contains a security flaw. The July edition corrects it.</p>

<p><em>Maintenance records from four workstations</em></p>

<table>
<thead><tr><th>Record</th><th>Editor in use</th><th>Latest action</th></tr></thead>
<tbody>
<tr><td>1</td><td>July edition</td><td>Editor update installed</td></tr>
<tr><td>2</td><td>June edition</td><td>Editor update downloaded</td></tr>
<tr><td>3</td><td>June edition</td><td>Operating system updated</td></tr>
<tr><td>4</td><td>June edition</td><td>Malware scan found no matches</td></tr>
</tbody>
</table>

<p>Which record supports closing the report specifically because the vulnerable software has been patched?</p>

<p><strong>A.</strong> Record 1</p>

<p><strong>B.</strong> Record 2</p>

<p><strong>C.</strong> Record 3</p>

<p><strong>D.</strong> Record 4</p>

## Question 4

<p><em>Inbound rules on the host</em></p>

<table>
<thead><tr><th>Rule</th><th>Action</th><th>Source</th><th>Destination</th><th>Direction</th><th>Port</th><th>Protocol</th></tr></thead>
<tbody>
<tr><td>1</td><td>Deny</td><td>10.42.8.31</td><td>10.42.8.12</td><td>Inbound</td><td>443</td><td>TCP</td></tr>
<tr><td>2</td><td>Allow</td><td>ALL</td><td>10.42.8.12</td><td>Inbound</td><td>443</td><td>TCP</td></tr>
<tr><td>3</td><td>Deny</td><td>ALL</td><td>10.42.8.12</td><td>Inbound</td><td>8443</td><td>TCP</td></tr>
<tr><td>4</td><td>Deny</td><td>ALL</td><td>10.42.8.12</td><td>Inbound</td><td>ALL</td><td>ALL</td></tr>
</tbody>
</table>

<p>The host firewall at 10.42.8.12 uses the first rule that matches a packet. Which test packet reaches the host under these settings?</p>

<p><strong>A.</strong> Inbound TCP port 443 from 10.42.8.31 to 10.42.8.12</p>

<p><strong>B.</strong> Inbound UDP port 443 from 10.42.8.32 to 10.42.8.12</p>

<p><strong>C.</strong> Inbound TCP port 8443 from 10.42.8.32 to 10.42.8.12</p>

<p><strong>D.</strong> Inbound TCP port 443 from 10.42.8.32 to 10.42.8.12</p>
