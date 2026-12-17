# Topic 3.3 answers

## Question 1 • D

<p>A screened subnet, also called a DMZ, lets visitors reach the catalog while the library controls traffic between that zone and staff systems. Putting the catalog beside either the workstations or the lending database loses that separation. Putting it on a separate, unfiltered connection loses the firewall protection.</p>

<p><strong>A.</strong> The lending database and public server would share a private segment.</p>

<p><strong>B.</strong> An independent connection could separate the server but would lack the required firewall controls.</p>

<p><strong>C.</strong> Staff workstations and the server would share a zone.</p>

<p><strong>D.</strong> A screened subnet provides a distinct public zone with firewall controls at its boundaries.</p>

## Question 2 • C

<p>Read from the left. Both ends of the permitted range begin with 10.42.60. The address 10.42.60.217 shares those three numbers and falls inside the range. The addresses starting with 10.42.6 and 10.42.59 differ at the third number, and the address starting with 172 differs at the first. Isolation blocks traffic to those peers.</p>

<p><strong>A.</strong> The third number is 6. This segment requires 60 in that position.</p>

<p><strong>B.</strong> The third number places this peer just outside the specified group of addresses.</p>

<p><strong>C.</strong> This peer shares the first three numbers, and 217 falls within the stated limits.</p>

<p><strong>D.</strong> The last two numbers match a reachable address, but the first two put it in a different range.</p>

## Question 3 • A

<p>Member devices stayed outside the affected group because the two VLANs were isolated. Guests could still see copies of other guest traffic, so the existing boundary did not prevent the flood.</p>

<p>Port security limits how many hardware addresses the switch learns on that port. That tackles the flood where it starts. Neither measure encrypts the copied data or hides a network name.</p>

<p><strong>A.</strong> Isolation kept the copies in the guest VLAN. A per-port limit addresses the source of the flooding.</p>

<p><strong>B.</strong> The VLANs set traffic boundaries. Port security supplies the limit on learned addresses.</p>

<p><strong>C.</strong> Separating VLANs supplies no encryption. A switch port limit does not hide a network name.</p>

<p><strong>D.</strong> The guest port learned many addresses during the incident despite the existing VLANs.</p>
