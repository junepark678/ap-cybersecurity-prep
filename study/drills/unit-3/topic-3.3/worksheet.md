# Topic 3.3 practice

Choose one answer for each question.

## Question 1

<p><strong>Pinecross Library hosting requirements</strong></p>

<p>Visitors on the internet need access to the catalog. Its server must sit in a separate zone with firewall rules controlling access from the internet and access to the internal network.</p>

<p>Which location meets the library’s requirements?</p>

<p><strong>A.</strong> The private staff segment alongside the lending database</p>

<p><strong>B.</strong> A standalone public connection without a firewall</p>

<p><strong>C.</strong> The internal VLAN used by the staff workstations</p>

<p><strong>D.</strong> A screened subnet between the internet and staff network</p>

## Question 2

<p>A practice device can exchange traffic with peers in its own segment. No traffic crosses between segments. Its segment uses the inclusive range <code>10.42.60.0 - 10.42.60.255</code>. Which peer is within reach?</p>

<p><strong>A.</strong> 10.42.6.60</p>

<p><strong>B.</strong> 10.42.59.217</p>

<p><strong>C.</strong> 10.42.60.217</p>

<p><strong>D.</strong> 172.25.60.217</p>

## Question 3

<p><em>Opalstream Club switch review</em></p>

<table>
<thead><tr><th>Observation</th><th>Finding</th></tr></thead>
<tbody>
<tr><td>Network layout</td><td>Guest and member devices share a switch but use separate VLANs with no forwarding between them.</td></tr>
<tr><td>Incident</td><td>One guest port learned a burst of different hardware addresses. The switch began sending copies of guest traffic to other guest ports.</td></tr>
<tr><td>Proposed change</td><td>Enable port security on the guest port.</td></tr>
</tbody>
</table>

<p>Which statement best explains what the existing segmentation achieved and what the proposed change would add?</p>

<p><strong>A.</strong> The VLANs confined the exposure to guests. Port security would limit addresses learned on the affected port.</p>

<p><strong>B.</strong> The VLANs limited addresses learned on the port. Port security would separate guest devices from member devices.</p>

<p><strong>C.</strong> The VLANs encrypted the copied traffic. Port security would keep the guest network name private.</p>

<p><strong>D.</strong> The VLANs stopped the address flood. Port security would repeat the same protection at the guest port.</p>
