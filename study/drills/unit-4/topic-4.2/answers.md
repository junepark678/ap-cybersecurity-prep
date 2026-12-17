# Topic 4.2 answers

## Question 1 • C

<p>The service can check what you typed without storing a readable password. It uses the account’s saved salt and settings so the same password produces the same digest. A fresh salt could give a different result even for the right password.</p>

<p>There is no decryption step. Digest length stays fixed across passwords, and hashing the stored digest again would leave the new submission untested.</p>

<p><strong>A.</strong> A password hash has no decryption step that recovers the password.</p>

<p><strong>B.</strong> Different password lengths can produce the same digest length.</p>

<p><strong>C.</strong> The same password, salt and settings reproduce the stored digest.</p>

<p><strong>D.</strong> The new calculation needs the submitted password as its input.</p>

## Question 2 • B

<p>A password and a security answer are two secrets a person knows. Someone who learns both could pass Plan 2 without holding an issued device or presenting a physical trait.</p>

<p>Count factor types. Plan 1 pairs possession with knowledge, Plan 3 pairs a biometric with possession, and Plan 4 pairs a biometric with knowledge.</p>

<p><strong>A.</strong> The card is something held and the code is something known.</p>

<p><strong>B.</strong> A password and a security answer are both things the person knows.</p>

<p><strong>C.</strong> A fingerprint is a physical trait and a token is something held.</p>

<p><strong>D.</strong> A voice pattern is a physical trait and a password is something known.</p>

## Question 3 • D

<p>Consider a password chosen four changes ago. It falls outside a two-password history, even if it still satisfies all the length and character rules. Keeping the six most recent hashes lets the device check the whole prohibited history.</p>

<p>Lockout limits failed sign-ins. Lowering the threshold would leave the device with the same two hashes to check at the next password change.</p>

<p><strong>A.</strong> A long password can still be one the user chose before.</p>

<p><strong>B.</strong> A password meeting both character rules may have been used recently.</p>

<p><strong>C.</strong> A lockout limits failed sign-ins, not password choices during a change.</p>

<p><strong>D.</strong> The six saved hashes allow the service to check each prohibited choice.</p>

## Question 4 • C

<p>Check each sign-in step separately. The exposed username and password satisfy the booking service. Keeping a separate account database offers little protection when the user has reused those credentials.</p>

<p>The same credentials also pass the archive’s password check. Access still depends on presenting the physical card, a possession factor the intruder lacks.</p>

<p><strong>A.</strong> The archive also needs evidence the intruder lacks.</p>

<p><strong>B.</strong> Separate records do not protect a password reused at the booking service.</p>

<p><strong>C.</strong> The disclosed password satisfies booking, while the card requirement remains unmet.</p>

<p><strong>D.</strong> The booking password is the disclosed one and the archive requires another factor.</p>
