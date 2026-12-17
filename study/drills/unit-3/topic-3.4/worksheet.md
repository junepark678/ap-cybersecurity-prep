# Topic 3.4 practice

Choose one answer for each question.

## Question 1

<p>Which decision can a stateless packet filter make from a packet’s header alone?</p>

<p><strong>A.</strong> Whether the packet continues an established session</p>

<p><strong>B.</strong> Whether the destination port is permitted by a rule</p>

<p><strong>C.</strong> Whether earlier packets completed a conversation</p>

<p><strong>D.</strong> Whether the application content includes a private note</p>

## Question 2

<p><em>Firewall test policy for inbound packets</em></p>

<table>
<thead><tr><th>Rule</th><th>Action</th><th>Direction</th><th>Protocol</th><th>Port</th><th>Source</th></tr></thead>
<tbody>
<tr><td>1</td><td>Allow</td><td>Inbound</td><td>TCP</td><td>443</td><td>10.42.6.0 - 10.42.6.255</td></tr>
<tr><td>2</td><td>Deny</td><td>Inbound</td><td>TCP</td><td>443</td><td>10.42.7.0 - 10.42.7.255</td></tr>
<tr><td>3</td><td>Allow</td><td>Inbound</td><td>UDP</td><td>443</td><td>ALL</td></tr>
<tr><td>4</td><td>Allow</td><td>Inbound</td><td>TCP</td><td>8443</td><td>ALL</td></tr>
</tbody>
</table>

<p><strong>Test report</strong></p>

<p>The firewall denied one of four test packets. The report lost the packet details. Each packet in the test plan matches exactly one listed rule.</p>

<p>Which packet from the test plan could account for the denial?</p>

<p><strong>A.</strong> Inbound TCP port 443 from 10.42.6.18</p>

<p><strong>B.</strong> Inbound UDP port 443 from 10.42.7.18</p>

<p><strong>C.</strong> Inbound TCP port 443 from 10.42.7.18</p>

<p><strong>D.</strong> Inbound TCP port 8443 from 10.42.7.18</p>

## Question 3

<p><strong>Pinecross Library access policy</strong></p>

<p>Keep the existing source range unchanged. Add an individual exception for any approved address outside it. The four addresses listed below are approved. Deny other traffic by default.</p>

<p>The catalog firewall already permits the entire source block <code>172.25.12.90 - 172.25.12.130</code>, including both endpoints. Which approved source needs a separate allow rule?</p>

<p><strong>A.</strong> 172.25.12.89</p>

<p><strong>B.</strong> 172.25.12.90</p>

<p><strong>C.</strong> 172.25.12.121</p>

<p><strong>D.</strong> 172.25.12.130</p>

## Question 4

<p><strong>Training lab network review</strong></p>

<p>The public catalog accepts web requests from any source. The private records service in a separate segment is for staff systems alone. A firewall checks the internet connection in both directions. An internal route connects the two segments without passing through that firewall.</p>

<p>Staff tightened the internet firewall, yet a test request from the catalog segment still reached the records service. Which change best corrects the problem while keeping the catalog public?</p>

<p><strong>A.</strong> Block incoming catalog requests from the internet at the existing firewall.</p>

<p><strong>B.</strong> Put a firewall at the records segment and copy the public catalog’s access rules.</p>

<p><strong>C.</strong> Add a rule to the internet firewall denying connections from the catalog to the records service.</p>

<p><strong>D.</strong> Filter the internal route at the records segment and permit requests from staff systems alone.</p>
