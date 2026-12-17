# Topic 4.3 answers

## Question 1 • A

<p>A password policy can direct staff to use a password manager instead of writing credentials down. Requests for new programs belong under software installation. Rules for removable drives and required updates govern acceptable use of devices.</p>

<p><strong>A.</strong> Choosing a secure place to keep credentials is part of password handling.</p>

<p><strong>B.</strong> Requesting an editor concerns permission to install software.</p>

<p><strong>C.</strong> A restriction on removable storage governs device use.</p>

<p><strong>D.</strong> A device update deadline concerns maintenance of the device.</p>

## Question 2 • C

<p>Both scans examined the same file in the same place. What changed was the scanner’s list of known malware patterns. The 09:10 update supplied a signature that matched the file at 09:30.</p>

<p>Quarantine isolates a suspicious file to limit harm. The scanner moved the file at 09:31, after it had already detected the match.</p>

<p><strong>A.</strong> The report confirms that the contents stayed the same.</p>

<p><strong>B.</strong> Both scans examined the same file in the same location.</p>

<p><strong>C.</strong> The database update supplied a new pattern for the later scan.</p>

<p><strong>D.</strong> Isolation followed the second result.</p>

## Question 3 • A

<p>Match the affected application to the fixed version in the notice. Record 1 shows that the editor update was installed and that the July edition is running. Record 2 shows why a download alone is weak evidence.</p>

<p>Both remaining computers still run the June editor. An operating system update fixes a different component, and a clean malware scan cannot establish that a software flaw is gone.</p>

<p><strong>A.</strong> The installed edition contains the fix for the reported flaw.</p>

<p><strong>B.</strong> An available download leaves the affected edition in use.</p>

<p><strong>C.</strong> A current operating system does not replace the affected editor.</p>

<p><strong>D.</strong> A scan result says nothing about applying the editor fix.</p>

## Question 4 • D

<p>Stop at the first rule that matches all packet fields. Rule 1 blocks TCP traffic on port 443 from 10.42.8.31. The same traffic from 10.42.8.32 reaches the broader allowance in rule 2.</p>

<p>Port 443 alone is insufficient. The UDP packet misses both TCP rules for that port and reaches the final denial. The TCP packet on port 8443 is denied earlier by rule 3.</p>

<p><strong>A.</strong> Rule 1 denies this source before the general allowance in rule 2.</p>

<p><strong>B.</strong> The allowance requires TCP, so this UDP packet reaches rule 4.</p>

<p><strong>C.</strong> Port 8443 matches the denial in rule 3.</p>

<p><strong>D.</strong> The source bypasses rule 1 and its TCP packet matches rule 2.</p>
