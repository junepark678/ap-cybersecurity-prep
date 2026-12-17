# Topic 4.2 practice

Choose one answer for each question.

## Question 1

<p>A sign-in service saves a password hash along with the account’s random salt and hashing settings. How does it check a password at the next sign-in?</p>

<p><strong>A.</strong> Decrypt the stored hash and compare the resulting text.</p>

<p><strong>B.</strong> Compare the length of the password with the digest length.</p>

<p><strong>C.</strong> Hash the submission with the saved salt and settings, then compare digests.</p>

<p><strong>D.</strong> Hash the saved digest again and compare it with the submitted text.</p>

## Question 2

<p><em>Proposed checks for a boathouse terminal</em></p>

<table>
<thead><tr><th>Plan</th><th>Check one</th><th>Check two</th></tr></thead>
<tbody>
<tr><td>1</td><td>Access card</td><td>Memorized PIN</td></tr>
<tr><td>2</td><td>Password</td><td>Answer to a security question</td></tr>
<tr><td>3</td><td>Fingerprint</td><td>Physical token</td></tr>
<tr><td>4</td><td>Voice pattern</td><td>Password</td></tr>
</tbody>
</table>

<p>Opalstream Club wants two different types of evidence at sign-in. Which proposal falls short even when both checks succeed?</p>

<p><strong>A.</strong> Plan 1</p>

<p><strong>B.</strong> Plan 2</p>

<p><strong>C.</strong> Plan 3</p>

<p><strong>D.</strong> Plan 4</p>

## Question 3

<p><strong>New requirement for the training lab</strong></p>

<p>At a password change, the device must reject a match with any of the six most recent passwords.</p>

<p><em>Current device settings</em></p>

<table>
<thead><tr><th>Setting</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Length</td><td>12 characters minimum</td></tr>
<tr><td>Required characters</td><td>Uppercase and lowercase letters</td></tr>
<tr><td>History</td><td>Two most recent hashes</td></tr>
<tr><td>Failed sign-ins before lockout</td><td>Five</td></tr>
</tbody>
</table>

<p>Which setting should Kitewater College change to enforce the new requirement while leaving the other sign-in rules intact?</p>

<p><strong>A.</strong> Increase the minimum password length to fourteen characters.</p>

<p><strong>B.</strong> Require a digit and a symbol in each replacement password.</p>

<p><strong>C.</strong> Lock the account after four consecutive failed sign-ins.</p>

<p><strong>D.</strong> Retain the hashes of the six most recent passwords.</p>

## Question 4

<p><em>The member uses the same username for both services</em></p>

<table>
<thead><tr><th>Service</th><th>Current password</th><th>Additional check</th></tr></thead>
<tbody>
<tr><td>Booking</td><td>Same as old membership password</td><td>No additional check</td></tr>
<tr><td>Archive</td><td>Same as old membership password</td><td>Present a physical access card</td></tr>
</tbody>
</table>

<p>An intruder knows a member’s username and an old membership password. The intruder has no other credentials or devices belonging to the member. Which conclusion follows from the settings shown?</p>

<p><strong>A.</strong> Both accounts can be opened with just the old membership password.</p>

<p><strong>B.</strong> Neither account can be opened because the services keep separate records.</p>

<p><strong>C.</strong> The booking account is accessible, but the archive still requires the card.</p>

<p><strong>D.</strong> The archive is accessible, but the booking service needs a separate password.</p>
