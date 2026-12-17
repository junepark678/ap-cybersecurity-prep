# Topic 3.4 answers

## Question 1 • B

<p>A stateless filter can check the current packet’s ports, addresses and protocol. It lacks the history needed to recognize an established session or a completed conversation. Reading a private note would require inspecting content beyond the header.</p>

<p><strong>A.</strong> Recognizing an established session requires connection history.</p>

<p><strong>B.</strong> The destination port is a field available to the filter.</p>

<p><strong>C.</strong> A summary of earlier packets requires information beyond this header.</p>

<p><strong>D.</strong> A private note would be part of the content being carried.</p>

## Question 2 • C

<p>Start with the denial in rule 2. A matching packet needs TCP, destination port 443 and a source in the 10.42.7.0 through 10.42.7.255 range. The TCP packet from 10.42.7.18 to port 443 fits. Changing the source to 10.42.6.18, switching to UDP or using port 8443 leads to a different, permitted case.</p>

<p><strong>A.</strong> Rule 1 permits TCP on port 443 from the range containing 10.42.6.18.</p>

<p><strong>B.</strong> The packet uses UDP, which rule 3 permits on port 443.</p>

<p><strong>C.</strong> The source is in the range denied by rule 2 for TCP on port 443.</p>

<p><strong>D.</strong> The port is 8443, so the TCP packet matches the permission in rule 4.</p>

## Question 3 • A

<p>The permitted range starts at 172.25.12.90 and ends at 172.25.12.130. Both endpoints and the address ending in 121 are covered. A separate rule for 172.25.12.89 adds the missing approved source while preserving the existing range.</p>

<p><strong>A.</strong> This address is just below the permitted range.</p>

<p><strong>B.</strong> The lower endpoint is included in the existing rule.</p>

<p><strong>C.</strong> This address lies between the two limits.</p>

<p><strong>D.</strong> The upper endpoint is included in the existing rule.</p>

## Question 4 • D

<p>Trace the test request before choosing a rule. It stays inside the lab, so changes at the internet connection cannot stop it. The records boundary is on its path. Putting a filter there lets the lab keep the catalog public and give the records service its own stricter policy. Copying the catalog policy would lose that distinction.</p>

<p><strong>A.</strong> Blocking outside visitors would close the public catalog and leave the internal route unchanged.</p>

<p><strong>B.</strong> A filter at that boundary could see the request, but a public service policy is too permissive for staff records.</p>

<p><strong>C.</strong> The new rule would sit on a device the test request never crosses.</p>

<p><strong>D.</strong> The rule would cover the actual route and enforce the staff restriction at the destination.</p>
